import csv
from dataclasses import dataclass
from pathlib import Path

from models import Expense, ValidationError

FIELDS = ("date", "category", "description", "amount")


class StorageError(Exception):
    pass


@dataclass(frozen=True)
class LoadResult:
    expenses: list[Expense]
    skipped_rows: int


def load_expenses(path: Path) -> LoadResult:
    expenses: list[Expense] = []
    skipped_rows = 0
    try:
        with path.open(newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            if not reader.fieldnames or not set(FIELDS) <= set(reader.fieldnames):
                raise StorageError(
                    f"{path.name} must have the columns: {', '.join(FIELDS)}."
                )
            for row in reader:
                try:
                    expenses.append(
                        Expense.from_text(
                            row["date"], row["category"], row["description"], row["amount"]
                        )
                    )
                except ValidationError:
                    skipped_rows += 1
    except FileNotFoundError:
        raise StorageError(f"File not found: {path}") from None
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        raise StorageError(f"Could not read {path.name}: {error}") from error
    return LoadResult(expenses, skipped_rows)


def save_expenses(path: Path, expenses: list[Expense]) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(FIELDS)
            writer.writerows(expense.to_row() for expense in expenses)
    except OSError as error:
        raise StorageError(f"Could not save {path.name}: {error}") from error
