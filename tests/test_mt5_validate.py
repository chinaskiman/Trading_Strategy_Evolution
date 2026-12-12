"""Synthetic-only tests for the sealed native MT5 structural validator."""

import csv
import hashlib
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr
from datetime import datetime, timedelta, timezone
from pathlib import Path

from scripts import mt5_validate as validator


START = datetime(2024, 2, 5, tzinfo=timezone.utc)
END = START + timedelta(days=1)


def row(epoch, **changes):
    value = {
        "time_epoch_s": str(epoch), "time_utc": validator.rendered_utc(epoch),
        "open": "10.00", "high": "11.00", "low": "9.00", "close": "10.50",
        "tick_volume": "12", "real_volume": "0", "spread": "3",
    }
    value.update(changes)
    return value


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.input_dir = self.base / "raw"
        self.report_dir = self.base / "reports"
        self.input_dir.mkdir()
        self.report_dir.mkdir()
        self.rows = {label: [row(int(START.timestamp()) + 900),
                             row(int(START.timestamp()) + 1800)]
                     for label in validator.FRAMES}

    def make_fixture(self):
        frames = {}
        for label in validator.FRAMES:
            path = self.input_dir / f"XAUUSD_{label}_native.csv"
            with path.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=validator.FIELDS,
                                        lineterminator="\n")
                writer.writeheader()
                writer.writerows(self.rows[label])
            digest, size = validator.digest_file(path)
            frames[label] = {
                "file_name": path.name, "file_sha256": digest, "file_bytes": size,
                "row_count": len(self.rows[label]),
                "requested_start_utc": START.isoformat(),
                "requested_end_exclusive_utc": END.isoformat(),
                "chunks": [{"start_utc": START.isoformat(),
                            "end_exclusive_utc": END.isoformat(),
                            "rows": len(self.rows[label])}],
            }
        manifest_path = self.base / "manifest.json"
        manifest_path.write_text(json.dumps({"run_id": "synthetic", "timeframes": frames}),
                                 encoding="utf-8")
        return manifest_path, {"source_run_id": "synthetic",
                               "manifest_sha256": validator.digest_file(manifest_path)[0],
                               "code_sha256": "0" * 64,
                               "config_sha256": hashlib.sha256(
                                   validator.canonical(validator.CONFIG)).hexdigest(),
                               "input_sha256": {label: frames[label]["file_sha256"]
                                                for label in validator.FRAMES}}

    def test_valid_fixture_is_deterministic(self):
        manifest, grant = self.make_fixture()
        first, private = validator.validate_run(manifest, self.input_dir,
                                                self.report_dir, grant)
        second, _ = validator.validate_run(manifest, self.input_dir,
                                           self.report_dir, grant)
        self.assertEqual(first, second)
        self.assertEqual(first["status"], "structurally_valid_returned_rows")
        self.assertFalse(first["timestamp_domain_verified"])
        self.assertFalse(first["research_ready"])
        self.assertEqual(private["frame_diagnostics"]["M15"]["examples"], [])

    def test_duplicate_order_chunk_and_ohlc_fail_without_repair(self):
        epoch = int(START.timestamp())
        self.rows["M15"] = [row(epoch + 900), row(epoch + 1800),
                            row(epoch + 900, high="8", tick_volume="-1")]
        manifest, grant = self.make_fixture()
        report, private = validator.validate_run(manifest, self.input_dir,
                                                 self.report_dir, grant)
        entry = report["frames"]["M15"]
        self.assertEqual(entry["status"], "blocked_invalid")
        self.assertEqual(entry["row_count"], 3)
        self.assertEqual(entry["invalid_row_count"], 1)
        for code in ("duplicate_timestamp", "timestamp_not_strictly_ascending",
                     "ohlc_containment", "invalid_tick_volume"):
            self.assertEqual(entry["validation_counts"][code], 1)
        self.assertEqual(len(private["frame_diagnostics"]["M15"]["examples"]), 1)

    def test_rendering_envelope_chunk_and_numeric_fields(self):
        epoch = int(START.timestamp())
        self.rows["H1"] = [row(epoch - 1, time_utc="wrong", open="NaN",
                               real_volume="-1", spread="-2")]
        manifest, grant = self.make_fixture()
        report, _ = validator.validate_run(manifest, self.input_dir,
                                           self.report_dir, grant)
        counts = report["frames"]["H1"]["validation_counts"]
        for code in ("timestamp_rendering", "outside_request_envelope",
                     "outside_request_chunk", "invalid_open",
                     "invalid_real_volume", "invalid_spread"):
            self.assertEqual(counts[code], 1)

    def test_hash_mismatch_blocks_scan(self):
        manifest, grant = self.make_fixture()
        grant["input_sha256"]["H4"] = "f" * 64
        report, _ = validator.validate_run(manifest, self.input_dir,
                                           self.report_dir, grant)
        self.assertEqual(report["frames"]["H4"]["status"],
                         "blocked_hash_or_size_mismatch")
        self.assertIsNone(report["frames"]["H4"]["row_count"])

    def test_manifest_hash_mismatch_blocks_before_market_reads(self):
        manifest, grant = self.make_fixture()
        grant["manifest_sha256"] = "f" * 64
        with self.assertRaisesRegex(ValueError, "manifest hash mismatch"):
            validator.validate_run(manifest, self.base / "missing", self.report_dir, grant)

    def test_malformed_header_is_blocked(self):
        manifest, grant = self.make_fixture()
        path = self.input_dir / "XAUUSD_M15_native.csv"
        path.write_text("wrong,header\n1,2\n", encoding="utf-8")
        changed, size = validator.digest_file(path)
        grant["input_sha256"]["M15"] = changed
        data = json.loads(manifest.read_text(encoding="utf-8"))
        data["timeframes"]["M15"].update(file_sha256=changed, file_bytes=size)
        manifest.write_text(json.dumps(data), encoding="utf-8")
        grant["manifest_sha256"] = validator.digest_file(manifest)[0]
        report, _ = validator.validate_run(manifest, self.input_dir,
                                           self.report_dir, grant)
        self.assertEqual(report["frames"]["M15"]["status"], "blocked_malformed")

    def test_cli_denies_before_opening_market_file(self):
        output = self.base / "output"
        with redirect_stderr(io.StringIO()):
            code = validator.main(["--grant", str(self.base / "no_grant.json"),
                                   "--actor", "steward", "--manifest",
                                   str(self.base / "no_manifest.json"),
                                   "--input-dir", str(self.base / "no_market"),
                                   "--output-dir", str(output)])
        self.assertEqual(code, 3)
        self.assertFalse(output.exists())

    def test_bounded_private_examples(self):
        epoch = int(START.timestamp())
        self.rows["M15"] = [row(epoch + 900 * i, spread="-1")
                            for i in range(1, 30)]
        manifest, grant = self.make_fixture()
        report, private = validator.validate_run(manifest, self.input_dir,
                                                 self.report_dir, grant)
        self.assertEqual(report["frames"]["M15"]["invalid_row_count"], 29)
        self.assertEqual(len(private["frame_diagnostics"]["M15"]["examples"]),
                         validator.MAX_EXAMPLES)

    def test_grant_preflight_denies_missing_and_expired_grants(self):
        code = "a" * 64
        output = validator.ROOT / "data" / "private" / "mt5_validation" / "synthetic"
        manifest = self.base / "manifest.json"
        with self.assertRaises(PermissionError):
            validator.parse_grant(self.base / "missing.json", "steward", manifest,
                                  self.input_dir, output, code,
                                  datetime.now(timezone.utc))
        grant = {
            "schema_version": 1, "director_approved": True,
            "approval_reference": "synthetic", "steward": "steward",
            "scope": validator.GRANT_SCOPE, "operations": sorted(validator.OPERATIONS),
            "recipients": ["steward"], "not_before_utc": "2020-01-01T00:00:00Z",
            "expires_utc": "2020-01-02T00:00:00Z",
            "source_run_id": validator.TARGET_RUN_ID,
            "manifest_sha256": "a" * 64,
            "input_sha256": validator.TARGET_INPUT_HASHES,
            "manifest_path": str(manifest), "input_directory": str(self.input_dir),
            "output_directory": str(output), "code_sha256": code,
            "config_sha256": hashlib.sha256(
                validator.canonical(validator.CONFIG)).hexdigest(),
        }
        grant_path = self.base / "grant.json"
        grant_path.write_text(json.dumps(grant), encoding="utf-8")
        with self.assertRaisesRegex(PermissionError, "time window"):
            validator.parse_grant(grant_path, "steward", manifest, self.input_dir,
                                  output, code, datetime.now(timezone.utc))


if __name__ == "__main__":
    unittest.main()
