"""Read-only, bounded Stage A structural validation of sealed native MT5 CSVs.

The command-line entry point requires a scoped Director grant before opening an
acquisition manifest or market file. It never certifies timezone, feed identity,
sessions, completeness, or research readiness. Synthetic tests call the pure
validation helpers with temporary fixtures; they do not bypass the CLI gate.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sqlite3
import sys
import uuid
from collections import Counter
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIELDS = ("time_epoch_s", "time_utc", "open", "high", "low", "close",
          "tick_volume", "real_volume", "spread")
FRAMES = ("M15", "H1", "H4")
INTEGER = re.compile(r"-?(?:0|[1-9][0-9]*)\Z")
MAX_EXAMPLES = 20
GRANT_SCOPE = "whole_history_integrity_including_protected"
OPERATIONS = {"hash", "structural_validate"}
TARGET_RUN_ID = "20261212T142354Z_209daa28"
TARGET_INPUT_HASHES = {
    "M15": "04350ee73fc5d189469734e046fa49cd65244cc1ed7240294fed8d1e9a4b5c6c",
    "H1": "cc780111bfe23622a2646d06decd1d31c3bbb637f33f6bf484e7e21b4fca8ba1",
    "H4": "8e75f657e2041110e51417ac0af0c7c143de704c1824304b54a6c0a3c8f5dd6c",
}
CONFIG = {"schema_version": 1, "fields": FIELDS, "frames": FRAMES,
          "checks": ("schema", "timestamp_rendering", "timestamp_order",
                     "duplicates", "request_membership", "decimal_ohlc",
                     "nonnegative_integer_volume_spread", "hash_size_count"),
          "example_limit": MAX_EXAMPLES}


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True).encode("utf-8")


def digest_file(path: Path) -> tuple[str, int]:
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
            size += len(block)
    return digest.hexdigest(), size


def epoch_from_text(value: str) -> int:
    moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if moment.tzinfo is None or moment.utcoffset() != timezone.utc.utcoffset(moment):
        raise ValueError("request bound must carry a zero UTC offset")
    return int(moment.timestamp())


def rendered_utc(epoch: int) -> str:
    """Check text rendering only; this does not certify the source time domain."""
    return datetime.fromtimestamp(epoch, timezone.utc).isoformat().replace(
        "+00:00", "Z")


def integer(value: str) -> int | None:
    return int(value) if isinstance(value, str) and INTEGER.fullmatch(value) else None


def price(value: str) -> Decimal | None:
    try:
        number = Decimal(value)
        return number if number.is_finite() and number > 0 else None
    except (InvalidOperation, TypeError, ValueError):
        return None


def row_issues(row: dict, previous: int | None, chunk: tuple[int, int] | None,
               envelope: tuple[int, int], seen: sqlite3.Connection) -> tuple[int | None, list[str]]:
    issues: list[str] = []
    if None in row or any(key not in row or row[key] is None for key in FIELDS):
        issues.append("schema_row")
    epoch = integer(row.get("time_epoch_s"))
    if epoch is None:
        issues.append("timestamp_integer")
    else:
        try:
            if row.get("time_utc") != rendered_utc(epoch):
                issues.append("timestamp_rendering")
        except (OverflowError, OSError, ValueError):
            issues.append("timestamp_rendering")
        if not envelope[0] <= epoch < envelope[1]:
            issues.append("outside_request_envelope")
        if chunk is None or not chunk[0] <= epoch < chunk[1]:
            issues.append("outside_request_chunk")
        if previous is not None and epoch <= previous:
            issues.append("timestamp_not_strictly_ascending")
        try:
            seen.execute("INSERT INTO timestamps(value) VALUES (?)", (str(epoch),))
        except sqlite3.IntegrityError:
            issues.append("duplicate_timestamp")
    prices = {name: price(row.get(name)) for name in ("open", "high", "low", "close")}
    for name, value in prices.items():
        if value is None:
            issues.append("invalid_" + name)
    if all(value is not None for value in prices.values()):
        if not (prices["low"] <= prices["open"] <= prices["high"] and
                prices["low"] <= prices["close"] <= prices["high"]):
            issues.append("ohlc_containment")
    for name in ("tick_volume", "real_volume", "spread"):
        value = integer(row.get(name))
        if value is None or value < 0:
            issues.append("invalid_" + name)
    return epoch, issues


def checked_chunks(frame: dict, envelope: tuple[int, int]) -> list[tuple[int, int, int]]:
    chunks = frame.get("chunks")
    if not isinstance(chunks, list) or not chunks:
        raise ValueError("missing chunk metadata")
    result = []
    previous_end = envelope[0]
    for chunk in chunks:
        if not isinstance(chunk, dict) or "error" in chunk:
            raise ValueError("invalid or API-error chunk metadata")
        start = epoch_from_text(chunk["start_utc"])
        end = epoch_from_text(chunk["end_exclusive_utc"])
        count = chunk.get("rows")
        if type(count) is not int or count < 0 or start != previous_end or end <= start:
            raise ValueError("invalid chunk boundary or count")
        result.append((start, end, count))
        previous_end = end
    if previous_end != envelope[1] or sum(x[2] for x in result) != frame.get("row_count"):
        raise ValueError("chunk coverage/count mismatch")
    return result


def scan_csv(path: Path, frame: dict, scratch: Path) -> tuple[dict, dict]:
    """Return deterministic aggregate counts and bounded private diagnostics."""
    envelope = (epoch_from_text(frame["requested_start_utc"]),
                epoch_from_text(frame["requested_end_exclusive_utc"]))
    chunks = checked_chunks(frame, envelope)
    counts: Counter[str] = Counter()
    examples = []
    rows = 0
    invalid_rows = 0
    previous = None
    chunk_index = 0
    chunk_rows = 0
    connection = sqlite3.connect(scratch)
    try:
        connection.execute("CREATE TABLE timestamps(value TEXT PRIMARY KEY)")
        with path.open("r", encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            if tuple(reader.fieldnames or ()) != FIELDS:
                raise ValueError("CSV schema mismatch")
            for row in reader:
                rows += 1
                while chunk_index < len(chunks) and chunk_rows >= chunks[chunk_index][2]:
                    chunk_index += 1
                    chunk_rows = 0
                chunk = chunks[chunk_index][:2] if chunk_index < len(chunks) else None
                chunk_rows += 1
                epoch, issues = row_issues(row, previous, chunk, envelope, connection)
                if epoch is not None:
                    previous = epoch
                if issues:
                    invalid_rows += 1
                    counts.update(issues)
                    if len(examples) < MAX_EXAMPLES:
                        examples.append({"row": rows, "codes": issues})
        if rows != frame["row_count"]:
            counts["row_count_mismatch"] += 1
        if rows == 0:
            counts["empty_file"] += 1
        status = "structurally_valid_returned_rows" if not counts else "blocked_invalid"
        aggregate = {"status": status, "row_count": rows,
                     "invalid_row_count": invalid_rows,
                     "validation_counts": dict(sorted(counts.items()))}
        return aggregate, {"examples": examples, "examples_limit": MAX_EXAMPLES}
    finally:
        connection.close()
        scratch.unlink(missing_ok=True)


def parse_grant(grant_path: Path, actor: str, manifest: Path, input_dir: Path,
                output_dir: Path, code_hash: str, now: datetime) -> dict:
    """Preflight metadata grant before any manifest or market file is opened."""
    if not grant_path.is_file():
        raise PermissionError("grant missing")
    grant = json.loads(grant_path.read_text(encoding="utf-8"))
    required = ("schema_version", "director_approved", "approval_reference", "steward",
                "scope", "operations", "recipients", "not_before_utc", "expires_utc",
                "source_run_id", "manifest_sha256", "input_sha256", "manifest_path",
                "input_directory", "output_directory", "code_sha256",
                "config_sha256")
    if not isinstance(grant, dict) or any(key not in grant for key in required):
        raise PermissionError("grant incomplete")
    if (grant["schema_version"] != 1 or grant["director_approved"] is not True or
            not grant["approval_reference"] or grant["steward"] != actor or
            grant["scope"] != GRANT_SCOPE or set(grant["operations"]) != OPERATIONS or
            not isinstance(grant["recipients"], list) or not grant["recipients"] or
            actor not in grant["recipients"] or grant["code_sha256"] != code_hash or
            grant["config_sha256"] != hashlib.sha256(canonical(CONFIG)).hexdigest() or
            not re.fullmatch(r"[0-9a-f]{64}", grant["manifest_sha256"]) or
            grant["source_run_id"] != TARGET_RUN_ID or
            not isinstance(grant["input_sha256"], dict) or
            grant["input_sha256"] != TARGET_INPUT_HASHES or
            any(not isinstance(v, str) or not re.fullmatch(r"[0-9a-f]{64}", v)
                for v in grant["input_sha256"].values())):
        raise PermissionError("grant scope or identity invalid")
    for key, actual in (("manifest_path", manifest), ("input_directory", input_dir),
                        ("output_directory", output_dir)):
        if Path(grant[key]).resolve() != actual.resolve():
            raise PermissionError("grant path mismatch")
    if not (ROOT / "data" / "private" / "mt5_validation") in output_dir.resolve().parents:
        raise PermissionError("output must be under ignored private validation directory")
    start = datetime.fromisoformat(grant["not_before_utc"].replace("Z", "+00:00"))
    end = datetime.fromisoformat(grant["expires_utc"].replace("Z", "+00:00"))
    if (start.tzinfo is None or end.tzinfo is None or
            start.utcoffset() != timedelta(0) or end.utcoffset() != timedelta(0) or
            start >= end or
            not start <= now < end):
        raise PermissionError("grant outside authorized time window")
    return grant


def validate_run(manifest_path: Path, input_dir: Path, report_dir: Path,
                 grant: dict) -> tuple[dict, dict]:
    manifest_hash, _ = digest_file(manifest_path)
    if manifest_hash != grant["manifest_sha256"]:
        raise ValueError("manifest hash mismatch")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("run_id") != grant["source_run_id"] or set(manifest.get("timeframes", {})) != set(FRAMES):
        raise ValueError("manifest run/timeframes mismatch")
    public = {"source_run_id": manifest["run_id"], "manifest_sha256": manifest_hash,
              "code_sha256": grant["code_sha256"],
              "config_sha256": grant["config_sha256"], "frames": {}}
    private = {"frame_diagnostics": {}}
    for label in FRAMES:
        frame = manifest["timeframes"][label]
        filename = frame.get("file_name")
        if filename != f"XAUUSD_{label}_native.csv":
            raise ValueError("unexpected input filename")
        path = input_dir / filename
        expected = grant["input_sha256"][label]
        found, size = digest_file(path)
        entry = {"input_sha256": found, "file_bytes": size,
                 "expected_row_count": frame.get("row_count")}
        if found != expected or found != frame.get("file_sha256") or size != frame.get("file_bytes"):
            entry.update(status="blocked_hash_or_size_mismatch", row_count=None,
                         invalid_row_count=None, validation_counts={})
        else:
            try:
                aggregate, detail = scan_csv(path, frame, report_dir / f"{label}_seen.sqlite")
                entry.update(aggregate)
                private["frame_diagnostics"][label] = detail
                after, _ = digest_file(path)
                if after != found:
                    entry["status"] = "blocked_input_changed_during_scan"
            except (OSError, ValueError, UnicodeError, csv.Error, sqlite3.Error) as exc:
                entry.update(status="blocked_malformed", row_count=None,
                             invalid_row_count=None, validation_counts={"malformed": 1})
                private["frame_diagnostics"][label] = {"error_type": type(exc).__name__}
        public["frames"][label] = entry
    public["status"] = ("structurally_valid_returned_rows" if all(
        item["status"] == "structurally_valid_returned_rows"
        for item in public["frames"].values()) else "blocked")
    public["research_ready"] = False
    public["timestamp_domain_verified"] = False
    public["validation_sha256"] = hashlib.sha256(canonical(public)).hexdigest()
    return public, private


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grant", required=True, type=Path)
    parser.add_argument("--actor", required=True)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--input-dir", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    code_hash, _ = digest_file(Path(__file__))
    now = datetime.now(timezone.utc)
    try:
        grant = parse_grant(args.grant, args.actor, args.manifest, args.input_dir,
                            args.output_dir, code_hash, now)
    except (OSError, ValueError, TypeError, KeyError, PermissionError) as exc:
        print("Authorization denied: " + type(exc).__name__, file=sys.stderr)
        return 3
    report_id = now.strftime("%Y%m%dT%H%M%SZ_") + uuid.uuid4().hex[:8]
    report_dir = args.output_dir / report_id
    report_dir.mkdir(parents=True, exist_ok=False)
    audit = {"report_id": report_id, "actor": args.actor,
             "approval_reference": grant["approval_reference"],
             "grant_sha256": digest_file(args.grant)[0],
             "operations": sorted(OPERATIONS), "recipients": grant["recipients"],
             "expires_utc": grant["expires_utc"],
             "started_utc": now.isoformat(), "status": "started"}
    (report_dir / "access_log.json").write_bytes(canonical(audit) + b"\n")
    try:
        public, private = validate_run(args.manifest, args.input_dir, report_dir, grant)
    except (OSError, ValueError, TypeError, KeyError, UnicodeError) as exc:
        public = {"status": "blocked", "reason": type(exc).__name__,
                  "research_ready": False, "timestamp_domain_verified": False}
        private = {"error_type": type(exc).__name__}
    public["report_id"] = report_id
    private["report_id"] = report_id
    (report_dir / "public_summary.json").write_bytes(canonical(public) + b"\n")
    (report_dir / "private_diagnostics.json").write_bytes(canonical(private) + b"\n")
    audit["finished_utc"] = datetime.now(timezone.utc).isoformat()
    audit["status"] = public["status"]
    (report_dir / "access_log.json").write_bytes(canonical(audit) + b"\n")
    print(json.dumps({"report_id": report_id, "status": public["status"]}))
    return 0 if public["status"] == "structurally_valid_returned_rows" else 2


if __name__ == "__main__":
    raise SystemExit(main())
