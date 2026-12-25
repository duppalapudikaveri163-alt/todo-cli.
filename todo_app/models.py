"""Data model for a task."""
from dataclasses import asdict, dataclass


# A dataclass keeps the model small and avoids hand-written boilerplate.
@dataclass
class Task:
    id: int
    title: str
    completed: bool = False

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Build a Task from saved data, rejecting anything malformed."""
        task = cls(data["id"], data["title"], data["completed"])
        # type() rather than isinstance(): True must not pass as an integer ID.
        if (type(task.id) is not int or task.id < 1
                or not isinstance(task.title, str)
                or not isinstance(task.completed, bool)):
            raise ValueError("invalid task record")
        return task
