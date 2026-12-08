import tempfile
import unittest
from datetime import date
from pathlib import Path

from content_factory.export import (
    export_schedule_csv,
    export_schedule_markdown,
    read_schedule_csv,
    schedule_to_csv_text,
    schedule_to_markdown,
)
from content_factory.scheduler import SchedulerConfig, generate_schedule
from content_factory.topics import Topic, TopicPool


def make_entries():
    pool = TopicPool([
        Topic(id=f"t{i}", theme=f"theme {i} 厨房收纳", angle="how-to",
              platforms=["tiktok", "instagram", "x", "linkedin", "youtube_shorts"], priority=5 - (i % 5))
        for i in range(8)
    ])
    return generate_schedule(pool, SchedulerConfig(date(2026, 1, 5), days=7, posts_per_week=5))


class TestExport(unittest.TestCase):
    def test_csv_round_trip(self):
        entries = make_entries()
        with tempfile.TemporaryDirectory() as tmp:
            path = export_schedule_csv(entries, Path(tmp) / "schedule.csv")
            rows = read_schedule_csv(path)
        self.assertEqual(len(rows), len(entries))
        for row, entry in zip(rows, entries):
            self.assertEqual(row["date"], entry.date.isoformat())
            self.assertEqual(row["platform"], entry.platform)
            self.assertEqual(row["topic_id"], entry.topic_id)
            self.assertEqual(row["theme"], entry.theme)
            self.assertEqual(row["priority"], str(entry.priority))

    def test_csv_is_utf8_sig(self):
        entries = make_entries()
        with tempfile.TemporaryDirectory() as tmp:
            path = export_schedule_csv(entries, Path(tmp) / "schedule.csv")
            raw = path.read_bytes()
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
        self.assertIn("厨房收纳", raw.decode("utf-8-sig"))

    def test_csv_header(self):
        text = schedule_to_csv_text(make_entries())
        self.assertTrue(text.startswith("date,platform,topic_id,theme,angle,priority"))

    def test_markdown_calendar_shape(self):
        entries = make_entries()
        md = schedule_to_markdown(entries, title="Week 1")
        self.assertIn("# Week 1", md)
        self.assertIn("## 2026-01-05", md)
        self.assertIn(f"Total: {len(entries)} scheduled post(s).", md)
        for entry in entries:
            self.assertIn(entry.topic_id, md)

    def test_markdown_export_file(self):
        entries = make_entries()
        with tempfile.TemporaryDirectory() as tmp:
            path = export_schedule_markdown(entries, Path(tmp) / "calendar.md")
            content = path.read_text(encoding="utf-8")
        self.assertIn("Content calendar", content)

    def test_empty_schedule(self):
        self.assertIn("Total: 0 scheduled post(s).", schedule_to_markdown([]))
        self.assertEqual(schedule_to_csv_text([]).strip(), "date,platform,topic_id,theme,angle,priority")


if __name__ == "__main__":
    unittest.main()
