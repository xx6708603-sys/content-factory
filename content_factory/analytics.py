"""Performance analytics: import a results CSV, summarise, suggest next-cycle topics."""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass, field
from pathlib import Path

REQUIRED_COLUMNS = {"platform", "views", "likes", "comments", "conversions"}


@dataclass
class PerformanceRecord:
    date: str
    platform: str
    topic_id: str
    angle: str
    views: int
    likes: int
    comments: int
    conversions: int

    @property
    def engagement(self) -> int:
        return self.likes + self.comments

    @property
    def engagement_rate(self) -> float:
        return self.engagement / self.views if self.views else 0.0

    @property
    def conversion_rate(self) -> float:
        return self.conversions / self.views if self.views else 0.0


@dataclass
class GroupSummary:
    key: str
    count: int
    avg_views: float
    avg_likes: float
    avg_comments: float
    avg_conversions: float
    avg_engagement_rate: float
    avg_conversion_rate: float


@dataclass
class Analysis:
    total_records: int
    by_platform: list[GroupSummary]
    by_angle: list[GroupSummary]
    top_by_views: list[PerformanceRecord]
    top_by_conversion_rate: list[PerformanceRecord]
    suggestions: list[str] = field(default_factory=list)


def _parse_int(value: str) -> int:
    value = (value or "").strip().replace(",", "")
    return int(float(value)) if value else 0


def parse_performance_csv(text: str) -> list[PerformanceRecord]:
    reader = csv.DictReader(io.StringIO(text.lstrip("\ufeff")))
    if reader.fieldnames is None:
        raise ValueError("performance CSV has no header row")
    fields = {f.strip().lower() for f in reader.fieldnames if f}
    missing = REQUIRED_COLUMNS - fields
    if missing:
        raise ValueError(f"performance CSV missing columns: {sorted(missing)}")
    records: list[PerformanceRecord] = []
    for row in reader:
        norm = {k.strip().lower(): (v or "") for k, v in row.items() if k}
        records.append(PerformanceRecord(
            date=norm.get("date", ""),
            platform=norm.get("platform", "").strip().lower(),
            topic_id=norm.get("topic_id", ""),
            angle=norm.get("angle", norm.get("topic_type", "unknown")).strip().lower() or "unknown",
            views=_parse_int(norm.get("views", "0")),
            likes=_parse_int(norm.get("likes", "0")),
            comments=_parse_int(norm.get("comments", "0")),
            conversions=_parse_int(norm.get("conversions", "0")),
        ))
    return records


def load_performance_csv(path: str | Path) -> list[PerformanceRecord]:
    return parse_performance_csv(Path(path).read_text(encoding="utf-8-sig"))


def _summarise(records: list[PerformanceRecord], key_fn) -> list[GroupSummary]:
    groups: dict[str, list[PerformanceRecord]] = {}
    for record in records:
        groups.setdefault(key_fn(record), []).append(record)
    summaries = []
    for key, group in groups.items():
        n = len(group)
        summaries.append(GroupSummary(
            key=key,
            count=n,
            avg_views=sum(r.views for r in group) / n,
            avg_likes=sum(r.likes for r in group) / n,
            avg_comments=sum(r.comments for r in group) / n,
            avg_conversions=sum(r.conversions for r in group) / n,
            avg_engagement_rate=sum(r.engagement_rate for r in group) / n,
            avg_conversion_rate=sum(r.conversion_rate for r in group) / n,
        ))
    return sorted(summaries, key=lambda s: -s.avg_engagement_rate)


def build_suggestions(by_platform: list[GroupSummary], by_angle: list[GroupSummary]) -> list[str]:
    """Rule-based suggestions grounded in the aggregated numbers."""
    suggestions: list[str] = []
    if by_angle:
        best = by_angle[0]
        suggestions.append(
            f"Weight the '{best.key}' angle higher next cycle: it averaged "
            f"{best.avg_engagement_rate:.2%} engagement over {best.count} post(s)."
        )
        if len(by_angle) > 1:
            worst = by_angle[-1]
            suggestions.append(
                f"Reduce or rework the '{worst.key}' angle: lowest average engagement "
                f"({worst.avg_engagement_rate:.2%}) across {worst.count} post(s)."
            )
    if by_platform:
        best_p = max(by_platform, key=lambda s: s.avg_conversion_rate)
        suggestions.append(
            f"Prioritise {best_p.key} for conversion-focused posts: highest average "
            f"conversion rate ({best_p.avg_conversion_rate:.2%})."
        )
        best_views = max(by_platform, key=lambda s: s.avg_views)
        suggestions.append(
            f"Use {best_views.key} for reach tests: highest average views "
            f"({best_views.avg_views:.0f}) per post."
        )
    if not suggestions:
        suggestions.append("Not enough data yet — publish at least one post per platform/angle, then re-run analysis.")
    return suggestions


def analyze(records: list[PerformanceRecord], top_n: int = 5) -> Analysis:
    by_platform = _summarise(records, lambda r: r.platform)
    by_angle = _summarise(records, lambda r: r.angle)
    return Analysis(
        total_records=len(records),
        by_platform=by_platform,
        by_angle=by_angle,
        top_by_views=sorted(records, key=lambda r: -r.views)[:top_n],
        top_by_conversion_rate=sorted(records, key=lambda r: -r.conversion_rate)[:top_n],
        suggestions=build_suggestions(by_platform, by_angle),
    )


def render_analysis_markdown(analysis: Analysis) -> str:
    lines = [f"# Performance analysis ({analysis.total_records} records)", "", "## By platform", "",
             "| Platform | Posts | Avg views | Avg likes | Avg comments | Avg conversions | Engagement rate | Conversion rate |",
             "|---|---|---|---|---|---|---|---|"]
    for s in analysis.by_platform:
        lines.append(f"| {s.key} | {s.count} | {s.avg_views:.1f} | {s.avg_likes:.1f} | {s.avg_comments:.1f} | {s.avg_conversions:.1f} | {s.avg_engagement_rate:.2%} | {s.avg_conversion_rate:.2%} |")
    lines += ["", "## By angle", "",
              "| Angle | Posts | Avg views | Engagement rate | Conversion rate |",
              "|---|---|---|---|---|"]
    for s in analysis.by_angle:
        lines.append(f"| {s.key} | {s.count} | {s.avg_views:.1f} | {s.avg_engagement_rate:.2%} | {s.avg_conversion_rate:.2%} |")
    lines += ["", "## Top by views", ""]
    for r in analysis.top_by_views:
        lines.append(f"- {r.topic_id or '(no id)'} on {r.platform}: {r.views} views, {r.conversions} conversions")
    lines += ["", "## Next-cycle topic suggestions", ""]
    for suggestion in analysis.suggestions:
        lines.append(f"- {suggestion}")
    return "\n".join(lines)
