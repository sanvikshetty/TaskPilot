from datetime import date


class Task:
    VALID_PRIORITIES = {"Low", "Medium", "High"}

    def __init__(self, title, description="", priority="Medium", due_date=None, task_id=None, completed=False):
        title = title.strip()
        if not title:
            raise ValueError("Task title cannot be empty.")
        if priority not in self.VALID_PRIORITIES:
            raise ValueError("Priority must be Low, Medium, or High.")
        if due_date:
            try:
                date.fromisoformat(due_date)
            except ValueError as exc:
                raise ValueError("Due date must use YYYY-MM-DD format.") from exc

        self.id = task_id
        self.title = title
        self.description = description.strip()
        self.priority = priority
        self.due_date = due_date or None
        self.completed = completed

    def mark_completed(self):
        self.completed = True

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "due_date": self.due_date,
            "completed": self.completed,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            title=data["title"],
            description=data.get("description", ""),
            priority=data.get("priority", "Medium"),
            due_date=data.get("due_date"),
            task_id=data.get("id"),
            completed=data.get("completed", False),
        )
