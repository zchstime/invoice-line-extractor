import csv
import tempfile
import unittest
from pathlib import Path

from invoice_line_extractor.__main__ import extract, main


class DecimalCommaTests(unittest.TestCase):
    def test_comma_input_from_cli(self):
        invoice = Path(__file__).parents[1] / "examples" / "invoice-comma.txt"
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "report.md"
            rows = Path(tmp) / "items.csv"
            main([str(invoice), "--locale", "comma", "-o", str(report), "--csv", str(rows)])
            with rows.open(newline="") as stream:
                items = list(csv.DictReader(stream))
            self.assertEqual(len(items), 2)
            self.assertEqual(items[0]["description"], "Ink, blue")
            self.assertEqual(float(items[0]["quantity"]), 1.5)
            self.assertEqual(float(items[0]["amount"]), 6.75)
            self.assertIn("Calculated subtotal: **11.75**", report.read_text())
            self.assertIn("Difference: **0.25**", report.read_text())

    def test_wrong_separator_does_not_turn_total_into_integer(self):
        self.assertIsNone(extract("Total: 12,50")["stated"])
        self.assertIsNone(extract("Total: 12.50", locale="comma")["stated"])

    def test_integer_and_fractional_totals(self):
        result = extract("Boxes | 2 | 9\nAmount Due: €18,50", locale="comma")
        self.assertEqual(result["difference"], 0.5)
        self.assertEqual(extract("Total: 1,25", locale="comma")["stated"], 1.25)
        self.assertEqual(extract("Total: 1.25")["stated"], 1.25)
