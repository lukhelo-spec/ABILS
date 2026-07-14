# controllers.py
from database import LibraryDB

_db_instance = None

def get_db():
    global _db_instance
    if _db_instance is None:
        _db_instance = LibraryDB("library.db")
    return _db_instance


class BookController:
    def __init__(self, db_path="library.db"):
        self.db = get_db()

    def add_book(self, title, author, isbn="", category="General",
                 total_quantity=1, shelf_location="", qr_code_path=""):
        title = title.strip()
        author = author.strip()
        category = category.strip() if category.strip() else "General"
        if not title:
            return False, "Title is required.", None
        if not author:
            return False, "Author is required.", None
        if total_quantity < 1:
            return False, "Quantity must be at least 1.", None
        if isbn.strip():
            existing = self.db.search_books(isbn.strip())
            for book in existing:
                if book['isbn'] == isbn.strip():
                    return False, f"A book with ISBN '{isbn}' already exists.", None
        try:
            book_id = self.db.add_book(
                title=title, author=author,
                isbn=isbn.strip() if isbn.strip() else None,
                category=category,
                total_quantity=total_quantity,
                shelf_location=shelf_location.strip() if shelf_location.strip() else None,
                qr_code_path=qr_code_path if qr_code_path else None
            )
            return True, f"'{title}' added successfully!", book_id
        except Exception as e:
            return False, f"Database error: {e}", None

    def get_all_books(self):
        return self.db.get_all_books()

    def get_book_by_id(self, book_id):
        return self.db.get_book_by_id(book_id)

    def search_books(self, keyword):
        if not keyword.strip():
            return self.db.get_all_books()
        return self.db.search_books(keyword.strip())

    def filter_by_category(self, category):
        if category == "All":
            return self.db.get_all_books()
        return self.db.filter_by_category(category)

    def get_all_categories(self):
        return self.db.get_all_categories()

    def update_book(self, book_id, title=None, author=None, isbn=None,
                    category=None, total_quantity=None, shelf_location=None):
        book = self.db.get_book_by_id(book_id)
        if not book:
            return False, "Book not found."
        updates = {}
        if title is not None and title.strip():
            updates['title'] = title.strip()
        if author is not None and author.strip():
            updates['author'] = author.strip()
        if category is not None and category.strip():
            updates['category'] = category.strip()
        if isbn is not None:
            isbn_clean = isbn.strip()
            if isbn_clean and isbn_clean != book['isbn']:
                existing = self.db.search_books(isbn_clean)
                for b in existing:
                    if b['isbn'] == isbn_clean and b['id'] != book_id:
                        return False, f"ISBN '{isbn_clean}' already in use."
                updates['isbn'] = isbn_clean
            elif not isbn_clean:
                updates['isbn'] = None
        if shelf_location is not None:
            updates['shelf_location'] = shelf_location.strip() if shelf_location.strip() else None
        if total_quantity is not None:
            if total_quantity < 0:
                return False, "Quantity cannot be negative."
            updates['total_quantity'] = total_quantity
            diff = total_quantity - book['total_quantity']
            new_available = book['available_count'] + diff
            if new_available < 0:
                new_available = 0
            updates['available_count'] = new_available
            updates['status'] = 'checked_out' if new_available == 0 else 'available'
        if not updates:
            return False, "No changes provided."
        success = self.db.update_book(book_id, **updates)
        if success:
            return True, "Book updated successfully!"
        return False, "No changes were made."

    def delete_book(self, book_id):
        book = self.db.get_book_by_id(book_id)
        if not book:
            return False, "Book not found."
        success = self.db.delete_book(book_id)
        if success:
            return True, f"'{book['title']}' deleted successfully!"
        return False, "Failed to delete book."

    def check_out(self, book_id, borrower_name="", student_id=""):
        borrower = borrower_name.strip() if borrower_name else None
        sid = student_id.strip() if student_id else None
        return self.db.check_out(book_id, borrower, sid)

    def check_in(self, book_id, borrower_name="", student_id=""):
        borrower = borrower_name.strip() if borrower_name else None
        sid = student_id.strip() if student_id else None
        return self.db.check_in(book_id, borrower, sid)

    def update_qr_path(self, book_id, qr_path):
        return self.db.update_book(book_id, qr_code_path=qr_path)

    def get_transaction_history(self, book_id=None):
        return self.db.get_transaction_history(book_id)

    def get_stats(self):
        books = self.db.get_all_books()
        total_books = sum(b['total_quantity'] for b in books)
        available = sum(b['available_count'] for b in books)
        checked_out = total_books - available
        return {
            'total_titles': len(books),
            'total_copies': total_books,
            'available': available,
            'checked_out': checked_out
        }

    def close(self):
        global _db_instance
        if _db_instance:
            _db_instance.close()
            _db_instance = None