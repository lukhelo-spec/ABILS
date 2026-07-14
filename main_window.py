# gui/main_window.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading, os
from PIL import Image, ImageTk

from gui.book_form import BookForm
from gui.book_list import BookList
from gui.dialogs import (
    show_book_details, show_checkout_dialog,
    show_checkin_dialog, show_scan_result,
)


class MainWindow:
    def __init__(self, controller, qr_handler, printer_handler):
        self.controller = controller
        self.qr_handler = qr_handler
        self.printer = printer_handler

        self.root = tk.Tk()
        self.root.title("Automated Book Identification and Location System")
        self.root.geometry("1100x640")
        self.root.minsize(1000, 560)
        self.root.configure(bg="#F5F5F5")

        self._build_menu()
        self._build_main_area()
        self._build_toolbar()
        self._build_status_bar()

        self.book_list.load_books()
        self._update_stats()
        self._center_window()

    def _btn(self, parent, text, command):
        return tk.Button(parent, text=text, command=command,
                         bg="#E0E0E0", fg="#333333",
                         font=("Arial", 9, "bold"), padx=10, pady=3,
                         relief="raised", bd=2, cursor="hand2",
                         activebackground="#D0D0D0", activeforeground="#000000")

    def _build_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Export to CSV...", command=self._export_csv)
        file_menu.add_command(label="Backup Database...", command=self._backup_db)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Scan QR Code", command=self._scan_qr)
        tools_menu.add_command(label="Print Label...", command=self._print_label)
        tools_menu.add_separator()
        tools_menu.add_command(label="Configure Cameras...", command=self._configure_cameras)
        tools_menu.add_command(label="Auto Inventory Scan...", command=self._auto_inventory)
        tools_menu.add_separator()
        tools_menu.add_command(label="Transaction History", command=self._view_history)
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self._show_about)
        help_menu.add_command(label="How to Use", command=self._show_help)

    def _build_toolbar(self):
        toolbar = tk.Frame(self.root, bd=1, relief="raised", bg="#D8D8D8")
        toolbar.pack(fill="x")
        for text, cmd in [
            ("Add Book", self._focus_add_form), ("Refresh", self.book_list.refresh),
            ("Scan QR", self._scan_qr), ("Print Label", self._print_label),
            ("Check Out", self._check_out), ("Check In", self._check_in),
            ("Inventory", self._auto_inventory), ("Delete", self._delete_book)
        ]:
            self._btn(toolbar, text, cmd).pack(side="left", padx=1, pady=2)

    def _build_main_area(self):
        main_frame = tk.Frame(self.root, bg="#F5F5F5")
        main_frame.pack(fill="both", expand=True, padx=8, pady=5)
        left_panel = tk.Frame(main_frame, width=340, bg="#F5F5F5")
        left_panel.pack(side="left", fill="y", padx=(0, 8))
        left_panel.pack_propagate(False)
        self.book_form = BookForm(left_panel, self.controller, on_book_changed=self._on_book_changed)
        self.book_form.pack(fill="x", pady=(0, 8))
        qr_frame = tk.LabelFrame(left_panel, text="QR Code Preview", padx=8, pady=8,
                                 bg="#F5F5F5", fg="#333333", font=("Arial", 10, "bold"))
        qr_frame.pack(fill="both", expand=True)
        self.qr_preview_label = tk.Label(qr_frame, text="Select a book and click\nPrint Label to generate QR",
                                         bg="white", relief="sunken", font=("Arial", 10), anchor="center")
        self.qr_preview_label.pack(fill="both", expand=True)
        self.qr_image_ref = None
        self.book_list = BookList(main_frame, self.controller,
                                  on_book_selected=self._on_book_selected,
                                  on_book_double_click=self._on_book_double_click)
        self.book_list.pack(side="left", fill="both", expand=True)

    def _build_status_bar(self):
        sf = tk.Frame(self.root, bd=1, relief="sunken", bg="#D8D8D8")
        sf.pack(fill="x", side="bottom")
        self.status_label = tk.Label(sf, text="Ready", anchor="w", padx=10,
                                     bg="#D8D8D8", fg="#333333", font=("Arial", 9))
        self.status_label.pack(side="left", fill="x", expand=True)
        self.stats_label = tk.Label(sf, text="", anchor="e", padx=10,
                                    bg="#D8D8D8", fg="#333333", font=("Arial", 9))
        self.stats_label.pack(side="right")

    # ========== CAMERA CONFIGURATION ==========
    def _configure_cameras(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Configure Cameras")
        dialog.geometry("550x480")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg="#F5F5F5")
        tk.Label(dialog, text="Camera Configuration", font=("Arial", 14, "bold"),
                 bg="#F5F5F5", fg="#333333").pack(pady=(15, 5))
        tk.Label(dialog, text="Name each camera by shelf/location (e.g., A1-01 Front Desk, A1-02 Back Room)",
                 bg="#F5F5F5", fg="#666666", font=("Arial", 9)).pack(pady=(0, 15))
        main = tk.Frame(dialog, bg="#F5F5F5")
        main.pack(fill="both", expand=True, padx=20)
        canvas = tk.Canvas(main, bg="#F5F5F5", highlightthickness=0, height=280)
        scrollbar = tk.Scrollbar(main, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg="#F5F5F5")
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        cameras = self.qr_handler.get_all_camera_info()
        name_entries = {}
        location_entries = {}
        if not cameras:
            tk.Label(scroll_frame, text="No cameras detected!\nConnect a webcam and click Refresh.",
                     bg="#F5F5F5", fg="#f44336", font=("Arial", 10)).pack(pady=20)
        else:
            for cam in cameras:
                frame = tk.LabelFrame(scroll_frame, text=f"Camera {cam['index']}",
                                      bg="#F5F5F5", fg="#333333", padx=10, pady=8,
                                      font=("Arial", 10, "bold"))
                frame.pack(fill="x", pady=5, padx=5)
                status = "Working" if self.qr_handler.test_camera(cam['index']) else "Not responding"
                status_color = "#4CAF50" if self.qr_handler.test_camera(cam['index']) else "#f44336"
                tk.Label(frame, text=f"Status: {status}", bg="#F5F5F5", fg=status_color,
                         font=("Arial", 9)).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 5))
                tk.Label(frame, text="Name:", bg="#F5F5F5", fg="#333333",
                         font=("Arial", 10)).grid(row=1, column=0, sticky="w", pady=2)
                e_name = tk.Entry(frame, width=30, font=("Arial", 10))
                e_name.insert(0, cam['name'])
                e_name.grid(row=1, column=1, sticky="ew", pady=2, padx=(5, 0))
                name_entries[cam['index']] = e_name
                tk.Label(frame, text="Location:", bg="#F5F5F5", fg="#333333",
                         font=("Arial", 10)).grid(row=2, column=0, sticky="w", pady=2)
                e_loc = tk.Entry(frame, width=30, font=("Arial", 10))
                e_loc.insert(0, cam['location'])
                e_loc.grid(row=2, column=1, sticky="ew", pady=2, padx=(5, 0))
                location_entries[cam['index']] = e_loc
        btn_frame = tk.Frame(dialog, bg="#F5F5F5")
        btn_frame.pack(pady=15)
        def save_config():
            for idx in name_entries:
                name = name_entries[idx].get().strip() or f"Camera {idx}"
                location = location_entries[idx].get().strip() or ""
                self.qr_handler.set_camera_name(idx, name, location)
            messagebox.showinfo("Saved", "Camera configuration saved!")
            dialog.destroy()
        def refresh():
            dialog.destroy()
            self._configure_cameras()
        tk.Button(btn_frame, text="Save", command=save_config,
                  bg="#E0E0E0", fg="#333333", font=("Arial", 10, "bold"),
                  padx=20, pady=5, relief="raised", bd=2).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Refresh", command=refresh,
                  bg="#E0E0E0", fg="#333333", font=("Arial", 10, "bold"),
                  padx=20, pady=5, relief="raised", bd=2).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Close", command=dialog.destroy,
                  bg="#E0E0E0", fg="#333333", font=("Arial", 10, "bold"),
                  padx=20, pady=5, relief="raised", bd=2).pack(side="left", padx=5)

    # ========== AUTO INVENTORY ==========
    def _auto_inventory(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Auto Inventory Scan")
        dialog.geometry("420x200")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg="#F5F5F5")
        tk.Label(dialog, text="Auto Inventory Scanner", font=("Arial", 13, "bold"),
                 bg="#F5F5F5", fg="#333333").pack(pady=(15, 5))
        tk.Label(dialog, text="Scan all shelves/cameras to find which\ntitles are present and which are missing.",
                 bg="#F5F5F5", fg="#666666", font=("Arial", 9)).pack(pady=(0, 10))
        dur_frame = tk.Frame(dialog, bg="#F5F5F5")
        dur_frame.pack(pady=10)
        tk.Label(dur_frame, text="Seconds per shelf:", bg="#F5F5F5", fg="#333333",
                 font=("Arial", 10)).pack(side="left")
        dur_var = tk.IntVar(value=30)
        tk.Spinbox(dur_frame, from_=10, to=120, increment=5, textvariable=dur_var,
                   width=5, font=("Arial", 10)).pack(side="left", padx=(5, 0))
        def start_inventory():
            duration = dur_var.get()
            dialog.destroy()
            self._run_inventory_scan(duration)
        btn_frame = tk.Frame(dialog, bg="#F5F5F5")
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Start Scan", command=start_inventory,
                  bg="#E0E0E0", fg="#333333", font=("Arial", 10, "bold"),
                  padx=20, pady=5, relief="raised", bd=2).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Cancel", command=dialog.destroy,
                  bg="#E0E0E0", fg="#333333", font=("Arial", 10, "bold"),
                  padx=20, pady=5, relief="raised", bd=2).pack(side="left", padx=5)

    def _run_inventory_scan(self, duration):
        self._set_status("Auto inventory scan starting...")
        cameras = self.qr_handler.detect_cameras()
        if not cameras:
            messagebox.showwarning("No Cameras", "No cameras detected.")
            return
        progress = tk.Toplevel(self.root)
        progress.title("Inventory In Progress...")
        progress.geometry("450x130")
        progress.transient(self.root)
        progress.grab_set()
        progress.configure(bg="#F5F5F5")
        tk.Label(progress, text="Auto Inventory in Progress", font=("Arial", 12, "bold"),
                 bg="#F5F5F5", fg="#333333").pack(pady=(15, 5))
        status_var = tk.StringVar(value="Starting...")
        tk.Label(progress, textvariable=status_var, bg="#F5F5F5", fg="#555555",
                 font=("Arial", 10)).pack()
        progress_bar = ttk.Progressbar(progress, mode="determinate", length=350)
        progress_bar.pack(pady=15)
        def update_progress(msg, current, total):
            status_var.set(msg)
            if total > 0:
                progress_bar["maximum"] = total
                progress_bar["value"] = current
            progress.update()
        def do_scan():
            found, all_ids, msg = self.qr_handler.auto_inventory_scan(
                scan_duration=duration, camera_indices=cameras, progress_callback=update_progress)
            self.root.after(0, lambda: self._show_inventory_results(found, all_ids, progress))
        threading.Thread(target=do_scan, daemon=True).start()

    def _show_inventory_results(self, found_books, all_found_ids, progress_window):
        progress_window.destroy()
        all_db_books = self.controller.get_all_books()
        db_ids = {b['id']: b for b in all_db_books}
        found_ids = all_found_ids if isinstance(all_found_ids, set) else set(all_found_ids)
        missing_ids = set(db_ids.keys()) - found_ids
        extra_ids = found_ids - set(db_ids.keys())

        dialog = tk.Toplevel(self.root)
        dialog.title("Inventory Results")
        dialog.geometry("720x550")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg="#F5F5F5")

        tk.Label(dialog, text="Inventory Scan Results", font=("Arial", 14, "bold"),
                 bg="#F5F5F5", fg="#333333").pack(pady=(15, 10))

        # Summary
        summary_frame = tk.Frame(dialog, bg="#F5F5F5")
        summary_frame.pack(fill="x", padx=20)
        for label, value, color in [
            ("Total titles in database:", len(db_ids), "#333333"),
            ("Titles FOUND on shelves:", len(found_ids), "#4CAF50"),
            ("Titles MISSING:", len(missing_ids), "#f44336"),
            ("Unknown titles found:", len(extra_ids), "#FF9800"),
        ]:
            f = tk.Frame(summary_frame, bg="#F5F5F5")
            f.pack(fill="x", pady=2)
            tk.Label(f, text=label, bg="#F5F5F5", fg="#333333",
                     font=("Arial", 10, "bold")).pack(side="left")
            tk.Label(f, text=f" {value}", bg="#F5F5F5", fg=color,
                     font=("Arial", 11, "bold")).pack(side="left")

        notebook = ttk.Notebook(dialog)
        notebook.pack(fill="both", expand=True, padx=20, pady=10)

        # Tab 1: By Shelf (WITH BOOK NAMES)
        shelf_frame = tk.Frame(notebook, bg="#F5F5F5")
        notebook.add(shelf_frame, text=" By Shelf ")
        shelf_tree = ttk.Treeview(shelf_frame, columns=("Camera", "Titles Found", "Books Found"), show="headings", height=8)
        shelf_tree.heading("Camera", text="Camera / Shelf")
        shelf_tree.heading("Titles Found", text="Titles Found")
        shelf_tree.heading("Books Found", text="Books Found")
        shelf_tree.column("Camera", width=160)
        shelf_tree.column("Titles Found", width=90)
        shelf_tree.column("Books Found", width=410)
        shelf_scroll = ttk.Scrollbar(shelf_frame, orient="vertical", command=shelf_tree.yview)
        shelf_tree.configure(yscrollcommand=shelf_scroll.set)
        shelf_tree.pack(side="left", fill="both", expand=True)
        shelf_scroll.pack(side="right", fill="y")
        for cam_name, book_set in found_books.items():
            ids_list = sorted(book_set) if isinstance(book_set, set) else []
            names = []
            for bid in ids_list[:8]:
                book = db_ids.get(bid)
                if book:
                    names.append(f"{book['title']} (ID:{bid})")
                else:
                    names.append(f"Unknown (ID:{bid})")
            names_str = ", ".join(names)
            if len(ids_list) > 8:
                names_str += f" ... (+{len(ids_list)-8} more)"
            count = len(ids_list)
            shelf_tree.insert("", "end", values=(cam_name, count, names_str or "None"))

        # Tab 2: Missing Books (WITH BOOK NAMES)
        missing_frame = tk.Frame(notebook, bg="#F5F5F5")
        notebook.add(missing_frame, text=" Missing Books ")
        missing_tree = ttk.Treeview(missing_frame, columns=("ID", "Title", "Author", "Shelf"), show="headings", height=8)
        missing_tree.heading("ID", text="ID")
        missing_tree.heading("Title", text="Title")
        missing_tree.heading("Author", text="Author")
        missing_tree.heading("Shelf", text="Expected Shelf")
        missing_tree.column("ID", width=50)
        missing_tree.column("Title", width=280)
        missing_tree.column("Author", width=180)
        missing_tree.column("Shelf", width=140)
        missing_scroll = ttk.Scrollbar(missing_frame, orient="vertical", command=missing_tree.yview)
        missing_tree.configure(yscrollcommand=missing_scroll.set)
        missing_tree.pack(side="left", fill="both", expand=True)
        missing_scroll.pack(side="right", fill="y")
        for mid in sorted(missing_ids):
            book = db_ids[mid]
            missing_tree.insert("", "end", values=(
                book['id'], book['title'], book['author'],
                book['shelf_location'] or "Unknown"
            ))

        # Tab 3: Unknown (WITH BOOK NAMES FROM QR DATA)
        extra_frame = tk.Frame(notebook, bg="#F5F5F5")
        notebook.add(extra_frame, text=" Unknown ")
        if extra_ids:
            extra_names = []
            for eid in sorted(extra_ids):
                book = db_ids.get(eid)
                if book:
                    extra_names.append(f"{book['title']} (ID:{eid})")
                else:
                    extra_names.append(f"Unknown Book (ID:{eid})")
            tk.Label(extra_frame,
                     text=f"Found {len(extra_ids)} title(s) not in database:\n\n" +
                          "\n".join(extra_names),
                     bg="#F5F5F5", fg="#FF9800", font=("Arial", 10),
                     justify="left").pack(padx=20, pady=20, anchor="w")
        else:
            tk.Label(extra_frame, text="No unknown books found.",
                     bg="#F5F5F5", fg="#4CAF50", font=("Arial", 10)).pack(padx=20, pady=20)

        # Report button
        btn_frame = tk.Frame(dialog, bg="#F5F5F5")
        btn_frame.pack(pady=10)
        def print_report():
            filepath = filedialog.asksaveasfilename(defaultextension=".txt",
                filetypes=[("Text Files", "*.txt")], title="Save Inventory Report")
            if filepath:
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write("=" * 60 + "\n")
                    f.write("LIBRARY INVENTORY REPORT\n")
                    f.write("=" * 60 + "\n\n")
                    f.write(f"Total titles in DB: {len(db_ids)}\n")
                    f.write(f"Titles found: {len(found_ids)}\n")
                    f.write(f"Titles missing: {len(missing_ids)}\n\n")
                    f.write("FOUND TITLES:\n" + "-" * 40 + "\n")
                    for bid in sorted(found_ids):
                        b = db_ids.get(bid)
                        if b:
                            f.write(f"ID {b['id']}: {b['title']} by {b['author']}\n")
                    f.write("\nMISSING TITLES:\n" + "-" * 40 + "\n")
                    for mid in sorted(missing_ids):
                        b = db_ids[mid]
                        f.write(f"ID {b['id']}: {b['title']} [{b['shelf_location'] or '?'}]\n")
                messagebox.showinfo("Saved", f"Report saved to:\n{filepath}")
        tk.Button(btn_frame, text="Save Report", command=print_report,
                  bg="#E0E0E0", fg="#333333", font=("Arial", 10, "bold"),
                  padx=20, pady=5, relief="raised", bd=2).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Close", command=dialog.destroy,
                  bg="#E0E0E0", fg="#333333", font=("Arial", 10, "bold"),
                  padx=20, pady=5, relief="raised", bd=2).pack(side="left", padx=5)

        self._set_status(f"Inventory: {len(found_ids)} titles found, {len(missing_ids)} titles missing")

    # ========== STANDARD FEATURES ==========
    def _on_book_changed(self):
        self.book_list.refresh()
        self._update_stats()

    def _on_book_selected(self, book_id):
        if book_id:
            book = self.controller.get_book_by_id(book_id)
            if book:
                self._set_status(f"Selected: {book['title']} (ID: {book_id})")
                lp = self.qr_handler.get_label_path(book_id)
                if os.path.exists(lp):
                    self._show_qr_preview(lp)
                else:
                    self.qr_preview_label.config(image="", text="No QR generated")
                    self.qr_image_ref = None

    def _on_book_double_click(self, book_id):
        if book_id:
            self.book_form.load_book(self.controller.get_book_by_id(book_id))

    def _focus_add_form(self):
        self.book_form.clear_form()

    def _show_qr_preview(self, path):
        try:
            img = Image.open(path)
            img.thumbnail((280, 280), Image.LANCZOS)
            self.qr_image_ref = ImageTk.PhotoImage(img)
            self.qr_preview_label.config(image=self.qr_image_ref, text="")
        except:
            self.qr_preview_label.config(image="", text="QR not found")
            self.qr_image_ref = None

    def _delete_book(self):
        bid = self.book_list.get_selected_book_id()
        if not bid:
            messagebox.showwarning("No Selection", "Select a book first.")
            return
        book = self.controller.get_book_by_id(bid)
        if not book:
            return
        if messagebox.askyesno("Confirm", f"Delete '{book['title']}'?"):
            self.qr_handler.delete_qr(bid)
            self.controller.delete_book(bid)
            self.book_form.clear_form()
            self._on_book_changed()
            self.qr_preview_label.config(image="", text="No QR generated")
            self.qr_image_ref = None

    def _check_out(self):
        bid = self.book_list.get_selected_book_id()
        if not bid:
            if messagebox.askyesno("No Selection", "Scan QR instead?"):
                self._scan_qr_for_action("checkout")
            return
        show_checkout_dialog(self.root, self.controller.get_book_by_id(bid), self._do_checkout)

    def _do_checkout(self, bid, name, student_id="", due_date=""):
        s, m = self.controller.check_out(bid, name, student_id, due_date)
        (messagebox.showinfo if s else messagebox.showerror)("Result", m)
        self._on_book_changed()

    def _check_in(self):
        bid = self.book_list.get_selected_book_id()
        if not bid:
            if messagebox.askyesno("No Selection", "Scan QR instead?"):
                self._scan_qr_for_action("checkin")
            return
        show_checkin_dialog(self.root, self.controller.get_book_by_id(bid), self._do_checkin)

    def _do_checkin(self, bid, name, student_id=""):
        s, m = self.controller.check_in(bid, name, student_id)
        (messagebox.showinfo if s else messagebox.showerror)("Result", m)
        self._on_book_changed()

    def _scan_qr(self):
        selected_id = self.book_list.get_selected_book_id()
        if selected_id:
            book = self.controller.get_book_by_id(selected_id)
            if book:
                self._set_status(f"Looking for: {book['title']} (ID: {selected_id})")
                def do_targeted():
                    found, cam_name, data, msg = self.qr_handler.scan_for_specific_book(
                        target_book_id=selected_id, switch_interval=15)
                    self.root.after(0, lambda: self._handle_targeted_scan(found, cam_name, data, msg, book))
                threading.Thread(target=do_targeted, daemon=True).start()
                return
        self._set_status("QR Scanner active")
        def do():
            s, d, m = self.qr_handler.scan_from_webcam(max_cycles=2, switch_interval=15)
            self.root.after(0, lambda: self._handle_scan(s, d, m))
        threading.Thread(target=do, daemon=True).start()

    def _handle_targeted_scan(self, found, cam_name, data, msg, book):
        if found:
            self._set_status(f"FOUND! {book['title']} located on {cam_name}")
            messagebox.showinfo("Book Located!",
                f"'{book['title']}' found!\n\nCamera: {cam_name}\nQR Data: {data}\n\nShelf Location in DB: {book['shelf_location'] or 'Not set'}")
        else:
            self._set_status(f"Book not found: {book['title']}")
            messagebox.showwarning("Not Found",
                f"'{book['title']}' (ID: {book['id']}) was not found on any camera.\n\nExpected shelf: {book['shelf_location'] or 'Unknown'}")

    def _scan_qr_for_action(self, action):
        def do():
            s, d, m = self.qr_handler.scan_from_webcam(max_cycles=2, switch_interval=15)
            self.root.after(0, lambda: self._handle_action_scan(s, d, m, action))
        threading.Thread(target=do, daemon=True).start()

    def _handle_scan(self, success, data, msg):
        self._set_status(msg)
        if success and data:
            bid, title, isbn = self.qr_handler.parse_qr_data(data)
            book = self.controller.get_book_by_id(bid) if bid else None
            show_scan_result(self.root, book, data)
            if book:
                self.book_list.load_books()
                for item in self.book_list.tree.get_children():
                    if self.book_list.tree.item(item)['values'][0] == bid:
                        self.book_list.tree.selection_set(item)
                        self.book_list.tree.see(item)
                        break

    def _handle_action_scan(self, success, data, msg, action):
        self._set_status(msg)
        if success and data:
            bid, title, isbn = self.qr_handler.parse_qr_data(data)
            book = self.controller.get_book_by_id(bid) if bid else None
            if not book:
                messagebox.showerror("Not Found", f"No book found with ID: {bid}")
                return
            if action == "checkout":
                show_checkout_dialog(self.root, book, self._do_checkout)
            else:
                show_checkin_dialog(self.root, book, self._do_checkin)

    def _print_label(self):
        bid = self.book_list.get_selected_book_id()
        if not bid:
            messagebox.showwarning("No Selection", "Select a book first.")
            return
        book = self.controller.get_book_by_id(bid)
        if not book:
            return
        if not self.qr_handler.qr_exists(bid):
            s, p, m = self.qr_handler.generate_qr(bid, book['title'], book['isbn'] or "")
            if s:
                self.controller.update_qr_path(bid, p)
            else:
                messagebox.showerror("QR Error", m)
                return
        s, m, _ = self.printer.print_book_label(book_id=bid, title=book['title'], author=book['author'], qr_handler=self.qr_handler)
        (messagebox.showinfo if s else messagebox.showerror)("Print", m)
        lp = self.qr_handler.get_label_path(bid)
        if os.path.exists(lp):
            self._show_qr_preview(lp)

    def _update_stats(self):
        st = self.controller.get_stats()
        self.stats_label.config(text=f"Titles: {st['total_titles']} | Copies: {st['total_copies']} | In: {st['available']} | Out: {st['checked_out']}")

    def _export_csv(self):
        import csv
        fp = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if not fp:
            return
        books = self.controller.get_all_books()
        with open(fp, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["ID","Title","Author","Category","ISBN","Qty","Available","Shelf","Status"])
            for b in books:
                w.writerow([b['id'],b['title'],b['author'],b['category'] or "",b['isbn'] or "",
                            b['total_quantity'],b['available_count'],b['shelf_location'] or "",b['status']])
        messagebox.showinfo("Done", f"Exported to:\n{fp}")

    def _backup_db(self):
        import shutil
        fp = filedialog.asksaveasfilename(defaultextension=".db", filetypes=[("DB", "*.db")])
        if not fp:
            return
        shutil.copy2("library.db", fp)
        messagebox.showinfo("Done", f"Backed up to:\n{fp}")

    def _view_history(self):
        h = self.controller.get_transaction_history()
        if not h:
            messagebox.showinfo("History", "No transactions yet.")
            return
        d = tk.Toplevel(self.root)
        d.title("Transaction History")
        d.geometry("900x400")
        f = tk.Frame(d, padx=10, pady=10)
        f.pack(fill="both", expand=True)
        cols = ("ID","Book ID","Action","Date/Time","Borrower","Student ID","Due Date")
        t = ttk.Treeview(f, columns=cols, show="headings", height=15)
        widths = {"ID":50,"Book ID":70,"Action":80,"Date/Time":150,"Borrower":150,"Student ID":120,"Due Date":120}
        for c in cols:
            t.heading(c, text=c)
            t.column(c, width=widths.get(c, 100))
        s = ttk.Scrollbar(f, orient="vertical", command=t.yview)
        t.configure(yscrollcommand=s.set)
        for r in h:
            t.insert("", "end", values=(
                r['id'], r['book_id'], r['action'], r['timestamp'],
                r['borrower_name'] or "-", r['student_id'] or "-",
                r['due_date'] or "-"
            ))
        t.pack(side="left", fill="both", expand=True)
        s.pack(side="right", fill="y")
        tk.Button(d, text="Close", command=d.destroy, bg="#E0E0E0", fg="#333333",
                  font=("Arial", 10), padx=20, pady=5).pack(pady=(10,0))

    def _show_about(self):
        messagebox.showinfo("About", "This is an Automated Book Identification and Location System\nThe first step towards great innovtion\n\nRegards,\nLukhelo")

    def _show_help(self):
        messagebox.showinfo("Help",
            "1. ADD BOOK: Fill form, click Add\n2. EDIT: Double-click a book\n"
            "3. CHECK OUT/IN: Select book, enter Name + Student ID + Due Date\n"
            "4. SCAN QR: Select a book then Scan QR to find it\n"
            "5. PRINT LABEL: Select book, click Print\n"
            "6. CONFIGURE CAMERAS: Tools > Configure Cameras\n"
            "7. AUTO INVENTORY: Tools > Auto Inventory Scan (titles only)\n"
            "8. EXPORT: File > Export to CSV")

    def _set_status(self, m):
        self.status_label.config(text=m)

    def _center_window(self):
        self.root.update_idletasks()
        w, h = self.root.winfo_width(), self.root.winfo_height()
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.root.geometry(f"+{(sw-w)//2}+{(sh-h)//2}")

    def run(self):
        self.root.mainloop()