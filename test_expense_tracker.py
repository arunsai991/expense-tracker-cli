import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from expense_tracker import format_amount, parse_amount, parse_date


SCRIPT = Path(__file__).with_name("expense_tracker.py")


class ValidationTests(unittest.TestCase):
    def test_date_requires_valid_iso_calendar_date(self):
        self.assertEqual(parse_date("2025-02-28"), "2025-02-28")
        for value in ("2025-2-28", "2025-02-30", "tomorrow"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_date(value)

    def test_amount_is_positive_and_exact_to_cents(self):
        self.assertEqual(parse_amount("12.34"), 1234)
        self.assertEqual(parse_amount("0.10"), 10)
        for value in (
            "0",
            "-1.00",
            "1.001",
            "0.001",
            "1e-100000",
            "92233720368547758.08",
            "not-money",
            "NaN",
            "Infinity",
        ):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_amount(value)

    def test_amount_format(self):
        self.assertEqual(format_amount(1234), "12.34")


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.temp_dir.name, "expenses.db")

    def tearDown(self):
        self.temp_dir.cleanup()

    def run_cli(self, *arguments):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--db", self.db, *arguments],
            capture_output=True,
            text=True,
        )

    def test_add_list_and_summary(self):
        added = self.run_cli(
            "add",
            "--date",
            "2025-01-15",
            "--amount",
            "12.34",
            "--category",
            "Food",
            "--description",
            "Lunch",
        )
        self.assertEqual(added.returncode, 0, added.stderr)

        listed = self.run_cli("list")
        self.assertIn("2025-01-15", listed.stdout)
        self.assertIn("12.34", listed.stdout)
        self.assertIn("Lunch", listed.stdout)

        summary = self.run_cli("summary")
        self.assertIn("Totals by category:", summary.stdout)
        self.assertIn("Food: 12.34", summary.stdout)
        self.assertIn("Totals by month:", summary.stdout)
        self.assertIn("2025-01: 12.34", summary.stdout)

    def test_invalid_add_is_rejected(self):
        result = self.run_cli(
            "add", "--date", "2025-02-30", "--amount", "0", "--category", "Food"
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("date must be a real calendar date", result.stderr)

    def test_empty_database_has_helpful_output(self):
        self.assertIn("No expenses found.", self.run_cli("list").stdout)
        self.assertIn("No expenses found.", self.run_cli("summary").stdout)


if __name__ == "__main__":
    unittest.main()
