import tkinter as tk
from tkinter import messagebox, ttk

from library import GENRES, Library

BACKGROUND = "#F8FAFC"
TEXT = "#0F172A"
MUTED = "#64748B"
PRIMARY = "#2563EB"
PRIMARY_DARK = "#1D4ED8"
BORROWED = "#B45309"
ERROR = "#DC2626"
SUCCESS = "#16A34A"
FONT = "Segoe UI"

COLUMNS = (
    ("id", "ID", 70),
    ("title", "Title", 270),
    ("author", "Author", 190),
    ("genre", "Genre", 110),
    ("status", "Status", 100),
)


class LibraryApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Library Book Manager")
        self.geometry("1000x600")
        self.minsize(920, 540)
        self.configure(bg=BACKGROUND)

        self.library = Library()
        self.title_var = tk.StringVar()
        self.author_var = tk.StringVar()
        self.genre_var = tk.StringVar()
        self.search_var = tk.StringVar()
        self.message_var = tk.StringVar()

        self._apply_styles()
        self._build_layout()
        self._refresh()

    def _apply_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background=BACKGROUND)
        style.configure("TLabel", background=BACKGROUND, foreground=TEXT, font=(FONT, 10))
        style.configure("Heading.TLabel", font=(FONT, 20, "bold"))
        style.configure("Section.TLabel", font=(FONT, 12, "bold"))
        style.configure("Muted.TLabel", foreground=MUTED)
        style.configure("TButton", font=(FONT, 10), padding=(14, 8))
        style.configure("Accent.TButton", background=PRIMARY, foreground="white", font=(FONT, 10, "bold"))
        style.map("Accent.TButton", background=[("active", PRIMARY_DARK)])
        style.configure("TEntry", padding=6)
        style.configure("TCombobox", padding=6)
        style.configure("Treeview", rowheight=32, font=(FONT, 10))
        style.configure("Treeview.Heading", font=(FONT, 10, "bold"), padding=8)

    def _build_layout(self):
        root = ttk.Frame(self, padding=24)
        root.pack(fill="both", expand=True)
        root.columnconfigure(1, weight=1)
        root.rowconfigure(1, weight=1)

        ttk.Label(root, text="Library Book Manager", style="Heading.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 18)
        )
        self._build_form(root).grid(row=1, column=0, sticky="n", padx=(0, 28))
        self._build_table(root).grid(row=1, column=1, sticky="nsew")

        self.summary_label = ttk.Label(root, style="Muted.TLabel")
        self.summary_label.grid(row=2, column=0, columnspan=2, sticky="w", pady=(14, 0))

    def _build_form(self, parent):
        form = ttk.Frame(parent)
        ttk.Label(form, text="Add a book", style="Section.TLabel").pack(anchor="w")

        self._add_field(form, "Title", ttk.Entry(form, textvariable=self.title_var, width=30))
        self._add_field(form, "Author", ttk.Entry(form, textvariable=self.author_var))
        self._add_field(form, "Genre", ttk.Combobox(
            form, textvariable=self.genre_var, values=GENRES, state="readonly"
        ))

        ttk.Button(form, text="Add Book", style="Accent.TButton", command=self._add_book).pack(
            fill="x", pady=(20, 0)
        )
        self.message_label = ttk.Label(form, textvariable=self.message_var, wraplength=240)
        self.message_label.pack(anchor="w", pady=(14, 0))
        return form

    def _add_field(self, parent, label, widget):
        ttk.Label(parent, text=label).pack(anchor="w", pady=(12, 4))
        widget.pack(fill="x")

    def _build_table(self, parent):
        panel = ttk.Frame(parent)
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(1, weight=1)

        search_row = ttk.Frame(panel)
        search_row.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        ttk.Label(search_row, text="Search").pack(side="left")
        ttk.Entry(search_row, textvariable=self.search_var).pack(side="left", fill="x", expand=True, padx=(10, 0))
        self.search_var.trace_add("write", lambda *_: self._refresh())

        self.table = ttk.Treeview(
            panel, columns=[key for key, _, _ in COLUMNS], show="headings", selectmode="browse"
        )
        for key, heading, width in COLUMNS:
            self.table.heading(key, text=heading, anchor="w")
            self.table.column(key, width=width, anchor="w")
        self.table.tag_configure("borrowed", foreground=BORROWED)
        self.table.grid(row=1, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(panel, command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=1, column=1, sticky="ns")

        actions = ttk.Frame(panel)
        actions.grid(row=2, column=0, columnspan=2, sticky="e", pady=(14, 0))
        for text, command in (
            ("Borrow", self._borrow_selected),
            ("Return", self._return_selected),
            ("Remove", self._remove_selected),
        ):
            ttk.Button(actions, text=text, command=command).pack(side="left", padx=(8, 0))
        return panel

    def _add_book(self):
        try:
            self.library.add_book(self.title_var.get(), self.author_var.get(), self.genre_var.get())
        except ValueError as error:
            self._notify(str(error), ERROR)
            return

        for variable in (self.title_var, self.author_var, self.genre_var):
            variable.set("")
        self._refresh()
        self._notify("Book added.", SUCCESS)

    def _borrow_selected(self):
        self._apply_to_selected(self.library.borrow, "Book borrowed.")

    def _return_selected(self):
        self._apply_to_selected(self.library.return_book, "Book returned.")

    def _remove_selected(self):
        if self._selected_id() and not messagebox.askyesno("Remove book", "Remove this book from the library?"):
            return
        self._apply_to_selected(self.library.remove_book, "Book removed.")

    def _apply_to_selected(self, action, success_message):
        book_id = self._selected_id()
        if not book_id:
            self._notify("Select a book first.", ERROR)
            return
        try:
            action(book_id)
        except ValueError as error:
            self._notify(str(error), ERROR)
            return
        self._refresh()
        self._notify(success_message, SUCCESS)

    def _selected_id(self):
        selection = self.table.selection()
        return selection[0] if selection else None

    def _notify(self, message, color):
        self.message_label.configure(foreground=color)
        self.message_var.set(message)

    def _refresh(self):
        self.table.delete(*self.table.get_children())
        for book in self.library.search(self.search_var.get()):
            borrowed = self.library.is_borrowed(book["id"])
            self.table.insert(
                "", "end", iid=book["id"],
                values=(
                    book["id"], book["title"], book["author"], book["genre"],
                    "Borrowed" if borrowed else "Available",
                ),
                tags=("borrowed",) if borrowed else (),
            )

        total = self.library.total_books()
        borrowed = self.library.borrowed_count()
        genres = "   ".join(f"{genre}: {count}" for genre, count in self.library.genre_counts().items() if count)
        self.summary_label.configure(
            text=f"{total} books   |   {total - borrowed} available   |   {borrowed} borrowed"
            + (f"   |   {genres}" if genres else "")
        )


def enable_sharp_text():
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except (ImportError, AttributeError, OSError):
        pass


if __name__ == "__main__":
    enable_sharp_text()
    LibraryApp().mainloop()