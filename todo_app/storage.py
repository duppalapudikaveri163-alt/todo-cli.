"""JSON file persistence, kept separate from the task rules."""
import json
import os
from pathlib import Path

from .models import Task


class StorageError(Exception):
    """Raised when the data file cannot be read or written."""


class JsonStorage:
    # JSON is human-readable and built in, so there is nothing to install.
    def __init__(self, path: str) -> None:
        self.path = Path(path)
        self.warning = ""

    def load(self) -> list:
        if not self.path.exists():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, list):
                raise ValueError("expected a list")
            tasks = [Task.from_dict(item) for item in data]
            if len({t.id for t in tasks}) != len(tasks):
                raise ValueError("duplicate IDs")
            return tasks
        except (ValueError, KeyError, TypeError):
            # Keep the damaged file for recovery instead of overwriting it.
            self._back_up()
            return []
        except OSError as error:
            raise StorageError(f"cannot read {self.path}: {error}") from error

    def _back_up(self) -> None:
        backup = self.path.with_name(self.path.name + ".bak")
        number = 1
        while backup.exists():  # never overwrite an earlier backup
            backup = self.path.with_name(f"{self.path.name}.bak{number}")
            number += 1
        try:
            self.path.rename(backup)
        except OSError as error:
            raise StorageError(f"cannot back up damaged file: {error}") from error
        self.warning = f"Data file was damaged. Saved a copy as {backup}."

    def save(self, tasks: list) -> None:
        temp = self.path.with_name(self.path.name + ".tmp")
        try:
            temp.write_text(json.dumps([t.to_dict() for t in tasks], indent=2),
                            encoding="utf-8")
            # Write then swap, so a crash cannot leave a half-written file.
            os.replace(temp, self.path)
        except OSError as error:
            raise StorageError(f"cannot save tasks: {error}") from error
