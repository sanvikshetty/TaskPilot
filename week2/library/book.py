from dataclasses import dataclass


@dataclass
class Book:
    title: str
    author: str
    book_type: str
    identifier: str = ""
    available: bool = True
    file_format: str = ""

    def to_record(self):
        return (self.identifier, self.title, self.author, self.book_type,
                int(self.available), self.file_format)


class PrintedBook(Book):
    def __init__(self, title, author, identifier="", available=True):
        super().__init__(title, author, "printed", identifier, available)


class EBook(Book):
    def __init__(self, title, author, identifier="", available=True, file_format="PDF"):
        super().__init__(title, author, "ebook", identifier, available, file_format)


class BookFactory:
    @staticmethod
    def create_book(book_type, title, author, identifier="", file_format="PDF"):
        normalized = book_type.strip().lower()
        if normalized == "printed":
            return PrintedBook(title, author, identifier)
        if normalized == "ebook":
            return EBook(title, author, identifier, file_format=file_format)
        raise ValueError("Book type must be 'printed' or 'ebook'.")
