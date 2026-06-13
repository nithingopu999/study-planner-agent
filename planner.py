"""Study plan generation engine."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from math import ceil
from typing import Dict, List


@dataclass(frozen=True)
class PlannerInput:
    """Input values required to generate a study plan."""

    student_name: str
    subject: str
    current_level: str
    hours_per_day: float
    target_date: date
    learning_goal: str
    language: str = "en"


TECH_KEYWORDS = {
    "python",
    "java",
    "javascript",
    "typescript",
    "react",
    "node",
    "sql",
    "data",
    "science",
    "machine learning",
    "ai",
    "web",
    "cloud",
    "devops",
    "cybersecurity",
    "programming",
    "coding",
}


CONTENT = {
    "en": {
        "foundation": "Foundation building",
        "concepts": "Core concepts and guided practice",
        "application": "Applied practice and problem solving",
        "revision": "Revision and weak-area repair",
        "assessment": "Mock tests and final assessment",
        "daily_read": "Study the scheduled topic with notes",
        "daily_practice": "Complete focused practice exercises",
        "daily_revise": "Revise prior notes and update flashcards",
        "daily_output": "Create a short summary or solved example",
        "resource_1": "Official documentation or standard textbook",
        "resource_1_reason": "Best source for accurate fundamentals",
        "resource_2": "YouTube lecture playlist from a trusted educator",
        "resource_2_reason": "Useful for visual explanations and revision",
        "resource_3": "Practice workbook or question bank",
        "resource_3_reason": "Builds fluency through repeated application",
        "platform_1": "LeetCode, HackerRank, or CodeChef",
        "platform_2": "freeCodeCamp, Kaggle, or Exercism",
        "platform_reason_1": "Coding practice",
        "platform_reason_2": "Project-based learning",
        "project_1": "Mini portfolio project",
        "project_1_desc": "Build a small project that proves the main concepts.",
        "project_2": "Capstone project",
        "project_2_desc": "Create an end-to-end project aligned with the learning goal.",
        "interview_1": "Explain core concepts in simple language",
        "interview_2": "Practice common problem-solving questions",
        "interview_3": "Prepare project walkthrough answers",
        "tip_1": "Use 50-minute focus blocks with 10-minute breaks.",
        "tip_2": "Review yesterday's work before starting new topics.",
        "tip_3": "Track one measurable output for every study session.",
        "final": "Complete one full mock assessment, review mistakes, and prepare a final summary sheet.",
        "checkpoint": "checkpoint",
        "portfolio_evidence": "portfolio evidence",
        "revision_cycle": "revision cycle",
        "practice_sprint": "practice sprint",
        "mock_test": "mock test",
        "coding_challenge": "coding challenge set",
        "coding_challenge_desc": "Solve and document 20 practical problems.",
        "interview_extra": "Prepare 10 interview questions with answers.",
    },
    "te": {
        "foundation": "పునాది నిర్మాణం",
        "concepts": "ముఖ్య భావనలు మరియు మార్గదర్శక అభ్యాసం",
        "application": "అనువర్తిత అభ్యాసం మరియు సమస్య పరిష్కారం",
        "revision": "పునశ్చరణ మరియు బలహీన అంశాల మెరుగుదల",
        "assessment": "మాక్ పరీక్షలు మరియు తుది మూల్యాంకనం",
        "daily_read": "నిర్దేశించిన అంశాన్ని నోట్స్‌తో చదవండి",
        "daily_practice": "కేంద్రీకృత అభ్యాస ప్రశ్నలను పూర్తి చేయండి",
        "daily_revise": "మునుపటి నోట్స్‌ను పునశ్చరణ చేసి ఫ్లాష్‌కార్డులను నవీకరించండి",
        "daily_output": "చిన్న సారాంశం లేదా పరిష్కరించిన ఉదాహరణను రూపొందించండి",
        "resource_1": "అధికారిక డాక్యుమెంటేషన్ లేదా ప్రామాణిక పాఠ్యపుస్తకం",
        "resource_1_reason": "ఖచ్చితమైన పునాదుల కోసం ఉత్తమ వనరు",
        "resource_2": "నమ్మకమైన బోధకుడి YouTube లెక్చర్ ప్లేలిస్ట్",
        "resource_2_reason": "దృశ్య వివరణలు మరియు పునశ్చరణకు ఉపయోగపడుతుంది",
        "resource_3": "అభ్యాస వర్క్‌బుక్ లేదా ప్రశ్నల బ్యాంక్",
        "resource_3_reason": "పునరావృత అనువర్తనంతో నైపుణ్యాన్ని పెంచుతుంది",
        "platform_1": "LeetCode, HackerRank, లేదా CodeChef",
        "platform_2": "freeCodeCamp, Kaggle, లేదా Exercism",
        "platform_reason_1": "కోడింగ్ అభ్యాసం",
        "platform_reason_2": "ప్రాజెక్ట్ ఆధారిత అభ్యాసం",
        "project_1": "చిన్న పోర్ట్‌ఫోలియో ప్రాజెక్ట్",
        "project_1_desc": "ముఖ్య భావనలను చూపించే చిన్న ప్రాజెక్ట్‌ను నిర్మించండి.",
        "project_2": "క్యాప్‌స్టోన్ ప్రాజెక్ట్",
        "project_2_desc": "అభ్యాస లక్ష్యానికి సరిపోయే పూర్తి ప్రాజెక్ట్‌ను రూపొందించండి.",
        "interview_1": "ముఖ్య భావనలను సరళమైన భాషలో వివరించండి",
        "interview_2": "సాధారణ సమస్య పరిష్కార ప్రశ్నలను అభ్యసించండి",
        "interview_3": "ప్రాజెక్ట్ వివరణ సమాధానాలను సిద్ధం చేయండి",
        "tip_1": "50 నిమిషాల కేంద్రీకృత అధ్యయనం తర్వాత 10 నిమిషాల విరామం తీసుకోండి.",
        "tip_2": "కొత్త అంశాలకు ముందు నిన్నటి పనిని పునశ్చరణ చేయండి.",
        "tip_3": "ప్రతి అధ్యయన సెషన్‌కు ఒక కొలిచగల ఫలితాన్ని నమోదు చేయండి.",
        "final": "ఒక పూర్తి మాక్ మూల్యాంకనం పూర్తి చేసి, తప్పులను సమీక్షించి, తుది సారాంశ షీట్ సిద్ధం చేయండి.",
        "checkpoint": "తనిఖీ మైలురాయి",
        "portfolio_evidence": "పోర్ట్‌ఫోలియో ఆధారం",
        "revision_cycle": "పునశ్చరణ చక్రం",
        "practice_sprint": "అభ్యాస స్ప్రింట్",
        "mock_test": "మాక్ పరీక్ష",
        "coding_challenge": "కోడింగ్ ఛాలెంజ్ సెట్",
        "coding_challenge_desc": "20 ప్రాయోగిక సమస్యలను పరిష్కరించి డాక్యుమెంట్ చేయండి.",
        "interview_extra": "సమాధానాలతో 10 ఇంటర్వ్యూ ప్రశ్నలను సిద్ధం చేయండి.",
    },
}


def is_technical_subject(subject: str) -> bool:
    """Return True when the subject is likely technical."""
    normalized = subject.lower()
    return any(keyword in normalized for keyword in TECH_KEYWORDS)


def generate_study_plan(planner_input: PlannerInput) -> Dict[str, object]:
    """Generate a personalized study plan from the supplied input."""
    language = planner_input.language if planner_input.language in CONTENT else "en"
    copy = CONTENT[language]
    today = date.today()
    total_days = max((planner_input.target_date - today).days + 1, 1)
    total_weeks = max(ceil(total_days / 7), 1)
    total_hours = round(total_days * planner_input.hours_per_day, 1)
    technical = is_technical_subject(planner_input.subject)

    phases = _build_phases(copy, planner_input.current_level)
    daily_tasks = _build_daily_tasks(planner_input, copy, phases, total_days, today)
    weekly_plan = _build_weekly_plan(planner_input, copy, phases, total_weeks)
    monthly_roadmap = _build_monthly_roadmap(planner_input, copy, phases, total_days)

    return {
        "summary": {
            "student_name": planner_input.student_name,
            "subject": planner_input.subject,
            "current_level": planner_input.current_level,
            "duration_days": total_days,
            "duration_weeks": total_weeks,
            "total_hours": total_hours,
            "hours_per_day": planner_input.hours_per_day,
            "target_date": planner_input.target_date.isoformat(),
            "learning_goal": planner_input.learning_goal,
        },
        "daily_tasks": daily_tasks,
        "weekly_plan": weekly_plan,
        "monthly_roadmap": monthly_roadmap,
        "milestones": _build_milestones(planner_input, phases),
        "revision_plan": _build_revision_plan(planner_input, copy, total_weeks),
        "practice_sessions": _build_practice_sessions(planner_input, copy, total_weeks),
        "mock_tests": _build_mock_tests(planner_input, copy, total_weeks),
        "final_assessment": [{"assessment": copy["final"], "preparation": planner_input.learning_goal}],
        "resources": _build_resources(copy, technical),
        "projects": _build_projects(planner_input, copy, technical),
        "interview_tasks": _build_interview_tasks(planner_input, copy, technical),
        "weekly_goals": _build_weekly_goals(planner_input, total_weeks, language),
        "productivity_tips": [copy["tip_1"], copy["tip_2"], copy["tip_3"]],
        "technical_subject": technical,
    }


def _build_phases(copy: Dict[str, str], level: str) -> List[str]:
    phases = [copy["foundation"], copy["concepts"], copy["application"], copy["revision"], copy["assessment"]]
    if level.lower() == "advanced":
        return phases[2:]
    if level.lower() == "intermediate":
        return phases[1:]
    return phases


def _build_daily_tasks(
    planner_input: PlannerInput,
    copy: Dict[str, str],
    phases: List[str],
    total_days: int,
    start_date: date,
) -> List[Dict[str, object]]:
    tasks: List[Dict[str, object]] = []
    for index in range(total_days):
        phase = phases[min(index * len(phases) // total_days, len(phases) - 1)]
        day_date = start_date + timedelta(days=index)
        tasks.append(
            {
                "day": index + 1,
                "date": day_date.isoformat(),
                "phase": phase,
                "topic": f"{planner_input.subject}: {phase}",
                "tasks": "; ".join(
                    [
                        copy["daily_read"],
                        copy["daily_practice"],
                        copy["daily_revise"],
                    ]
                ),
                "hours": planner_input.hours_per_day,
                "output": copy["daily_output"],
            }
        )
    return tasks


def _build_weekly_plan(
    planner_input: PlannerInput,
    copy: Dict[str, str],
    phases: List[str],
    total_weeks: int,
) -> List[Dict[str, object]]:
    weekly: List[Dict[str, object]] = []
    for week in range(1, total_weeks + 1):
        phase = phases[min((week - 1) * len(phases) // total_weeks, len(phases) - 1)]
        weekly.append(
            {
                "week": week,
                "focus": phase,
            "tasks": f"{planner_input.subject} - {phase}. {copy['daily_practice']}.",
            "hours": round(planner_input.hours_per_day * 7, 1),
            "milestone": f"{phase} {copy['checkpoint']}",
            }
        )
    return weekly


def _build_monthly_roadmap(
    planner_input: PlannerInput,
    copy: Dict[str, str],
    phases: List[str],
    total_days: int,
) -> List[Dict[str, str]]:
    month_count = max(ceil(total_days / 30), 1)
    return [
        {
            "month": str(month),
            "focus": phases[min((month - 1) * len(phases) // month_count, len(phases) - 1)],
            "output": f"{planner_input.subject} {copy['portfolio_evidence']} {month}",
        }
        for month in range(1, month_count + 1)
    ]


def _build_milestones(planner_input: PlannerInput, phases: List[str]) -> List[Dict[str, str]]:
    return [
        {
            "milestone": f"{planner_input.subject} - {phase}",
            "status": "Not Started",
        }
        for phase in phases
    ]


def _build_revision_plan(planner_input: PlannerInput, copy: Dict[str, str], total_weeks: int) -> List[Dict[str, object]]:
    return [
        {
            "week": week,
            "focus": f"{planner_input.subject} {copy['revision_cycle']} {week}",
            "tasks": copy["daily_revise"],
        }
        for week in range(1, total_weeks + 1)
        if week == 1 or week % 2 == 0 or week == total_weeks
    ]


def _build_practice_sessions(planner_input: PlannerInput, copy: Dict[str, str], total_weeks: int) -> List[Dict[str, object]]:
    return [
        {
            "week": week,
            "focus": f"{planner_input.subject} {copy['practice_sprint']}",
            "tasks": copy["daily_practice"],
            "hours": round(max(planner_input.hours_per_day * 2, 1), 1),
        }
        for week in range(1, total_weeks + 1)
    ]


def _build_mock_tests(planner_input: PlannerInput, copy: Dict[str, str], total_weeks: int) -> List[Dict[str, str]]:
    weeks = sorted(set([max(total_weeks // 2, 1), total_weeks]))
    return [
        {
            "week": week,
            "assessment": f"{planner_input.subject} {copy['mock_test']} {position + 1}",
            "preparation": copy["assessment"],
        }
        for position, week in enumerate(weeks)
    ]


def _build_resources(copy: Dict[str, str], technical: bool) -> List[Dict[str, str]]:
    resources = [
        {"resource": copy["resource_1"], "reason": copy["resource_1_reason"]},
        {"resource": copy["resource_2"], "reason": copy["resource_2_reason"]},
        {"resource": copy["resource_3"], "reason": copy["resource_3_reason"]},
    ]
    if technical:
        resources.extend(
            [
                {"resource": copy["platform_1"], "reason": copy["platform_reason_1"]},
                {"resource": copy["platform_2"], "reason": copy["platform_reason_2"]},
            ]
        )
    return resources


def _build_projects(planner_input: PlannerInput, copy: Dict[str, str], technical: bool) -> List[Dict[str, str]]:
    projects = [
        {"project": copy["project_1"], "description": copy["project_1_desc"]},
        {"project": copy["project_2"], "description": copy["project_2_desc"]},
    ]
    if technical:
        projects.append(
            {
                "project": f"{planner_input.subject} {copy['coding_challenge']}",
                "description": copy["coding_challenge_desc"],
            }
        )
    return projects


def _build_interview_tasks(planner_input: PlannerInput, copy: Dict[str, str], technical: bool) -> List[str]:
    tasks = [copy["interview_1"], copy["interview_2"], copy["interview_3"]]
    if technical:
        tasks.append(f"{planner_input.subject}: {copy['interview_extra']}")
    return tasks


def _build_weekly_goals(planner_input: PlannerInput, total_weeks: int, language: str) -> List[str]:
    if language == "te":
        return [f"{week}వ వారం: {planner_input.subject}లో కొలిచగల పురోగతిని పూర్తి చేయండి." for week in range(1, total_weeks + 1)]
    return [f"Week {week}: Complete measurable progress in {planner_input.subject}." for week in range(1, total_weeks + 1)]
