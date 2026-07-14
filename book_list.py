# gui/book_list.py
import tkinter as tk
from tkinter import ttk


class BookList(tk.LabelFrame):
    def __init__(self, parent, controller, on_book_selected=None, on_book_double_click=None):
        super().__init__(parent, text="Book List", padx=10, pady=10,
                         bg="#F5F5F5", fg="#333333", font=("Arial", 11, "bold"))
        self.controller = controller
        self.on_book_selected = on_book_selected
        self.on_book_double_click = on_book_double_click
        self._build_list()

    def _build_list(self):
        # Top bar: search + category filter
        top_frame = tk.Frame(self, bg="#F5F5F5")
        top_frame.pack(fill="x", pady=(0, 8))

        tk.Label(top_frame, text="Search:", bg="#F5F5F5", fg="#333333",
                 font=("Arial", 10)).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *a: self._on_search())
        tk.Entry(top_frame, textvariable=self.search_var, width=20,
                 font=("Arial", 10)).pack(side="left", padx=(5, 15))

        tk.Label(top_frame, text="Category:", bg="#F5F5F5", fg="#333333",
                 font=("Arial", 10)).pack(side="left")
        self.category_var = tk.StringVar(value="All")
        self.combo_filter = ttk.Combobox(top_frame, textvariable=self.category_var,
                                         state="readonly", width=28, font=("Arial", 10))
        self.combo_filter.bind("<<ComboboxSelected>>", lambda e: self._filter_category())
        self.combo_filter.pack(side="left", padx=(5, 0))

        # Treeview
        columns = ("ID", "Title", "Author", "Category", "ISBN", "Qty", "Avail", "Shelf", "Status")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", selectmode="browse", height=12)
        widths = {"ID":35, "Title":180, "Author":130, "Category":130, "ISBN":110, "Qty":40, "Avail":40, "Shelf":55, "Status":55}
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=widths.get(col, 80), anchor="center")
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", self._on_double_click)

        self.status_var = tk.StringVar(value="Ready")
        tk.Label(self, textvariable=self.status_var, bd=1, relief="sunken",
                 anchor="w", font=("Arial", 9), bg="#E8E8E8", fg="#333333"
                 ).pack(fill="x", pady=(5, 0))

    # -----------------------------------------------------------------
    # Helper: extract short category name for display
    # e.g. "Engineering - Mechatronics" -> "Mechatronics"
    #      "General" -> "General"
    # -----------------------------------------------------------------
    @staticmethod
    def _short_category(full_cat):
        if not full_cat:
            return "General"
        if " - " in full_cat:
            # Take the part after the last " - "
            return full_cat.split(" - ", 1)[1]
        return full_cat

    # -----------------------------------------------------------------
    def load_books(self, books=None):
        for item in self.tree.get_children():
            self.tree.delete(item)
        if books is None:
            books = self.controller.get_all_books()
        for book in books:
            full_cat = book['category'] or "General"
            short_cat = BookList._short_category(full_cat)
            status_display = "In" if book['status'] == 'available' else "Out"
            self.tree.insert("", "end", values=(
                book['id'],
                book['title'],
                book['author'],
                short_cat,
                book['isbn'] or "-",
                book['total_quantity'],
                book['available_count'],
                book['shelf_location'] or "-",
                status_display
            ))
        total = len(books)
        available = sum(1 for b in books if b['status'] == 'available')
        self.status_var.set(f"Showing {total} book(s) | {available} available | {total - available} checked out")
        self._update_category_filter()

    def refresh(self):
        self.load_books()

    def get_selected_book_id(self):
        selection = self.tree.selection()
        if not selection:
            return None
        return self.tree.item(selection[0])['values'][0]

    def _on_search(self):
        keyword = self.search_var.get()
        books = self.controller.search_books(keyword) if keyword.strip() else self.controller.get_all_books()
        self.load_books(books)

    def _filter_category(self):
        cat = self.category_var.get()
        if cat == "All":
            books = self.controller.get_all_books()
        else:
            books = self.controller.filter_by_category(cat)
        self.load_books(books)

    def _update_category_filter(self):
        # Show full category strings in the filter dropdown
        cats = ["All"] + self.controller.get_all_categories()
        self.combo_filter['values'] = cats

    def _on_select(self, event):
        if self.on_book_selected:
            self.on_book_selected(self.get_selected_book_id())

    def _on_double_click(self, event):
        if self.on_book_double_click:
            self.on_book_double_click(self.get_selected_book_id())