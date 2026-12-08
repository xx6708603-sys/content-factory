import tempfile
import unittest
from pathlib import Path

from content_factory.analytics import analyze, load_performance_csv, parse_performance_csv, render_analysis_markdown

CSV_TEXT = """date,platform,topic_id,angle,views,likes,comments,conversions
2026-01-05,tiktok,t1,how-to,1000,100,20,10
2026-01-06,tiktok,t2,how-to,3000,300,60,30
2026-01-07,instagram,t3,story,500,10,2,1
2026-01-08,x,t4,story,200,4,0,0
"""


class TestAnalytics(unittest.TestCase):
    def setUp(self):
        self.records = parse_performance_csv(CSV_TEXT)
        self.analysis = analyze(self.records)

    def test_parse_records(self):
        self.assertEqual(len(self.records), 4)
        self.assertEqual(self.records[0].views, 1000)
        self.assertEqual(self.records[0].engagement, 120)
        self.assertAlmostEqual(self.records[0].engagement_rate, 0.12)

    def test_platform_averages(self):
        tiktok = next(s for s in self.analysis.by_platform if s.key == "tiktok")
        self.assertEqual(tiktok.count, 2)
        self.assertEqual(tiktok.avg_views, 2000.0)
        self.assertEqual(tiktok.avg_likes, 200.0)
        self.assertEqual(tiktok.avg_conversions, 20.0)

    def test_angle_averages_and_order(self):
        how_to = next(s for s in self.analysis.by_angle if s.key == "how-to")
        story = next(s for s in self.analysis.by_angle if s.key == "story")
        self.assertGreater(how_to.avg_engagement_rate, story.avg_engagement_rate)
        self.assertEqual(self.analysis.by_angle[0].key, "how-to")

    def test_top_by_views(self):
        self.assertEqual(self.analysis.top_by_views[0].topic_id, "t2")
        self.assertEqual(self.analysis.top_by_views[0].views, 3000)

    def test_top_by_conversion_rate(self):
        # t1 and t2 both 1%; tie keeps input order after stable sort by rate.
        self.assertAlmostEqual(self.analysis.top_by_conversion_rate[0].conversion_rate, 0.01)

    def test_suggestions_grounded_in_data(self):
        text = " ".join(self.analysis.suggestions)
        self.assertIn("how-to", text)
        self.assertIn("tiktok", text)
        self.assertTrue(any("Weight the 'how-to' angle higher" in s for s in self.analysis.suggestions))

    def test_missing_columns_raise(self):
        with self.assertRaises(ValueError):
            parse_performance_csv("platform,views\ntiktok,10\n")

    def test_load_from_file_utf8_sig(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "perf.csv"
            path.write_text(CSV_TEXT, encoding="utf-8-sig")
            records = load_performance_csv(path)
        self.assertEqual(len(records), 4)

    def test_empty_analysis_suggestion(self):
        empty = analyze([])
        self.assertEqual(empty.total_records, 0)
        self.assertIn("Not enough data", empty.suggestions[0])

    def test_render_markdown(self):
        md = render_analysis_markdown(self.analysis)
        self.assertIn("## By platform", md)
        self.assertIn("## Next-cycle topic suggestions", md)
        self.assertIn("| tiktok | 2 | 2000.0 |", md)


if __name__ == "__main__":
    unittest.main()
