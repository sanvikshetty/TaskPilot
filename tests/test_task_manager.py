import tempfile
import unittest
from pathlib import Path

from src.storage import TaskStorage
from src.task import Task
from src.task_manager import TaskManager


class TaskManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        storage = TaskStorage(Path(self.temp_dir.name) / "tasks.json")
        self.manager = TaskManager(storage)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_and_find_task(self):
        task = self.manager.add_task("Prepare interview", priority="High")
        self.assertEqual(self.manager.get_task(task.id).title, "Prepare interview")

    def test_complete_task(self):
        task = self.manager.add_task("Read documentation")
        self.manager.complete_task(task.id)
        self.assertTrue(self.manager.get_task(task.id).completed)

    def test_delete_task(self):
        task = self.manager.add_task("Temporary task")
        self.manager.delete_task(task.id)
        self.assertEqual(self.manager.list_tasks(), [])

    def test_tasks_are_loaded_from_json(self):
        self.manager.add_task("Saved task")
        reloaded = TaskManager(self.manager.storage)
        self.assertEqual(reloaded.list_tasks()[0].title, "Saved task")

    def test_rejects_invalid_priority(self):
        with self.assertRaises(ValueError):
            Task("Invalid task", priority="Urgent")

    def test_rejects_invalid_due_date(self):
        with self.assertRaises(ValueError):
            Task("Invalid date", due_date="tomorrow")


if __name__ == "__main__":
    unittest.main()
