import tkinter as tk
from datetime import date
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from models import CATEGORIES, DATE_FORMAT, Expense, ValidationError
from storage import StorageError, load_expenses, save_expenses

DEFAULT_FILE = Path(__file__).parent / "data" / "expenses.csv"
ALL_CATEGORIES = "All"
ACCENT = "#2563eb"
ACCENT_ACTIVE = "#1d4ed8"


class ExpenseTrackerApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Expense Tracker")
        self.geometry("880x580")
        self.minsize(720, 480)

        self.expenses: list[Expense] = []
        self.file_path = DEFAULT_FILE

        self.date_var = tk.StringVar(value=self._today())
        self.category_var = tk.StringVar(value=CATEGORIES[0])
        self.description_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        self.filter_var = tk.StringVar(value=ALL_CATEGORIES)
        self.total_var = tk.StringVar()
        self.status_var = tk.StringVar()

        self._configure_style()
        self._build_layout()
        self._open_file(DEFAULT_FILE)

    @staticmethod
    def _today() -> str:
        return date.today().strftime(DATE_FORMAT)

    def _configure_style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"))
        style.configure("Total.TLabel", font=("Segoe UI", 12, "bold"), foreground=ACCENT)
        style.configure("Muted.TLabel", foreground="#6b7280")
        style.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure(
            "Accent.TButton", background=ACCENT, foreground="white", padding=(14, 6)
        )
        style.map("Accent.TButton", background=[("active", ACCENT_ACTIVE)])

    def _build_layout(self) -> None:
        main = ttk.Frame(self, padding=16)
        main.pack(fill="both", expand=True)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(3, weight=1)

        self._build_toolbar(main).grid(row=0, column=0, sticky="ew")
        self._build_form(main).grid(row=1, column=0, sticky="ew", pady=12)
        self._build_filter_bar(main).grid(row=2, column=0, sticky="ew", pady=(0, 8))
        self._build_table(main).grid(row=3, column=0, sticky="nsew")
        self._build_footer(main).grid(row=4, column=0, sticky="ew", pady=(10, 0))

    def _build_toolbar(self, parent: ttk.Frame) -> ttk.Frame:
        toolbar = ttk.Frame(parent)
        toolbar.columnconfigure(0, weight=1)
        ttk.Label(toolbar, text="Expense Tracker", style="Title.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Button(toolbar, text="Open CSV", command=self._choose_file).grid(
            row=0, column=1, padx=(0, 8)
        )
        ttk.Button(toolbar, text="Save", command=self._save).grid(row=0, column=2)
        return toolbar

    def _build_form(self, parent: ttk.Frame) -> ttk.LabelFrame:
        form = ttk.LabelFrame(parent, text="New expense", padding=12)
        form.columnconfigure(2, weight=1)
        fields = (
            ("Date", ttk.Entry(form, textvariable=self.date_var, width=12)),
            (
                "Category",
                ttk.Combobox(
                    form,
                    textvariable=self.category_var,
                    values=CATEGORIES,
                    state="readonly",
                    width=12,
                ),
            ),
            ("Description", ttk.Entry(form, textvariable=self.description_var)),
            ("Amount (Rs.)", ttk.Entry(form, textvariable=self.amount_var, width=12)),
        )
        for column, (label, widget) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=0, column=column, sticky="w")
            widget.grid(row=1, column=column, sticky="ew", padx=(0, 10))
        ttk.Button(
            form, text="Add", style="Accent.TButton", command=self._add_expense
        ).grid(row=1, column=4)
        return form

    def _build_filter_bar(self, parent: ttk.Frame) -> ttk.Frame:
        bar = ttk.Frame(parent)
        bar.columnconfigure(2, weight=1)
        ttk.Label(bar, text="Show").grid(row=0, column=0, padx=(0, 8))
        filter_box = ttk.Combobox(
            bar,
            textvariable=self.filter_var,
            values=(ALL_CATEGORIES, *CATEGORIES),
            state="readonly",
            width=14,
        )
        filter_box.grid(row=0, column=1)
        filter_box.bind("<<ComboboxSelected>>", lambda _: self._refresh())
        ttk.Label(bar, textvariable=self.total_var, style="Total.TLabel").grid(
            row=0, column=2, sticky="e"
        )
        return bar

    def _build_table(self, parent: ttk.Frame) -> ttk.Frame:
        container = ttk.Frame(parent)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(0, weight=1)

        self.table = ttk.Treeview(
            container,
            columns=("date", "category", "description", "amount"),
            show="headings",
            selectmode="extended",
        )
        headings = (
            ("date", "Date", 110, "w", False),
            ("category", "Category", 120, "w", False),
            ("description", "Description", 300, "w", True),
            ("amount", "Amount (Rs.)", 130, "e", False),
        )
        for key, text, width, anchor, stretch in headings:
            self.table.heading(key, text=text)
            self.table.column(key, width=width, anchor=anchor, stretch=stretch)

        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        return container

    def _build_footer(self, parent: ttk.Frame) -> ttk.Frame:
        footer = ttk.Frame(parent)
        footer.columnconfigure(0, weight=1)
        ttk.Label(footer, textvariable=self.status_var, style="Muted.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Button(footer, text="Delete selected", command=self._delete_selected).grid(
            row=0, column=1
        )
        return footer

    def _refresh(self) -> None:
        self.table.delete(*self.table.get_children())
        category = self.filter_var.get()
        visible = sorted(
            (
                (index, expense)
                for index, expense in enumerate(self.expenses)
                if category in (ALL_CATEGORIES, expense.category)
            ),
            key=lambda item: item[1].spent_on,
            reverse=True,
        )
        for index, expense in visible:
            date_text, category_text, description, _ = expense.to_row()
            self.table.insert(
                "",
                "end",
                iid=str(index),
                values=(date_text, category_text, description, f"{expense.amount:,.2f}"),
            )
        total = sum(expense.amount for _, expense in visible)
        self.total_var.set(f"Total: Rs. {total:,.2f}")
        self.status_var.set(f"{self.file_path.name} · {len(self.expenses)} records")

    def _add_expense(self) -> None:
        try:
            expense = Expense.from_text(
                self.date_var.get(),
                self.category_var.get(),
                self.description_var.get(),
                self.amount_var.get(),
            )
        except ValidationError as error:
            messagebox.showwarning("Invalid expense", str(error))
            return
        self.expenses.append(expense)
        self.description_var.set("")
        self.amount_var.set("")
        self._refresh()

    def _delete_selected(self) -> None:
        indexes = sorted((int(iid) for iid in self.table.selection()), reverse=True)
        if not indexes:
            messagebox.showinfo("Delete expense", "Select at least one expense first.")
            return
        for index in indexes:
            del self.expenses[index]
        self._refresh()

    def _choose_file(self) -> None:
        selected = filedialog.askopenfilename(
            title="Open expenses file",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if selected:
            self._open_file(Path(selected))

    def _open_file(self, path: Path) -> None:
        try:
            result = load_expenses(path)
        except StorageError as error:
            messagebox.showerror("Could not open file", str(error))
            return
        self.file_path = path
        self.expenses = result.expenses
        self._refresh()
        if result.skipped_rows:
            messagebox.showwarning(
                "Some rows were skipped",
                f"{result.skipped_rows} invalid row(s) in {path.name} were ignored.",
            )

    def _save(self) -> None:
        try:
            save_expenses(self.file_path, self.expenses)
        except StorageError as error:
            messagebox.showerror("Save failed", str(error))
            return
        self.status_var.set(f"Saved to {self.file_path.name}")
