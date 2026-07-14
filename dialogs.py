# gui/dialogs.py
import tkinter as tk
from tkinter import messagebox


def show_book_details(parent, book):
    if not book:
        messagebox.showinfo("Not Found", "Book not found.")
        return
    dialog = tk.Toplevel(parent)
    dialog.title(f"Book Details - {book['title']}")
    dialog.geometry("420x380")
    dialog.resizable(False, False)
    dialog.transient(parent)
    dialog.grab_set()
    dialog.configure(bg="#F5F5F5")
    frame = tk.Frame(dialog, padx=20, pady=20, bg="#F5F5F5")
    frame.pack(fill="both", expand=True)
    tk.Label(frame, text=book['title'], font=("Arial", 14, "bold"),
             bg="#F5F5F5", fg="#333333").pack(anchor="w", pady=(0, 5))
    tk.Label(frame, text=f"by {book['author']}", font=("Arial", 11),
             bg="#F5F5F5", fg="#555555").pack(anchor="w", pady=(0, 15))
    status_text = "AVAILABLE" if book['status'] == 'available' else "CHECKED OUT"
    status_color = "#4CAF50" if book['status'] == 'available' else "#f44336"
    details = [
        ("ID", book['id']), ("ISBN", book['isbn'] or "N/A"),
        ("Category", book['category'] or "General"),
        ("Total Copies", book['total_quantity']),
        ("Available", book['available_count']),
        ("Checked Out", book['total_quantity'] - book['available_count']),
        ("Shelf Location", book['shelf_location'] or "N/A"),
        ("Status", status_text),
    ]
    for label, value in details:
        row = tk.Frame(frame, bg="#F5F5F5")
        row.pack(fill="x", pady=2)
        tk.Label(row, text=f"{label}:", font=("Arial", 10, "bold"),
                 bg="#F5F5F5", fg="#333333", width=14, anchor="w").pack(side="left")
        lbl = tk.Label(row, text=str(value), font=("Arial", 10),
                       bg="#F5F5F5", fg="#333333", anchor="w")
        lbl.pack(side="left")
        if label == "Status":
            lbl.config(fg=status_color, font=("Arial", 10, "bold"))
    tk.Button(dialog, text="Close", command=dialog.destroy,
              bg="#E0E0E0", fg="#333333", font=("Arial", 10, "bold"),
              padx=25, pady=5, relief="raised", bd=2).pack(pady=(15, 10))


def show_checkout_dialog(parent, book, callback):
    if not book:
        messagebox.showinfo("Not Found", "Book not found.")
        return
    if book['available_count'] <= 0:
        messagebox.showwarning("Unavailable",
            f"'{book['title']}' has no copies available.\nAll {book['total_quantity']} are checked out.")
        return

    dialog = tk.Toplevel(parent)
    dialog.title("Check Out Book")
    dialog.geometry("400x310")
    dialog.resizable(False, False)
    dialog.transient(parent)
    dialog.grab_set()
    dialog.configure(bg="#F5F5F5")

    frame = tk.Frame(dialog, padx=20, pady=20, bg="#F5F5F5")
    frame.pack(fill="both", expand=True)

    tk.Label(frame, text="Check Out Book", font=("Arial", 13, "bold"),
             bg="#F5F5F5", fg="#333333").pack(anchor="w", pady=(0, 10))
    tk.Label(frame, text=f"Title: {book['title']}",
             bg="#F5F5F5", fg="#333333", font=("Arial", 10)).pack(anchor="w")
    tk.Label(frame, text=f"Author: {book['author']}",
             bg="#F5F5F5", fg="#333333", font=("Arial", 10)).pack(anchor="w")
    tk.Label(frame, text=f"Available: {book['available_count']} of {book['total_quantity']}",
             bg="#F5F5F5", fg="#4CAF50", font=("Arial", 10)).pack(anchor="w", pady=(0, 12))

    tk.Label(frame, text="Borrower Name *:", bg="#F5F5F5", fg="#333333",
             font=("Arial", 10, "bold")).pack(anchor="w")
    entry_name = tk.Entry(frame, width=35, font=("Arial", 10))
    entry_name.pack(fill="x", pady=(2, 8))

    tk.Label(frame, text="Student ID *:", bg="#F5F5F5", fg="#333333",
             font=("Arial", 10, "bold")).pack(anchor="w")
    entry_student_id = tk.Entry(frame, width=35, font=("Arial", 10))
    entry_student_id.pack(fill="x", pady=(2, 12))

    entry_name.focus()

    btn_frame = tk.Frame(frame, bg="#F5F5F5")
    btn_frame.pack()

    def on_confirm():
        name = entry_name.get().strip()
        student_id = entry_student_id.get().strip()
        if not name:
            messagebox.showwarning("Missing Field", "Borrower name is required.", parent=dialog)
            entry_name.focus()
            return
        if not student_id:
            messagebox.showwarning("Missing Field", "Student ID is required.", parent=dialog)
            entry_student_id.focus()
            return
        callback(book['id'], name, student_id)
        dialog.destroy()

    tk.Button(btn_frame, text="Confirm Checkout", command=on_confirm,
              bg="#E0E0E0", fg="#333333", font=("Arial", 10, "bold"),
              padx=15, pady=5, relief="raised", bd=2).pack(side="left", padx=(0, 10))
    tk.Button(btn_frame, text="Cancel", command=dialog.destroy,
              bg="#E0E0E0", fg="#333333", font=("Arial", 10, "bold"),
              padx=15, pady=5, relief="raised", bd=2).pack(side="left")


