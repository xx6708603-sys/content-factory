"""Command-line interface: plan / variants / storyboard / export / analyze."""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from .analytics import analyze, load_performance_csv, render_analysis_markdown
from .export import export_schedule_csv, export_schedule_markdown, schedule_to_markdown
from .platforms import PLATFORM_RULES, generate_variants
from .scheduler import SchedulerConfig, generate_schedule
from .storyboard import generate_storyboard
from .topics import Topic, load_topics_json


def _topic_from_args(args) -> Topic:
    return Topic(
        id=getattr(args, "topic_id", "topic-1"),
        theme=args.theme,
        angle=getattr(args, "angle", ""),
        platforms=[p.strip() for p in getattr(args, "platforms", "").split(",") if p.strip()],
        selling_points=[s.strip() for s in getattr(args, "selling_points", "").split(";") if s.strip()],
    )


def _config_from_args(args) -> SchedulerConfig:
    platforms = tuple(p.strip() for p in args.platforms.split(",") if p.strip()) or tuple(PLATFORM_RULES)
    return SchedulerConfig(
        start_date=date.fromisoformat(args.start),
        days=args.days,
        posts_per_week=args.posts_per_week,
        platforms=platforms,
    )


def cmd_plan(args) -> int:
    pool = load_topics_json(args.topics)
    entries = generate_schedule(pool, _config_from_args(args))
    print(schedule_to_markdown(entries, title="Planned schedule"))
    return 0


def cmd_variants(args) -> int:
    topic = _topic_from_args(args)
    platforms = [p.strip() for p in args.platforms.split(",") if p.strip()] or None
    for variant in generate_variants(topic, platforms):
        print(f"## {variant.platform} ({variant.char_count} chars)")
        print(variant.full_text)
        print(f"\n[{variant.disclaimer}]\n")
    return 0


def cmd_storyboard(args) -> int:
    topic = _topic_from_args(args)
    board = generate_storyboard(topic, duration_seconds=args.duration)
    print(board.to_markdown())
    return 0


def cmd_export(args) -> int:
    pool = load_topics_json(args.topics)
    entries = generate_schedule(pool, _config_from_args(args))
    out = Path(args.out)
    if args.format == "csv":
        export_schedule_csv(entries, out)
    else:
        export_schedule_markdown(entries, out)
    print(f"Wrote {len(entries)} scheduled post(s) to {out}")
    return 0


def cmd_analyze(args) -> int:
    records = load_performance_csv(args.csv)
    print(render_analysis_markdown(analyze(records, top_n=args.top)))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="content-factory", description="Batch social-content planning from templates.")
    sub = parser.add_subparsers(dest="command", required=True)

    def add_schedule_args(p):
        p.add_argument("--topics", required=True, help="topics JSON file")
        p.add_argument("--start", default="2026-01-05", help="start date YYYY-MM-DD")
        p.add_argument("--days", type=int, default=7)
        p.add_argument("--posts-per-week", type=int, default=5)
        p.add_argument("--platforms", default="tiktok,instagram,x,linkedin,youtube_shorts")

    def add_topic_args(p):
        p.add_argument("--theme", required=True)
        p.add_argument("--angle", default="")
        p.add_argument("--topic-id", default="topic-1")
        p.add_argument("--selling-points", default="", help="semicolon-separated, user-verified selling points")

    plan = sub.add_parser("plan", help="generate a schedule and print it as a Markdown calendar")
    add_schedule_args(plan)
    plan.set_defaults(func=cmd_plan)

    variants = sub.add_parser("variants", help="generate per-platform copy variants for one topic")
    add_topic_args(variants)
    variants.add_argument("--platforms", default="", help="comma-separated; default: all platforms")
    variants.set_defaults(func=cmd_variants)

    storyboard = sub.add_parser("storyboard", help="generate a short-video storyboard")
    add_topic_args(storyboard)
    storyboard.add_argument("--duration", type=int, default=30, choices=[15, 30, 60])
    storyboard.set_defaults(func=cmd_storyboard)

    export = sub.add_parser("export", help="export a schedule to CSV or Markdown")
    add_schedule_args(export)
    export.add_argument("--format", choices=["csv", "markdown"], default="csv")
    export.add_argument("--out", required=True)
    export.set_defaults(func=cmd_export)

    analyze_cmd = sub.add_parser("analyze", help="analyse a performance CSV")
    analyze_cmd.add_argument("--csv", required=True)
    analyze_cmd.add_argument("--top", type=int, default=5)
    analyze_cmd.set_defaults(func=cmd_analyze)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
