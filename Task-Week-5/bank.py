from dataclasses import dataclass, field
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from itertools import count

CENT = Decimal("0.01")
MAX_AMOUNT = Decimal("1000000000")


class InsufficientFundsError(ValueError):
    pass


def to_amount(value):
    try:
        amount = Decimal(str(value).strip())
    except InvalidOperation:
        raise ValueError("Enter a valid amount.") from None
    if not amount.is_finite() or not CENT <= amount <= MAX_AMOUNT:
        raise ValueError(f"Amount must be between {CENT} and {MAX_AMOUNT:,}.")
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class Transaction:
    description: str
    amount: Decimal
    balance_after: Decimal
    timestamp: datetime = field(default_factory=datetime.now)


class Account:
    _number_sequence = count(1001)

    def __init__(self, owner, opening_balance=0):
        owner = owner.strip()
        if not owner:
            raise ValueError("Account holder name is required.")
        self.owner = owner
        self._balance = Decimal("0.00")
        self._transactions = []
        if opening_balance:
            self._credit(opening_balance, "Opening balance")
        self.number = f"AC-{next(self._number_sequence)}"

    def __str__(self):
        return f"{self.owner} ({self.number})"

    @property
    def balance(self):
        return self._balance

    @property
    def history(self):
        return tuple(self._transactions)

    def deposit(self, amount):
        self._credit(amount, "Deposit")

    def withdraw(self, amount):
        self._debit(amount, "Withdrawal")

    def transfer_to(self, other, amount):
        if other is self:
            raise ValueError("Choose a different account to transfer to.")
        self._debit(amount, f"Transfer to {other.number}")
        other._credit(amount, f"Transfer from {self.number}")

    def _credit(self, amount, description):
        amount = to_amount(amount)
        self._balance += amount
        self._record(description, amount)

    def _debit(self, amount, description):
        amount = to_amount(amount)
        if amount > self._balance:
            raise InsufficientFundsError("Insufficient funds for this transaction.")
        self._balance -= amount
        self._record(description, -amount)

    def _record(self, description, amount):
        self._transactions.append(Transaction(description, amount, self._balance))


class Bank:
    def __init__(self, name):
        self.name = name
        self._accounts = {}

    @property
    def accounts(self):
        return tuple(self._accounts.values())

    @property
    def total_balance(self):
        return sum((account.balance for account in self.accounts), Decimal("0.00"))

    def open_account(self, owner, opening_balance=0):
        account = Account(owner, opening_balance)
        self._accounts[account.number] = account
        return account

    def get_account(self, number):
        try:
            return self._accounts[number]
        except KeyError:
            raise LookupError(f"No account found with number {number}.") from None
