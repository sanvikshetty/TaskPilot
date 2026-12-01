import tempfile
import unittest
from pathlib import Path

from week2.library.book import BookFactory, EBook, PrintedBook
from week2.library.database import DatabaseConnection
from week2.library.observers import NotificationCenter
from week2.library.service import LibraryService


class RecordingObserver:
    def __init__(self):
        self.events = []

    def update(self, event, book):
        self.events.append((event, book["identifier"]))


class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        DatabaseConnection.reset_for_tests()
        self.connection = DatabaseConnection().connect(str(Path(self.temp_dir.name) / "library.db"))
        self.center = NotificationCenter()
        self.service = LibraryService(self.connection, self.center)

    def tearDown(self):
        DatabaseConnection.reset_for_tests()
        self.temp_dir.cleanup()

    def test_factory_creates_book_types(self):
        self.assertIsInstance(BookFactory.create_book("printed", "A", "B"), PrintedBook)
        self.assertIsInstance(BookFactory.create_book("ebook", "A", "B"), EBook)
        with self.assertRaises(ValueError):
            BookFactory.create_book("audio", "A", "B")

    def test_singleton_returns_same_instance(self):
        self.assertIs(DatabaseConnection(), DatabaseConnection())

    def test_add_list_get_update_delete_book(self):
        book = self.service.add_book("Clean Code", "Robert Martin")
        self.assertEqual(self.service.get_book(book.identifier)["title"], "Clean Code")
        self.assertEqual(len(self.service.list_books()), 1)
        updated = self.service.update_book(book.identifier, title="Clean Code 2")
        self.assertEqual(updated["title"], "Clean Code 2")
        self.assertEqual(self.service.delete_book(book.identifier)["title"], "Clean Code 2")
        self.assertEqual(self.service.list_books(), [])

    def test_rejects_missing_title_or_author(self):
        with self.assertRaises(ValueError):
            self.service.add_book("", "Author")

    def test_observer_receives_availability_event(self):
        observer = RecordingObserver()
        self.center.subscribe(observer)
        book = self.service.add_book("Algorithms", "Author")
        self.service.set_availability(book.identifier, False)
        self.assertEqual(observer.events, [("unavailable", book.identifier)])
        self.center.unsubscribe(observer)
        self.service.set_availability(book.identifier, True)
        self.assertEqual(len(observer.events), 1)

    def test_missing_book_raises_error(self):
        with self.assertRaises(ValueError):
            self.service.get_book("missing")
