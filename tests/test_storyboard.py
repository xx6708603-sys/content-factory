import unittest

from content_factory.storyboard import AI_DISCLOSURE_LINE, generate_storyboard
from content_factory.topics import Topic

TOPIC = Topic(id="lamp-1", theme="foldable desk lamp", angle="how-to",
              selling_points=["folds flat for storage"])


class TestStoryboard(unittest.TestCase):
    def test_durations_sum_to_total(self):
        for total in (15, 30, 60):
            board = generate_storyboard(TOPIC, total)
            self.assertEqual(board.total_duration, total)
            self.assertEqual(sum(s.duration for s in board.shots), total)

    def test_ugc_structure_order(self):
        board = generate_storyboard(TOPIC, 30)
        self.assertEqual([s.segment for s in board.shots], ["hook", "pain", "demo", "benefit", "cta"])

    def test_shot_fields_present(self):
        board = generate_storyboard(TOPIC, 60)
        for shot in board.shots:
            self.assertTrue(shot.visual)
            self.assertTrue(shot.dialogue)
            self.assertTrue(shot.subtitle)
            self.assertTrue(shot.transition)
            self.assertGreater(shot.duration, 0)
        self.assertEqual([s.shot_no for s in board.shots], [1, 2, 3, 4, 5])

    def test_selling_point_only_from_topic(self):
        board = generate_storyboard(TOPIC, 30)
        benefit = board.shots[3]
        self.assertIn("folds flat for storage", benefit.dialogue)

    def test_missing_selling_point_placeholder(self):
        bare = Topic(id="bare", theme="mug", angle="story")
        board = generate_storyboard(bare, 15)
        self.assertIn("verified selling point", board.shots[3].dialogue)
        self.assertIn("must not invent claims", board.shots[3].dialogue)

    def test_ai_disclosure_line_present(self):
        board = generate_storyboard(TOPIC, 30)
        self.assertIn(AI_DISCLOSURE_LINE, board.compliance_notes)
        self.assertIn("AI-generated content must be disclosed", board.to_markdown())

    def test_invalid_duration_raises(self):
        with self.assertRaises(ValueError):
            generate_storyboard(TOPIC, 45)

    def test_markdown_table_shape(self):
        md = generate_storyboard(TOPIC, 15).to_markdown()
        self.assertIn("| Shot | Segment | Duration (s) |", md)
        self.assertEqual(md.count("| hook |"), 1)


if __name__ == "__main__":
    unittest.main()
