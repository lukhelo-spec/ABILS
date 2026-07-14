# gui/book_form.py
import tkinter as tk
from tkinter import ttk, messagebox

# -------------------------------------------------------------------
# Hierarchical category structure
# Key: Main Discipline, Value: List of subcategories
# -------------------------------------------------------------------
CATEGORIES = {
    "General": ["General"],

    "Engineering": [
        "Mechatronics",
        "Mechanical",
        "Electrical",
        "Civil",
        "Chemical",
        "Aerospace",
        "Computer",
        "Industrial",
        "Biomedical",
        "Environmental",
        "Materials",
        "Structural",
        "Telecommunications",
        "Petroleum",
        "Nuclear",
        "Marine",
        "Automotive",
        "Robotics",
        "Software",
        "Agricultural",
        "Mining",
        "Geological",
        "Other"
    ],

    "Law": [
        "Criminal",
        "Family",
        "Land & Property",
        "Corporate & Commercial",
        "Constitutional",
        "International",
        "Human Rights",
        "Environmental",
        "Intellectual Property",
        "Labour & Employment",
        "Tax",
        "Maritime",
        "Civil Litigation",
        "Contract",
        "Tort",
        "Administrative",
        "Other"
    ],

    "Medicine & Health Sciences": [
        "General Practice",
        "Surgery",
        "Pediatrics",
        "Cardiology",
        "Neurology",
        "Obstetrics & Gynecology",
        "Psychiatry",
        "Radiology",
        "Anesthesiology",
        "Dermatology",
        "Ophthalmology",
        "Orthopedics",
        "Pathology",
        "Pharmacology",
        "Public Health",
        "Nursing",
        "Dentistry",
        "Veterinary",
        "Other"
    ],

    "Natural Sciences": [
        "Physics",
        "Chemistry",
        "Biology",
        "Mathematics",
        "Geology",
        "Astronomy",
        "Environmental Science",
        "Oceanography",
        "Meteorology",
        "Biochemistry",
        "Microbiology",
        "Genetics",
        "Zoology",
        "Botany",
        "Other"
    ],

    "Social Sciences": [
        "Psychology",
        "Sociology",
        "Anthropology",
        "Political Science",
        "Economics",
        "Geography",
        "History",
        "Archaeology",
        "Linguistics",
        "Criminology",
        "International Relations",
        "Public Administration",
        "Other"
    ],

    "Business & Management": [
        "Accounting",
        "Finance",
        "Marketing",
        "Human Resources",
        "Operations Management",
        "Entrepreneurship",
        "International Business",
        "Supply Chain",
        "Project Management",
        "Business Analytics",
        "Other"
    ],

    "Arts & Humanities": [
        "Literature",
        "Philosophy",
        "Fine Arts",
        "Music",
        "Theatre & Drama",
        "Film & Media",
        "Architecture",
        "Design",
        "Photography",
        "Other"
    ],

    "Education": [
        "Early Childhood",
        "Primary",
        "Secondary",
        "Higher Education",
        "Special Education",
        "Curriculum & Instruction",
        "Educational Psychology",
        "Adult Education",
        "Other"
    ],

    "Information Technology": [
        "Programming",
        "Web Development",
        "Database Management",
        "Networking",
        "Cybersecurity",
        "Data Science",
        "Artificial Intelligence",
        "Cloud Computing",
        "Mobile Development",
        "Other"
    ],

    "Agriculture": [
        "Agronomy",
        "Horticulture",
        "Animal Science",
        "Soil Science",
        "Agricultural Economics",
        "Forestry",
        "Fisheries",
        "Other"
    ],

    "Other": ["Other"]
}
# -------------------------------------------------------------------


