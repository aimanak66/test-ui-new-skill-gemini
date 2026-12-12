from __future__ import annotations

import html
from pathlib import Path
from typing import List

import pandas as pd
import plotly.express as px
import streamlit as st

from services.task_service import VALID_STATUSES, Task


def load_css(css_path: Path) -> None:
    """Inject external stylesheet if it exists."""
    if css_path.exists():
        css = css_path.read_text(encoding="utf-8")
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def render_page_header(title: str, subtitle: str) -> None:
    """Render a consistent top page header."""
    safe_title = html.escape(title)
    safe_subtitle = html.escape(subtitle)
    st.markdown(
        f"""
        <div class="fd-header">
            <h1 class="fd-title">{safe_title}</h1>
            <p class="fd-subtitle">{safe_subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, helper: str) -> None:
    """Render a bordered KPI summary card."""
    safe_label = html.escape(label)
    safe_value = html.escape(value)
    safe_helper = html.escape(helper)
    st.markdown(
        f"""
        <div class="fd-kpi-card">
            <div class="fd-kpi-label">{safe_label}</div>
            <div class="fd-kpi-value">{safe_value}</div>
            <div class="fd-kpi-helper">{safe_helper}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_project_hours_chart(project_df: pd.DataFrame) -> None:
    """Render a clean horizontal bar chart of focus hours by project."""
    if project_df.empty:
        st.info("No project hours available yet. Add a task to populate this chart.")
        return

    fig = px.bar(
        project_df,
        x="Hours",
        y="Project",
        orientation="h",
        text="Hours",
        color_discrete_sequence=["#2563EB"],
    )
    fig.update_traces(
        texttemplate="%{text:.1f}h",
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Estimated Effort: %{x:.1f} hrs<extra></extra>",
    )
    fig.update_layout(
        title="Estimated Effort by Project (Hours)",
        xaxis_title="Hours",
        yaxis_title="",
        margin=dict(l=10, r=30, t=45, b=20),
        height=320,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#0F172A", size=13),
        xaxis=dict(gridcolor="#E2E8F0", zeroline=False),
        yaxis=dict(showgrid=False),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def render_status_breakdown_chart(tasks: List[Task]) -> None:
    """Render task count breakdown across workflow statuses."""
    if not tasks:
        st.info("No tasks available to analyze.")
        return

    counts = {status: 0 for status in VALID_STATUSES}
    for task in tasks:
        if task.status in counts:
            counts[task.status] += 1

    status_df = pd.DataFrame({"Status": list(counts.keys()), "Tasks": list(counts.values())})
    color_map = {
        "To Do": "#94A3B8",
        "In Progress": "#2563EB",
        "Done": "#10B981",
    }

    fig = px.bar(
        status_df,
        x="Status",
        y="Tasks",
        color="Status",
        color_discrete_map=color_map,
        text="Tasks",
    )
    fig.update_traces(
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>Count: %{y} tasks<extra></extra>",
    )
    fig.update_layout(
        title="Task Distribution by Status",
        xaxis_title="",
        yaxis_title="Number of Tasks",
        showlegend=False,
        margin=dict(l=10, r=20, t=45, b=20),
        height=320,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#0F172A", size=13),
        yaxis=dict(gridcolor="#E2E8F0", dtick=1, zeroline=False),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
