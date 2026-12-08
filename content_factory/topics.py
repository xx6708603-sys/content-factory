"""Topic pool: topics with theme, angle, target platforms, priority and status."""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path

VALID_STATUSES = ("idea", "approved", "scheduled", "used", "archived")


@dataclass
class Topic:
    id: str
    theme: str
    angle: str
    platforms: list[str] = field(default_factory=list)
    priority: int = 3  # 1 (low) .. 5 (high)
    status: str = "approved"
    selling_points: list[str] = field(default_factory=list)
    hook_seed: str = ""

    def __post_init__(self) -> None:
        if not self.id or not self.theme:
            raise ValueError("Topic requires a non-empty id and theme")
        if self.status not in VALID_STATUSES:
            raise ValueError(f"status must be one of {VALID_STATUSES}, got {self.status!r}")
        if not 1 <= self.priority <= 5:
            raise ValueError("priority must be between 1 and 5")
        self.platforms = [p.strip().lower() for p in self.platforms if p.strip()]

    @property
    def text_for_dedupe(self) -> str:
        return f"{self.theme} {self.angle} {self.hook_seed}".strip()

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Topic":
        return cls(
            id=str(data["id"]),
            theme=str(data["theme"]),
            angle=str(data.get("angle", "")),
            platforms=list(data.get("platforms", [])),
            priority=int(data.get("priority", 3)),
            status=str(data.get("status", "approved")),
            selling_points=list(data.get("selling_points", [])),
            hook_seed=str(data.get("hook_seed", "")),
        )


class TopicPool:
    """An ordered collection of topics."""

    def __init__(self, topics: list[Topic] | None = None) -> None:
        self._topics: dict[str, Topic] = {}
        for topic in topics or []:
            self.add(topic)

    def add(self, topic: Topic) -> None:
        if topic.id in self._topics:
            raise ValueError(f"duplicate topic id: {topic.id}")
        self._topics[topic.id] = topic

    def get(self, topic_id: str) -> Topic:
        return self._topics[topic_id]

    def all(self) -> list[Topic]:
        return list(self._topics.values())

    def __len__(self) -> int:
        return len(self._topics)

    def __iter__(self):
        return iter(self._topics.values())

    def available(self, platform: str | None = None) -> list[Topic]:
        """Topics eligible for scheduling: not used/archived, optionally matching a platform."""
        result = [t for t in self._topics.values() if t.status not in ("used", "archived")]
        if platform is not None:
            platform = platform.lower()
            result = [t for t in result if not t.platforms or platform in t.platforms]
        return sorted(result, key=lambda t: (-t.priority, t.id))

    def mark_used(self, topic_id: str) -> None:
        self._topics[topic_id].status = "used"

    def by_status(self, status: str) -> list[Topic]:
        return [t for t in self._topics.values() if t.status == status]


def load_topics_json(path: str | Path) -> TopicPool:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("topics", [])
    return TopicPool([Topic.from_dict(item) for item in data])


def save_topics_json(pool: TopicPool, path: str | Path) -> None:
    payload = {"topics": [t.to_dict() for t in pool.all()]}
    Path(path).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
