"""Streamlit application for Study Planner Agent."""

from __future__ import annotations

from datetime import date
from typing import Dict

import pandas as pd
import streamlit as st

from planner import PlannerInput, generate_study_plan
from translations import get_translations
from utils import create_csv_export, create_pdf_export, create_txt_export, validate_inputs


LEVEL_KEYS = ["beginner", "intermediate", "advanced"]
LANGUAGE_OPTIONS = {"English": "en", "తెలుగు": "te"}


def main() -> None:
    """Run the Streamlit app."""
    st.set_page_config(page_title="Study Planner Agent", page_icon="📚", layout="wide")
    _inject_styles()
    _initialize_state()

    initial_t = get_translations(st.session_state.language)
    language_label = st.selectbox(
        initial_t["language"],
        options=list(LANGUAGE_OPTIONS.keys()),
        index=list(LANGUAGE_OPTIONS.values()).index(st.session_state.language),
        key="language_selector",
    )
    st.session_state.language = LANGUAGE_OPTIONS[language_label]
    t = get_translations(st.session_state.language)

    with st.sidebar:
        st.markdown(f"## {t['sidebar_title']}")
        st.caption(t["sidebar_caption"])
        page = st.radio(
            t["navigation"],
            [t["planner"], t["dashboard"], t["exports"], t["about"]],
            label_visibility="visible",
        )
        status_text = t["plan_created"] if st.session_state.plan else t["ready"]
        st.info(f"{t['sidebar_status']}: {status_text}")
        st.markdown("---")
        st.caption(t["footer_note"])

    st.title(t["app_title_emoji"])

    if page == t["planner"]:
        _render_planner(t)
    elif page == t["dashboard"]:
        _render_dashboard(t)
    elif page == t["exports"]:
        _render_exports(t)
    else:
        _render_about(t)


