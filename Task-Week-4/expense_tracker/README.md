# Expense Tracker

A desktop app for recording personal expenses and keeping them in a CSV file.

## Run

```
python main.py
```

Requires Python 3.10+ (Tkinter ships with the standard installer).

## Structure

| File | Responsibility |
| --- | --- |
| `models.py` | `Expense` record and input validation |
| `storage.py` | Reading and writing CSV files, file-level errors |
| `app.py` | Tkinter interface |
| `main.py` | Entry point |
| `data/expenses.csv` | Demo data |

## Error handling

- Missing, unreadable, or wrongly formatted files show a clear message instead of crashing.
- Rows with an invalid date, category, description, or amount are skipped when loading, and the count is reported.
- The add form rejects invalid dates, empty descriptions, and non-positive or non-numeric amounts.
