"""Task Manager - a small command-line tool for keeping a to-do list.

Run `task` with no arguments to see all the options.
Tasks are saved in a JSON file so they are still there next time you run it.
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

# The date format the user types, e.g. 2026-12-15
DATE_FORMAT = "%Y-%m-%d"


# --------------------------------------------------------------------------
# Saving and loading
# --------------------------------------------------------------------------

def get_data_file():
    """Return the path of the file where tasks are saved.

    By default this is ~/.tasks.json (in the user's home folder).
    Setting the TASK_FILE environment variable changes it (the tests use this
    so they never touch your real tasks).
    """
    return Path(os.environ.get("TASK_FILE", Path.home() / ".tasks.json"))


def load_tasks(path):
    """Read the task list from the file. Return an empty list if no file yet."""
    path = Path(path)
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_tasks(tasks, path):
    """Write the task list to the file."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2)


# --------------------------------------------------------------------------
# The actual task logic (each function does one small job)
# --------------------------------------------------------------------------

def add_task(tasks, title, due=None):
    """Add a new task to the list and return it.

    Each task is a dictionary with an id, a title, a status and a due date.
    The id is always one higher than the biggest existing id, so ids are never
    re-used even after a task is deleted.
    """
    new_id = max((t["id"] for t in tasks), default=0) + 1
    task = {"id": new_id, "title": title, "status": "todo", "due": due}
    tasks.append(task)
    return task


def find_task(tasks, task_id):
    """Return the task with this id, or None if there isn't one."""
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None


def mark_done(tasks, task_id):
    """Mark a task as done. Return the task, or None if the id doesn't exist."""
    task = find_task(tasks, task_id)
    if task:
        task["status"] = "done"
    return task


def delete_task(tasks, task_id):
    """Remove a task from the list. Return True if it was removed."""
    task = find_task(tasks, task_id)
    if task:
        tasks.remove(task)
        return True
    return False


def filter_tasks(tasks, status="all", due=None):
    """Return only the tasks that match the filters.

    status: "all", "todo" (not finished) or "done" (finished)
    due:    a date string like "2026-12-15". Keeps tasks due on or before that
            date. Tasks with no due date are left out when this is used.
    """
    result = tasks
    if status != "all":
        result = [t for t in result if t["status"] == status]
    if due:
        result = [t for t in result if t["due"] and t["due"] <= due]
    return result


# --------------------------------------------------------------------------
# Showing things on screen
# --------------------------------------------------------------------------

def print_tasks(tasks):
    """Print tasks as a simple, easy-to-read list."""
    if not tasks:
        print("No tasks to show.")
        return
    for t in tasks:
        box = "[x]" if t["status"] == "done" else "[ ]"
        due = f"  (due {t['due']})" if t["due"] else ""
        print(f"{t['id']:>3}. {box} {t['title']}{due}")


def print_welcome():
    """Shown when the user runs `task` with no command: a quick guide."""
    print(
        """
Task Manager - keep track of what you need to do

What would you like to do?

  task add "make tea"            Add a new task
  task add "pay bill" --due 2026-12-15
                                 Add a task with a due date
  task list                      Show ALL tasks
  task list --status todo        Show only tasks NOT finished yet
  task list --status done        Show only COMPLETED tasks
  task list --due 2026-12-15     Show tasks due on or before that date
  task done 3                    Mark task number 3 as completed
  task delete 3                  Delete task number 3
  task --help                    Show the full help

Tip: run `task list` first to see each task's number.
"""
    )


# --------------------------------------------------------------------------
# Command-line setup (argparse)
# --------------------------------------------------------------------------

def valid_date(text):
    """Check the user typed a real date like 2026-12-15, else raise an error."""
    try:
        datetime.strptime(text, DATE_FORMAT)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"'{text}' is not a valid date. Use YYYY-MM-DD, e.g. 2026-12-15"
        )
    return text


def build_parser():
    """Create the parser that understands the commands and their options."""
    parser = argparse.ArgumentParser(
        prog="task",
        description="A simple task manager. Run 'task' with no command to see examples.",
    )
    # Each subcommand (add, list, done, delete) is created below.
    sub = parser.add_subparsers(dest="command", metavar="command")

    # task add "title" [--due DATE]
    p_add = sub.add_parser("add", help="add a new task",
                           description="Add a new task. Example: task add \"make tea\"")
    p_add.add_argument("title", help="what you need to do (put it in quotes)")
    p_add.add_argument("--due", type=valid_date, metavar="DATE",
                       help="optional due date, format YYYY-MM-DD")

    # task list [--status all|todo|done] [--due DATE]
    p_list = sub.add_parser("list", help="show tasks",
                            description="Show tasks. With no options, shows all of them.")
    p_list.add_argument("--status", choices=["all", "todo", "done"], default="all",
                        help="all = everything (default), todo = not finished, done = completed")
    p_list.add_argument("--due", type=valid_date, metavar="DATE",
                        help="only tasks due on or before this date (YYYY-MM-DD)")

    # task done ID
    p_done = sub.add_parser("done", help="mark a task as completed",
                            description="Mark a task as completed. Example: task done 3")
    p_done.add_argument("id", type=int, help="the task number (see 'task list')")

    # task delete ID
    p_del = sub.add_parser("delete", help="delete a task",
                           description="Delete a task for good. Example: task delete 3")
    p_del.add_argument("id", type=int, help="the task number (see 'task list')")

    return parser


def main(argv=None):
    """Entry point: read the command, do the job, save, and finish."""
    parser = build_parser()
    args = parser.parse_args(argv)

    # No command typed: show the friendly guide instead of an error.
    if args.command is None:
        print_welcome()
        return 0

    path = get_data_file()
    tasks = load_tasks(path)

    if args.command == "add":
        task = add_task(tasks, args.title, args.due)
        save_tasks(tasks, path)
        print(f"Added task {task['id']}: {task['title']}")

    elif args.command == "list":
        print_tasks(filter_tasks(tasks, args.status, args.due))

    elif args.command == "done":
        task = mark_done(tasks, args.id)
        if task is None:
            print(f"No task with number {args.id}. Run 'task list' to see the numbers.")
            return 1
        save_tasks(tasks, path)
        print(f"Marked task {task['id']} as done: {task['title']}")

    elif args.command == "delete":
        if not delete_task(tasks, args.id):
            print(f"No task with number {args.id}. Run 'task list' to see the numbers.")
            return 1
        save_tasks(tasks, path)
        print(f"Deleted task {args.id}.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
