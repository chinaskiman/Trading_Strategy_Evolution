"""Sealed, read-only MT5 candle acquisition for DATA-0001 Stage A.

It never requests account details, changes Market Watch, sends orders, or
publishes market rows. All outputs are written under ignored local data
directories. MT5 API timestamps are saved as returned, with a separate UTC
rendering for inspection only.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata
import json
import math
import operator
import subprocess
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path


UTC = timezone.utc
FIELDS = (
    "time_epoch_s",
    "time_utc",
    "open",
    "high",
    "low",
    "close",
    "tick_volume",
    "real_volume",
    "spread",
)
SYMBOL_FIELDS = (
    "name", "description", "path", "currency_base", "currency_profit",
    "currency_margin", "digits", "point", "trade_tick_size",
    "trade_contract_size", "trade_calc_mode", "trade_mode", "trade_exemode",
    "spread", "spread_float", "visible", "volume_min", "volume_max",
    "volume_step", "start_time", "expiration_time",
)
TERMINAL_FIELDS = (
    "company", "name", "build", "connected", "maxbars", "language",
    "path", "data_path", "commondata_path",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def utc_text(epoch: int) -> str:
    return datetime.fromtimestamp(epoch, UTC).isoformat().replace("+00:00", "Z")


def existing_naive_bounds(path: Path) -> tuple[datetime, datetime]:
    """Use timestamp text only to make a padded acquisition envelope.

    Treating these naive fields as UTC here is a query convenience, NOT a
    scientific assertion about the CSV's timezone or candle boundaries.
    """
    first = last = None
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None or "time" not in reader.fieldnames:
            raise ValueError("existing CSV has no time column")
        for row in reader:
            value = datetime.strptime(row["time"], "%Y-%m-%d %H:%M:%S")
            if first is None:
                first = value
            last = value
    if first is None or last is None or last < first:
        raise ValueError("existing CSV has no ordered timestamp range")
    return first, last


def running_terminal_count() -> int:
    result = subprocess.run(
        ["tasklist", "/FI", "IMAGENAME eq terminal64.exe", "/FO", "CSV", "/NH"],
        capture_output=True, text=True, errors="replace", check=True,
    )
    return sum(
        bool(row) and row[0].lower() == "terminal64.exe"
        for row in csv.reader(result.stdout.splitlines())
    )


def month_after(moment: datetime) -> datetime:
    if moment.month == 12:
        return moment.replace(year=moment.year + 1, month=1, day=1, hour=0,
                              minute=0, second=0, microsecond=0)
    return moment.replace(month=moment.month + 1, day=1, hour=0,
                          minute=0, second=0, microsecond=0)


def windows(start: datetime, end_exclusive: datetime):
    left = start
    while left < end_exclusive:
        right = min(month_after(left), end_exclusive)
        yield left, right
        left = right


def selected_fields(record, names: tuple[str, ...]) -> dict:
    values = record._asdict()
    return {name: values[name] for name in names if name in values}


def unverified_provenance() -> dict:
    """Current terminal metadata is a snapshot, not historical feed proof."""
    return {
        "broker_server_verified": False,
        "original_csv_same_feed_verified": False,
        "historical_feed_provenance_verified": False,
        "historical_sessions_verified": False,
        "research_ready": False,
        "reasons": {
            "broker_server_verified": "No independently confirmed server identifier; terminal path and company do not establish server identity.",
            "original_csv_same_feed_verified": "No external provenance or native-versus-original reconciliation has been approved.",
            "historical_feed_provenance_verified": "Current terminal and symbol settings do not prove historical feed identity or revisions.",
            "historical_sessions_verified": "No broker-backed historical session and DST calendar has been supplied.",
            "research_ready": "Structural collection alone cannot establish source provenance, sessions, completeness or quality acceptance.",
        },
    }


def raw_field(bar, name: str):
    try:
        return bar[name]
    except (KeyError, ValueError, IndexError, TypeError):
        return None


def integer_field(value):
    try:
        number = operator.index(value)
    except TypeError:
        return None, "" if value is None else str(value)
    return number, str(number)


def price_field(value):
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None, "" if value is None else str(value)
    return number, repr(number)


def validate_and_render(bar, chunk_start: int, chunk_end: int,
                        request_start: int, request_end: int,
                        previous_epoch: int | None,
                        seen_in_chunk: set[int]) -> tuple[list, int | None, list[str]]:
    """Validate one native bar while rendering every original field for audit.

    No invalid bar is repaired, filtered or deduplicated. A missing/invalid
    field remains visible in the sealed CSV and is counted in the manifest.
    """
    issues = []
    epoch, epoch_text = integer_field(raw_field(bar, "time"))
    rendered_utc = ""
    if epoch is None:
        issues.append("invalid_timestamp")
    else:
        try:
            rendered_utc = utc_text(epoch)
        except (OverflowError, OSError, ValueError):
            issues.append("invalid_timestamp")
        if not chunk_start <= epoch < chunk_end:
            issues.append("outside_requested_chunk")
        if not request_start <= epoch < request_end:
            issues.append("outside_requested_envelope")
        if epoch in seen_in_chunk or epoch == previous_epoch:
            issues.append("duplicate_timestamp")
        if previous_epoch is not None and epoch < previous_epoch:
            issues.append("timestamp_out_of_order")
        seen_in_chunk.add(epoch)

    prices = {}
    price_texts = {}
    for name in ("open", "high", "low", "close"):
        value, rendered = price_field(raw_field(bar, name))
        prices[name] = value
        price_texts[name] = rendered
        if value is None or not math.isfinite(value) or value <= 0:
            issues.append(f"invalid_{name}_price")
    if all(value is not None and math.isfinite(value) and value > 0
           for value in prices.values()):
        if not (prices["low"] <= prices["open"] <= prices["high"] and
                prices["low"] <= prices["close"] <= prices["high"]):
            issues.append("invalid_ohlc_range")

    integers = {}
    integer_texts = {}
    for name in ("tick_volume", "real_volume", "spread"):
        value, rendered = integer_field(raw_field(bar, name))
        integers[name] = value
        integer_texts[name] = rendered
        if value is None or value < 0:
            issues.append(f"invalid_{name}")

    rendered_row = [
        epoch_text, rendered_utc,
        *(price_texts[name] for name in ("open", "high", "low", "close")),
        integer_texts["tick_volume"], integer_texts["real_volume"],
        integer_texts["spread"],
    ]
    return rendered_row, epoch, issues


def export_timeframe(mt5, symbol: str, label: str, timeframe: int,
                     start: datetime, end: datetime, directory: Path) -> dict:
    path = directory / f"{symbol}_{label}_native.csv"
    report = {
        "timeframe": label,
        "requested_start_utc": start.isoformat(),
        "requested_end_exclusive_utc": end.isoformat(),
        "api_date_to_inclusive": True,
        "row_count": 0,
        "chunk_count": 0,
        "empty_chunks": 0,
        "errors": [],
        "first_epoch_s": None,
        "last_epoch_s": None,
        "max_chunk_rows": 0,
        "chunks": [],
        "invalid_rows": 0,
        "validation_error_counts": {},
        "validation_examples": [],
        "validation_example_limit": 20,
    }
    request_start = int(start.timestamp())
    request_end = int(end.timestamp())
    previous_epoch = None
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(FIELDS)
        for left, right in windows(start, end):
            report["chunk_count"] += 1
            seen_in_chunk = set()
            # The MT5 end parameter is inclusive; subtract one second so
            # adjacent requests cannot share a bar at the window boundary.
            array = mt5.copy_rates_range(symbol, timeframe, left,
                                         right - timedelta(seconds=1))
            chunk = {"start_utc": left.isoformat(),
                     "end_exclusive_utc": right.isoformat()}
            if array is None:
                error = mt5.last_error()
                chunk["error"] = [str(error[0]), str(error[1])]
                report["errors"].append(chunk)
                report["chunks"].append(chunk)
                continue
            chunk["rows"] = len(array)
            report["max_chunk_rows"] = max(report["max_chunk_rows"], len(array))
            if len(array) == 0:
                report["empty_chunks"] += 1
            for row_in_chunk, bar in enumerate(array, start=1):
                rendered, epoch, issues = validate_and_render(
                    bar, int(left.timestamp()), int(right.timestamp()),
                    request_start, request_end, previous_epoch, seen_in_chunk,
                )
                writer.writerow(rendered)
                report["row_count"] += 1
                if epoch is not None:
                    previous_epoch = epoch
                if epoch is not None and rendered[1]:
                    if chunk.get("first_epoch_s") is None:
                        chunk["first_epoch_s"] = epoch
                    chunk["last_epoch_s"] = epoch
                    if report["first_epoch_s"] is None:
                        report["first_epoch_s"] = epoch
                    report["last_epoch_s"] = epoch
                if issues:
                    report["invalid_rows"] += 1
                    for code in issues:
                        counts = report["validation_error_counts"]
                        counts[code] = counts.get(code, 0) + 1
                        if len(report["validation_examples"]) < report["validation_example_limit"]:
                            report["validation_examples"].append({
                                "chunk": report["chunk_count"],
                                "row_in_chunk": row_in_chunk,
                                "error": code,
                            })
            report["chunks"].append(chunk)
    report["file_name"] = path.name
    report["file_bytes"] = path.stat().st_size
    report["file_sha256"] = sha256_file(path)
    report["first_utc"] = (utc_text(report["first_epoch_s"])
                           if report["first_epoch_s"] is not None else None)
    report["last_utc"] = (utc_text(report["last_epoch_s"])
                          if report["last_epoch_s"] is not None else None)
    report["status"] = ("blocked_api_error" if report["errors"] else
                        "blocked_invalid_bars" if report["invalid_rows"] else
                        "blocked_no_rows" if report["row_count"] == 0 else
                        "structurally_valid_returned_rows")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--terminal-path", type=Path, required=True)
    parser.add_argument("--existing-m15", type=Path, required=True)
    parser.add_argument("--symbol", default="XAUUSD")
    args = parser.parse_args()

    project = next(
        (parent for parent in Path(__file__).resolve().parents
         if (parent / "AGENTS.md").is_file()),
        None,
    )
    if project is None:
        parser.error("cannot locate project root containing AGENTS.md")
    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ") + "_" + uuid.uuid4().hex[:8]
    raw_dir = project / "data" / "raw" / "mt5_acquisition" / run_id
    private_dir = project / "data" / "private" / "mt5_acquisition" / run_id
    raw_dir.mkdir(parents=True, exist_ok=False)
    private_dir.mkdir(parents=True, exist_ok=False)
    manifest = {
        "run_id": run_id,
        "purpose": "DATA-0001 Stage A sealed raw acquisition only",
        "started_at_utc": datetime.now(UTC).isoformat(),
        "symbol_requested": args.symbol,
        "existing_file_name": args.existing_m15.name,
        "errors": [],
        **unverified_provenance(),
        "unavailable_or_unverified": [
            "historical broker timezone/DST and session rules",
            "historical spread semantics",
            "historical symbol property revisions",
            "bar publication latency and completeness",
        ],
        "timeframes": {},
    }
    mt5 = None
    initialized = False
    try:
        if not args.terminal_path.is_file():
            raise RuntimeError("specified terminal executable does not exist")
        count = running_terminal_count()
        manifest["running_terminal_process_count"] = count
        if count != 1:
            raise RuntimeError(f"expected exactly one running terminal64.exe; found {count}")
        original_hash = sha256_file(args.existing_m15)
        manifest["existing_m15_sha256_before"] = original_hash
        manifest["existing_m15_bytes"] = args.existing_m15.stat().st_size
        first, last = existing_naive_bounds(args.existing_m15)
        manifest["existing_naive_first"] = first.isoformat()
        manifest["existing_naive_last"] = last.isoformat()
        start = (first - timedelta(days=7)).replace(tzinfo=UTC)
        end = (last + timedelta(days=7, seconds=1)).replace(tzinfo=UTC)
        manifest["query_envelope_note"] = (
            "Padded naive CSV bounds are used only to request overlapping API history; "
            "this does not verify the CSV timestamp timezone."
        )
        manifest["requested_start_utc"] = start.isoformat()
        manifest["requested_end_exclusive_utc"] = end.isoformat()

        import MetaTrader5 as mt5
        manifest["python_version"] = sys.version.split()[0]
        manifest["package_version"] = importlib.metadata.version("MetaTrader5")
        manifest["module_version"] = mt5.__version__
        if not mt5.initialize(str(args.terminal_path), timeout=60000):
            raise RuntimeError(f"MT5 initialize failed: {mt5.last_error()!r}")
        initialized = True
        terminal = mt5.terminal_info()
        if terminal is None:
            raise RuntimeError(f"terminal_info failed: {mt5.last_error()!r}")
        manifest["terminal"] = selected_fields(terminal, TERMINAL_FIELDS)
        manifest["terminal_version_tuple"] = list(mt5.version())
        if not terminal.connected:
            raise RuntimeError("terminal reports disconnected from broker")
        # This checks only local installation matching, never broker/feed identity.
        terminal_folder = Path(terminal.path).resolve()
        if terminal_folder != args.terminal_path.resolve().parent:
            raise RuntimeError("connected terminal path differs from running executable")
        if "server" in terminal._asdict():
            manifest["broker_server"] = terminal._asdict()["server"]
        else:
            manifest["unavailable_or_unverified"].append(
                "broker server identifier (not exposed by terminal_info; account_info not called)"
            )

        symbol = mt5.symbol_info(args.symbol)
        if symbol is None:
            matches = mt5.symbols_get(group=f"*{args.symbol}*")
            manifest["symbol_candidates"] = ([item.name for item in matches]
                                              if matches is not None else [])
            raise RuntimeError(f"symbol_info({args.symbol!r}) unavailable: {mt5.last_error()!r}")
        manifest["symbol_snapshot"] = selected_fields(symbol, SYMBOL_FIELDS)
        manifest["symbol_snapshot_note"] = (
            "Current terminal values are not proof of historical specifications, "
            "spread units, or sessions."
        )

        for label, timeframe in (("M15", mt5.TIMEFRAME_M15),
                                 ("H1", mt5.TIMEFRAME_H1),
                                 ("H4", mt5.TIMEFRAME_H4)):
            manifest["timeframes"][label] = export_timeframe(
                mt5, args.symbol, label, timeframe, start, end, raw_dir
            )
        after = sha256_file(args.existing_m15)
        manifest["existing_m15_sha256_after"] = after
        if after != original_hash:
            raise RuntimeError("existing M15 CSV changed during acquisition")
    except Exception as exc:
        manifest["errors"].append(str(exc))
    finally:
        if initialized:
            mt5.shutdown()
        manifest["finished_at_utc"] = datetime.now(UTC).isoformat()
        metadata_path = private_dir / "manifest.json"
        with metadata_path.open("w", encoding="utf-8") as stream:
            json.dump(manifest, stream, indent=2, default=str)
            stream.write("\n")

    # Console output contains only coverage and status. Broker, server,
    # symbol details, API error text, paths and raw bars remain local.
    summary = {
        "run_id": run_id,
        "status": ("blocked" if manifest["errors"] or any(
            report["status"] != "structurally_valid_returned_rows"
            for report in manifest["timeframes"].values()) else
            "sealed_acquisition_structurally_valid"),
        "research_ready": False,
        "package_version": manifest.get("package_version"),
        "terminal_build": manifest.get("terminal", {}).get("build"),
        "requested_start_utc": manifest.get("requested_start_utc"),
        "requested_end_exclusive_utc": manifest.get("requested_end_exclusive_utc"),
        "existing_file_unchanged": bool(
            manifest.get("existing_m15_sha256_before") and
            manifest.get("existing_m15_sha256_before") ==
            manifest.get("existing_m15_sha256_after")
        ),
        "timeframes": {
            label: {key: report.get(key) for key in (
                "status", "row_count", "first_utc", "last_utc", "file_bytes",
                "file_sha256", "chunk_count", "empty_chunks", "max_chunk_rows",
                "invalid_rows", "validation_error_counts")}
            | {"api_error_chunks": len(report["errors"])}
            for label, report in manifest["timeframes"].items()
        },
        "error_count": len(manifest["errors"]),
    }
    print(json.dumps(summary, indent=2))
    return 2 if manifest["errors"] or any(
        report["status"] != "structurally_valid_returned_rows"
        for report in manifest["timeframes"].values()
    ) else 0


if __name__ == "__main__":
    raise SystemExit(main())
