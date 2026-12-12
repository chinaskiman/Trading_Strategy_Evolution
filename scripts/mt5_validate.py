"""Read-only, bounded Stage A structural validation of sealed native MT5 CSVs.

The command-line entry point requires two offline attestations before opening
an acquisition manifest or market file: a proposed Director grant and a separate
steward verification record. Neither JSON file authenticates a GitHub decision.
The steward must independently verify the cited Director comment and file
hashes outside this program before execution. No current grant exists.

A completed report requires a final completion marker; artifacts without it are
blocked/incomplete even if a preliminary summary says validation passed. A
crash or power loss can leave scratch or partial artifacts; the steward must
quarantine and inspect such directories before any later run. It never certifies
timezone, feed identity, sessions, completeness, or research readiness.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sqlite3
import sys
import tempfile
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
HISTORICAL_MANIFEST_SHA256 = "a72e5388c17439b7bd828b6268ccb47ff677b29eba862003ba503738f1731ddb"
APPROVALS = ROOT / "data" / "private" / "mt5_validation" / "authorizations"
REPORTS = ROOT / "data" / "private" / "mt5_validation" / "reports"
MANIFEST = ROOT / "data" / "private" / "mt5_acquisition" / TARGET_RUN_ID / "manifest.json"
INPUTS = ROOT / "data" / "raw" / "mt5_acquisition" / TARGET_RUN_ID
REVIEW_CHECKS = ("director_comment_verified", "steward_and_recipients_verified",
                 "files_and_hashes_verified", "operations_and_scope_verified",
                 "expiry_verified", "protected_access_approved")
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


def safe_path(path: Path, expected: Path | None = None, within: Path | None = None) -> Path:
    """Reject symlink/junction components and aliases before file access."""
    if not path.is_absolute():
        raise PermissionError("absolute path required")
    for component in (path, *path.parents):
        if component.is_symlink() or getattr(component, "is_junction", lambda: False)():
            raise PermissionError("symlink or junction path denied")
    resolved = path.resolve(strict=False)
    if path != resolved:
        raise PermissionError("path alias denied")
    if expected is not None and resolved != expected.resolve(strict=False):
        raise PermissionError("unexpected path")
    if within is not None and within.resolve(strict=False) not in resolved.parents:
        raise PermissionError("path outside private authorization area")
    return resolved


def atomic_json(path: Path, value: object) -> None:
    """Replace one private JSON file atomically; completion is multi-file gated."""
    fd, temporary = tempfile.mkstemp(prefix=".writing_", suffix=".json", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(canonical(value) + b"\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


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
        if not isinstance(chunk, dict) or "error" in chunk or set(chunk) - {
                "start_utc", "end_exclusive_utc", "rows", "first_epoch_s", "last_epoch_s"}:
            raise ValueError("invalid or API-error chunk metadata")
        if not isinstance(chunk.get("start_utc"), str) or not isinstance(chunk.get("end_exclusive_utc"), str):
            raise ValueError("invalid chunk boundary types")
        start = epoch_from_text(chunk["start_utc"])
        end = epoch_from_text(chunk["end_exclusive_utc"])
        count = chunk.get("rows")
        if type(count) is not int or count < 0 or start != previous_end or end <= start:
            raise ValueError("invalid chunk boundary or count")
        first, last = chunk.get("first_epoch_s"), chunk.get("last_epoch_s")
        if count == 0:
            if first is not None or last is not None:
                raise ValueError("empty chunk has timestamps")
        elif (type(first) is not int or type(last) is not int or
              not start <= first <= last < end):
            raise ValueError("missing or invalid chunk observed bounds")
        result.append((start, end, count))
        previous_end = end
    if previous_end != envelope[1] or sum(x[2] for x in result) != frame.get("row_count"):
        raise ValueError("chunk coverage/count mismatch")
    return result


def checked_manifest(manifest: object, grant: dict) -> dict:
    """Validate the old acquisition manifest shape before opening CSV files."""
    if not isinstance(manifest, dict) or manifest.get("run_id") != TARGET_RUN_ID or \
            manifest.get("symbol_requested") != "XAUUSD" or \
            manifest.get("errors") != [] or \
            manifest.get("run_id") != grant["source_run_id"] or \
            not isinstance(manifest.get("timeframes"), dict) or \
            set(manifest["timeframes"]) != set(FRAMES):
        raise ValueError("manifest run/timeframes mismatch")
    if (not isinstance(manifest.get("requested_start_utc"), str) or
            not isinstance(manifest.get("requested_end_exclusive_utc"), str)):
        raise ValueError("missing run request envelope")
    envelope = (epoch_from_text(manifest["requested_start_utc"]),
                epoch_from_text(manifest["requested_end_exclusive_utc"]))
    if envelope[0] <= 0 or envelope[1] <= envelope[0]:
        raise ValueError("invalid run request envelope")
    for label in FRAMES:
        frame = manifest["timeframes"][label]
        if not isinstance(frame, dict):
            raise ValueError("invalid timeframe structure")
        if (frame.get("timeframe") != label or
                frame.get("file_name") != f"XAUUSD_{label}_native.csv" or
                frame.get("requested_start_utc") != manifest["requested_start_utc"] or
                frame.get("requested_end_exclusive_utc") != manifest["requested_end_exclusive_utc"] or
                frame.get("api_date_to_inclusive") is not True or
                frame.get("status") != "acquired" or
                frame.get("errors") != [] or
                type(frame.get("row_count")) is not int or frame["row_count"] <= 0 or
                type(frame.get("file_bytes")) is not int or frame["file_bytes"] <= 0 or
                type(frame.get("chunk_count")) is not int or
                type(frame.get("empty_chunks")) is not int or
                type(frame.get("max_chunk_rows")) is not int or
                not isinstance(frame.get("file_sha256"), str) or
                frame["file_sha256"] != grant["input_sha256"][label]):
            raise ValueError("invalid timeframe metadata")
        chunks = checked_chunks(frame, envelope)
        if (frame["chunk_count"] != len(chunks) or
                frame["empty_chunks"] != sum(count == 0 for _, _, count in chunks) or
                frame["max_chunk_rows"] != max(count for _, _, count in chunks)):
            raise ValueError("chunk accounting mismatch")
        first, last = frame.get("first_epoch_s"), frame.get("last_epoch_s")
        if (type(first) is not int or type(last) is not int or
                not envelope[0] <= first <= last < envelope[1]):
            raise ValueError("invalid timeframe observed bounds")
    return manifest


def scan_csv(path: Path, frame: dict, scratch_dir: Path) -> tuple[dict, dict]:
    """Return deterministic counts; declared row order cannot prove API provenance.

    The concatenated CSV lacks per-row request IDs. Cumulative manifest row
    counts give only a proposed chunk assignment, not independent evidence of
    which MT5 request actually produced a row.
    """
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
    fd, scratch_name = tempfile.mkstemp(prefix=".seen_", suffix=".sqlite", dir=scratch_dir)
    os.close(fd)
    scratch = Path(scratch_name)
    connection = None
    try:
        connection = sqlite3.connect(scratch)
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
                if chunk is None:
                    issues.append("chunk_assignment_overflow")
                if epoch is not None:
                    previous = epoch
                if issues:
                    invalid_rows += 1
                    counts.update(issues)
                    if len(examples) < MAX_EXAMPLES:
                        examples.append({"row": rows, "codes": issues})
        if rows != frame["row_count"]:
            counts["row_count_mismatch"] += 1
            counts["chunk_assignment_count_mismatch"] += 1
        if rows == 0:
            counts["empty_file"] += 1
        status = "structurally_valid_returned_rows" if not counts else "blocked_invalid"
        aggregate = {"status": status, "row_count": rows,
                     "invalid_row_count": invalid_rows,
                     "validation_counts": dict(sorted(counts.items()))}
        return aggregate, {"examples": examples, "examples_limit": MAX_EXAMPLES,
                           "chunk_membership_basis": "declared_cumulative_counts_not_independent_request_provenance"}
    finally:
        try:
            if connection is not None:
                connection.close()
        finally:
            for suffix in ("", "-journal", "-wal", "-shm"):
                Path(str(scratch) + suffix).unlink(missing_ok=True)


def utc_instant(value: object) -> datetime:
    if not isinstance(value, str):
        raise PermissionError("UTC instant must be text")
    moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if moment.tzinfo is None or moment.utcoffset() != timedelta(0):
        raise PermissionError("UTC instant must have zero offset")
    return moment


def parse_grant(grant_path: Path, review_path: Path, actor: str,
                manifest: Path, input_dir: Path, output_dir: Path,
                code_hash: str, now: datetime) -> dict:
    """Check two offline attestations, never authenticate a Director decision.

    Before any real run a designated human must independently verify the
    actual GitHub Director comment, scope, hashes and recipients, then record
    that check in the separate private review file. Both files can be forged
    by a local caller; this preflight prevents accidental unscoped execution,
    not malicious circumvention or independent authorization verification.
    """
    safe_path(grant_path, within=APPROVALS)
    safe_path(review_path, within=APPROVALS)
    safe_path(manifest, expected=MANIFEST)
    safe_path(input_dir, expected=INPUTS)
    safe_path(output_dir, expected=REPORTS)
    if not isinstance(actor, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", actor):
        raise PermissionError("unsafe actor")
    if not grant_path.is_file() or not review_path.is_file():
        raise PermissionError("grant and independent review record required")
    grant_bytes = grant_path.read_bytes()
    if len(grant_bytes) > 65536:
        raise PermissionError("grant too large")
    grant = json.loads(grant_bytes)
    required = {"schema_version", "director_approved", "approval_reference", "steward",
                "scope", "operations", "recipients", "not_before_utc", "expires_utc",
                "source_run_id", "manifest_sha256", "input_sha256", "manifest_path",
                "input_directory", "output_directory", "code_sha256", "config_sha256"}
    if not isinstance(grant, dict) or set(grant) != required:
        raise PermissionError("grant schema invalid")
    comment_pattern = r"https://github\.com/chinaskiman/Trading_Strategy_Evolution/issues/3#issuecomment-[0-9]+"
    if (type(grant["schema_version"]) is not int or grant["schema_version"] != 1 or
            grant["director_approved"] is not True or
            not isinstance(grant["approval_reference"], str) or
            re.fullmatch(comment_pattern, grant["approval_reference"]) is None or
            grant["steward"] != actor or grant["scope"] != GRANT_SCOPE or
            type(grant["operations"]) is not list or
            len(grant["operations"]) != len(OPERATIONS) or
            any(type(value) is not str for value in grant["operations"]) or
            set(grant["operations"]) != OPERATIONS or
            type(grant["recipients"]) is not list or grant["recipients"] != [actor] or
            grant["code_sha256"] != code_hash or
            grant["config_sha256"] != hashlib.sha256(canonical(CONFIG)).hexdigest() or
            type(grant["manifest_sha256"]) is not str or
            grant["manifest_sha256"] != HISTORICAL_MANIFEST_SHA256 or
            grant["source_run_id"] != TARGET_RUN_ID or
            type(grant["input_sha256"]) is not dict or
            grant["input_sha256"] != TARGET_INPUT_HASHES):
        raise PermissionError("grant scope or identity invalid")
    for key, actual in (("manifest_path", MANIFEST), ("input_directory", INPUTS),
                        ("output_directory", REPORTS)):
        if type(grant[key]) is not str or Path(grant[key]) != actual:
            raise PermissionError("grant path mismatch")
    start = utc_instant(grant["not_before_utc"])
    end = utc_instant(grant["expires_utc"])
    if start >= end or not start <= now < end:
        raise PermissionError("grant outside authorized time window")
    review_bytes = review_path.read_bytes()
    if len(review_bytes) > 65536:
        raise PermissionError("review record too large")
    review = json.loads(review_bytes)
    if not isinstance(review, dict) or set(review) != {
            "schema_version", "verified_by", "verified_at_utc", "grant_sha256",
            "director_comment_url", "verification_reference", "checks"}:
        raise PermissionError("review record schema invalid")
    reviewer = review["verified_by"]
    if (type(review["schema_version"]) is not int or review["schema_version"] != 1 or
            not isinstance(reviewer, str) or
            re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", reviewer) is None or
            reviewer == actor or
            review["grant_sha256"] != hashlib.sha256(grant_bytes).hexdigest() or
            review["director_comment_url"] != grant["approval_reference"] or
            type(review["verification_reference"]) is not str or
            re.fullmatch(comment_pattern, review["verification_reference"]) is None or
            review["verification_reference"] == grant["approval_reference"] or
            type(review["checks"]) is not dict or
            set(review["checks"]) != set(REVIEW_CHECKS) or
            any(value is not True for value in review["checks"].values()) or
            not start <= utc_instant(review["verified_at_utc"]) <= now):
        raise PermissionError("independent review attestation invalid")
    grant["_attestation"] = {"grant_sha256": hashlib.sha256(grant_bytes).hexdigest(),
                              "review_sha256": hashlib.sha256(review_bytes).hexdigest(),
                              "verified_by": reviewer,
                              "verification_reference": review["verification_reference"]}
    return grant


def validate_run(manifest_path: Path, input_dir: Path, report_dir: Path,
                 grant: dict) -> tuple[dict, dict]:
    with manifest_path.open("rb") as stream:
        manifest_bytes = stream.read(5_000_001)
    if len(manifest_bytes) > 5_000_000:
        raise ValueError("manifest too large")
    manifest_hash = hashlib.sha256(manifest_bytes).hexdigest()
    if manifest_hash != grant["manifest_sha256"]:
        raise ValueError("manifest hash mismatch")
    manifest = checked_manifest(json.loads(manifest_bytes), grant)
    public = {"source_run_id": manifest["run_id"], "manifest_sha256": manifest_hash,
              "code_sha256": grant["code_sha256"],
              "config_sha256": grant["config_sha256"], "frames": {}}
    private = {"frame_diagnostics": {}}
    for label in FRAMES:
        frame = manifest["timeframes"][label]
        filename = frame.get("file_name")
        if filename != f"XAUUSD_{label}_native.csv":
            raise ValueError("unexpected input filename")
        path = safe_path(input_dir / filename, within=input_dir)
        expected = grant["input_sha256"][label]
        found, size = digest_file(path)
        entry = {"input_sha256": found, "file_bytes": size,
                 "expected_row_count": frame.get("row_count")}
        if found != expected or found != frame.get("file_sha256") or size != frame.get("file_bytes"):
            entry.update(status="blocked_hash_or_size_mismatch", row_count=None,
                         invalid_row_count=None, validation_counts={})
        else:
            try:
                aggregate, detail = scan_csv(path, frame, report_dir)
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
    parser.add_argument("--review-record", required=True, type=Path)
    parser.add_argument("--actor", required=True)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--input-dir", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    code_hash, _ = digest_file(Path(__file__))
    now = datetime.now(timezone.utc)
    try:
        grant = parse_grant(args.grant, args.review_record, args.actor,
                            args.manifest, args.input_dir, args.output_dir,
                            code_hash, now)
        if not args.output_dir.is_dir():
            raise PermissionError("private report root must already exist")
    except (OSError, ValueError, TypeError, KeyError, PermissionError) as exc:
        print("Attestation preflight denied: " + type(exc).__name__, file=sys.stderr)
        return 3
    report_id = now.strftime("%Y%m%dT%H%M%SZ_") + uuid.uuid4().hex[:8]
    report_dir = args.output_dir / report_id
    audit = {"report_id": report_id, "actor": args.actor,
             "claimed_director_comment_url": grant["approval_reference"],
             "authorization_authenticated_by_program": False,
             "offline_attestation_only": True,
             "grant_sha256": grant["_attestation"]["grant_sha256"],
             "review_record_sha256": grant["_attestation"]["review_sha256"],
             "verified_by_attestation": grant["_attestation"]["verified_by"],
             "claimed_review_reference": grant["_attestation"]["verification_reference"],
             "operations": sorted(OPERATIONS), "recipients": grant["recipients"],
             "expires_utc": grant["expires_utc"],
             "started_utc": now.isoformat(), "status": "blocked_incomplete"}
    try:
        report_dir.mkdir(mode=0o700, parents=False, exist_ok=False)
        safe_path(report_dir, within=REPORTS)
        atomic_json(report_dir / "access_log.json", audit)
        try:
            public, private = validate_run(args.manifest, args.input_dir,
                                           report_dir, grant)
        except (Exception, KeyboardInterrupt) as exc:
            public = {"status": "blocked", "reason": type(exc).__name__,
                      "research_ready": False, "timestamp_domain_verified": False}
            private = {"error_type": type(exc).__name__}
        public["report_id"] = report_id
        public["complete_only_with_marker"] = True
        private["report_id"] = report_id
        atomic_json(report_dir / "private_diagnostics.json", private)
        atomic_json(report_dir / "public_summary.json", public)
        audit["finished_utc"] = datetime.now(timezone.utc).isoformat()
        audit["status"] = "artifacts_written_pending_marker"
        atomic_json(report_dir / "access_log.json", audit)
        marker = {"report_id": report_id, "status": public["status"],
                  "artifacts": {name: digest_file(report_dir / name)[0] for name in
                                ("access_log.json", "private_diagnostics.json",
                                 "public_summary.json")}}
        atomic_json(report_dir / "completion_marker.json", marker)
        print(json.dumps({"report_id": report_id, "status": public["status"]}))
        return 0 if public["status"] == "structurally_valid_returned_rows" else 2
    except (Exception, KeyboardInterrupt) as exc:
        # No completion marker means every artifact remains blocked, even if a
        # preliminary summary was written before this failure.
        try:
            if report_dir.is_dir():
                audit["status"] = "blocked_output_failure"
                audit["error_type"] = type(exc).__name__
                atomic_json(report_dir / "access_log.json", audit)
        except (Exception, KeyboardInterrupt):
            pass
        print("Validation output incomplete: " + type(exc).__name__, file=sys.stderr)
        return 4


if __name__ == "__main__":
    raise SystemExit(main())