class BookForm(tk.LabelFrame):
    def __init__(self, parent, controller, on_book_changed=None):
        super().__init__(parent, text="Book Details", padx=10, pady=10,
                         bg="#F5F5F5", fg="#333333", font=("Arial", 11, "bold"))
        self.controller = controller
        self.on_book_changed = on_book_changed
        self.current_book_id = None
        self._build_form()

    def _btn(self, parent, text, command, state="normal"):
        return tk.Button(parent, text=text, command=command, state=state,
                         bg="#E0E0E0", fg="#333333", font=("Arial", 10, "bold"),
                         padx=12, pady=4, relief="raised", bd=2,
                         activebackground="#D0D0D0", activeforeground="#000000")

    def _build_form(self):
        fields = [
            ("Title *", "entry_title"),
            ("Author *", "entry_author"),
            ("ISBN", "entry_isbn"),
        ]
        for i, (label, attr) in enumerate(fields):
            tk.Label(self, text=label, font=("Arial", 10),
                     bg="#F5F5F5", fg="#333333").grid(row=i, column=0, sticky="w", pady=3)
            entry = tk.Entry(self, width=28, font=("Arial", 10))
            entry.grid(row=i, column=1, sticky="ew", pady=3, padx=(5, 0))
            setattr(self, attr, entry)

        # ----- Category dropdown (hierarchical menu) -----
        row = len(fields)
        tk.Label(self, text="Category", font=("Arial", 10),
                 bg="#F5F5F5", fg="#333333").grid(row=row, column=0, sticky="w", pady=3)

        self.category_var = tk.StringVar(value="General")
        self.category_btn = tk.Menubutton(
            self, textvariable=self.category_var,
            relief="raised", bg="#E0E0E0", fg="#333333",
            font=("Arial", 10), padx=10, pady=3, width=24,
            activebackground="#D0D0D0", activeforeground="#000000",
            direction="below"
        )
        self.category_btn.grid(row=row, column=1, sticky="ew", pady=3, padx=(5, 0))

        # Build hierarchical menu
        self.category_menu = tk.Menu(self.category_btn, tearoff=0, font=("Arial", 10))
        self.category_btn.configure(menu=self.category_menu)

        for main_field, subcats in CATEGORIES.items():
            submenu = tk.Menu(self.category_menu, tearoff=0, font=("Arial", 10))
            for sub in subcats:
                # The stored value: "MainField - Subcategory"
                value = f"{main_field} - {sub}" if main_field != sub else main_field
                submenu.add_command(
                    label=sub,
                    command=lambda v=value: self._set_category(v)
                )
            self.category_menu.add_cascade(label=main_field, menu=submenu)

        # -------------------------------------------------

        row += 1
        tk.Label(self, text="Qty", font=("Arial", 10),
                 bg="#F5F5F5", fg="#333333").grid(row=row, column=0, sticky="w", pady=3)
        self.spin_quantity = tk.Spinbox(self, from_=1, to=999, width=6, font=("Arial", 10))
        self.spin_quantity.grid(row=row, column=1, sticky="w", pady=3, padx=(5, 0))

        row += 1
        tk.Label(self, text="Shelf", font=("Arial", 10),
                 bg="#F5F5F5", fg="#333333").grid(row=row, column=0, sticky="w", pady=3)
        self.entry_shelf = tk.Entry(self, width=28, font=("Arial", 10))
        self.entry_shelf.grid(row=row, column=1, sticky="ew", pady=3, padx=(5, 0))

        row += 1
        btn_frame = tk.Frame(self, bg="#F5F5F5")
        btn_frame.grid(row=row, column=0, columnspan=2, pady=(12, 5))

        self.btn_add = self._btn(btn_frame, "Add Book", self._add_book)
        self.btn_add.pack(side="left", padx=(0, 8))

        self.btn_update = self._btn(btn_frame, "Update Book", self._update_book, state="disabled")
        self.btn_update.pack(side="left", padx=(0, 8))

        self.btn_clear = self._btn(btn_frame, "Clear", self.clear_form)
        self.btn_clear.pack(side="left")

        self.columnconfigure(1, weight=1)

    def _set_category(self, value):
        """Set the selected category and update the button text."""
        # Show a shortened version on the button
        parts = value.split(" - ", 1)
        if len(parts) == 2:
            short = f"{parts[0][:3]}.. - {parts[1][:20]}" if len(parts[0]) > 3 else value
        else:
            short = value
        self.category_var.set(value)
        # Keep full value in variable but display truncated on button
        # Actually, the button text is the full value via textvariable, but we can set a shorter text directly
        # For simplicity, just store full and let it show; if too long, the menu button width handles it

    def _add_book(self):
        title = self.entry_title.get().strip()
        author = self.entry_author.get().strip()
        if not title:
            messagebox.showwarning("Missing Field", "Title is required.")
            return
        if not author:
            messagebox.showwarning("Missing Field", "Author is required.")
            return
        try:
            quantity = int(self.spin_quantity.get())
        except:
            quantity = 1
        success, msg, _ = self.controller.add_book(
            title=title, author=author,
            isbn=self.entry_isbn.get().strip(),
            category=self.category_var.get(),
            total_quantity=quantity,
            shelf_location=self.entry_shelf.get().strip()
        )
        if success:
            messagebox.showinfo("Success", msg)
            self.clear_form()
            if self.on_book_changed:
                self.on_book_changed()
        else:
            messagebox.showerror("Error", msg)

    def _update_book(self):
        if self.current_book_id is None:
            return
        title = self.entry_title.get().strip()
        author = self.entry_author.get().strip()
        if not title or not author:
            messagebox.showwarning("Missing Field", "Title and Author are required.")
            return
        try:
            quantity = int(self.spin_quantity.get())
        except:
            quantity = 1
        success, msg = self.controller.update_book(
            book_id=self.current_book_id,
            title=title, author=author,
            isbn=self.entry_isbn.get().strip(),
            category=self.category_var.get(),
            total_quantity=quantity,
            shelf_location=self.entry_shelf.get().strip()
        )
        if success:
            messagebox.showinfo("Success", msg)
            self.clear_form()
            if self.on_book_changed:
                self.on_book_changed()
        else:
            messagebox.showerror("Error", msg)

    def load_book(self, book):
        self.current_book_id = book['id']
        self.entry_title.delete(0, tk.END)
        self.entry_title.insert(0, book['title'])
        self.entry_author.delete(0, tk.END)
        self.entry_author.insert(0, book['author'])
        self.entry_isbn.delete(0, tk.END)
        self.entry_isbn.insert(0, book['isbn'] or "")
        # Set category
        cat = book['category'] or "General"
        self.category_var.set(cat)
        self.spin_quantity.delete(0, tk.END)
        self.spin_quantity.insert(0, str(book['total_quantity']))
        self.entry_shelf.delete(0, tk.END)
        self.entry_shelf.insert(0, book['shelf_location'] or "")
        self.btn_add.config(state="disabled")
        self.btn_update.config(state="normal")
        self.config(text=f"Editing: {book['title'][:30]}")

    def clear_form(self):
        self.current_book_id = None
        self.config(text="Book Details")
        self.entry_title.delete(0, tk.END)
        self.entry_author.delete(0, tk.END)
        self.entry_isbn.delete(0, tk.END)
        self.category_var.set("General")
        self.spin_quantity.delete(0, tk.END)
        self.spin_quantity.insert(0, "1")
        self.entry_shelf.delete(0, tk.END)
        self.btn_add.config(state="normal")
        self.btn_update.config(state="disabled")
        self.entry_title.focus()