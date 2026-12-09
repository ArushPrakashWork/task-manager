# Task Manager

A simple command-line task manager. Add tasks, mark them done, delete them,
and filter the list by status or due date. Tasks are saved in a file, so they
are still there the next time you run it.

## Install

You need Python 3.8 or newer.

```bash
git clone https://github.com/ArushPrakashWork/task-manager.git
cd task-manager
pip install .
```

This creates a `task` command you can run from anywhere.

## Usage

Run `task` on its own to see a quick guide to every option.

```bash
task add "make breakfast"                 # add a task
task add "pay bill" --due 2026-12-15      # add a task with a due date
task list                                 # show all tasks
task list --status todo                   # show tasks not finished yet
task list --status done                   # show completed tasks
task list --due 2026-12-15                # show tasks due on or before this date
task done 1                               # mark task 1 as completed
task delete 2                             # delete task 2
task --help                               # full help
task add --help                           # help for one command
```

Example:

```
$ task add "go buy groceries" --due 2026-12-10
Added task 1: go buy groceries
$ task add "make tea"
Added task 2: make tea
$ task done 2
Marked task 2 as done: make tea
$ task list
  1. [ ] go buy groceries  (due 2026-12-10)
  2. [x] make tea
```

## Where tasks are saved

In `~/.tasks.json` (your home folder). Set the `TASK_FILE` environment
variable to use a different file.

## Run the tests

```bash
pip install pytest
pytest
```

## Design decisions

- **argparse subcommands** (`add`, `list`, `done`, `delete`) instead of a menu
  loop, so it behaves like a real command-line tool. Running `task` with no
  command prints a guide rather than an error.
- **JSON file for storage**: simple, readable, no database needed.
- **`--due` filter means "due on or before"**, which is the most useful
  question ("what do I need to do by Friday?"). Tasks with no due date are
  left out when filtering by date.
- Task numbers are never re-used after a delete, so a number always refers to
  the same task.
