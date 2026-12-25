"""Business logic. No input() or print() here, so it is easy to test."""
from dataclasses import replace

from .models import Task

MAX_TITLE = 100


class TaskNotFoundError(Exception):
    pass


class TodoManager:
    def __init__(self, storage) -> None:
        self.storage = storage
        self._tasks = storage.load()

    def list_tasks(self, completed=None) -> list:
        """All tasks, or only done (True) / pending (False) ones."""
        return [t for t in self._tasks if completed is None or t.completed == completed]

    def add(self, title: str) -> Task:
        title = title.strip()
        if not title:
            raise ValueError("Title cannot be empty.")
        if len(title) > MAX_TITLE:
            raise ValueError(f"Title must be at most {MAX_TITLE} characters.")
        if not title.isprintable():
            raise ValueError("Title contains unsupported characters.")
        new_id = max((t.id for t in self._tasks), default=0) + 1
        task = Task(new_id, title)
        self._commit(self._tasks + [task])
        return task

    def complete(self, task_id: int) -> Task:
        task = self.get(task_id)
        if task.completed:
            raise ValueError("Task is already completed.")
        done = replace(task, completed=True)
        self._commit([done if t.id == task_id else t for t in self._tasks])
        return done

    def remove(self, task_id: int) -> Task:
        task = self.get(task_id)
        self._commit([t for t in self._tasks if t.id != task_id])
        return task

    def get(self, task_id: int) -> Task:
        for task in self._tasks:
            if task.id == task_id:
                return task
        raise TaskNotFoundError(f"No task with ID {task_id}.")

    def _commit(self, tasks: list) -> None:
        # Save first: if it fails, the in-memory list stays unchanged.
        self.storage.save(tasks)
        self._tasks = tasks
