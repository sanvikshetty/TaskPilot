from uuid import uuid4

from week2.library.book import BookFactory
from week2.library.observers import NotificationCenter


class LibraryService:
    def __init__(self, connection, notifications=None):
        self.connection = connection
        self.notifications = notifications or NotificationCenter()

    def add_book(self, title, author, book_type="printed", file_format="PDF"):
        if not title.strip() or not author.strip():
            raise ValueError("Title and author are required.")
        book = BookFactory.create_book(book_type, title.strip(), author.strip(),
                                       identifier=str(uuid4())[:8], file_format=file_format)
        self.connection.execute("INSERT INTO books VALUES (?, ?, ?, ?, ?, ?)", book.to_record())
        self.connection.commit()
        return book

    def list_books(self):
        rows = self.connection.execute("SELECT * FROM books ORDER BY title COLLATE NOCASE").fetchall()
        return [dict(row) for row in rows]

    def get_book(self, identifier):
        row = self.connection.execute("SELECT * FROM books WHERE identifier = ?", (identifier,)).fetchone()
        if row is None:
            raise ValueError(f"No book found with ID {identifier}.")
        return dict(row)

    def update_book(self, identifier, title=None, author=None, book_type=None, file_format=None):
        current = self.get_book(identifier)
        new_title = title.strip() if title is not None else current["title"]
        new_author = author.strip() if author is not None else current["author"]
        new_type = book_type.strip().lower() if book_type is not None else current["book_type"]
        new_format = file_format.strip() if file_format is not None else current["file_format"]
        if not new_title or not new_author:
            raise ValueError("Title and author are required.")
        if new_type not in {"printed", "ebook"}:
            raise ValueError("Book type must be 'printed' or 'ebook'.")
        self.connection.execute(
            """UPDATE books SET title = ?, author = ?, book_type = ?, file_format = ?
               WHERE identifier = ?""",
            (new_title, new_author, new_type, new_format, identifier))
        self.connection.commit()
        return self.get_book(identifier)

    def set_availability(self, identifier, available):
        book = self.get_book(identifier)
        self.connection.execute("UPDATE books SET available = ? WHERE identifier = ?",
                                 (int(bool(available)), identifier))
        self.connection.commit()
        book["available"] = int(bool(available))
        self.notifications.notify("available" if available else "unavailable", book)
        return book

    def delete_book(self, identifier):
        book = self.get_book(identifier)
        self.connection.execute("DELETE FROM books WHERE identifier = ?", (identifier,))
        self.connection.commit()
        return book
