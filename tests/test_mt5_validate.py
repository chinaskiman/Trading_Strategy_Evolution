"""Synthetic-only tests for the sealed native MT5 structural validator."""

import csv
import hashlib
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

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
        self.approvals = self.base / "approvals"
        self.approvals.mkdir()
        for name, value in (("APPROVALS", self.approvals),
                            ("REPORTS", self.report_dir),
                            ("MANIFEST", self.base / "manifest.json"),
                            ("INPUTS", self.input_dir)):
            patcher = mock.patch.object(validator, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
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
                "timeframe": label, "file_name": path.name,
                "file_sha256": digest, "file_bytes": size,
                "row_count": len(self.rows[label]),
                "requested_start_utc": START.isoformat(),
                "requested_end_exclusive_utc": END.isoformat(),
                "api_date_to_inclusive": True, "status": "acquired", "errors": [],
                "chunk_count": 1, "empty_chunks": 0,
                "max_chunk_rows": len(self.rows[label]),
                "first_epoch_s": int(START.timestamp()) + 900,
                "last_epoch_s": int(START.timestamp()) + 1800,
                "first_utc": validator.rendered_utc(int(START.timestamp()) + 900),
                "last_utc": validator.rendered_utc(int(START.timestamp()) + 1800),
                "chunks": [{"start_utc": START.isoformat(),
                            "end_exclusive_utc": END.isoformat(),
                            "rows": len(self.rows[label]),
                            "first_epoch_s": int(START.timestamp()) + 900,
                            "last_epoch_s": int(START.timestamp()) + 1800}],
            }
        manifest_path = self.base / "manifest.json"
        historical_shape = {
            "run_id": validator.TARGET_RUN_ID, "purpose": "synthetic_only",
            "started_at_utc": START.isoformat(), "symbol_requested": "XAUUSD",
            "existing_file_name": "synthetic_reference.csv", "errors": [],
            "unavailable_or_unverified": ["synthetic provenance"],
            "timeframes": frames, "running_terminal_process_count": 0,
            "existing_m15_sha256_before": "0" * 64,
            "existing_m15_bytes": 1,
            "existing_naive_first": "2024-02-05T00:00:00",
            "existing_naive_last": "2024-02-05T00:30:00",
            "query_envelope_note": "synthetic-only fixture",
            "requested_start_utc": START.isoformat(),
            "requested_end_exclusive_utc": END.isoformat(),
            "python_version": "synthetic", "package_version": "synthetic",
            "module_version": "synthetic", "terminal": {"build": 1},
            "terminal_version_tuple": [1, 0, "synthetic"],
            "symbol_snapshot": {"name": "XAUUSD"},
            "symbol_snapshot_note": "synthetic-only fixture",
            "existing_m15_sha256_after": "0" * 64,
            "finished_at_utc": END.isoformat(),
        }
        manifest_path.write_text(json.dumps(historical_shape),
                                 encoding="utf-8")
        return manifest_path, {"source_run_id": validator.TARGET_RUN_ID,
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
        with (self.input_dir / "XAUUSD_H4_native.csv").open("a", encoding="utf-8") as stream:
            stream.write("unexpected bytes\n")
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
        with redirect_stderr(io.StringIO()):
            code = validator.main(["--grant", str(self.approvals / "no_grant.json"),
                                   "--review-record", str(self.approvals / "no_review.json"),
                                   "--actor", "steward", "--manifest",
                                   str(validator.MANIFEST),
                                   "--input-dir", str(self.input_dir),
                                   "--output-dir", str(self.report_dir)])
        self.assertEqual(code, 3)
        self.assertEqual(list(self.report_dir.iterdir()), [])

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

    def attestations(self):
        code = "a" * 64
        now = datetime.now(timezone.utc)
        start = (now - timedelta(hours=1)).isoformat()
        end = (now + timedelta(hours=1)).isoformat()
        reference = "https://github.com/chinaskiman/Trading_Strategy_Evolution/issues/3#issuecomment-12345"
        grant = {
            "schema_version": 1, "director_approved": True,
            "approval_reference": reference, "steward": "steward",
            "scope": validator.GRANT_SCOPE, "operations": sorted(validator.OPERATIONS),
            "recipients": ["steward"], "not_before_utc": start,
            "expires_utc": end,
            "source_run_id": validator.TARGET_RUN_ID,
            "manifest_sha256": validator.HISTORICAL_MANIFEST_SHA256,
            "input_sha256": validator.TARGET_INPUT_HASHES,
            "manifest_path": str(validator.MANIFEST),
            "input_directory": str(self.input_dir),
            "output_directory": str(self.report_dir), "code_sha256": code,
            "config_sha256": hashlib.sha256(
                validator.canonical(validator.CONFIG)).hexdigest(),
        }
        grant_path = self.approvals / "grant.json"
        grant_path.write_text(json.dumps(grant), encoding="utf-8")
        review = {"schema_version": 1, "verified_by": "other_steward",
                  "verified_at_utc": now.isoformat(),
                  "grant_sha256": validator.digest_file(grant_path)[0],
                  "director_comment_url": reference,
                  "verification_reference": "https://github.com/chinaskiman/Trading_Strategy_Evolution/issues/3#issuecomment-67890",
                  "checks": {name: True for name in validator.REVIEW_CHECKS}}
        review_path = self.approvals / "review.json"
        review_path.write_text(json.dumps(review), encoding="utf-8")
        return grant_path, review_path, grant, review, code, now

    def preflight(self, grant_path, review_path, code, now):
        return validator.parse_grant(grant_path, review_path, "steward",
                                     validator.MANIFEST, self.input_dir,
                                     self.report_dir, code, now)

    def test_grant_preflight_requires_separate_review_and_expiry(self):
        grant_path, review_path, grant, review, code, now = self.attestations()
        self.assertEqual(self.preflight(grant_path, review_path, code, now)["steward"],
                         "steward")
        review_path.unlink()
        with self.assertRaises(PermissionError):
            self.preflight(grant_path, review_path, code, now)
        grant["expires_utc"] = "2020-01-02T00:00:00Z"
        grant_path.write_text(json.dumps(grant), encoding="utf-8")
        review_path.write_text(json.dumps(review), encoding="utf-8")
        with self.assertRaisesRegex(PermissionError, "time window"):
            self.preflight(grant_path, review_path, code, now)

    def test_bad_grant_types_and_forged_self_review_are_denied(self):
        for field, value in (("operations", ["hash", 1]),
                             ("operations", None),
                             ("recipients", ["steward", 1]),
                             ("schema_version", True),
                             ("manifest_sha256", 123),
                             ("approval_reference", "self approved")):
            with self.subTest(field=field, value=value):
                grant_path, review_path, grant, _, code, now = self.attestations()
                grant[field] = value
                grant_path.write_text(json.dumps(grant), encoding="utf-8")
                with self.assertRaises(PermissionError):
                    self.preflight(grant_path, review_path, code, now)
        grant_path, review_path, _, review, code, now = self.attestations()
        review["verified_by"] = "steward"
        review_path.write_text(json.dumps(review), encoding="utf-8")
        with self.assertRaises(PermissionError):
            self.preflight(grant_path, review_path, code, now)

    def test_paths_reject_escape_overlap_and_symlink(self):
        grant_path, review_path, _, _, code, now = self.attestations()
        with self.assertRaises(PermissionError):
            validator.parse_grant(self.base / "outside.json", review_path, "steward",
                                  validator.MANIFEST, self.input_dir,
                                  self.report_dir, code, now)
        with self.assertRaises(PermissionError):
            validator.parse_grant(grant_path, review_path, "steward",
                                  validator.MANIFEST, self.report_dir,
                                  self.report_dir, code, now)
        alias = self.base / "raw_alias"
        try:
            alias.symlink_to(self.input_dir, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("symlink creation unavailable on this host")
        with self.assertRaises(PermissionError):
            validator.parse_grant(grant_path, review_path, "steward",
                                  validator.MANIFEST, alias,
                                  self.report_dir, code, now)

    def test_mocked_symlink_component_is_denied(self):
        original = Path.is_symlink

        def fake_symlink(path):
            return path == self.input_dir or original(path)

        with mock.patch.object(Path, "is_symlink", fake_symlink):
            with self.assertRaisesRegex(PermissionError, "symlink"):
                validator.safe_path(self.input_dir)

    def test_atomic_write_failure_removes_temporary_file(self):
        target = self.report_dir / "summary.json"
        with mock.patch.object(validator.os, "replace", side_effect=OSError("synthetic")):
            with self.assertRaises(OSError):
                validator.atomic_json(target, {"status": "blocked"})
        self.assertFalse(target.exists())
        self.assertFalse(list(self.report_dir.glob(".writing_*")))

    def test_manifest_rejects_bad_types_and_boundaries(self):
        manifest, grant = self.make_fixture()
        source = json.loads(manifest.read_text(encoding="utf-8"))
        mutations = (
            lambda m: m["timeframes"]["M15"].update(row_count=True),
            lambda m: m["timeframes"]["M15"].update(chunk_count=2),
            lambda m: m["timeframes"]["M15"]["chunks"][0].update(rows=True),
            lambda m: m["timeframes"]["M15"].update(
                requested_start_utc="2024-02-06T00:00:00+00:00"),
            lambda m: m["timeframes"]["M15"]["chunks"][0].update(
                end_exclusive_utc=START.isoformat()),
        )
        for mutate in mutations:
            candidate = json.loads(json.dumps(source))
            mutate(candidate)
            with self.assertRaises(ValueError):
                validator.checked_manifest(candidate, grant)

    def test_zero_chunk_is_skipped_without_reclassifying_rows(self):
        manifest, _ = self.make_fixture()
        frame = json.loads(manifest.read_text(encoding="utf-8"))["timeframes"]["M15"]
        midpoint = START + timedelta(hours=1)
        frame["chunks"] = [{"start_utc": START.isoformat(),
                            "end_exclusive_utc": midpoint.isoformat(), "rows": 0},
                           {"start_utc": midpoint.isoformat(),
                            "end_exclusive_utc": END.isoformat(), "rows": 2,
                            "first_epoch_s": int(midpoint.timestamp()),
                            "last_epoch_s": int(midpoint.timestamp()) + 900}]
        result, _ = validator.scan_csv(self.input_dir / frame["file_name"],
                                       frame, self.report_dir)
        self.assertEqual(result["validation_counts"]["outside_request_chunk"], 2)

    def test_request_end_is_exclusive(self):
        self.rows["H4"] = [row(int(START.timestamp())),
                           row(int(END.timestamp()))]
        manifest, grant = self.make_fixture()
        report, _ = validator.validate_run(manifest, self.input_dir,
                                           self.report_dir, grant)
        counts = report["frames"]["H4"]["validation_counts"]
        self.assertEqual(counts["outside_request_envelope"], 1)
        self.assertEqual(counts["outside_request_chunk"], 1)

    def test_extra_row_has_no_declared_chunk_and_is_blocked(self):
        manifest, _ = self.make_fixture()
        frame = json.loads(manifest.read_text(encoding="utf-8"))["timeframes"]["M15"]
        with (self.input_dir / frame["file_name"]).open("a", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=validator.FIELDS,
                                    lineterminator="\n")
            writer.writerow(row(int(START.timestamp()) + 2700))
        result, _ = validator.scan_csv(self.input_dir / frame["file_name"],
                                       frame, self.report_dir)
        self.assertEqual(result["validation_counts"]["chunk_assignment_overflow"], 1)
        self.assertEqual(result["validation_counts"]["chunk_assignment_count_mismatch"], 1)

    def test_scratch_is_removed_after_interrupted_scan(self):
        manifest, _ = self.make_fixture()
        frame = json.loads(manifest.read_text(encoding="utf-8"))["timeframes"]["M15"]
        with mock.patch.object(validator, "row_issues", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                validator.scan_csv(self.input_dir / frame["file_name"],
                                   frame, self.report_dir)
        self.assertFalse(list(self.report_dir.glob(".seen_*")))

    def test_output_failure_never_creates_completion_marker(self):
        code = validator.digest_file(Path(validator.__file__))[0]
        grant_path, review_path, grant, review, _, now = self.attestations()
        grant["code_sha256"] = code
        grant_path.write_text(json.dumps(grant), encoding="utf-8")
        review["grant_sha256"] = validator.digest_file(grant_path)[0]
        review_path.write_text(json.dumps(review), encoding="utf-8")
        original_write = validator.atomic_json

        def fail_private(path, value):
            if path.name == "private_diagnostics.json":
                raise OSError("synthetic disk failure")
            original_write(path, value)

        with mock.patch.object(validator, "validate_run", return_value=(
                {"status": "structurally_valid_returned_rows"}, {})), \
             mock.patch.object(validator, "atomic_json", side_effect=fail_private), \
             redirect_stderr(io.StringIO()):
            result = validator.main(["--grant", str(grant_path),
                                     "--review-record", str(review_path),
                                     "--actor", "steward", "--manifest",
                                     str(validator.MANIFEST), "--input-dir",
                                     str(self.input_dir), "--output-dir",
                                     str(self.report_dir)])
        self.assertEqual(result, 4)
        generated = list(self.report_dir.iterdir())
        self.assertEqual(len(generated), 1)
        self.assertFalse((generated[0] / "completion_marker.json").exists())
        self.assertEqual(json.loads((generated[0] / "access_log.json").read_text())["status"],
                         "blocked_output_failure")

    def test_historical_shape_synthetic_cli_success(self):
        """Use the verified old manifest keys/status/chunk fields, synthetic bars only."""
        manifest, fixture = self.make_fixture()
        code = validator.digest_file(Path(validator.__file__))[0]
        with mock.patch.object(validator, "HISTORICAL_MANIFEST_SHA256",
                               fixture["manifest_sha256"]), \
             mock.patch.object(validator, "TARGET_INPUT_HASHES",
                               fixture["input_sha256"]):
            grant_path, review_path, grant, review, _, _ = self.attestations()
            grant["code_sha256"] = code
            grant["manifest_sha256"] = fixture["manifest_sha256"]
            grant["input_sha256"] = fixture["input_sha256"]
            grant_path.write_text(json.dumps(grant), encoding="utf-8")
            review["grant_sha256"] = validator.digest_file(grant_path)[0]
            review_path.write_text(json.dumps(review), encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                result = validator.main(["--grant", str(grant_path),
                                         "--review-record", str(review_path),
                                         "--actor", "steward", "--manifest", str(manifest),
                                         "--input-dir", str(self.input_dir),
                                         "--output-dir", str(self.report_dir)])
        self.assertEqual(result, 0)
        report_dirs = list(self.report_dir.iterdir())
        self.assertEqual(len(report_dirs), 1)
        report_dir = report_dirs[0]
        marker = json.loads((report_dir / "completion_marker.json").read_text())
        summary = json.loads((report_dir / "public_summary.json").read_text())
        self.assertEqual(marker["status"], "structurally_valid_returned_rows")
        self.assertEqual(summary["status"], marker["status"])
        self.assertFalse(summary["research_ready"])
        self.assertFalse(summary["timestamp_domain_verified"])
        for name, expected in marker["artifacts"].items():
            self.assertEqual(validator.digest_file(report_dir / name)[0], expected)


if __name__ == "__main__":
    unittest.main()
