"""Utility functions for validation and export generation."""

from __future__ import annotations

import csv
import io
from datetime import date
from pathlib import Path
from typing import Dict, Iterable, List, Optional

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


EXPORT_DIR = Path("exports")


def validate_inputs(
    student_name: str,
    subject: str,
    hours_per_day: float,
    target_date: date,
    learning_goal: str,
    messages: Dict[str, str],
) -> Optional[str]:
    """Validate form input and return a translated error message if invalid."""
    if not all([student_name.strip(), subject.strip(), learning_goal.strip()]):
        return messages["validation_required"]
    if hours_per_day <= 0:
        return messages["validation_hours"]
    if target_date < date.today():
        return messages["validation_date"]
    return None


def plan_to_dataframes(plan: Dict[str, object]) -> Dict[str, pd.DataFrame]:
    """Convert major plan sections into DataFrames for display and CSV export."""
    return {
        "summary": pd.DataFrame([plan["summary"]]),
        "weekly_plan": pd.DataFrame(plan["weekly_plan"]),
        "daily_tasks": pd.DataFrame(plan["daily_tasks"]),
        "revision_plan": pd.DataFrame(plan["revision_plan"]),
        "resources": pd.DataFrame(plan["resources"]),
        "projects": pd.DataFrame(plan["projects"]),
        "mock_tests": pd.DataFrame(plan["mock_tests"]),
    }


def create_csv_export(plan: Dict[str, object]) -> bytes:
    """Create a UTF-8 CSV export with section headers."""
    output = io.StringIO()
    writer = csv.writer(output)
    for section, dataframe in plan_to_dataframes(plan).items():
        writer.writerow([section.replace("_", " ").title()])
        writer.writerow(dataframe.columns.tolist())
        writer.writerows(dataframe.astype(str).values.tolist())
        writer.writerow([])
    return output.getvalue().encode("utf-8-sig")


def create_txt_export(plan: Dict[str, object], labels: Dict[str, str]) -> bytes:
    """Create a plain text export for the generated plan."""
    lines: List[str] = [labels["app_title"], "=" * 40, ""]
    summary = plan["summary"]
    lines.extend(
        [
            f"{labels['name']}: {summary['student_name']}",
            f"{labels['subject']}: {summary['subject']}",
            f"{labels['duration']}: {summary['duration_days']} {labels['days']}",
            f"{labels['total_hours']}: {summary['total_hours']}",
            "",
        ]
    )

    _append_section(lines, labels["weekly_plan"], plan["weekly_plan"], ["week", "focus", "tasks", "hours"])
    _append_section(lines, labels["daily_tasks"], plan["daily_tasks"], ["day", "date", "topic", "tasks", "hours"])
    _append_section(lines, labels["revision_plan"], plan["revision_plan"], ["week", "focus", "tasks"])
    _append_section(lines, labels["recommended_resources"], plan["resources"], ["resource", "reason"])
    _append_section(lines, labels["suggested_projects"], plan["projects"], ["project", "description"])
    lines.extend(["", labels["productivity_tips"]])
    lines.extend(f"- {tip}" for tip in plan["productivity_tips"])
    return "\n".join(lines).encode("utf-8")


def create_pdf_export(plan: Dict[str, object], labels: Dict[str, str]) -> bytes:
    """Create a PDF export for the generated plan."""
    buffer = io.BytesIO()
    font_name = _register_unicode_font()
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "StudyTitle",
        parent=styles["Title"],
        fontName=font_name,
        fontSize=20,
        leading=26,
        textColor=colors.HexColor("#16324F"),
    )
    heading_style = ParagraphStyle(
        "StudyHeading",
        parent=styles["Heading2"],
        fontName=font_name,
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#1F7A8C"),
    )
    normal_style = ParagraphStyle("StudyNormal", parent=styles["BodyText"], fontName=font_name, fontSize=9, leading=12)

    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=0.45 * inch, leftMargin=0.45 * inch, topMargin=0.5 * inch)
    elements: List[object] = [Paragraph(labels["app_title"], title_style), Spacer(1, 12)]
    summary = plan["summary"]
    summary_rows = [
        [labels["name"], str(summary["student_name"])],
        [labels["subject"], str(summary["subject"])],
        [labels["duration"], f"{summary['duration_days']} {labels['days']}"],
        [labels["total_hours"], str(summary["total_hours"])],
    ]
    elements.append(_styled_table(summary_rows, font_name))

    sections = [
        (labels["weekly_plan"], plan["weekly_plan"], ["week", "focus", "tasks", "hours"]),
        (labels["daily_tasks"], plan["daily_tasks"][:20], ["day", "date", "topic", "tasks", "hours"]),
        (labels["revision_plan"], plan["revision_plan"], ["week", "focus", "tasks"]),
        (labels["recommended_resources"], plan["resources"], ["resource", "reason"]),
        (labels["suggested_projects"], plan["projects"], ["project", "description"]),
    ]
    for title, rows, keys in sections:
        elements.extend([Spacer(1, 10), Paragraph(title, heading_style)])
        elements.append(_styled_table(_rows_from_dicts(rows, keys, normal_style), font_name))

    elements.extend([Spacer(1, 10), Paragraph(labels["productivity_tips"], heading_style)])
    for tip in plan["productivity_tips"]:
        elements.append(Paragraph(f"- {tip}", normal_style))

    doc.build(elements)
    return buffer.getvalue()


def save_export(filename: str, content: bytes) -> Path:
    """Save export bytes into the exports directory and return the path."""
    EXPORT_DIR.mkdir(exist_ok=True)
    path = EXPORT_DIR / filename
    path.write_bytes(content)
    return path


def _append_section(lines: List[str], title: str, rows: Iterable[Dict[str, object]], keys: List[str]) -> None:
    lines.extend(["", title, "-" * len(title)])
    for row in rows:
        lines.append(" | ".join(str(row.get(key, "")) for key in keys))


def _register_unicode_font() -> str:
    candidates = [
        Path("assets/NotoSansTelugu-Regular.ttf"),
        Path("C:/Windows/Fonts/Nirmala.ttf"),
        Path("C:/Windows/Fonts/Gautami.ttf"),
        Path("C:/Windows/Fonts/NotoSansTelugu-Regular.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            pdfmetrics.registerFont(TTFont("StudyUnicode", str(candidate)))
            return "StudyUnicode"
    return "Helvetica"


def _styled_table(rows: List[List[object]], font_name: str) -> Table:
    table = Table(rows, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8F1F2")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#16324F")),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#CBD5E1")),
                ("FONTNAME", (0, 0), (-1, -1), font_name),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ]
        )
    )
    return table


def _rows_from_dicts(rows: Iterable[Dict[str, object]], keys: List[str], style: ParagraphStyle) -> List[List[object]]:
    table_rows: List[List[object]] = [[key.replace("_", " ").title() for key in keys]]
    for row in rows:
        table_rows.append([Paragraph(str(row.get(key, "")), style) for key in keys])
    return table_rows
