import tempfile
import unittest
from pathlib import Path

from todo_app.manager import TaskNotFoundError, TodoManager
from todo_app.storage import JsonStorage


class TodoTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "tasks.json"
        self.manager = TodoManager(JsonStorage(self.path))

    def test_add_complete_and_reload(self):
        task = self.manager.add("  Study  ")
        self.manager.complete(task.id)
        saved = TodoManager(JsonStorage(self.path)).list_tasks(True)
        self.assertEqual([t.title for t in saved], ["Study"])

    def test_remove(self):
        self.manager.remove(self.manager.add("A").id)
        self.assertEqual(self.manager.list_tasks(), [])

    def test_invalid_input(self):
        for title in ("", "   ", "a" * 101):
            with self.assertRaises(ValueError):
                self.manager.add(title)
        with self.assertRaises(TaskNotFoundError):
            self.manager.complete(99)

    def test_damaged_file_is_backed_up(self):
        self.path.write_text("not json", encoding="utf-8")
        self.assertEqual(TodoManager(JsonStorage(self.path)).list_tasks(), [])
        self.assertTrue(self.path.with_name("tasks.json.bak").exists())


if __name__ == "__main__":
    unittest.main()
