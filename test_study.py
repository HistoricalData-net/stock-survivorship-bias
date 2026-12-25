"""Offline tests with synthetic prices and published aggregates."""

import json
import tempfile
import unittest
from decimal import Decimal as D
from pathlib import Path
from xml.etree import ElementTree

import chart
import study


class TestMembership(unittest.TestCase):
    def setUp(self):
        self.panel = {
            "A": {"1": D(10), "2": D(12), "3": D(12)},
            "B": {"1": D(100), "2": D(90)},
        }

    def test_equal_dollars_not_equal_shares(self):
        self.assertEqual(study.buy_and_hold(self.panel, ["A", "B"], "1", "2"), D(5))

    def test_screen_changes_sign_of_gap_when_omitted_return_changes(self):
        basket = ["A", "B"]
        screened = study.snapshot(self.panel, basket, "3")
        self.assertEqual(screened, ["A"])
        result = study.compare(self.panel, basket, screened, "1", "2")
        self.assertEqual(result["screened_minus_original_pp"], 15)
        self.panel["B"]["2"] = D(140)
        result = study.compare(self.panel, basket, screened, "1", "2")
        self.assertEqual(result["screened_minus_original_pp"], -10)

    def test_no_forward_fill(self):
        with self.assertRaises(KeyError):
            study.buy_and_hold(self.panel, ["A", "B"], "1", "3")

    def test_segment_validation(self):
        for tickers, start, end in [([], "1", "2"), (["A"], "2", "1"), (["A"], "1", "1")]:
            with self.assertRaises(ValueError):
                study.buy_and_hold(self.panel, tickers, start, end)

    def test_invalid_price_rows(self):
        for price in ("", "0", "-1", "NaN"):
            with self.assertRaises(ValueError):
                study.prices([{"date": "2022-08-01", "adj_close": price}])
        row = {"date": "2022-08-01", "adj_close": "10.25"}
        with self.assertRaises(ValueError):
            study.prices([row, row])

    def test_unrecognized_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "wrong.zip"
            archive.write_bytes(b"unverified")
            with self.assertRaisesRegex(ValueError, "Sample ZIP changed"):
                study.read_archive(archive)

    def test_reference_accounting_and_chart(self):
        result = json.loads((study.HERE / "results.json").read_text())
        self.assertEqual(result["sha256"], study.SHA256)
        self.assertNotIn("SPY", result["original_members"])
        self.assertLess(result["last_shared_session"], result["delisting_date_from_filename"])
        self.assertLess(result["delisting_date_from_filename"], result["screen_date"])
        self.assertEqual(result["primary"], result["first_session_of_each_month"][0])
        self.assertAlmostEqual(sum(result["omit_one_minus_original_pp"].values()), 0, places=5)
        for row in result["first_session_of_each_month"]:
            self.assertEqual(row["end"], result["last_shared_session"])
            self.assertAlmostEqual(row["screened_pct"] - row["original_pct"],
                                   row["screened_minus_original_pp"], places=5)
        figure = chart.render(result)
        ElementTree.fromstring(figure)
        self.assertEqual(figure, (study.HERE / "figure.svg").read_text(encoding="utf-8"))
