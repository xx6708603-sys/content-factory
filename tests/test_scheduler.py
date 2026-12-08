import random
import unittest
from datetime import date, timedelta

from content_factory.scheduler import SchedulerConfig, generate_schedule
from content_factory.topics import Topic, TopicPool

PLATFORMS = ("tiktok", "instagram", "x", "linkedin", "youtube_shorts")


def make_pool(n=12):
    return TopicPool([
        Topic(id=f"t{i}", theme=f"theme {i}", angle="how-to", platforms=list(PLATFORMS), priority=(i % 5) + 1)
        for i in range(n)
    ])


class TestScheduler(unittest.TestCase):
    def test_posts_per_week_count(self):
        entries = generate_schedule(make_pool(), SchedulerConfig(date(2026, 1, 5), days=7, posts_per_week=5, platforms=PLATFORMS))
        self.assertEqual(len(entries), 5)

    def test_two_weeks(self):
        entries = generate_schedule(make_pool(20), SchedulerConfig(date(2026, 1, 5), days=14, posts_per_week=5, platforms=PLATFORMS))
        self.assertEqual(len(entries), 10)

    def test_no_topic_reuse_and_no_conflicts(self):
        entries = generate_schedule(make_pool(), SchedulerConfig(date(2026, 1, 5), days=7, posts_per_week=5, platforms=PLATFORMS))
        ids = [e.topic_id for e in entries]
        self.assertEqual(len(ids), len(set(ids)))
        slots = [(e.date, e.platform, e.topic_id) for e in entries]
        self.assertEqual(len(slots), len(set(slots)))

    def test_used_topics_avoided(self):
        pool = make_pool()
        pool.mark_used("t4")  # priority 5 topic
        entries = generate_schedule(pool, SchedulerConfig(date(2026, 1, 5), days=7, posts_per_week=5, platforms=PLATFORMS))
        self.assertNotIn("t4", [e.topic_id for e in entries])

    def test_platform_rotation(self):
        entries = generate_schedule(make_pool(), SchedulerConfig(date(2026, 1, 5), days=7, posts_per_week=5, platforms=PLATFORMS))
        self.assertEqual([e.platform for e in entries], list(PLATFORMS))

    def test_dates_within_range_and_sorted(self):
        start = date(2026, 1, 5)
        entries = generate_schedule(make_pool(20), SchedulerConfig(start, days=14, posts_per_week=5, platforms=PLATFORMS))
        for e in entries:
            self.assertTrue(start <= e.date < start + timedelta(days=14))
        self.assertEqual([e.date for e in entries], sorted(e.date for e in entries))

    def test_priority_order_first_pick(self):
        pool = TopicPool([
            Topic(id="low", theme="low", angle="how-to", platforms=["x"], priority=1),
            Topic(id="high", theme="high", angle="how-to", platforms=["x"], priority=5),
        ])
        entries = generate_schedule(pool, SchedulerConfig(date(2026, 1, 5), days=7, posts_per_week=1, platforms=("x",)))
        self.assertEqual(entries[0].topic_id, "high")

    def test_pool_exhaustion_stops(self):
        entries = generate_schedule(make_pool(2), SchedulerConfig(date(2026, 1, 5), days=7, posts_per_week=5, platforms=PLATFORMS))
        self.assertEqual(len(entries), 2)

    def test_daily_frequency(self):
        entries = generate_schedule(make_pool(20), SchedulerConfig(date(2026, 1, 5), days=7, posts_per_week=7, platforms=PLATFORMS))
        self.assertEqual(len(entries), 7)
        self.assertEqual(len({e.date for e in entries}), 7)

    def test_randomised_pools_have_no_conflicts(self):
        rng = random.Random(20260105)
        for trial in range(30):
            n = rng.randint(3, 25)
            topics = []
            for i in range(n):
                plats = rng.sample(PLATFORMS, rng.randint(1, len(PLATFORMS)))
                status = rng.choice(["approved", "idea", "used"])
                topics.append(Topic(id=f"r{trial}-{i}", theme=f"random theme {trial} {i}", angle="how-to",
                                    platforms=plats, priority=rng.randint(1, 5), status=status))
            pool = TopicPool(topics)
            days = rng.choice([7, 14, 21])
            per_week = rng.randint(1, 7)
            config = SchedulerConfig(date(2026, 1, 5), days=days, posts_per_week=per_week, platforms=PLATFORMS)
            entries = generate_schedule(pool, config)
            # No topic scheduled twice.
            ids = [e.topic_id for e in entries]
            self.assertEqual(len(ids), len(set(ids)), f"trial {trial}")
            # No used topic scheduled.
            used_ids = {t.id for t in topics if t.status == "used"}
            self.assertTrue(set(ids).isdisjoint(used_ids), f"trial {trial}")
            # Every entry's platform is supported by its topic.
            by_id = {t.id: t for t in topics}
            for e in entries:
                self.assertIn(e.platform, by_id[e.topic_id].platforms, f"trial {trial}")
            # Dates within range, count within frequency bound.
            self.assertLessEqual(len(entries), (days // 7 + 1) * per_week)
            for e in entries:
                self.assertTrue(date(2026, 1, 5) <= e.date < date(2026, 1, 5) + timedelta(days=days))


if __name__ == "__main__":
    unittest.main()
