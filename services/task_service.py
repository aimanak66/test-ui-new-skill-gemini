from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
from typing import Dict, List
from uuid import uuid4

import pandas as pd

VALID_STATUSES = ("To Do", "In Progress", "Done")
VALID_PRIORITIES = ("High", "Medium", "Low")


@dataclass(frozen=True)
class Task:
    """Represents a single work item in FocusDesk."""

    id: str
    title: str
    project: str
    priority: str
    status: str
    hours: float
    due_date: str


def get_demo_tasks() -> List[Task]:
    """Return synthetic demo tasks for initial workspace rendering."""
    return [
        Task("TSK-101", "Finalize Q4 dashboard wireframes", "Design System", "High", "In Progress", 4.5, "2026-12-15"),
        Task("TSK-102", "Audit API error handling", "Core Platform", "High", "To Do", 3.0, "2026-12-16"),
        Task("TSK-103", "Write onboarding microcopy", "Design System", "Medium", "Done", 2.0, "2026-12-11"),
        Task("TSK-104", "Optimize CSV export memory usage", "Core Platform", "Medium", "In Progress", 5.0, "2026-12-18"),
        Task("TSK-105", "Prepare weekly stakeholder metrics", "Analytics", "Low", "Done", 1.5, "2026-12-10"),
        Task("TSK-106", "Add keyboard focus styles to forms", "Design System", "Medium", "To Do", 2.5, "2026-12-19"),
        Task("TSK-107", "Review retention funnel query", "Analytics", "High", "Done", 3.5, "2026-12-12"),
    ]


def validate_task_input(title: str, project: str, hours: float) -> List[str]:
    """Validate user-provided task fields and return a list of error messages."""
    errors: List[str] = []
    if not title or not title.strip():
        errors.append("Task title is required.")
    elif len(title.strip()) > 120:
        errors.append("Task title must be 120 characters or fewer.")

    if not project or not project.strip():
        errors.append("Project name is required.")

    if hours <= 0 or hours > 100:
        errors.append("Estimated hours must be between 0.5 and 100.")

    return errors


def add_task(
    tasks: List[Task],
    title: str,
    project: str,
    priority: str,
    hours: float,
    due_date: date | str,
) -> List[Task]:
    """Return a new task list with the validated task appended."""
    if priority not in VALID_PRIORITIES:
        raise ValueError(f"Unsupported priority: {priority}")

    formatted_date = due_date.isoformat() if isinstance(due_date, date) else str(due_date)
    new_task = Task(
        id=f"TSK-{uuid4().hex[:5].upper()}",
        title=title.strip(),
        project=project.strip(),
        priority=priority,
        status="To Do",
        hours=round(float(hours), 1),
        due_date=formatted_date,
    )
    return [new_task, *tasks]


def update_task_status(tasks: List[Task], task_id: str, new_status: str) -> List[Task]:
    """Return a new task list with the target task's status updated."""
    if new_status not in VALID_STATUSES:
        raise ValueError(f"Unsupported status: {new_status}")

    updated: List[Task] = []
    for task in tasks:
        if task.id == task_id:
            updated.append(
                Task(
                    id=task.id,
                    title=task.title,
                    project=task.project,
                    priority=task.priority,
                    status=new_status,
                    hours=task.hours,
                    due_date=task.due_date,
                )
            )
        else:
            updated.append(task)
    return updated


def filter_tasks(
    tasks: List[Task],
    status: str = "All",
    priority: str = "All",
    search_query: str = "",
) -> List[Task]:
    """Filter tasks by status, priority, and case-insensitive search term."""
    query = search_query.strip().lower()
    result: List[Task] = []
    for task in tasks:
        if status != "All" and task.status != status:
            continue
        if priority != "All" and task.priority != priority:
            continue
        if query and query not in task.title.lower() and query not in task.project.lower():
            continue
        result.append(task)
    return result


def compute_metrics(tasks: List[Task]) -> Dict[str, float | int]:
    """Compute top-level KPI metrics for the workspace."""
    total = len(tasks)
    completed = sum(1 for t in tasks if t.status == "Done")
    in_progress = sum(1 for t in tasks if t.status == "In Progress")
    open_tasks = total - completed
    total_hours = round(sum(t.hours for t in tasks), 1)
    completion_rate = round((completed / total) * 100, 1) if total > 0 else 0.0

    return {
        "total": total,
        "open": open_tasks,
        "in_progress": in_progress,
        "completed": completed,
        "total_hours": total_hours,
        "completion_rate": completion_rate,
    }


def tasks_to_dataframe(tasks: List[Task]) -> pd.DataFrame:
    """Convert tasks to a display-ready DataFrame."""
    if not tasks:
        return pd.DataFrame(columns=["ID", "Title", "Project", "Priority", "Status", "Hours", "Due Date"])

    df = pd.DataFrame([asdict(t) for t in tasks])
    return df.rename(
        columns={
            "id": "ID",
            "title": "Title",
            "project": "Project",
            "priority": "Priority",
            "status": "Status",
            "hours": "Hours",
            "due_date": "Due Date",
        }
    )


def hours_by_project(tasks: List[Task]) -> pd.DataFrame:
    """Aggregate estimated focus hours per project."""
    if not tasks:
        return pd.DataFrame(columns=["Project", "Hours"])

    df = pd.DataFrame([{"Project": t.project, "Hours": t.hours} for t in tasks])
    return (
        df.groupby("Project", as_index=False)["Hours"]
        .sum()
        .sort_values("Hours", ascending=True)
    )
