from src.storage import TaskStorage
from src.task_manager import TaskManager


def show_tasks(manager):
    tasks = manager.list_tasks()
    if not tasks:
        print("\nNo tasks yet. Add one to get started.")
        return

    print("\nYour tasks")
    print("-" * 72)
    for task in tasks:
        status = "Done" if task.completed else "Pending"
        due = task.due_date or "No due date"
        print(f"{task.id} | {task.title} | {task.priority} | {status} | {due}")
        if task.description:
            print(f"    {task.description}")


def main():
    manager = TaskManager(TaskStorage())
    actions = {
        "1": "Add task",
        "2": "View tasks",
        "3": "Update task",
        "4": "Complete task",
        "5": "Delete task",
        "6": "Exit",
    }

    while True:
        print("\n=== TaskPilot ===")
        for key, label in actions.items():
            print(f"{key}. {label}")
        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                title = input("Title: ")
                description = input("Description (optional): ")
                priority = input("Priority (Low/Medium/High) [Medium]: ").strip().title() or "Medium"
                due_date = input("Due date (YYYY-MM-DD, optional): ").strip() or None
                task = manager.add_task(title, description, priority, due_date)
                print(f"Added task with ID {task.id}.")
            elif choice == "2":
                show_tasks(manager)
            elif choice == "3":
                task_id = input("Task ID to update: ").strip()
                current = manager.get_task(task_id)
                print("Press Enter to keep the current value.")
                title = input(f"Title [{current.title}]: ").strip() or current.title
                description = input(f"Description [{current.description}]: ").strip() or current.description
                priority = input(f"Priority [{current.priority}]: ").strip().title() or current.priority
                due_date = input(f"Due date [{current.due_date or 'none'}]: ").strip()
                due_date = due_date if due_date else current.due_date
                manager.update_task(task_id, title, description, priority, due_date)
                print("Task updated.")
            elif choice == "4":
                task = manager.complete_task(input("Task ID to complete: ").strip())
                print(f"Marked '{task.title}' as completed.")
            elif choice == "5":
                task = manager.delete_task(input("Task ID to delete: ").strip())
                print(f"Deleted '{task.title}'.")
            elif choice == "6":
                print("Thanks for using TaskPilot.")
                break
            else:
                print("Please choose a number from 1 to 6.")
        except ValueError as error:
            print(f"Could not complete that action: {error}")


if __name__ == "__main__":
    main()
