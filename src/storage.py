import json
from pathlib import Path

from src.task import Task


class TaskStorage:
    def __init__(self, file_path="data/tasks.json"):
        self.file_path = Path(file_path)

    def load(self):
        if not self.file_path.exists():
            return []
        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
            return [Task.from_dict(item) for item in data]
        except (json.JSONDecodeError, KeyError, TypeError) as exc:
            raise ValueError(f"Could not read task data: {exc}") from exc

    def save(self, tasks):
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = self.file_path.with_suffix(".tmp")
        with temporary_path.open("w", encoding="utf-8") as file:
            json.dump([task.to_dict() for task in tasks], file, indent=4)
        temporary_path.replace(self.file_path)
