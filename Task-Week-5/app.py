import tkinter as tk
from tkinter import ttk

from bank import Account
from demo import create_sample_bank

BACKGROUND = "#F3F4F8"
SURFACE = "#FFFFFF"
BORDER = "#E3E6EE"
TEXT = "#1F2430"
MUTED = "#6B7280"
PRIMARY = "#4F46E5"
PRIMARY_DARK = "#4338CA"
SOFT = "#EEF0FF"
SOFT_DARK = "#DDE1FF"
SUCCESS = "#15803D"
DANGER = "#DC2626"
FONT = "Segoe UI"


def format_money(amount):
    return f"Rs. {amount:,.2f}"


class PocketBankApp(tk.Tk):
    def __init__(self, bank):
        super().__init__()
        self.bank = bank
        self.selected = None
        self._targets = []
        self._create_variables()
        self._configure_window()
        self._configure_styles()
        self._build_sidebar()
        self._build_main_panel()
        self._load_accounts()

    def _create_variables(self):
        self.total_var = tk.StringVar()
        self.new_owner_var = tk.StringVar()
        self.new_balance_var = tk.StringVar()
        self.owner_var = tk.StringVar()
        self.number_var = tk.StringVar()
        self.balance_var = tk.StringVar()
        self.amount_var = tk.StringVar()

    def _configure_window(self):
        self.title(self.bank.name)
        self.geometry("1040x680")
        self.minsize(900, 620)
        self.configure(bg=BACKGROUND)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

    def _configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", background=BACKGROUND, foreground=TEXT, font=(FONT, 10))
        style.configure("Card.TFrame", background=SURFACE)
        style.configure("Card.TLabel", background=SURFACE)
        style.configure("Muted.TLabel", background=SURFACE, foreground=MUTED)
        style.configure("Title.TLabel", background=SURFACE, foreground=PRIMARY, font=(FONT, 18, "bold"))
        style.configure("Heading.TLabel", background=SURFACE, font=(FONT, 14, "bold"))
        style.configure("Total.TLabel", background=SURFACE, font=(FONT, 16, "bold"))
        style.configure("Balance.TLabel", background=SURFACE, foreground=PRIMARY, font=(FONT, 26, "bold"))
        style.configure("Status.TLabel", font=(FONT, 10, "bold"))

        style.configure(
            "TEntry", padding=8, fieldbackground=SURFACE,
            bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER,
        )
        style.map(
            "TEntry",
            bordercolor=[("focus", PRIMARY)],
            lightcolor=[("focus", PRIMARY)],
            darkcolor=[("focus", PRIMARY)],
        )
        style.configure("TCombobox", padding=8, fieldbackground=SURFACE, bordercolor=BORDER, arrowcolor=MUTED)
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", SURFACE)],
            bordercolor=[("focus", PRIMARY)],
        )

        for name, background, hover, foreground in (
            ("Primary", PRIMARY, PRIMARY_DARK, "white"),
            ("Secondary", SOFT, SOFT_DARK, PRIMARY),
        ):
            style.configure(
                f"{name}.TButton", background=background, foreground=foreground,
                borderwidth=0, focusthickness=0, padding=(18, 9), font=(FONT, 10, "bold"),
            )
            style.map(f"{name}.TButton", background=[("active", hover)])

        style.configure("Treeview", background=SURFACE, fieldbackground=SURFACE, rowheight=34, borderwidth=0)
        style.map("Treeview", background=[("selected", SOFT)], foreground=[("selected", TEXT)])
        style.configure(
            "Treeview.Heading", background=BACKGROUND, foreground=MUTED,
            relief="flat", padding=8, font=(FONT, 9, "bold"),
        )
        style.map("Treeview.Heading", background=[("active", BACKGROUND)])

    def _card(self, parent, **grid_options):
        card = ttk.Frame(parent, style="Card.TFrame", padding=20)
        card.grid(**grid_options)
        return card

    def _build_sidebar(self):
        sidebar = self._card(self, row=0, column=0, sticky="ns", padx=(20, 10), pady=20)
        sidebar.columnconfigure(0, weight=1)
        sidebar.rowconfigure(3, weight=1)

        ttk.Label(sidebar, text=self.bank.name, style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(sidebar, text="Total holdings", style="Muted.TLabel").grid(row=1, column=0, sticky="w", pady=(12, 0))
        ttk.Label(sidebar, textvariable=self.total_var, style="Total.TLabel").grid(row=2, column=0, sticky="w")

        self.tree = ttk.Treeview(
            sidebar, columns=("owner", "balance"), show="headings", selectmode="browse", height=5,
        )
        self.tree.heading("owner", text="Account holder", anchor="w")
        self.tree.heading("balance", text="Balance", anchor="e")
        self.tree.column("owner", width=150, anchor="w")
        self.tree.column("balance", width=130, anchor="e")
        self.tree.bind("<<TreeviewSelect>>", self._on_account_selected)
        self.tree.grid(row=3, column=0, sticky="nsew", pady=16)

        ttk.Label(sidebar, text="Open new account", style="Heading.TLabel").grid(row=4, column=0, sticky="w")
        self._add_field(sidebar, 5, "Account holder name", self.new_owner_var)
        self._add_field(sidebar, 7, "Opening balance (optional)", self.new_balance_var)
        ttk.Button(
            sidebar, text="Open account", style="Primary.TButton", command=self._open_account,
        ).grid(row=9, column=0, sticky="ew", pady=(16, 0))

    def _add_field(self, parent, row, caption, variable):
        ttk.Label(parent, text=caption, style="Muted.TLabel").grid(row=row, column=0, sticky="w", pady=(10, 4))
        ttk.Entry(parent, textvariable=variable).grid(row=row + 1, column=0, sticky="ew")

    def _build_main_panel(self):
        panel = ttk.Frame(self)
        panel.grid(row=0, column=1, sticky="nsew", padx=(10, 20), pady=20)
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(2, weight=1)

        self._build_summary(panel)
        self._build_actions(panel)
        self._build_history(panel)

        self.status_label = ttk.Label(panel, style="Status.TLabel")
        self.status_label.grid(row=3, column=0, sticky="w", pady=(12, 0))

    def _build_summary(self, panel):
        summary = self._card(panel, row=0, column=0, sticky="ew")
        summary.columnconfigure(0, weight=1)
        ttk.Label(summary, textvariable=self.owner_var, style="Heading.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(summary, textvariable=self.number_var, style="Muted.TLabel").grid(row=1, column=0, sticky="w")
        ttk.Label(summary, text="Available balance", style="Muted.TLabel").grid(row=0, column=1, sticky="e")
        ttk.Label(summary, textvariable=self.balance_var, style="Balance.TLabel").grid(row=1, column=1, sticky="e")

    def _build_actions(self, panel):
        actions = self._card(panel, row=1, column=0, sticky="ew", pady=16)
        actions.columnconfigure(1, weight=1)
        actions.columnconfigure((2, 3), uniform="buttons")

        ttk.Label(actions, text="Amount (Rs.)", style="Card.TLabel").grid(row=0, column=0, sticky="w", padx=(0, 16))
        ttk.Entry(actions, textvariable=self.amount_var).grid(row=0, column=1, sticky="ew")
        ttk.Button(
            actions, text="Deposit", style="Primary.TButton",
            command=lambda: self._perform(Account.deposit, "Deposit completed."),
        ).grid(row=0, column=2, sticky="ew", padx=(12, 0))
        ttk.Button(
            actions, text="Withdraw", style="Secondary.TButton",
            command=lambda: self._perform(Account.withdraw, "Withdrawal completed."),
        ).grid(row=0, column=3, sticky="ew", padx=(12, 0))

        ttk.Label(actions, text="Transfer to", style="Card.TLabel").grid(row=1, column=0, sticky="w", pady=(12, 0))
        self.target_box = ttk.Combobox(actions, state="readonly")
        self.target_box.grid(row=1, column=1, sticky="ew", pady=(12, 0))
        ttk.Button(
            actions, text="Transfer", style="Secondary.TButton",
            command=lambda: self._perform(self._transfer, "Transfer completed."),
        ).grid(row=1, column=2, columnspan=2, sticky="ew", padx=(12, 0), pady=(12, 0))

    def _build_history(self, panel):
        history = self._card(panel, row=2, column=0, sticky="nsew")
        history.columnconfigure(0, weight=1)
        history.rowconfigure(1, weight=1)
        ttk.Label(history, text="Recent activity", style="Heading.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 12))

        self.history_tree = ttk.Treeview(
            history, columns=("time", "description", "amount", "balance"), show="headings", selectmode="none",
        )
        for column, title, width, anchor in (
            ("time", "Date", 150, "w"),
            ("description", "Description", 200, "w"),
            ("amount", "Amount", 110, "e"),
            ("balance", "Balance", 120, "e"),
        ):
            self.history_tree.heading(column, text=title, anchor=anchor)
            self.history_tree.column(column, width=width, anchor=anchor, stretch=column == "description")
        self.history_tree.tag_configure("credit", foreground=SUCCESS)
        self.history_tree.tag_configure("debit", foreground=DANGER)
        self.history_tree.grid(row=1, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(history, orient="vertical", command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=1, column=1, sticky="ns")

    def _load_accounts(self):
        for account in self.bank.accounts:
            self._insert_row(account)
        self.tree.selection_set(self.bank.accounts[0].number)

    def _insert_row(self, account):
        self.tree.insert("", "end", iid=account.number, values=self._row_values(account))

    @staticmethod
    def _row_values(account):
        return account.owner, format_money(account.balance)

    def _on_account_selected(self, _event):
        self.selected = self.bank.get_account(self.tree.selection()[0])
        self._refresh()

    def _refresh(self):
        for account in self.bank.accounts:
            self.tree.item(account.number, values=self._row_values(account))
        self.total_var.set(format_money(self.bank.total_balance))
        self._show_account_details()
        self._show_history()

    def _show_account_details(self):
        account = self.selected
        self.owner_var.set(account.owner)
        self.number_var.set(f"Account {account.number}")
        self.balance_var.set(format_money(account.balance))

        self._targets = [other for other in self.bank.accounts if other is not account]
        self.target_box.configure(values=[str(other) for other in self._targets])
        self.target_box.set("")

    def _show_history(self):
        self.history_tree.delete(*self.history_tree.get_children())
        for entry in reversed(self.selected.history):
            self.history_tree.insert(
                "", "end",
                values=(
                    entry.timestamp.strftime("%d %b %Y, %H:%M"),
                    entry.description,
                    f"{entry.amount:+,.2f}",
                    f"{entry.balance_after:,.2f}",
                ),
                tags=("credit" if entry.amount > 0 else "debit",),
            )

    def _perform(self, operation, success_message):
        try:
            operation(self.selected, self.amount_var.get())
        except ValueError as error:
            self._notify(str(error), success=False)
        else:
            self.amount_var.set("")
            self._refresh()
            self._notify(success_message)

    def _transfer(self, account, amount):
        index = self.target_box.current()
        if index < 0:
            raise ValueError("Choose an account to transfer to.")
        account.transfer_to(self._targets[index], amount)

    def _open_account(self):
        try:
            account = self.bank.open_account(self.new_owner_var.get(), self.new_balance_var.get() or 0)
        except ValueError as error:
            self._notify(str(error), success=False)
        else:
            self.new_owner_var.set("")
            self.new_balance_var.set("")
            self._insert_row(account)
            self.tree.selection_set(account.number)
            self._notify(f"Account {account.number} opened for {account.owner}.")

    def _notify(self, message, success=True):
        self.status_label.configure(text=message, foreground=SUCCESS if success else DANGER)


def main():
    PocketBankApp(create_sample_bank()).mainloop()


if __name__ == "__main__":
    main()
