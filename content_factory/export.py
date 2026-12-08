"""Batch export of schedules: CSV (utf-8-sig) and Markdown calendar."""
from __future__ import annotations

import csv
import io
from collections import defaultdict
from pathlib import Path

from .scheduler import ScheduleEntry

CSV_FIELDS = ["date", "platform", "topic_id", "theme", "angle", "priority"]


def schedule_to_csv_text(entries: list[ScheduleEntry]) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=CSV_FIELDS, lineterminator="\n")
    writer.writeheader()
    for entry in entries:
        writer.writerow(entry.to_row())
    return buffer.getvalue()


def export_schedule_csv(entries: list[ScheduleEntry], path: str | Path) -> Path:
    path = Path(path)
    # utf-8-sig so spreadsheet apps open non-ASCII themes correctly.
    path.write_text(schedule_to_csv_text(entries), encoding="utf-8-sig")
    return path


def schedule_to_markdown(entries: list[ScheduleEntry], title: str = "Content calendar") -> str:
    by_date: dict[str, list[ScheduleEntry]] = defaultdict(list)
    for entry in entries:
        by_date[entry.date.isoformat()].append(entry)
    lines = [f"# {title}", ""]
    for day in sorted(by_date):
        lines.append(f"## {day}")
        lines.append("")
        lines.append("| Platform | Topic | Theme | Angle | Priority |")
        lines.append("|---|---|---|---|---|")
        for entry in by_date[day]:
            lines.append(f"| {entry.platform} | {entry.topic_id} | {entry.theme} | {entry.angle} | {entry.priority} |")
        lines.append("")
    lines.append(f"Total: {len(entries)} scheduled post(s).")
    return "\n".join(lines)


def export_schedule_markdown(entries: list[ScheduleEntry], path: str | Path, title: str = "Content calendar") -> Path:
    path = Path(path)
    path.write_text(schedule_to_markdown(entries, title=title), encoding="utf-8")
    return path


def read_schedule_csv(path: str | Path) -> list[dict[str, str]]:
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))
