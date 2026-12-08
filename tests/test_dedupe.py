import unittest

from content_factory.dedupe import char_ngrams, find_duplicates, find_topic_duplicates, jaccard, similarity
from content_factory.topics import Topic


class TestDedupe(unittest.TestCase):
    def test_identical_texts_score_one(self):
        self.assertEqual(similarity("small kitchen storage tips", "small kitchen storage tips"), 1.0)

    def test_disjoint_texts_score_low(self):
        self.assertLess(similarity("aaaa bbbb", "zzzz yyyy"), 0.2)

    def test_similar_texts_score_high(self):
        score = similarity("small kitchen storage ideas", "small kitchen storage idea")
        self.assertGreater(score, 0.6)

    def test_jaccard_basics(self):
        self.assertEqual(jaccard(set(), set()), 1.0)
        self.assertEqual(jaccard({"a"}, set()), 0.0)
        self.assertEqual(jaccard({"a", "b"}, {"b", "c"}), 1 / 3)

    def test_ngram_size(self):
        self.assertEqual(char_ngrams("abcd", 2), {"ab", "bc", "cd"})
        self.assertEqual(char_ngrams("ab", 3), {"ab"})
        self.assertEqual(char_ngrams("", 3), set())

    def test_find_duplicates_threshold(self):
        items = [
            ("a", "small kitchen storage ideas for renters"),
            ("b", "small kitchen storage ideas for renters!"),
            ("c", "how to train a puppy at home"),
        ]
        pairs = find_duplicates(items, threshold=0.6)
        self.assertEqual(len(pairs), 1)
        self.assertEqual((pairs[0].id1, pairs[0].id2), ("a", "b"))
        self.assertGreaterEqual(pairs[0].score, 0.6)

    def test_threshold_configurable(self):
        items = [("a", "kitchen storage ideas"), ("b", "kitchen storage tips")]
        self.assertEqual(find_duplicates(items, threshold=0.99), [])
        self.assertTrue(find_duplicates(items, threshold=0.1))

    def test_invalid_threshold_raises(self):
        with self.assertRaises(ValueError):
            find_duplicates([("a", "x")], threshold=1.5)

    def test_topic_duplicates(self):
        topics = [
            Topic(id="t1", theme="small kitchen storage", angle="how-to"),
            Topic(id="t2", theme="small kitchen storage", angle="how-to"),
            Topic(id="t3", theme="balcony gardening", angle="story"),
        ]
        pairs = find_topic_duplicates(topics, threshold=0.6)
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0].score, 1.0)


if __name__ == "__main__":
    unittest.main()
