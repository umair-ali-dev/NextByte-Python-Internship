import argparse
import csv
import tkinter as tk
from datetime import date
from decimal import Decimal
from pathlib import Path
from tkinter import messagebox, ttk

from expense_tracker import (
    DATA_FILE,
    category_totals,
    load_expenses,
    make_expense,
    save_expenses,
)

BG = "#F3F6FA"
WHITE = "#FFFFFF"
INK = "#172B43"
MUTED = "#60758C"
TEAL = "#117E73"
BORDER = "#D9E3ED"
NAVY = "#163049"
RED = "#B33D4B"


class ExpenseTrackerApp:
    def __init__(self, root, path):
        self.root = root
        self.path = path
        self.expenses = load_expenses(path)
        self.root.title("SpendWise | Expense Tracker")
        self.root.configure(bg=BG)
        self.root.minsize(810, 650)
        width = min(1100, self.root.winfo_screenwidth() - 50)
        height = min(720, self.root.winfo_screenheight() - 90)
        self.root.geometry(f"{max(810, width)}x{max(650, height)}")

        self.style_widgets()
        self.build_header()
        self.build_dashboard()
        self.refresh()

    def style_widgets(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10), foreground=INK, background=WHITE)
        style.configure("Card.TFrame", background=WHITE, borderwidth=1, relief="solid")
        style.configure("Page.TFrame", background=BG)
        style.configure("Card.TLabel", background=WHITE, foreground=INK)
        style.configure("Title.TLabel", background=WHITE, foreground=INK, font=("Segoe UI", 15, "bold"))
        style.configure("Muted.TLabel", background=WHITE, foreground=MUTED, font=("Segoe UI", 10))
        style.configure("Metric.TLabel", background=WHITE, foreground=INK, font=("Segoe UI", 17, "bold"))
        style.configure("Field.TLabel", background=WHITE, foreground=INK, font=("Segoe UI", 10, "bold"))
        style.configure("TEntry", padding=(9, 5), fieldbackground=WHITE, bordercolor=BORDER)
        style.configure("TCombobox", padding=(9, 5), fieldbackground=WHITE, bordercolor=BORDER)
        style.configure("TButton", padding=(13, 8), borderwidth=0, font=("Segoe UI", 10, "bold"))
        style.configure("Primary.TButton", background=TEAL, foreground=WHITE)
        style.map("Primary.TButton", background=[("active", "#0D695F"), ("pressed", "#0A594F")])
        style.configure("Secondary.TButton", background="#EAF0F6", foreground=INK)
        style.map("Secondary.TButton", background=[("active", "#D9E3ED")])
        style.configure("Danger.TButton", background="#FCEBED", foreground=RED)
        style.map("Danger.TButton", background=[("disabled", "#F3F6FA"), ("active", "#F6D5DA")],
                  foreground=[("disabled", "#9AAABB")])
        style.configure("Treeview", background=WHITE, fieldbackground=WHITE, borderwidth=0, rowheight=30)
        style.configure("Treeview.Heading", background="#EAF0F6", foreground=INK,
                        font=("Segoe UI", 10, "bold"), padding=(6, 7), relief="flat")
        style.map("Treeview", background=[("selected", "#CBEBE6")], foreground=[("selected", INK)])

    def build_header(self):
        header = tk.Frame(self.root, bg=NAVY, padx=24, pady=15)
        header.pack(fill="x")

        tk.Label(header, text="SpendWise", bg=NAVY, fg=WHITE,
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(header, text="Your daily expense dashboard  •  PKR",
                 bg=NAVY, fg="#B7CDD9", font=("Segoe UI", 10)).pack(anchor="w")

    def build_dashboard(self):
        page = ttk.Frame(self.root, style="Page.TFrame", padding=16)
        page.pack(fill="both", expand=True)
        page.columnconfigure(0, minsize=260)
        page.columnconfigure(1, weight=1)
        page.rowconfigure(1, weight=1)

        metrics = ttk.Frame(page, style="Page.TFrame")
        metrics.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        self.total_var = tk.StringVar()
        self.count_var = tk.StringVar()
        self.top_var = tk.StringVar()

        for index, (label, variable) in enumerate((
            ("TOTAL SPENDING  (PKR)", self.total_var),
            ("TRANSACTIONS", self.count_var),
            ("TOP CATEGORY", self.top_var),
        )):
            metrics.columnconfigure(index, weight=1, uniform="metrics")
            card = ttk.Frame(metrics, style="Card.TFrame", padding=(14, 10))
            card.grid(row=0, column=index, sticky="nsew", padx=(0, 10 if index < 2 else 0))
            ttk.Label(card, text=label, style="Muted.TLabel").pack(anchor="w")
            ttk.Label(card, textvariable=variable, style="Metric.TLabel").pack(anchor="w", pady=(3, 0))

        self.build_form(page)
        self.build_transactions(page)

    def build_form(self, parent):
        card = ttk.Frame(parent, style="Card.TFrame", padding=16)
        card.grid(row=1, column=0, sticky="nsew", padx=(0, 12))
        card.columnconfigure(0, weight=1)

        ttk.Label(card, text="Add expense", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(card, text="Record a new transaction.", style="Muted.TLabel").grid(row=1, column=0, sticky="w", pady=(3, 14))

        self.date_var = tk.StringVar(value=date.today().isoformat())
        self.category_var = tk.StringVar()
        self.description_var = tk.StringVar()
        self.amount_var = tk.StringVar()

        fields = [
            ("Date (YYYY-MM-DD)", self.date_var),
            ("Category", self.category_var),
            ("Description", self.description_var),
            ("Amount (PKR)", self.amount_var),
        ]

        for index, (label, variable) in enumerate(fields):
            row = index * 2 + 2
            ttk.Label(card, text=label, style="Field.TLabel").grid(row=row, column=0, sticky="w")
            if variable is self.category_var:
                widget = ttk.Combobox(card, textvariable=variable, values=(
                    "Food", "Transport", "Education", "Groceries",
                    "Utilities", "Shopping", "Health", "Other",
                ))
            else:
                widget = ttk.Entry(card, textvariable=variable)
            widget.grid(row=row + 1, column=0, sticky="ew", pady=(3, 8))

        self.add_button = ttk.Button(card, text="Add expense", style="Primary.TButton", command=self.add_expense)
        self.add_button.grid(row=10, column=0, sticky="ew", pady=(2, 6))
        ttk.Button(card, text="Clear fields", style="Secondary.TButton", command=self.clear_fields).grid(
            row=11, column=0, sticky="ew")

        self.status = tk.StringVar(value="Changes are saved automatically.")
        self.status_label = tk.Label(card, textvariable=self.status, fg=MUTED, bg=WHITE,
                                     wraplength=210, justify="left", font=("Segoe UI", 10))
        self.status_label.grid(row=12, column=0, sticky="w", pady=(12, 0))

    def build_transactions(self, parent):
        right = ttk.Frame(parent, style="Page.TFrame")
        right.grid(row=1, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(0, weight=3)
        right.rowconfigure(1, weight=2)

        card = ttk.Frame(right, style="Card.TFrame", padding=12)
        card.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        card.columnconfigure(0, weight=1)
        card.rowconfigure(1, weight=1)

        toolbar = ttk.Frame(card)
        toolbar.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        ttk.Label(toolbar, text="Transactions", style="Title.TLabel").pack(side="left")
        self.delete_button = ttk.Button(toolbar, text="Delete selected", style="Danger.TButton",
                                        command=self.delete_expense)
        self.delete_button.pack(side="right")

        self.table = ttk.Treeview(card, columns=("date", "category", "description", "amount"),
                                  show="headings", selectmode="browse", height=5)
        for column, title, width, minimum, anchor in (
            ("date", "DATE", 100, 94, "w"),
            ("category", "CATEGORY", 115, 95, "w"),
            ("description", "DESCRIPTION", 235, 115, "w"),
            ("amount", "AMOUNT (PKR)", 120, 110, "e"),
        ):
            self.table.heading(column, text=title, anchor=anchor)
            self.table.column(column, width=width, minwidth=minimum, anchor=anchor,
                              stretch=column == "description")

        self.table.tag_configure("even", background="#F6F9FC")
        self.table.grid(row=1, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(card, orient="vertical", command=self.table.yview)
        scrollbar.grid(row=1, column=1, sticky="ns")
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.bind("<<TreeviewSelect>>", self.update_delete_button)

        summary = ttk.Frame(right, style="Card.TFrame", padding=12)
        summary.grid(row=1, column=0, sticky="nsew")
        summary.columnconfigure(0, weight=1)
        summary.rowconfigure(1, weight=1)
        ttk.Label(summary, text="Spending by category", style="Title.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.summary_table = ttk.Treeview(summary, columns=("category", "total", "share"),
                                          show="headings", height=4, selectmode="none")
        for column, title, width, minimum, anchor in (
            ("category", "CATEGORY", 220, 100, "w"),
            ("total", "AMOUNT (PKR)", 130, 110, "e"),
            ("share", "SHARE", 90, 65, "e"),
        ):
            self.summary_table.heading(column, text=title, anchor=anchor)
            self.summary_table.column(column, width=width, minwidth=minimum, anchor=anchor,
                                       stretch=column == "category")
        self.summary_table.tag_configure("even", background="#F6F9FC")
        self.summary_table.grid(row=1, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(summary, orient="vertical", command=self.summary_table.yview)
        scrollbar.grid(row=1, column=1, sticky="ns")
        self.summary_table.configure(yscrollcommand=scrollbar.set)

    def update_delete_button(self, event=None):
        self.delete_button.configure(state="normal" if self.table.selection() else "disabled")

    def set_status(self, text, error=False):
        self.status.set(text)
        self.status_label.configure(fg=RED if error else TEAL)

    def clear_fields(self):
        self.date_var.set(date.today().isoformat())
        self.category_var.set("")
        self.description_var.set("")
        self.amount_var.set("")
        self.status.set("Changes are saved automatically.")
        self.status_label.configure(fg=MUTED)

    def add_expense(self):
        try:
            expense = make_expense(self.date_var.get(), self.category_var.get(),
                                   self.description_var.get(), self.amount_var.get())
            updated = self.expenses + [expense]
            save_expenses(self.path, updated)
        except (ValueError, OSError) as error:
            self.set_status(str(error), error=True)
            return

        self.expenses = updated
        self.clear_fields()
        self.refresh()
        self.set_status("Expense saved successfully.")

    def delete_expense(self):
        selected = self.table.selection()
        if not selected:
            return

        index = int(selected[0])
        expense = self.expenses[index]
        if not messagebox.askyesno("Delete expense", f"Delete '{expense['description']}'?",
                                   parent=self.root):
            return

        updated = self.expenses[:index] + self.expenses[index + 1:]
        try:
            save_expenses(self.path, updated)
        except OSError as error:
            self.set_status(f"Could not save: {error}", error=True)
            return

        self.expenses = updated
        self.refresh()
        self.set_status("Expense deleted.")

    def refresh(self):
        self.table.delete(*self.table.get_children())
        self.summary_table.delete(*self.summary_table.get_children())

        for index, expense in enumerate(self.expenses):
            self.table.insert("", "end", iid=str(index), values=(
                expense["date"], expense["category"], expense["description"],
                f"{expense['amount']:,.2f}",
            ), tags=("even",) if index % 2 else ())

        totals = category_totals(self.expenses)
        total = sum(totals.values(), Decimal("0.00"))
        self.total_var.set(f"{total:,.2f}")
        self.count_var.set(str(len(self.expenses)))
        top_category = max(totals, key=totals.get) if totals else "None"
        self.top_var.set(top_category if len(top_category) <= 19 else top_category[:18] + "…")

        for index, (category, amount) in enumerate(sorted(totals.items(), key=lambda item: -item[1])):
            share = amount / total * 100 if total else 0
            self.summary_table.insert("", "end", values=(category, f"{amount:,.2f}", f"{share:.1f}%"),
                                      tags=("even",) if index % 2 else ())

        self.update_delete_button()


def main():
    parser = argparse.ArgumentParser(description="SpendWise Expense Tracker GUI")
    parser.add_argument("--file", type=Path, default=DATA_FILE, help="Path to the expense CSV file")
    args = parser.parse_args()

    root = tk.Tk()
    try:
        ExpenseTrackerApp(root, args.file)
    except (OSError, ValueError, csv.Error) as error:
        messagebox.showerror("Could not load expenses", str(error), parent=root)
        root.destroy()
        return 1

    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