def show_checkin_dialog(parent, book, callback):
    if not book:
        messagebox.showinfo("Not Found", "Book not found.")
        return
    if book['available_count'] >= book['total_quantity']:
        messagebox.showinfo("All Returned", f"All copies of '{book['title']}' are already available.")
        return

    dialog = tk.Toplevel(parent)
    dialog.title("Check In Book")
    dialog.geometry("400x310")
    dialog.resizable(False, False)
    dialog.transient(parent)
    dialog.grab_set()
    dialog.configure(bg="#F5F5F5")

    frame = tk.Frame(dialog, padx=20, pady=20, bg="#F5F5F5")
    frame.pack(fill="both", expand=True)

    tk.Label(frame, text="Check In Book", font=("Arial", 13, "bold"),
             bg="#F5F5F5", fg="#333333").pack(anchor="w", pady=(0, 10))
    tk.Label(frame, text=f"Title: {book['title']}",
             bg="#F5F5F5", fg="#333333", font=("Arial", 10)).pack(anchor="w")
    tk.Label(frame, text=f"Author: {book['author']}",
             bg="#F5F5F5", fg="#333333", font=("Arial", 10)).pack(anchor="w")
    checked_out = book['total_quantity'] - book['available_count']
    tk.Label(frame, text=f"Currently checked out: {checked_out}",
             bg="#F5F5F5", fg="#f44336", font=("Arial", 10)).pack(anchor="w", pady=(0, 12))

    tk.Label(frame, text="Returning Student Name *:", bg="#F5F5F5", fg="#333333",
             font=("Arial", 10, "bold")).pack(anchor="w")
    entry_name = tk.Entry(frame, width=35, font=("Arial", 10))
    entry_name.pack(fill="x", pady=(2, 8))

    tk.Label(frame, text="Student ID *:", bg="#F5F5F5", fg="#333333",
             font=("Arial", 10, "bold")).pack(anchor="w")
    entry_student_id = tk.Entry(frame, width=35, font=("Arial", 10))
    entry_student_id.pack(fill="x", pady=(2, 12))

    entry_name.focus()

    btn_frame = tk.Frame(frame, bg="#F5F5F5")
    btn_frame.pack()

    def on_confirm():
        name = entry_name.get().strip()
        student_id = entry_student_id.get().strip()
        if not name:
            messagebox.showwarning("Missing Field", "Student name is required.", parent=dialog)
            entry_name.focus()
            return
        if not student_id:
            messagebox.showwarning("Missing Field", "Student ID is required.", parent=dialog)
            entry_student_id.focus()
            return
        callback(book['id'], name, student_id)
        dialog.destroy()

    tk.Button(btn_frame, text="Confirm Return", command=on_confirm,
              bg="#E0E0E0", fg="#333333", font=("Arial", 10, "bold"),
              padx=15, pady=5, relief="raised", bd=2).pack(side="left", padx=(0, 10))
    tk.Button(btn_frame, text="Cancel", command=dialog.destroy,
              bg="#E0E0E0", fg="#333333", font=("Arial", 10, "bold"),
              padx=15, pady=5, relief="raised", bd=2).pack(side="left")


def show_scan_result(parent, book, qr_data):
    dialog = tk.Toplevel(parent)
    dialog.title("QR Scan Result")
    dialog.geometry("400x280")
    dialog.resizable(False, False)
    dialog.transient(parent)
    dialog.grab_set()
    dialog.configure(bg="#F5F5F5")
    frame = tk.Frame(dialog, padx=20, pady=20, bg="#F5F5F5")
    frame.pack(fill="both", expand=True)
    tk.Label(frame, text="QR Code Scanned!", font=("Arial", 13, "bold"),
             bg="#F5F5F5", fg="#333333").pack(pady=(0, 10))
    parts = qr_data.split("|")
    for label, val in [("Book ID", parts[0] if len(parts)>0 else "N/A"),
                        ("Title", parts[1] if len(parts)>1 else "N/A"),
                        ("ISBN", parts[2] if len(parts)>2 else "N/A")]:
        row = tk.Frame(frame, bg="#F5F5F5")
        row.pack(fill="x", pady=2)
        tk.Label(row, text=f"{label}:", font=("Arial", 10, "bold"),
                 bg="#F5F5F5", fg="#333333", width=10, anchor="w").pack(side="left")
        tk.Label(row, text=val, font=("Arial", 10), bg="#F5F5F5", fg="#555555", anchor="w").pack(side="left")
    tk.Frame(frame, bg="#F5F5F5", height=10).pack()
    if book:
        st = "AVAILABLE" if book['status'] == 'available' else "CHECKED OUT"
        sc = "#4CAF50" if book['status'] == 'available' else "#f44336"
        tk.Label(frame, text=f"Status: {st}", font=("Arial", 12, "bold"),
                 bg="#F5F5F5", fg=sc).pack(pady=(5, 0))
        tk.Label(frame, text=f"Category: {book['category'] or 'General'}",
                 bg="#F5F5F5", fg="#555555", font=("Arial", 10)).pack()
        tk.Label(frame, text=f"Shelf: {book['shelf_location'] or 'N/A'}",
                 bg="#F5F5F5", fg="#555555", font=("Arial", 10)).pack()
    else:
        tk.Label(frame, text="Book not found in database.", bg="#F5F5F5", fg="#f44336",
                 font=("Arial", 10, "bold")).pack(pady=(10, 0))
    tk.Button(dialog, text="Close", command=dialog.destroy,
              bg="#E0E0E0", fg="#333333", font=("Arial", 10, "bold"),
              padx=25, pady=5, relief="raised", bd=2).pack(pady=(15, 0))