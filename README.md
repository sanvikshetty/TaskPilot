# TaskPilot

TaskPilot is a small command-line task manager built with Python. It lets you keep a list of tasks, set priorities and due dates, and save your work between sessions.

## Features

- Add, view, update, complete and delete tasks
- Set Low, Medium or High priority
- Add an optional due date in YYYY-MM-DD format
- Store tasks locally in a JSON file
- Validate task titles, priorities and dates
- Run automated tests with Python's built-in unittest module

## Requirements

- Python 3.10 or newer
- No third-party packages are required

## Run the app

Clone the repository and open its folder in a terminal. Then run:

    python main.py

The first task you add creates data/tasks.json automatically. That file stays on your computer and stores your task list.

## Run the tests

From the project root, run:

    python -m unittest discover -s tests -v

## Project structure

    TaskPilot/
    ├── src/
    │   ├── task.py           # Task model and validation
    │   ├── task_manager.py   # Task operations
    │   └── storage.py        # JSON file storage
    ├── tests/
    │   └── test_task_manager.py
    ├── data/                 # Created when tasks are saved
    ├── main.py               # Command-line menu
    └── README.md

## How it works

Each task is represented by a Task object. TaskManager handles operations on the task list, while TaskStorage reads and writes the list as JSON. Keeping these responsibilities separate makes the code easier to test and maintain.
