# Week 7 – Python Capstone: SpendWise Expense Tracker

A Python application with a command-line interface and a modern Tkinter desktop interface for recording and reviewing daily expenses in Pakistani rupees (PKR).

## Features

- Use either the Tkinter dashboard or the original command-line interface.
- Add expenses with a date, category, description and amount.
- Display saved transactions in a table.
- Calculate spending totals by category and the overall total.
- Delete an incorrect transaction after confirmation.
- Validate dates, positive amounts and required fields.
- Save expenses to a CSV file so records remain after restarting the application.

## Project structure

```text
Task-Week-7/
├── expense_tracker.py
├── expense_tracker_gui.py
├── expenses.csv
├── test_expense_tracker.py
├── test_expense_tracker_gui.py
└── README.md
```

## Requirements

Python 3.9 or later. All modules are part of the Python standard library; no pip installation is required. The GUI uses Tkinter, which is usually included in the standard Windows Python installer. Run `python -m tkinter` to check whether it is available.

## Run the application

Open a terminal inside the extracted `Task-Week-7` folder.

### Tkinter dashboard

```bash
python expense_tracker_gui.py
```

The dashboard shows total spending, transaction count, the highest-spending category, transactions and category breakdowns. Enter a date, category, description and amount, then click **Add expense**. Select a transaction and click **Delete selected** to remove it after confirmation. Totals update automatically. Both interfaces use the same CSV file.

For a separate test file, run `python expense_tracker_gui.py --file demo.csv`.

### Original CLI

Run the original interface with:

```bash
python expense_tracker.py
```

On Windows, use `py expense_tracker.py` if the `python` command is unavailable. On macOS/Linux, use `python3 expense_tracker.py` if needed.

```text
=== EXPENSE TRACKER ===
1. Add expense
2. View expenses
3. Spending summary
4. Delete expense
5. Exit
```

### Reproducible demo

The included `expenses.csv` contains eight fictional expenses for a student. Start the app with the commands above and select option 2 to view them. Select option 3 to see this initial summary:

| Category | Amount (PKR) |
| --- | ---: |
| Education | 180.00 |
| Food | 1,090.00 |
| Groceries | 1,450.00 |
| Transport | 400.00 |
| Utilities | 500.00 |
| **Total** | **3,620.00** |

To demonstrate persistence without modifying the sample, start a fresh CSV file:

```bash
python expense_tracker.py --file demo.csv
```

1. Choose **1**.
2. Enter `2026-12-28`, `Food`, `Lunch`, and `350.50` when prompted.
3. Choose **5** to exit.
4. Run the same command again. Choose **2** or **3** to verify the expense was saved.
5. Choose **4**, enter expense number `1`, and confirm with `y` to demonstrate deletion.

The app creates `demo.csv` when the first expense is added.

## Python concepts used

| Concept | Application |
| --- | --- |
| Functions | Separate input validation, loading, saving, adding, displaying, deleting and summarizing. |
| Lists | Store expenses in order, allowing them to be displayed and removed. |
| Dictionaries | Store each expense as named fields and group totals by category. |
| Loops and conditionals | Run the menu, validate selections and iterate through transactions. |
| Exception handling | Handle invalid input, damaged CSV data, and file errors. |
| File persistence | Use the built-in `csv` module to read and write records. |
| Decimal | Represent money without floating-point rounding errors. |

## Run the tests

```bash
python -m unittest -v
```

The tests cover amount and date validation, required fields, category totals, saving and reloading records, invalid file headers, GUI callback behavior, and live Tkinter controls. Live GUI tests automatically skip if the machine has no graphical display.

## Deliverable

NextByte Studio – Python Programming Internship, Week 7.
