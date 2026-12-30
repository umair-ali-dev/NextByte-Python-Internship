import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from expense_tracker import (
    category_totals,
    load_expenses,
    make_expense,
    save_expenses,
    validate_amount,
    validate_date,
)


class ExpenseTrackerTests(unittest.TestCase):
    def test_valid_amount_and_date(self):
        self.assertEqual(validate_amount("320.5"), Decimal("320.50"))
        self.assertEqual(validate_date("2026-12-21"), "2026-12-21")

    def test_invalid_amounts(self):
        for value in ("0", "-5", "abc", "NaN", "Infinity", "1.234", "1e3"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_amount(value)

    def test_invalid_dates(self):
        for value in ("2026-02-30", "20261221", "21-12-2026", ""):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_date(value)

    def test_required_fields(self):
        for category, description in (("", "Lunch"), ("Food", " ")):
            with self.subTest(category=category), self.assertRaises(ValueError):
                make_expense("2026-12-21", category, description, "100")

    def test_category_summary(self):
        expenses = [
            make_expense("2026-12-21", "food", "Lunch", "100.10"),
            make_expense("2026-12-22", "Food", "Tea", "50.20"),
            make_expense("2026-12-22", "Transport", "Bus", "80"),
        ]
        self.assertEqual(
            category_totals(expenses),
            {"Food": Decimal("150.30"), "Transport": Decimal("80.00")},
        )

    def test_file_persistence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "expenses.csv"
            self.assertEqual(load_expenses(path), [])

            expense = make_expense("2026-12-21", "food", "Tea, snacks", "120")
            save_expenses(path, [expense])
            self.assertEqual(load_expenses(path), [expense])

            save_expenses(path, [])
            self.assertEqual(load_expenses(path), [])

    def test_invalid_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "expenses.csv"
            path.write_text("bad,headers\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_expenses(path)


if __name__ == "__main__":
    unittest.main()
