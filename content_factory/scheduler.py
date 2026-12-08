"""Calendar scheduling: frequency rules, platform rotation, no reused topics."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from .topics import TopicPool


@dataclass
class ScheduleEntry:
    date: date
    platform: str
    topic_id: str
    theme: str
    angle: str
    priority: int

    def to_row(self) -> dict[str, str]:
        return {
            "date": self.date.isoformat(),
            "platform": self.platform,
            "topic_id": self.topic_id,
            "theme": self.theme,
            "angle": self.angle,
            "priority": str(self.priority),
        }


@dataclass
class SchedulerConfig:
    start_date: date
    days: int = 7
    posts_per_week: int = 5
    platforms: tuple[str, ...] = ("tiktok", "instagram", "x", "linkedin", "youtube_shorts")
    avoid_used: bool = True
    allow_topic_reuse: bool = False

    def __post_init__(self) -> None:
        if self.days < 1:
            raise ValueError("days must be >= 1")
        if self.posts_per_week < 1:
            raise ValueError("posts_per_week must be >= 1")
        if not self.platforms:
            raise ValueError("at least one platform is required")
        self.platforms = tuple(p.lower() for p in self.platforms)


def _slot_dates(config: SchedulerConfig) -> list[date]:
    """Distribute posts_per_week evenly across each 7-day block."""
    slots: list[date] = []
    remaining = config.days
    block_start = config.start_date
    while remaining > 0:
        block_len = min(7, remaining)
        count = min(config.posts_per_week, block_len * max(1, config.posts_per_week // 7 + 1))
        # For posts_per_week <= 7: spread across distinct days.
        # For > 7: allow multiple slots per day, evenly spaced.
        if config.posts_per_week <= 7:
            count = min(config.posts_per_week, block_len)
            offsets = sorted({(i * block_len) // count for i in range(count)}) if count else []
            # If rounding collapsed offsets (small blocks), fill sequentially.
            while len(offsets) < count:
                for cand in range(block_len):
                    if cand not in offsets:
                        offsets.append(cand)
                        break
                offsets.sort()
            slots.extend(block_start + timedelta(days=o) for o in offsets[:count])
        else:
            per_day = config.posts_per_week // 7
            extra = config.posts_per_week % 7
            for d in range(block_len):
                n = per_day + (1 if d < extra else 0)
                slots.extend([block_start + timedelta(days=d)] * n)
        remaining -= block_len
        block_start += timedelta(days=block_len)
    return slots


def generate_schedule(pool: TopicPool, config: SchedulerConfig) -> list[ScheduleEntry]:
    """Generate a schedule.

    Rules:
    - Slots follow the frequency rule (posts_per_week spread over each week).
    - Platforms rotate in the configured order.
    - Topics already marked ``used``/``archived`` are skipped when
      ``avoid_used`` is True.
    - A topic is scheduled at most once unless ``allow_topic_reuse``.
    - Higher-priority topics are picked first.
    """
    slots = _slot_dates(config)
    entries: list[ScheduleEntry] = []
    scheduled_ids: set[str] = set()
    rotation = list(config.platforms)
    rotation_index = 0

    def pick(platform: str):
        candidates = pool.available(platform) if config.avoid_used else sorted(
            [t for t in pool.all() if not t.platforms or platform in t.platforms],
            key=lambda t: (-t.priority, t.id),
        )
        for topic in candidates:
            if not config.allow_topic_reuse and topic.id in scheduled_ids:
                continue
            return topic
        return None

    for slot_date in slots:
        chosen = None
        chosen_platform = None
        # Try platforms in rotation order starting at rotation_index.
        for step in range(len(rotation)):
            platform = rotation[(rotation_index + step) % len(rotation)]
            topic = pick(platform)
            if topic is not None:
                chosen, chosen_platform = topic, platform
                rotation_index = (rotation_index + step + 1) % len(rotation)
                break
        if chosen is None:
            break  # pool exhausted
        scheduled_ids.add(chosen.id)
        entries.append(ScheduleEntry(
            date=slot_date,
            platform=chosen_platform,
            topic_id=chosen.id,
            theme=chosen.theme,
            angle=chosen.angle,
            priority=chosen.priority,
        ))
    return entries
