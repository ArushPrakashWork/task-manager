"""Tests for the task manager. Run them with:  pytest"""

import pytest

import tasks


def test_add_task_gives_new_ids_and_todo_status():
    """Adding tasks creates them as 'todo' with increasing ids."""
    lst = []
    first = tasks.add_task(lst, "make tea")
    second = tasks.add_task(lst, "make lunch", due="2026-12-15")
    assert first["id"] == 1
    assert second["id"] == 2
    assert first["status"] == "todo"
    assert second["due"] == "2026-12-15"


def test_mark_done_and_delete():
    """A task can be marked done, and deleted; bad ids are handled."""
    lst = []
    tasks.add_task(lst, "make tea")
    tasks.add_task(lst, "make dinner")
    assert tasks.mark_done(lst, 1)["status"] == "done"
    assert tasks.mark_done(lst, 99) is None
    assert tasks.delete_task(lst, 2) is True
    assert tasks.delete_task(lst, 2) is False
    assert len(lst) == 1


def test_filter_by_status():
    """Filtering by status returns only matching tasks."""
    lst = []
    tasks.add_task(lst, "a")
    tasks.add_task(lst, "b")
    tasks.mark_done(lst, 1)
    assert [t["title"] for t in tasks.filter_tasks(lst, "done")] == ["a"]
    assert [t["title"] for t in tasks.filter_tasks(lst, "todo")] == ["b"]
    assert len(tasks.filter_tasks(lst, "all")) == 2


def test_filter_by_due_date():
    """Filtering by due date keeps tasks due on or before the date."""
    lst = []
    tasks.add_task(lst, "early", due="2026-12-10")
    tasks.add_task(lst, "late", due="2026-12-30")
    tasks.add_task(lst, "no date")
    result = tasks.filter_tasks(lst, due="2026-12-15")
    assert [t["title"] for t in result] == ["early"]


def test_tasks_are_saved_between_runs(tmp_path):
    """Tasks written to the file can be loaded back."""
    path = tmp_path / "tasks.json"
    lst = []
    tasks.add_task(lst, "make breakfast")
    tasks.save_tasks(lst, path)
    assert tasks.load_tasks(path)[0]["title"] == "make breakfast"


def test_command_line_add_list_done(tmp_path, monkeypatch, capsys):
    """The real commands work end to end, using a temporary file."""
    monkeypatch.setenv("TASK_FILE", str(tmp_path / "tasks.json"))
    assert tasks.main(["add", "make tea"]) == 0
    assert tasks.main(["done", "1"]) == 0
    capsys.readouterr()  # clear earlier output
    tasks.main(["list", "--status", "done"])
    assert "make tea" in capsys.readouterr().out


def test_invalid_date_is_rejected(tmp_path, monkeypatch):
    """A badly formatted date makes argparse exit with an error."""
    monkeypatch.setenv("TASK_FILE", str(tmp_path / "tasks.json"))
    with pytest.raises(SystemExit):
        tasks.main(["add", "x", "--due", "tomorrow"])
