"""Menu-driven user interface: all input and output lives here."""
from .manager import TaskNotFoundError, TodoManager
from .storage import StorageError

MENU = """
=== To-Do List ===
1. Add task
2. View all
3. View pending
4. View completed
5. Mark task completed
6. Remove task
0. Exit"""


class TodoCLI:
    def __init__(self, manager: TodoManager) -> None:
        self.manager = manager
        # A dictionary replaces a long if/elif chain; new commands are one line.
        self.actions = {
            "1": self.add,
            "2": lambda: self.show(None),
            "3": lambda: self.show(False),
            "4": lambda: self.show(True),
            "5": self.complete,
            "6": self.remove,
        }

    def run(self) -> None:
        if self.manager.storage.warning:
            print(self.manager.storage.warning)
        try:
            while True:
                print(MENU)
                choice = input("Choose an option: ").strip()
                if choice == "0":
                    break
                action = self.actions.get(choice)
                if action is None:
                    print("Invalid option. Enter a number from 0 to 6.")
                    continue
                try:
                    action()
                except (ValueError, TaskNotFoundError, StorageError) as error:
                    print(f"Error: {error}")
        except (KeyboardInterrupt, EOFError):
            print()  # Ctrl+C / Ctrl+D exit cleanly, without a traceback
        print("Goodbye!")

    def add(self) -> None:
        task = self.manager.add(input("Task title: "))
        print(f"Added task {task.id}.")

    def show(self, completed) -> None:
        tasks = self.manager.list_tasks(completed)
        if not tasks:
            print("No tasks to show.")
        for task in tasks:
            mark = "x" if task.completed else " "
            print(f"{task.id:>3}. [{mark}] {task.title}")

    def ask_id(self) -> int:
        text = input("Task ID: ").strip()
        try:
            return int(text)
        except ValueError:
            raise ValueError("Task ID must be a whole number.") from None

    def complete(self) -> None:
        task = self.manager.complete(self.ask_id())
        print(f"Completed: {task.title}")

    def remove(self) -> None:
        task = self.manager.get(self.ask_id())
        # Deleting cannot be undone, so ask first.
        if input(f"Remove '{task.title}'? (y/n): ").strip().lower() == "y":
            self.manager.remove(task.id)
            print("Task removed.")
        else:
            print("Cancelled.")
