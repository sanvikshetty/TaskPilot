import sqlite3
from pathlib import Path


class DatabaseConnection:
    _instance = None

    def __new__(cls, database_path="week2/data/library.db"):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._connection = None
            cls._instance._database_path = None
        return cls._instance

    def connect(self, database_path=None):
        path = str(database_path or self._database_path or "week2/data/library.db")
        if self._connection is None or self._database_path != path:
            if self._connection is not None:
                self._connection.close()
            if path != ":memory:":
                Path(path).parent.mkdir(parents=True, exist_ok=True)
            self._connection = sqlite3.connect(path)
            self._connection.row_factory = sqlite3.Row
            self._database_path = path
            self._connection.execute(
                """CREATE TABLE IF NOT EXISTS books (
                    identifier TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    book_type TEXT NOT NULL,
                    available INTEGER NOT NULL DEFAULT 1,
                    file_format TEXT NOT NULL DEFAULT ''
                )"""
            )
            self._connection.commit()
        return self._connection

    def close(self):
        if self._connection is not None:
            self._connection.close()
            self._connection = None
            self._database_path = None

    @classmethod
    def reset_for_tests(cls):
        if cls._instance is not None:
            cls._instance.close()
        cls._instance = None
