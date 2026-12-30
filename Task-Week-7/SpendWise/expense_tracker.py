import argparse
import csv
import re
from datetime import date
from decimal import Decimal
from pathlib import Path

DATA_FILE = Path(__file__).with_name("expenses.csv")
FIELDS = ["date", "category", "description", "amount"]


def validate_date(value):
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        raise ValueError("Enter a valid date in YYYY-MM-DD format.") from None

    if parsed.isoformat() != value:
        raise ValueError("Use YYYY-MM-DD format.")
    return value


def validate_amount(value):
    if not re.fullmatch(r"[0-9]{1,9}(\.[0-9]{1,2})?", value):
        raise ValueError("Enter a positive amount (up to 9 digits and 2 decimal places).")

    amount = Decimal(value)
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    return amount.quantize(Decimal("0.01"))


def make_expense(expense_date, category, description, amount):
    category = category.strip().title()
    description = description.strip()

    if not category or not description:
        raise ValueError("Category and description cannot be empty.")

    return {
        "date": validate_date(expense_date.strip()),
        "category": category,
        "description": description,
        "amount": validate_amount(amount.strip()),
    }


def load_expenses(path):
    if not path.exists():
        return []

    with path.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != FIELDS:
            raise ValueError("CSV has invalid column headers.")

        expenses = []
        for row in reader:
            if None in row or any(row[field] is None for field in FIELDS):
                raise ValueError(f"Invalid CSV row {reader.line_num}.")
            expenses.append(make_expense(*(row[field] for field in FIELDS)))
        return expenses


def save_expenses(path, expenses):
    temporary = path.with_name(path.name + ".tmp")

    with temporary.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(expenses)

    temporary.replace(path)


def category_totals(expenses):
    totals = {}
    for expense in expenses:
        category = expense["category"]
        totals[category] = totals.get(category, Decimal("0.00")) + expense["amount"]
    return totals


def add_expense(expenses, path):
    while True:
        try:
            expense = make_expense(
                input("Date (YYYY-MM-DD, Enter for today): ").strip() or date.today().isoformat(),
                input("Category: "),
                input("Description: "),
                input("Amount (PKR): "),
            )
            break
        except ValueError as error:
            print(error)
            print("Please enter the expense again.\n")

    updated = expenses + [expense]
    save_expenses(path, updated)
    expenses.append(expense)
    print("Expense saved.")


def show_expenses(expenses):
    if not expenses:
        print("No expenses recorded.")
        return

    print(f"\n{'No.':<5}{'Date':<13}{'Category':<18}{'Description':<32}{'PKR':>14}")
    print("-" * 82)

    for index, expense in enumerate(expenses, start=1):
        print(
            f"{index:<5}{expense['date']:<13}"
            f"{expense['category'][:16]:<18}{expense['description'][:30]:<32}"
            f"{expense['amount']:>14,.2f}"
        )


def show_summary(expenses):
    if not expenses:
        print("No expenses to summarize.")
        return

    totals = category_totals(expenses)
    print("\nSpending by category (PKR)")
    print("-" * 35)
    for category, total in sorted(totals.items()):
        print(f"{category:<20} {total:>14,.2f}")
    print("-" * 35)
    print(f"{'Total expenses':<20} {sum(totals.values()):>14,.2f}")
    print(f"Transactions: {len(expenses)}")


def delete_expense(expenses, path):
    if not expenses:
        print("No expenses to delete.")
        return

    show_expenses(expenses)
    choice = input("Enter expense number (0 to cancel): ").strip()

    if choice == "0":
        return
    try:
        index = int(choice) - 1
    except ValueError:
        print("Invalid expense number.")
        return

    if not 0 <= index < len(expenses):
        print("Invalid expense number.")
        return
    if input("Delete this expense? (y/n): ").strip().lower() != "y":
        print("Deletion cancelled.")
        return

    updated = expenses[:index] + expenses[index + 1:]
    save_expenses(path, updated)
    expenses.pop(index)
    print("Expense deleted.")


def main():
    parser = argparse.ArgumentParser(description="Command-line Expense Tracker")
    parser.add_argument("--file", type=Path, default=DATA_FILE, help="Path to the expense CSV file")
    path = parser.parse_args().file

    try:
        expenses = load_expenses(path)
    except (OSError, ValueError, csv.Error) as error:
        print(f"Could not load expenses: {error}")
        return 1

    while True:
        print("\n=== EXPENSE TRACKER ===")
        print("1. Add expense")
        print("2. View expenses")
        print("3. Spending summary")
        print("4. Delete expense")
        print("5. Exit")

        try:
            choice = input("Choose an option: ").strip()

            if choice == "1":
                add_expense(expenses, path)
            elif choice == "2":
                show_expenses(expenses)
            elif choice == "3":
                show_summary(expenses)
            elif choice == "4":
                delete_expense(expenses, path)
            elif choice == "5":
                print("Goodbye!")
                return 0
            else:
                print("Please choose an option from 1 to 5.")
        except OSError as error:
            print(f"Could not save expenses: {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            return 0


if __name__ == "__main__":
    raise SystemExit(main())
