from bank import Bank, InsufficientFundsError


def create_sample_bank():
    bank = Bank("PocketBank")
    ayesha = bank.open_account("Ayesha Khan", 25_000)
    bilal = bank.open_account("Bilal Ahmed", 12_500)
    bank.open_account("Sana Malik")

    ayesha.deposit(3_000)
    ayesha.transfer_to(bilal, 4_500)
    bilal.withdraw(1_200)
    return bank


def print_statement(account):
    print(f"{account} - balance: {account.balance:,.2f}")
    for entry in account.history:
        print(f"  {entry.description:<24}{entry.amount:>+12,.2f}{entry.balance_after:>14,.2f}")


def main():
    bank = create_sample_bank()
    for account in bank.accounts:
        print_statement(account)

    print(f"\nTotal held by {bank.name}: {bank.total_balance:,.2f}")

    sana = bank.accounts[-1]
    try:
        sana.withdraw(500)
    except InsufficientFundsError as error:
        print(f"Withdrawal rejected: {error}")

    try:
        sana.balance = 1_000_000
    except AttributeError:
        print("Balance is read-only; use deposit() instead.")


if __name__ == "__main__":
    main()
