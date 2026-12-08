"""Multi-platform copy variants generated from templates.

Everything here is template-based: hook sentence banks and structure
templates filled with topic fields. The output is a draft scaffold and is
labelled as template-generated; it is not AI-written copy and needs human
polish before publishing.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .topics import Topic

TEMPLATE_DISCLAIMER = "Template-generated draft — requires human polish before publishing. Not AI-written copy."


@dataclass(frozen=True)
class PlatformRule:
    name: str
    char_limit: int
    title_limit: int
    hashtag_max: int
    hashtag_style: str  # e.g. "#tag", "inline", "trailing block"
    title_style: str
    cta_position: str  # "end", "pinned comment", "description"
    content_type: str


PLATFORM_RULES: dict[str, PlatformRule] = {
    "tiktok": PlatformRule("tiktok", 2200, 0, 5, "trailing block", "spoken hook, no title", "end of caption", "short-video script"),
    "reels": PlatformRule("reels", 2200, 0, 5, "trailing block", "spoken hook, no title", "end of caption", "short-video script"),
    "instagram": PlatformRule("instagram", 2200, 0, 10, "trailing block", "first line is the hook", "end of caption", "photo/carousel caption"),
    "x": PlatformRule("x", 280, 0, 2, "inline", "no title, single post", "final sentence", "short post"),
    "linkedin": PlatformRule("linkedin", 3000, 0, 5, "trailing block", "professional opening line", "closing paragraph", "long-form post"),
    "youtube_shorts": PlatformRule("youtube_shorts", 5000, 100, 3, "trailing block", "searchable title <= 100 chars", "description", "short video title + description"),
}

HOOK_TEMPLATES = [
    "Stop scrolling if {theme} is on your list.",
    "Nobody talks about this side of {theme}.",
    "I tested {theme} for a week — here is what changed.",
    "3 mistakes people make with {theme} (and the fix).",
    "POV: you finally get {theme} right.",
    "The {angle} approach to {theme}, explained simply.",
]

ANGLE_STRUCTURES = {
    "how-to": ["Hook", "Problem", "Step-by-step", "Result", "CTA"],
    "mistakes": ["Hook", "Common mistakes", "Fixes", "Result", "CTA"],
    "story": ["Hook", "Situation", "Turning point", "Lesson", "CTA"],
    "comparison": ["Hook", "Option A", "Option B", "Verdict", "CTA"],
    "default": ["Hook", "Context", "Key points", "Takeaway", "CTA"],
}


@dataclass
class Variant:
    platform: str
    title: str
    body: str
    hashtags: list[str]
    cta: str
    disclaimer: str = TEMPLATE_DISCLAIMER

    @property
    def full_text(self) -> str:
        parts = []
        if self.title:
            parts.append(self.title)
        parts.append(self.body)
        if self.cta:
            parts.append(self.cta)
        if self.hashtags:
            parts.append(" ".join(self.hashtags))
        return "\n\n".join(p for p in parts if p)

    @property
    def char_count(self) -> int:
        return len(self.full_text)


def _slug_words(text: str) -> list[str]:
    words = re.findall(r"[A-Za-z0-9]+", text.lower())
    stop = {"the", "a", "an", "for", "and", "with", "your", "you", "to", "of", "in", "on"}
    return [w for w in words if w not in stop and len(w) > 2]


def make_hashtags(topic: Topic, rule: PlatformRule) -> list[str]:
    words = _slug_words(topic.theme) + _slug_words(topic.angle)
    seen: list[str] = []
    for w in words:
        tag = f"#{w}"
        if tag not in seen:
            seen.append(tag)
    return seen[: rule.hashtag_max]


def _hook(topic: Topic) -> str:
    if topic.hook_seed:
        return topic.hook_seed
    # Stable across runs (Python's hash() is randomised per process for str).
    template = HOOK_TEMPLATES[sum(topic.id.encode("utf-8")) % len(HOOK_TEMPLATES)]
    return template.format(theme=topic.theme, angle=topic.angle or "practical")


def _selling_point_line(topic: Topic) -> str:
    if topic.selling_points:
        return "; ".join(topic.selling_points)
    return "[Add your verified selling point here — do not invent claims.]"


def _truncate(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    cut = text[: max(0, limit - 1)].rstrip()
    return cut + "…"


def generate_variant(topic: Topic, platform: str) -> Variant:
    platform = platform.lower()
    if platform not in PLATFORM_RULES:
        raise ValueError(f"unknown platform {platform!r}; supported: {sorted(PLATFORM_RULES)}")
    rule = PLATFORM_RULES[platform]
    hook = _hook(topic)
    hashtags = make_hashtags(topic, rule)
    points = _selling_point_line(topic)
    structure = ANGLE_STRUCTURES.get(topic.angle.lower(), ANGLE_STRUCTURES["default"])
    cta = "Save this for later and follow for the next part."

    if platform in ("tiktok", "reels"):
        body = (
            f"[0-3s Hook] {hook}\n"
            f"[3-10s Problem] Most people approach {topic.theme} the hard way.\n"
            f"[10-25s Demo] Show the {topic.angle or 'practical'} way, step by step.\n"
            f"[25-35s Proof] {points}\n"
            f"[35-40s CTA] {cta}"
        )
        variant = Variant(platform, "", body, hashtags, "")
    elif platform == "instagram":
        body = (
            f"{hook}\n\n"
            f"Here is the {topic.angle or 'practical'} take on {topic.theme}:\n"
            f"1) Start with the basics.\n2) {points}\n3) Keep it consistent for a week.\n\n"
            f"Structure used: {' → '.join(structure)}."
        )
        variant = Variant(platform, "", body, hashtags, cta)
    elif platform == "x":
        base = f"{hook} {points}"
        tags = " ".join(hashtags)
        text = base
        if tags:
            text = f"{base} {tags}"
        text = _truncate(text, rule.char_limit)
        # If truncation cut into hashtags, drop hashtags and keep clean text.
        if len(text) > rule.char_limit:
            text = _truncate(base, rule.char_limit)
        variant = Variant(platform, "", text, [], "")
        # full_text == body for X; hashtags are inline already.
        variant.hashtags = []
        return variant
    elif platform == "linkedin":
        body = (
            f"{hook}\n\n"
            f"In our work on {topic.theme}, one pattern keeps repeating: people optimise the "
            f"visible details and skip the fundamentals.\n\n"
            f"Our {topic.angle or 'practical'} approach:\n"
            f"- Start from the real constraint, not the trend.\n"
            f"- {points}\n"
            f"- Measure for a week before changing anything else.\n\n"
            f"The takeaway: small, consistent systems beat occasional big efforts."
        )
        variant = Variant(platform, "", body, hashtags, "What has worked in your experience? Share it in the comments.")
    else:  # youtube_shorts
        title = _truncate(f"{topic.theme}: {topic.angle or 'quick guide'} in 60 seconds", rule.title_limit)
        body = (
            f"{hook}\n\n{points}\n\n"
            f"Chapters: 0:00 Hook · 0:10 Demo · 0:40 Result\n"
            f"AI-generated or AI-assisted content must be disclosed per platform policy."
        )
        variant = Variant(platform, title, body, hashtags, "Subscribe for the next episode.")

    if variant.char_count > rule.char_limit:
        variant.body = _truncate(variant.body, max(0, rule.char_limit - len(variant.title) - len(variant.cta) - len(" ".join(variant.hashtags)) - 10))
    return variant


def generate_variants(topic: Topic, platforms: list[str] | None = None) -> list[Variant]:
    targets = platforms or topic.platforms or list(PLATFORM_RULES)
    return [generate_variant(topic, p) for p in targets]
