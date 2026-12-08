"""Duplicate detection via character n-gram Jaccard similarity (self-implemented)."""
from __future__ import annotations

import re
from dataclasses import dataclass


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def char_ngrams(text: str, n: int = 3) -> set[str]:
    if n < 1:
        raise ValueError("n must be >= 1")
    text = normalize(text)
    if len(text) < n:
        return {text} if text else set()
    return {text[i : i + n] for i in range(len(text) - n + 1)}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def similarity(text1: str, text2: str, n: int = 3) -> float:
    return jaccard(char_ngrams(text1, n), char_ngrams(text2, n))


@dataclass
class DuplicatePair:
    id1: str
    id2: str
    score: float


def find_duplicates(items: list[tuple[str, str]], threshold: float = 0.6, n: int = 3) -> list[DuplicatePair]:
    """items: list of (id, text). Returns pairs at or above threshold, highest first."""
    if not 0.0 <= threshold <= 1.0:
        raise ValueError("threshold must be between 0 and 1")
    pairs: list[DuplicatePair] = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            score = similarity(items[i][1], items[j][1], n=n)
            if score >= threshold:
                pairs.append(DuplicatePair(items[i][0], items[j][0], round(score, 4)))
    return sorted(pairs, key=lambda p: -p.score)


def find_topic_duplicates(topics, threshold: float = 0.6, n: int = 3) -> list[DuplicatePair]:
    return find_duplicates([(t.id, t.text_for_dedupe) for t in topics], threshold=threshold, n=n)
