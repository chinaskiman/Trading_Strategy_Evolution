"""Synthetic, mocked-MT5 structural tests; never read protected market data."""

import csv
import math
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from scripts import mt5_acquire as acquisition


UTC = timezone.utc


def moment(hour, minute=0, *, day=1, month=2):
    return datetime(2024, month, day, hour, minute, tzinfo=UTC)


def bar(when, **changes):
    result = {
        "time": int(when.timestamp()),
        "open": 2000.0,
        "high": 2001.0,
        "low": 1999.0,
        "close": 2000.5,
        "tick_volume": 3,
        "real_volume": 0,
        "spread": 8,
    }
    result.update(changes)
    return result


class MockMT5:
    def __init__(self, chunks):
        self.chunks = iter(chunks)
        self.requests = []

    def copy_rates_range(self, symbol, timeframe, left, right):
        self.requests.append((symbol, timeframe, left, right))
        return next(self.chunks)

    def last_error(self):
        return (-1, "synthetic API error")


class StructuralAcquisitionTests(unittest.TestCase):
    def export(self, chunks, start, end):
        mock = MockMT5(chunks)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            report = acquisition.export_timeframe(mock, "XAUUSD", "M15", 15,
                                                  start, end, path)
            with (path / "XAUUSD_M15_native.csv").open(newline="") as stream:
                rows = list(csv.DictReader(stream))
        return report, rows, mock.requests

    def test_valid_rows_across_month_boundary(self):
        start, end = moment(23, day=31, month=1), moment(1)
        report, rows, requests = self.export(
            [[bar(moment(23, 45, day=31, month=1))], [bar(moment(0))]],
            start, end,
        )
        self.assertEqual(report["status"], "structurally_valid_returned_rows")
        self.assertEqual(report["row_count"], 2)
        self.assertEqual(report["invalid_rows"], 0)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1]["time_epoch_s"], str(int(moment(0).timestamp())))
        self.assertEqual(requests[0][3], moment(0).replace(second=0) - acquisition.timedelta(seconds=1))

    def test_duplicate_at_chunk_boundary_is_preserved_and_blocks(self):
        start, end = moment(23, day=31, month=1), moment(1)
        repeated = bar(moment(0))
        report, rows, _ = self.export([[repeated], [repeated]], start, end)
        self.assertEqual(report["status"], "blocked_invalid_bars")
        self.assertEqual(report["validation_error_counts"]["outside_requested_chunk"], 1)
        self.assertEqual(report["validation_error_counts"]["duplicate_timestamp"], 1)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["time_epoch_s"], rows[1]["time_epoch_s"])

    def test_order_and_envelope_violations_block_without_discard(self):
        start, end = moment(0), moment(1)
        report, rows, _ = self.export([[
            bar(moment(0, 30)), bar(moment(0, 15)), bar(moment(1)),
        ]], start, end)
        self.assertEqual(report["status"], "blocked_invalid_bars")
        self.assertEqual(report["validation_error_counts"]["timestamp_out_of_order"], 1)
        self.assertEqual(report["validation_error_counts"]["outside_requested_chunk"], 1)
        self.assertEqual(report["validation_error_counts"]["outside_requested_envelope"], 1)
        self.assertEqual(len(rows), 3)

    def test_nonadjacent_duplicate_in_one_chunk_is_reported(self):
        start, end = moment(0), moment(1)
        report, rows, _ = self.export([[
            bar(moment(0)), bar(moment(0, 15)), bar(moment(0)),
        ]], start, end)
        self.assertEqual(report["validation_error_counts"]["duplicate_timestamp"], 1)
        self.assertEqual(report["validation_error_counts"]["timestamp_out_of_order"], 1)
        self.assertEqual(len(rows), 3)

    def test_invalid_prices_ohlc_volumes_and_spread_block(self):
        start, end = moment(0), moment(1)
        report, rows, _ = self.export([[
            bar(moment(0), open=0.0, high=math.nan,
                tick_volume=-1, real_volume=-2, spread=-3),
            bar(moment(0, 15), open=2002.0),
            bar(moment(0, 30), time="not an integer"),
        ]], start, end)
        self.assertEqual(report["status"], "blocked_invalid_bars")
        self.assertEqual(report["invalid_rows"], 3)
        for code in ("invalid_open_price", "invalid_high_price",
                     "invalid_ohlc_range", "invalid_tick_volume",
                     "invalid_real_volume", "invalid_spread", "invalid_timestamp"):
            self.assertIn(code, report["validation_error_counts"])
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["high"], "nan")
        self.assertEqual(rows[2]["time_epoch_s"], "not an integer")

    def test_error_examples_are_bounded(self):
        start, end = moment(0), moment(1)
        report, rows, _ = self.export([[
            bar(moment(0), open=0.0) for _ in range(25)
        ]], start, end)
        self.assertEqual(report["invalid_rows"], 25)
        self.assertEqual(len(report["validation_examples"]), 20)
        self.assertEqual(len(rows), 25)

    def test_api_error_and_empty_response_block(self):
        start, end = moment(0), moment(1)
        errored, rows, _ = self.export([None], start, end)
        self.assertEqual(errored["status"], "blocked_api_error")
        self.assertEqual(rows, [])
        empty, rows, _ = self.export([[]], start, end)
        self.assertEqual(empty["status"], "blocked_no_rows")
        self.assertEqual(rows, [])

    def test_unverified_provenance_flags_are_explicit(self):
        status = acquisition.unverified_provenance()
        for key in ("broker_server_verified", "original_csv_same_feed_verified",
                    "historical_feed_provenance_verified", "historical_sessions_verified",
                    "research_ready"):
            self.assertIs(status[key], False)
            self.assertTrue(status["reasons"][key])


if __name__ == "__main__":
    unittest.main()
