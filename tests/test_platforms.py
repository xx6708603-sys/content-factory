import unittest

from content_factory.platforms import PLATFORM_RULES, generate_variant, generate_variants
from content_factory.topics import Topic

TOPIC = Topic(
    id="kitchen-1",
    theme="small kitchen storage",
    angle="how-to",
    platforms=["tiktok", "instagram", "x", "linkedin", "youtube_shorts"],
    priority=5,
    selling_points=["stackable bamboo boxes", "fits a 30 cm shelf"],
)


class TestPlatforms(unittest.TestCase):
    def test_all_platforms_covered(self):
        for name in ("tiktok", "reels", "instagram", "x", "linkedin", "youtube_shorts"):
            self.assertIn(name, PLATFORM_RULES)

    def test_x_within_280(self):
        variant = generate_variant(TOPIC, "x")
        self.assertLessEqual(variant.char_count, 280)
        self.assertLessEqual(len(variant.full_text), 280)

    def test_x_long_topic_still_within_280(self):
        long_topic = Topic(id="long", theme="an extremely long theme about organising every corner of a tiny apartment kitchen",
                           angle="how-to", selling_points=["a very long selling point " * 10])
        variant = generate_variant(long_topic, "x")
        self.assertLessEqual(len(variant.full_text), 280)

    def test_hashtag_counts_within_rules(self):
        for name, rule in PLATFORM_RULES.items():
            variant = generate_variant(TOPIC, name)
            count = variant.full_text.count("#")
            self.assertLessEqual(count, rule.hashtag_max, name)

    def test_instagram_has_hashtag_block(self):
        variant = generate_variant(TOPIC, "instagram")
        self.assertTrue(variant.hashtags)
        self.assertTrue(all(h.startswith("#") for h in variant.hashtags))

    def test_youtube_shorts_title_limit(self):
        variant = generate_variant(TOPIC, "youtube_shorts")
        self.assertLessEqual(len(variant.title), 100)
        self.assertTrue(variant.title)

    def test_tiktok_is_script_shaped(self):
        variant = generate_variant(TOPIC, "tiktok")
        self.assertIn("[0-3s Hook]", variant.body)
        self.assertIn("CTA", variant.body)

    def test_linkedin_is_longer_than_x(self):
        self.assertGreater(generate_variant(TOPIC, "linkedin").char_count, generate_variant(TOPIC, "x").char_count)

    def test_selling_points_come_from_topic(self):
        variant = generate_variant(TOPIC, "instagram")
        self.assertIn("stackable bamboo boxes", variant.full_text)

    def test_missing_selling_points_use_placeholder_not_invention(self):
        bare = Topic(id="bare", theme="desk setup", angle="story")
        variant = generate_variant(bare, "instagram")
        self.assertIn("do not invent claims", variant.full_text)

    def test_disclaimer_present(self):
        for variant in generate_variants(TOPIC):
            self.assertIn("Template-generated", variant.disclaimer)
            self.assertIn("human polish", variant.disclaimer)

    def test_unknown_platform_raises(self):
        with self.assertRaises(ValueError):
            generate_variant(TOPIC, "myspace")

    def test_char_limits_respected(self):
        for name, rule in PLATFORM_RULES.items():
            variant = generate_variant(TOPIC, name)
            self.assertLessEqual(variant.char_count, rule.char_limit, name)


if __name__ == "__main__":
    unittest.main()
