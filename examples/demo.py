"""Demo: NorthNest Home (fictional home-goods shop) runs one content week.

Flow: topic pool -> weekly schedule -> per-platform variants -> 30s storyboard
-> CSV export -> duplicate check -> performance analysis with next-cycle
suggestions. Run: python examples/demo.py
"""
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from content_factory import (
    SchedulerConfig,
    Topic,
    TopicPool,
    analyze,
    find_topic_duplicates,
    generate_schedule,
    generate_storyboard,
    generate_variants,
    parse_performance_csv,
    schedule_to_markdown,
)
from content_factory.analytics import render_analysis_markdown
from content_factory.export import schedule_to_csv_text

PLATFORMS = ("tiktok", "instagram", "x", "linkedin", "youtube_shorts")

pool = TopicPool([
    Topic(id="nn-01", theme="small kitchen storage", angle="how-to", platforms=list(PLATFORMS),
          priority=5, selling_points=["stackable bamboo boxes", "fits a 30 cm shelf"]),
    Topic(id="nn-02", theme="foldable desk lamp", angle="how-to", platforms=list(PLATFORMS),
          priority=5, selling_points=["folds flat for storage", "USB-C charging"]),
    Topic(id="nn-03", theme="entryway shoe clutter", angle="mistakes", platforms=list(PLATFORMS),
          priority=4, selling_points=["two-tier rack holds 8 pairs"]),
    Topic(id="nn-04", theme="balcony herb corner", angle="story", platforms=list(PLATFORMS),
          priority=3, selling_points=["self-watering pots, 7-day reservoir"]),
    Topic(id="nn-05", theme="cable mess behind the desk", angle="how-to", platforms=list(PLATFORMS),
          priority=4, selling_points=["one tray hides 6 cables"]),
    Topic(id="nn-06", theme="small kitchen storage ideas", angle="how-to", platforms=list(PLATFORMS),
          priority=2, selling_points=["stackable bamboo boxes"]),
    Topic(id="nn-07", theme="winter blanket storage", angle="comparison", platforms=list(PLATFORMS),
          priority=3, selling_points=["vacuum bags halve shelf space"]),
    Topic(id="nn-08", theme="desk lamp for night reading", angle="story", platforms=list(PLATFORMS),
          priority=2, status="used", selling_points=["warm 2700K light"]),
])

print("=== 1. Weekly schedule (5 posts/week, platform rotation) ===")
entries = generate_schedule(pool, SchedulerConfig(
    start_date=date(2026, 1, 5), days=7, posts_per_week=5, platforms=PLATFORMS))
print(schedule_to_markdown(entries, title="NorthNest Home — week of 2026-01-05"))

print("=== 2. Per-platform variants for nn-01 ===")
for variant in generate_variants(pool.get("nn-01")):
    print(f"--- {variant.platform} ({variant.char_count} chars) ---")
    print(variant.full_text)
    print(f"[{variant.disclaimer}]")
    print()

print("=== 3. Storyboard: nn-02, 30 seconds, UGC ad structure ===")
print(generate_storyboard(pool.get("nn-02"), duration_seconds=30).to_markdown())
print()

print("=== 4. CSV export ===")
print(schedule_to_csv_text(entries), end="")

print("=== 5. Duplicate check (threshold 0.5) ===")
pairs = find_topic_duplicates(pool.all(), threshold=0.5)
for pair in pairs:
    print(f"{pair.id1} ~ {pair.id2}: similarity {pair.score}")
if not pairs:
    print("No duplicate pairs above threshold.")
print()

print("=== 6. Performance analysis (last week's results) ===")
performance_csv = """date,platform,topic_id,angle,views,likes,comments,conversions
2026-12-29,tiktok,nn-01,how-to,4200,380,42,25
2026-12-30,instagram,nn-03,mistakes,1800,120,18,6
2026-12-31,x,nn-05,how-to,900,40,5,2
2027-01-01,linkedin,nn-04,story,650,22,9,1
2027-01-02,youtube_shorts,nn-02,how-to,5100,460,55,31
2027-01-03,tiktok,nn-07,comparison,2600,150,12,4
"""
analysis = analyze(parse_performance_csv(performance_csv))
print(render_analysis_markdown(analysis))
