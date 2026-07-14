# database.py
import sqlite3
import os

class LibraryDB:
    """Handles all database operations for the library system."""

    def __init__(self, db_path="library.db"):
        self.db_path = db_path
        self.is_new_db = not os.path.exists(db_path)
        self.conn = sqlite3.connect(db_path, timeout=10)
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA busy_timeout=5000")
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        result = self._create_tables()
        print(result)

    def _create_tables(self):
        self.cursor.executescript("""
            CREATE TABLE IF NOT EXISTS books (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                title           TEXT    NOT NULL,
                author          TEXT    NOT NULL,
                isbn            TEXT    UNIQUE,
                category        TEXT    DEFAULT 'General',
                total_quantity  INTEGER NOT NULL DEFAULT 1,
                available_count INTEGER NOT NULL DEFAULT 1,
                shelf_location  TEXT,
                qr_code_path    TEXT,
                status          TEXT    NOT NULL DEFAULT 'available'
            );

            CREATE TABLE IF NOT EXISTS transactions (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id         INTEGER NOT NULL,
                action          TEXT    NOT NULL,
                timestamp       DATETIME DEFAULT CURRENT_TIMESTAMP,
                borrower_name   TEXT,
                student_id      TEXT,
                FOREIGN KEY (book_id) REFERENCES books (id)
            );
        """)
        self.conn.commit()

        if self.is_new_db:
            return "Database created successfully!"
        else:
            try:
                self.cursor.execute("SELECT category FROM books LIMIT 1")
            except:
                self.cursor.execute("ALTER TABLE books ADD COLUMN category TEXT DEFAULT 'General'")
                self.conn.commit()
            try:
                self.cursor.execute("SELECT student_id FROM transactions LIMIT 1")
            except:
                self.cursor.execute("ALTER TABLE transactions ADD COLUMN student_id TEXT")
                self.conn.commit()
            return "Database connected successfully!"

    def add_book(self, title, author, isbn=None, category="General",
                 total_quantity=1, shelf_location=None, qr_code_path=None):
        self.cursor.execute("""
            INSERT INTO books (title, author, isbn, category, total_quantity,
                               available_count, shelf_location, qr_code_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (title, author, isbn, category, total_quantity, total_quantity,
              shelf_location, qr_code_path))
        self.conn.commit()
        return self.cursor.lastrowid

    def get_all_books(self):
        self.cursor.execute("SELECT * FROM books ORDER BY id DESC")
        return self.cursor.fetchall()

    def get_book_by_id(self, book_id):
        self.cursor.execute("SELECT * FROM books WHERE id = ?", (book_id,))
        return self.cursor.fetchone()

    def search_books(self, keyword):
        param = f"%{keyword}%"
        self.cursor.execute("""
            SELECT * FROM books
            WHERE title LIKE ? OR author LIKE ? OR isbn LIKE ? OR category LIKE ?
            ORDER BY id DESC
        """, (param, param, param, param))
        return self.cursor.fetchall()

    def filter_by_category(self, category):
        self.cursor.execute("SELECT * FROM books WHERE category = ? ORDER BY id DESC", (category,))
        return self.cursor.fetchall()

    def get_all_categories(self):
        self.cursor.execute("SELECT DISTINCT category FROM books ORDER BY category")
        return [row['category'] for row in self.cursor.fetchall()]

    def update_book(self, book_id, **kwargs):
        allowed = {'title', 'author', 'isbn', 'category', 'total_quantity',
                   'available_count', 'shelf_location', 'qr_code_path', 'status'}
        updates = {k: v for k, v in kwargs.items() if k in allowed}
        if not updates:
            return False
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        values = list(updates.values()) + [book_id]
        self.cursor.execute(f"UPDATE books SET {set_clause} WHERE id = ?", values)
        self.conn.commit()
        return self.cursor.rowcount > 0

    def delete_book(self, book_id):
        self.cursor.execute("DELETE FROM books WHERE id = ?", (book_id,))
        self.conn.commit()
        return self.cursor.rowcount > 0

    def check_out(self, book_id, borrower_name=None, student_id=None):
        book = self.get_book_by_id(book_id)
        if not book:
            return False, "Book not found."
        if book['available_count'] <= 0:
            return False, f"No copies available. All {book['total_quantity']} are checked out."
        new_available = book['available_count'] - 1
        new_status = 'checked_out' if new_available == 0 else 'available'
        self.cursor.execute("UPDATE books SET available_count = ?, status = ? WHERE id = ?",
                            (new_available, new_status, book_id))
        self.cursor.execute(
            "INSERT INTO transactions (book_id, action, borrower_name, student_id) VALUES (?, 'check_out', ?, ?)",
            (book_id, borrower_name, student_id))
        self.conn.commit()
        return True, f"'{book['title']}' checked out. {new_available} remaining."

    def check_in(self, book_id, borrower_name=None, student_id=None):
        book = self.get_book_by_id(book_id)
        if not book:
            return False, "Book not found."
        if book['available_count'] >= book['total_quantity']:
            return False, f"All {book['total_quantity']} copies already returned."
        new_available = book['available_count'] + 1
        self.cursor.execute("UPDATE books SET available_count = ?, status = 'available' WHERE id = ?",
                            (new_available, book_id))
        self.cursor.execute(
            "INSERT INTO transactions (book_id, action, borrower_name, student_id) VALUES (?, 'check_in', ?, ?)",
            (book_id, borrower_name, student_id))
        self.conn.commit()
        return True, f"'{book['title']}' checked in. {new_available} now available."

    def get_transaction_history(self, book_id=None):
        if book_id:
            self.cursor.execute("SELECT * FROM transactions WHERE book_id = ? ORDER BY timestamp DESC", (book_id,))
        else:
            self.cursor.execute("SELECT * FROM transactions ORDER BY timestamp DESC")
        return self.cursor.fetchall()

    def close(self):
        self.conn.close()