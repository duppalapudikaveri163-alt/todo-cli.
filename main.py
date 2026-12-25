"""Entry point: python main.py [--file PATH]"""
import argparse
import sys

from todo_app.cli import TodoCLI
from todo_app.manager import TodoManager
from todo_app.storage import JsonStorage, StorageError


def main() -> int:
    parser = argparse.ArgumentParser(description="Simple To-Do List Manager")
    parser.add_argument("--file", default="tasks.json", help="data file (default: tasks.json)")
    args = parser.parse_args()
    try:
        # Layers are wired here so each can be replaced or tested on its own.
        manager = TodoManager(JsonStorage(args.file))
    except StorageError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    TodoCLI(manager).run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
