from uuid import uuid4

from src.task import Task


class TaskManager:
    def __init__(self, storage):
        self.storage = storage
        self.tasks = self.storage.load()

    def add_task(self, title, description="", priority="Medium", due_date=None):
        task = Task(title, description, priority, due_date, task_id=str(uuid4())[:8])
        self.tasks.append(task)
        self.storage.save(self.tasks)
        return task

    def list_tasks(self, show_completed=True):
        if show_completed:
            return list(self.tasks)
        return [task for task in self.tasks if not task.completed]

    def get_task(self, task_id):
        for task in self.tasks:
            if task.id == task_id:
                return task
        raise ValueError(f"No task found with ID {task_id}.")

    def update_task(self, task_id, title=None, description=None, priority=None, due_date=None):
        task = self.get_task(task_id)
        updated = Task(
            title=title if title is not None else task.title,
            description=description if description is not None else task.description,
            priority=priority if priority is not None else task.priority,
            due_date=due_date if due_date is not None else task.due_date,
            task_id=task.id,
            completed=task.completed,
        )
        self.tasks[self.tasks.index(task)] = updated
        self.storage.save(self.tasks)
        return updated

    def complete_task(self, task_id):
        task = self.get_task(task_id)
        task.mark_completed()
        self.storage.save(self.tasks)
        return task

    def delete_task(self, task_id):
        task = self.get_task(task_id)
        self.tasks.remove(task)
        self.storage.save(self.tasks)
        return task
