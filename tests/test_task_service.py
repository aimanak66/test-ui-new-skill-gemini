from datetime import date

import pytest

from services.task_service import (
    add_task,
    compute_metrics,
    filter_tasks,
    get_demo_tasks,
    update_task_status,
    validate_task_input,
)


def test_validate_task_input_valid() -> None:
    assert validate_task_input("Ship v1", "Core Platform", 3.5) == []


def test_validate_task_input_errors() -> None:
    errors = validate_task_input("   ", "", 0)
    assert len(errors) == 3


def test_add_task_prepends_new_item() -> None:
    tasks = get_demo_tasks()
    updated = add_task(tasks, "New Item", "Analytics", "High", 2.0, date(2026, 12, 20))
    assert len(updated) == len(tasks) + 1
    assert updated[0].title == "New Item"
    assert updated[0].status == "To Do"


def test_update_task_status() -> None:
    tasks = get_demo_tasks()
    target_id = tasks[0].id
    updated = update_task_status(tasks, target_id, "Done")
    assert updated[0].status == "Done"


def test_update_task_status_invalid_raises() -> None:
    with pytest.raises(ValueError):
        update_task_status(get_demo_tasks(), "TSK-101", "Archived")


def test_filter_tasks_by_status_and_query() -> None:
    tasks = get_demo_tasks()
    filtered = filter_tasks(tasks, status="Done", search_query="Design")
    assert len(filtered) == 1
    assert filtered[0].project == "Design System"


def test_compute_metrics_empty() -> None:
    metrics = compute_metrics([])
    assert metrics["total"] == 0
    assert metrics["completion_rate"] == 0.0
