# Week 2 — Library Management System

This folder contains the Week 2 assignment. It is separate from the Week 1 TaskPilot project so both submissions stay in one repository.

## Features
- Add, list, search by ID, update, mark available/unavailable and delete books
- SQLite persistence
- Factory pattern for printed books and e-books
- Observer pattern for availability notifications
- Singleton pattern for a shared SQLite connection
- CLI interface
- Stack, queue, linked list, binary search tree and hash map implemented from scratch
- Ten algorithm exercises across searching, sorting, recursion and dynamic programming
- Automated tests using unittest

## Requirements
Python 3.10 or newer. The project uses only the standard library.

## Run
From the repository root:

    python -m week2.main

The database is created at week2/data/library.db.

## Tests

    python -m unittest discover -s week2/tests -v

To measure coverage:

    python -m pip install coverage
    coverage run --source=week2 -m unittest discover -s week2/tests
    coverage report -m

The 90% coverage target must be confirmed from the report after running the tests; it is not represented as already verified.

## Patterns
- Factory: BookFactory creates the correct book subtype.
- Observer: NotificationCenter broadcasts availability changes.
- Singleton: DatabaseConnection reuses one connection instance.

## Layout
- library/: book model, SQLite connection, observers and service
- dsa/: five data structures and ten algorithm exercises
- tests/: unit tests for the library, structures and algorithms
- main.py: command-line interface