def _initialize_state() -> None:
    defaults = {
        "language": "en",
        "plan": None,
        "student_name": "",
        "subject": "",
        "hours_per_day": 2.0,
        "target_date": date.today(),
        "learning_goal": "",
        "current_level_key": "beginner",
        "reset_done": False,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def _reset_form() -> None:
    st.session_state.student_name = ""
    st.session_state.subject = ""
    st.session_state.hours_per_day = 2.0
    st.session_state.target_date = date.today()
    st.session_state.learning_goal = ""
    st.session_state.current_level_key = "beginner"
    st.session_state.plan = None
    st.session_state.reset_done = True


def _render_planner(t: Dict[str, str]) -> None:
    st.markdown(f"<p class='subtitle'>{t['main_subheading']}</p>", unsafe_allow_html=True)
    if st.session_state.reset_done:
        st.success(t["reset_success"])
        st.session_state.reset_done = False

    with st.container():
        st.markdown(f"<div class='section-title'>{t['main_heading']}</div>", unsafe_allow_html=True)
        col_left, col_right = st.columns(2)
        with col_left:
            st.markdown(f"<div class='card-title'>{t['input_details']}</div>", unsafe_allow_html=True)
            student_name = st.text_input(t["student_name"], placeholder=t["student_name_placeholder"], key="student_name")
            subject = st.text_input(t["subject"], placeholder=t["subject_placeholder"], key="subject")
            level_labels = [t[key] for key in LEVEL_KEYS]
            selected_label = st.selectbox(
                t["current_level"],
                level_labels,
                index=LEVEL_KEYS.index(st.session_state.current_level_key),
            )
            st.session_state.current_level_key = LEVEL_KEYS[level_labels.index(selected_label)]

        with col_right:
            st.markdown(f"<div class='card-title'>{t['planning_details']}</div>", unsafe_allow_html=True)
            hours_per_day = st.number_input(t["hours_per_day"], min_value=0.0, max_value=24.0, step=0.5, key="hours_per_day")
            target_date = st.date_input(t["target_date"], min_value=date.today(), key="target_date")
            learning_goal = st.text_area(t["learning_goal"], placeholder=t["learning_goal_placeholder"], height=128, key="learning_goal")

        action_col, reset_col = st.columns([1, 1])
        with action_col:
            generate_clicked = st.button(t["generate_plan"], type="primary", use_container_width=True)
        with reset_col:
            st.button(t["reset_form"], use_container_width=True, on_click=_reset_form)

    if generate_clicked:
        error = validate_inputs(student_name, subject, hours_per_day, target_date, learning_goal, t)
        if error:
            st.error(error)
            return
        planner_input = PlannerInput(
            student_name=student_name.strip(),
            subject=subject.strip(),
            current_level=st.session_state.current_level_key,
            hours_per_day=hours_per_day,
            target_date=target_date,
            learning_goal=learning_goal.strip(),
            language=st.session_state.language,
        )
        st.session_state.plan = generate_study_plan(planner_input)
        st.success(t["success_plan"])
        _render_dashboard(t)


def _render_dashboard(t: Dict[str, str]) -> None:
    plan = st.session_state.plan
    if not plan:
        st.warning(t["no_plan"])
        return

    summary = plan["summary"]
    st.markdown(f"<div class='section-title'>{t['study_summary']}</div>", unsafe_allow_html=True)
    metric_cols = st.columns(4)
    metric_cols[0].metric(t["name"], summary["student_name"])
    metric_cols[1].metric(t["subject"], summary["subject"])
    metric_cols[2].metric(t["duration"], f"{summary['duration_days']} {t['days']}")
    metric_cols[3].metric(t["total_hours"], summary["total_hours"])

    progress = min(1.0, len(plan["weekly_plan"]) / max(summary["duration_weeks"], 1))
    st.markdown(f"### {t['progress_tracker']}")
    st.progress(progress)

    tab_labels = [
        t["weekly_plan"],
        t["daily_tasks"],
        t["revision_plan"],
        t["recommended_resources"],
        t["suggested_projects"],
    ]
    tabs = st.tabs(tab_labels)
    with tabs[0]:
        _dataframe(plan["weekly_plan"], t)
        with st.expander(t["weekly_goals"], expanded=False):
            for goal in plan["weekly_goals"]:
                st.write(f"- {goal}")
    with tabs[1]:
        _dataframe(plan["daily_tasks"], t)
    with tabs[2]:
        _dataframe(plan["revision_plan"], t)
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown(f"#### {t['practice_sessions']}")
            _dataframe(plan["practice_sessions"], t)
        with col_b:
            st.markdown(f"#### {t['mock_tests']}")
            _dataframe(plan["mock_tests"], t)
    with tabs[3]:
        _dataframe(plan["resources"], t)
        with st.expander(t["interview_prep"], expanded=True):
            for task in plan["interview_tasks"]:
                st.write(f"- {task}")
    with tabs[4]:
        _dataframe(plan["projects"], t)
        with st.expander(t["monthly_roadmap"], expanded=False):
            _dataframe(plan["monthly_roadmap"], t)
        with st.expander(t["learning_milestones"], expanded=False):
            _dataframe(plan["milestones"], t)

    st.markdown(f"### {t['productivity_tips']}")
    tip_cols = st.columns(3)
    for index, tip in enumerate(plan["productivity_tips"]):
        with tip_cols[index % 3]:
            st.markdown(f"<div class='tip-card'>{tip}</div>", unsafe_allow_html=True)


def _render_exports(t: Dict[str, str]) -> None:
    plan = st.session_state.plan
    st.markdown(f"<div class='section-title'>{t['export_heading']}</div>", unsafe_allow_html=True)
    st.caption(t["export_caption"])
    if not plan:
        st.warning(t["no_plan"])
        return

    pdf_bytes = create_pdf_export(plan, t)
    csv_bytes = create_csv_export(plan)
    txt_bytes = create_txt_export(plan, t)
    file_prefix = f"study_plan_{plan['summary']['student_name'].replace(' ', '_').lower()}"

    col_pdf, col_csv, col_txt = st.columns(3)
    with col_pdf:
        st.download_button(t["download_pdf"], pdf_bytes, f"{file_prefix}.pdf", "application/pdf", use_container_width=True)
        st.caption(t["pdf_ready"])
    with col_csv:
        st.download_button(t["download_csv"], csv_bytes, f"{file_prefix}.csv", "text/csv", use_container_width=True)
        st.caption(t["csv_ready"])
    with col_txt:
        st.download_button(t["download_txt"], txt_bytes, f"{file_prefix}.txt", "text/plain", use_container_width=True)
        st.caption(t["txt_ready"])


def _render_about(t: Dict[str, str]) -> None:
    st.markdown(f"<div class='section-title'>{t['about_heading']}</div>", unsafe_allow_html=True)
    st.info(t["about_text"])
    st.markdown(
        f"""
        <div class="about-grid">
            <div class="about-card">{t['about_feature_roadmap']}</div>
            <div class="about-card">{t['about_feature_revision']}</div>
            <div class="about-card">{t['about_feature_exports']}</div>
            <div class="about-card">{t['about_feature_language']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _dataframe(rows: object, t: Dict[str, str]) -> None:
    dataframe = pd.DataFrame(rows)
    rename_map = {
        "student_name": t["student_name"],
        "subject": t["subject"],
        "duration_days": t["duration"],
        "total_hours": t["total_hours"],
        "hours_per_day": t["daily_hours"],
        "week": t["week"],
        "day": t["day"],
        "date": t["table_date"],
        "phase": t["table_phase"],
        "topic": t["topic"],
        "focus": t["focus"],
        "tasks": t["tasks"],
        "hours": t["hours"],
        "output": t["table_output"],
        "milestone": t["milestone"],
        "status": t["status"],
        "resource": t["table_resource"],
        "reason": t["table_reason"],
        "project": t["table_project"],
        "description": t["table_description"],
        "assessment": t["table_assessment"],
        "preparation": t["table_preparation"],
        "month": t["monthly_roadmap"],
    }
    dataframe = dataframe.rename(columns={key: value for key, value in rename_map.items() if key in dataframe.columns})
    st.dataframe(dataframe, use_container_width=True, hide_index=True)


def _inject_styles() -> None:
    st.markdown(
        """
        <style>
            .stApp {
                background: linear-gradient(180deg, rgba(248,250,252,0.98), rgba(239,246,255,0.86));
            }
            [data-testid="stSidebar"] {
                border-right: 1px solid rgba(148, 163, 184, 0.25);
            }
            .subtitle {
                color: #475569;
                font-size: 1.05rem;
                margin-top: -0.5rem;
            }
            .section-title {
                color: #0f172a;
                font-size: 1.35rem;
                font-weight: 700;
                margin: 1rem 0 0.75rem;
            }
            .card-title {
                color: #1e293b;
                font-size: 1rem;
                font-weight: 700;
                padding: 0.75rem 0;
            }
            .tip-card, .about-card {
                border: 1px solid rgba(148, 163, 184, 0.28);
                border-radius: 8px;
                padding: 1rem;
                min-height: 88px;
                background: rgba(255, 255, 255, 0.78);
                box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
            }
            .about-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
                gap: 0.75rem;
                margin-top: 1rem;
            }
            @media (prefers-color-scheme: dark) {
                .stApp {
                    background: #0f172a;
                }
                .section-title, .card-title {
                    color: #e2e8f0;
                }
                .subtitle {
                    color: #cbd5e1;
                }
                .tip-card, .about-card {
                    background: rgba(30, 41, 59, 0.85);
                    border-color: rgba(148, 163, 184, 0.25);
                    color: #e2e8f0;
                }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
