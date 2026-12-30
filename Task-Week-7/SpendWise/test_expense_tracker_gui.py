import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from expense_tracker import load_expenses
from expense_tracker_gui import ExpenseTrackerApp


class ExpenseTrackerCallbackTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.app = ExpenseTrackerApp.__new__(ExpenseTrackerApp)
        self.app.path = Path(self.folder.name) / "expenses.csv"
        self.app.expenses = []
        self.app.root = None
        self.app.date_var = Mock()
        self.app.category_var = Mock()
        self.app.description_var = Mock()
        self.app.amount_var = Mock()
        self.app.date_var.get.return_value = "2026-12-28"
        self.app.category_var.get.return_value = "Food"
        self.app.description_var.get.return_value = "Lunch"
        self.app.amount_var.get.return_value = "350.50"
        self.app.table = Mock()
        self.app.table.selection.return_value = ("0",)
        self.app.clear_fields = Mock()
        self.app.refresh = Mock()
        self.app.set_status = Mock()

    def test_callback_add_delete_and_persist(self):
        self.app.add_expense()
        self.assertEqual(len(load_expenses(self.app.path)), 1)
        self.assertEqual(len(self.app.expenses), 1)
        self.app.refresh.assert_called_once()

        with patch("expense_tracker_gui.messagebox.askyesno", return_value=False):
            self.app.delete_expense()
        self.assertEqual(len(self.app.expenses), 1)

        with patch("expense_tracker_gui.messagebox.askyesno", return_value=True):
            self.app.delete_expense()
        self.assertEqual(self.app.expenses, [])
        self.assertEqual(load_expenses(self.app.path), [])

    def test_invalid_amount_does_not_write(self):
        self.app.amount_var.get.return_value = "-5"
        self.app.add_expense()
        self.assertFalse(self.app.path.exists())
        self.assertEqual(self.app.expenses, [])
        self.assertTrue(self.app.set_status.call_args.kwargs["error"])

    def test_failed_save_does_not_change_data(self):
        with patch("expense_tracker_gui.save_expenses", side_effect=OSError("write failed")):
            self.app.add_expense()
        self.assertEqual(self.app.expenses, [])
        self.assertTrue(self.app.set_status.call_args.kwargs["error"])


class ExpenseTrackerGUITests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("A graphical display is required for Tkinter tests.")

        self.root.withdraw()
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / "expenses.csv"
        self.app = ExpenseTrackerApp(self.root, self.path)

    def tearDown(self):
        self.root.destroy()
        self.folder.cleanup()

    def fill_fields(self, amount):
        self.app.date_var.set("2026-12-28")
        self.app.category_var.set("Food")
        self.app.description_var.set("Lunch")
        self.app.amount_var.set(amount)

    def test_add_and_delete(self):
        self.fill_fields("350.50")
        self.app.add_button.invoke()
        self.assertEqual(self.app.count_var.get(), "1")
        self.assertEqual(self.app.total_var.get(), "350.50")
        self.assertEqual(len(load_expenses(self.path)), 1)
        self.assertEqual(len(self.app.summary_table.get_children()), 1)

        self.app.table.selection_set("0")
        self.app.update_delete_button()
        with patch("expense_tracker_gui.messagebox.askyesno", return_value=False):
            self.app.delete_button.invoke()
        self.assertEqual(len(load_expenses(self.path)), 1)

        with patch("expense_tracker_gui.messagebox.askyesno", return_value=True):
            self.app.delete_button.invoke()
        self.assertEqual(self.app.count_var.get(), "0")
        self.assertEqual(self.app.total_var.get(), "0.00")
        self.assertEqual(load_expenses(self.path), [])

    def test_invalid_input(self):
        self.fill_fields("-10")
        self.app.add_button.invoke()
        self.assertIn("positive amount", self.app.status.get())
        self.assertFalse(self.path.exists())
        self.assertEqual(self.app.count_var.get(), "0")


if __name__ == "__main__":
    unittest.main()
