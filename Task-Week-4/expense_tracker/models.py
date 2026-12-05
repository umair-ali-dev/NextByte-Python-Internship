from dataclasses import dataclass
from datetime import date, datetime
from math import isfinite

DATE_FORMAT = "%Y-%m-%d"
CATEGORIES = ("Food", "Transport", "Bills", "Shopping", "Health", "Other")


class ValidationError(ValueError):
    pass


def _parse_date(text: str | None) -> date:
    try:
        return datetime.strptime((text or "").strip(), DATE_FORMAT).date()
    except ValueError:
        raise ValidationError("Date must use the YYYY-MM-DD format.") from None


def _parse_amount(text: str | None) -> float:
    try:
        amount = float((text or "").strip())
    except ValueError:
        raise ValidationError("Amount must be a number.") from None
    if not isfinite(amount) or amount <= 0:
        raise ValidationError("Amount must be greater than zero.")
    return amount


@dataclass(frozen=True)
class Expense:
    spent_on: date
    category: str
    description: str
    amount: float

    @classmethod
    def from_text(
        cls,
        spent_on: str | None,
        category: str | None,
        description: str | None,
        amount: str | None,
    ) -> "Expense":
        parsed_date = _parse_date(spent_on)
        category = (category or "").strip()
        description = (description or "").strip()
        if category not in CATEGORIES:
            raise ValidationError("Choose a valid category.")
        if not description:
            raise ValidationError("Description cannot be empty.")
        return cls(parsed_date, category, description, _parse_amount(amount))

    def to_row(self) -> list[str]:
        return [
            self.spent_on.strftime(DATE_FORMAT),
            self.category,
            self.description,
            f"{self.amount:.2f}",
        ]
