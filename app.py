from __future__ import annotations

from datetime import date
from pathlib import Path

import streamlit as st

from components.ui import (
    load_css,
    render_kpi_card,
    render_page_header,
    render_project_hours_chart,
    render_status_breakdown_chart,
)
from services.task_service import (
    VALID_PRIORITIES,
    VALID_STATUSES,
    add_task,
    compute_metrics,
    filter_tasks,
    get_demo_tasks,
    hours_by_project,
    tasks_to_dataframe,
    update_task_status,
    validate_task_input,
)

st.set_page_config(
    page_title="FocusDesk — Workspace",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS_PATH = Path(__file__).parent / "assets" / "styles.css"
load_css(CSS_PATH)


def init_state() -> None:
    """Initialize session state safely on first load."""
    if "tasks" not in st.session_state:
        st.session_state["tasks"] = get_demo_tasks()


def render_sidebar() -> str:
    """Render primary navigation and workspace controls."""
    with st.sidebar:
        st.markdown(
            """
            <div class="fd-brand">
                <p class="fd-brand-name">FocusDesk</p>
                <p class="fd-brand-tag">Desktop Task &amp; Effort Workspace</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        page = st.radio(
            "Navigation",
            options=["Overview", "Tasks", "Analytics"],
            label_visibility="collapsed",
        )

        st.divider()
        st.caption("Running on synthetic demo data stored in session memory.")
        if st.button("Reset Demo Data", use_container_width=True):
            st.session_state["tasks"] = get_demo_tasks()
            st.toast("Demo data restored.")
            st.rerun()

    return page


def render_overview() -> None:
    """Render the high-level desktop overview page."""
    tasks = st.session_state["tasks"]
    metrics = compute_metrics(tasks)

    render_page_header(
        "Workspace Overview",
        "Track active work, effort allocation, and completion progress across projects.",
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_kpi_card("Open Tasks", str(metrics["open"]), f"{metrics['in_progress']} currently in progress")
    with col2:
        render_kpi_card("Completed", str(metrics["completed"]), f"{metrics['completion_rate']}% completion rate")
    with col3:
        render_kpi_card("Total Effort", f"{metrics['total_hours']}h", f"Across {metrics['total']} total tasks")
    with col4:
        high_open = sum(1 for t in tasks if t.priority == "High" and t.status != "Done")
        render_kpi_card("High Priority Open", str(high_open), "Requires immediate attention")

    st.write("")
    left_col, right_col = st.columns([1.2, 1], gap="large")

    with left_col:
        with st.container(border=True):
            render_project_hours_chart(hours_by_project(tasks))

    with right_col:
        with st.container(border=True):
            render_status_breakdown_chart(tasks)

    st.write("")
    st.markdown('<p class="fd-section-title">Active Queue</p>', unsafe_allow_html=True)
    active_tasks = [t for t in tasks if t.status != "Done"]
    if not active_tasks:
        st.success("All tasks are completed. Head to the Tasks tab to add new items.")
    else:
        st.dataframe(
            tasks_to_dataframe(active_tasks),
            use_container_width=True,
            hide_index=True,
        )


def render_tasks() -> None:
    """Render task management, filtering, creation, and status updates."""
    tasks = st.session_state["tasks"]

    render_page_header(
        "Tasks",
        "Filter work items, update statuses, or add a new task to the workspace.",
    )

    main_col, form_col = st.columns([1.65, 1], gap="large")

    with main_col:
        f1, f2, f3 = st.columns([1.5, 1, 1])
        with f1:
            search_query = st.text_input("Search", placeholder="Filter by title or project...")
        with f2:
            status_filter = st.selectbox("Status", ["All", *VALID_STATUSES])
        with f3:
            priority_filter = st.selectbox("Priority", ["All", *VALID_PRIORITIES])

        filtered = filter_tasks(tasks, status=status_filter, priority=priority_filter, search_query=search_query)

        if not filtered:
            st.info("No tasks match your current filters. Try clearing the search or filter criteria.")
        else:
            st.dataframe(tasks_to_dataframe(filtered), use_container_width=True, hide_index=True)

            st.write("")
            with st.container(border=True):
                st.markdown('<p class="fd-section-title">Quick Status Update</p>', unsafe_allow_html=True)
                u1, u2, u3 = st.columns([2, 1.2, 0.8])
                task_options = {f"{t.id} — {t.title}": t.id for t in filtered}
                with u1:
                    selected_label = st.selectbox("Select Task", list(task_options.keys()))
                with u2:
                    new_status = st.selectbox("New Status", list(VALID_STATUSES))
                with u3:
                    st.write("")
                    st.write("")
                    if st.button("Update", type="primary", use_container_width=True):
                        target_id = task_options[selected_label]
                        st.session_state["tasks"] = update_task_status(tasks, target_id, new_status)
                        st.toast(f"Updated {target_id} to {new_status}.")
                        st.rerun()

    with form_col:
        with st.container(border=True):
            st.markdown('<p class="fd-section-title">Add New Task</p>', unsafe_allow_html=True)
            with st.form("add_task_form", clear_on_submit=True):
                title = st.text_input("Task Title", placeholder="e.g., Review deployment checklist")
                project = st.text_input("Project", value="Design System")
                priority = st.selectbox("Priority", list(VALID_PRIORITIES), index=1)
                hours = st.number_input("Estimated Hours", min_value=0.5, max_value=100.0, value=2.0, step=0.5)
                due = st.date_input("Due Date", value=date.today())

                submitted = st.form_submit_button("Create Task", type="primary", use_container_width=True)
                if submitted:
                    errors = validate_task_input(title, project, hours)
                    if errors:
                        for err in errors:
                            st.error(err)
                    else:
                        st.session_state["tasks"] = add_task(
                            st.session_state["tasks"],
                            title=title,
                            project=project,
                            priority=priority,
                            hours=hours,
                            due_date=due,
                        )
                        st.toast("Task added.")
                        st.rerun()


def render_analytics() -> None:
    """Render project and priority effort breakdowns."""
    tasks = st.session_state["tasks"]

    render_page_header(
        "Analytics",
        "Inspect effort allocation across projects and monitor delivery balance.",
    )

    if not tasks:
        st.info("No data available. Add tasks or reset demo data from the sidebar.")
        return

    c1, c2 = st.columns(2, gap="large")
    with c1:
        with st.container(border=True):
            render_project_hours_chart(hours_by_project(tasks))
    with c2:
        with st.container(border=True):
            render_status_breakdown_chart(tasks)

    st.write("")
    st.markdown('<p class="fd-section-title">Project Summary Table</p>', unsafe_allow_html=True)
    df = tasks_to_dataframe(tasks)
    summary = (
        df.groupby("Project", as_index=False)
        .agg(
            Tasks=("ID", "count"),
            Completed=("Status", lambda s: (s == "Done").sum()),
            Total_Hours=("Hours", "sum"),
        )
        .rename(columns={"Total_Hours": "Total Hours"})
    )
    st.dataframe(summary, use_container_width=True, hide_index=True)


def main() -> None:
    init_state()
    selected_page = render_sidebar()

    if selected_page == "Overview":
        render_overview()
    elif selected_page == "Tasks":
        render_tasks()
    elif selected_page == "Analytics":
        render_analytics()


if __name__ == "__main__":
    main()
