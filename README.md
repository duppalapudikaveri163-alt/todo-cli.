# To-Do List Manager (Python CLI)

Add, view, complete and remove tasks from the terminal. Tasks are saved between runs.

## Requirements and running
Python 3.8 or newer. No third-party packages, so nothing to install.

    python main.py                  # uses tasks.json in the current folder
    python main.py --file my.json   # uses another data file

On some systems the command is `python3`.

## Structure
| File | Responsibility |
|---|---|
| main.py | Reads arguments and connects the parts |
| todo_app/models.py | `Task` data class and record validation |
| todo_app/storage.py | `JsonStorage`: loading and saving |
| todo_app/manager.py | `TodoManager`: task rules |
| todo_app/cli.py | `TodoCLI`: menu, input, output |
| tests/test_todo.py | Automated tests |

## Flow
    Start -> load tasks.json (if damaged: back it up, start empty)
      loop:
        show menu -> read choice
          0 / Ctrl+C / Ctrl+D -> exit
          invalid -> message, repeat
          add / view / complete / remove
              -> validate input -> update -> save
              -> on error: show message, repeat

## Design decisions
- **Separate layers:** the interface or storage can change without rewriting the task rules.
- **JSON storage:** readable and part of the standard library.
- **Safe saving:** data goes to a temporary file that then replaces the original.
- **Save before updating memory:** a failed save does not show a change that was never stored.
- **IDs:** one more than the current highest ID, so deleting other tasks never renumbers them. The highest ID can be reused after it is removed.
- **Limitation:** designed for one user running one copy at a time.

## Testing
Automated, from the project folder:

    python -m unittest -v

Manual (start with `python main.py --file test.json`):

| # | Action | Expected result |
|---|---|---|
| 1 | Option 1, enter `Buy milk` | "Added task 1." |
| 2 | Option 1, press Enter | Empty title error |
| 3 | Option 2 | `1. [ ] Buy milk` |
| 4 | Option 5, ID `1` | Task completed |
| 5 | Option 5, ID `1` again | Already completed error |
| 6 | Option 5, ID `abc` | Whole number error |
| 7 | Option 6, ID `99` | No such task error |
| 8 | Option 9 | Invalid option message |
| 9 | Exit, restart, option 4 | Completed task still listed |
| 10 | Option 6, ID `1`, then `y` | Task removed |
