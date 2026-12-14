# PocketBank

A small banking application built with object-oriented Python and a modern Tkinter interface. It models accounts, transactions and a bank as cooperating classes, and shows how constructors, instance methods and encapsulation work in a real-world setting.

## Features

- Open accounts with an optional opening balance
- Deposit, withdraw and transfer money between accounts
- View a color-coded transaction history for every account
- See the total holdings of the bank at a glance
- Clear validation messages for invalid amounts, empty names and insufficient funds
- Responsive layout that resizes with the window

## Object-Oriented Design

| Concept | Where it appears |
| --- | --- |
| Constructors | `Account.__init__` validates the owner and applies an optional opening balance. `Bank.__init__` prepares an empty account registry. |
| Instance methods | `deposit()`, `withdraw()`, `transfer_to()` on `Account`; `open_account()` and `get_account()` on `Bank`. |
| Encapsulation | `_balance` and `_transactions` are protected. `balance` is a read-only property and `history` returns an immutable copy. Internal helpers (`_credit`, `_debit`, `_record`) are not part of the public interface. |
| Class attributes | `Account._number_sequence` generates unique account numbers. |
| Composition | A `Bank` owns many `Account` objects, and each `Account` owns its `Transaction` records. |
| Custom exceptions | `InsufficientFundsError` signals an overdraft. |
| Dunder methods | `Account.__str__` provides a readable account label. |

## Project Structure

```
pocketbank/
├── bank.py     # Domain classes: Transaction, Account, Bank
├── demo.py     # Console walkthrough and sample data
├── app.py      # Tkinter graphical interface
└── README.md
```

## Requirements

- Python 3.9 or newer
- Tkinter (included with the standard Python installer for Windows and macOS; on Debian/Ubuntu install it with `sudo apt install python3-tk`)

No third-party packages are needed.

## Getting Started

```bash
git clone https://github.com/umair-ali-dev/NextByte-Python-Internship.git
cd NextByte-Python-Internship
git switch Task-Week-5
cd Task-Week-5
```

Launch the graphical application:

```bash
python app.py
```

Run the console demo:

```bash
python demo.py
```

## Using the Classes

```python
from bank import Bank, InsufficientFundsError

bank = Bank("PocketBank")

ayesha = bank.open_account("Ayesha Khan", 25_000)
bilal = bank.open_account("Bilal Ahmed")

ayesha.deposit(3_000)
ayesha.transfer_to(bilal, 4_500)

print(ayesha.balance)
print(bank.total_balance)

for entry in bilal.history:
    print(entry.description, entry.amount, entry.balance_after)

try:
    bilal.withdraw(10_000)
except InsufficientFundsError as error:
    print(error)

ayesha.balance = 1_000_000
```

The last line raises `AttributeError`: the balance can only change through `deposit()`, `withdraw()` and `transfer_to()`.

## Sample Console Output

```
Ayesha Khan (AC-1001) - balance: 23,500.00
  Opening balance           +25,000.00     25,000.00
  Deposit                    +3,000.00     28,000.00
  Transfer to AC-1002        -4,500.00     23,500.00
Bilal Ahmed (AC-1002) - balance: 15,800.00
  Opening balance           +12,500.00     12,500.00
  Transfer from AC-1001      +4,500.00     17,000.00
  Withdrawal                 -1,200.00     15,800.00
Sana Malik (AC-1003) - balance: 0.00

Total held by PocketBank: 39,300.00
Withdrawal rejected: Insufficient funds for this transaction.
Balance is read-only; use deposit() instead.
```

## Design Notes

- **Decimal arithmetic:** money is stored as `Decimal` and rounded to two places, which avoids floating-point errors.
- **Single validation point:** every amount passes through `to_amount()`, so the model enforces its own rules no matter what calls it.
- **Separation of concerns:** `bank.py` has no knowledge of the interface, and `app.py` only calls the public methods of the domain classes.
- **Safe transfers:** the sender is debited before the receiver is credited, so a failed transfer never changes either balance.