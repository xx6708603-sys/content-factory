"""Short-video storyboard templates (15/30/60 seconds), UGC ad structure."""
from __future__ import annotations

from dataclasses import dataclass, field

from .topics import Topic

AI_DISCLOSURE_LINE = "AI-generated content must be disclosed: add the platform's AI label and a spoken/written disclosure."
SELLING_POINT_PLACEHOLDER = "[Insert your verified selling point here — template must not invent claims.]"

# UGC ad structure: hook -> pain -> demo -> benefit -> CTA
UGC_DURATIONS: dict[int, list[tuple[str, int]]] = {
    15: [("hook", 3), ("pain", 3), ("demo", 4), ("benefit", 3), ("cta", 2)],
    30: [("hook", 5), ("pain", 6), ("demo", 9), ("benefit", 6), ("cta", 4)],
    60: [("hook", 8), ("pain", 12), ("demo", 20), ("benefit", 12), ("cta", 8)],
}

SEGMENT_TEMPLATES = {
    "hook": ("Creator faces camera, product/problem in frame", "Stop — if {theme} frustrates you, watch this.", "hard cut"),
    "pain": ("Show the everyday problem up close", "This is the part nobody warns you about.", "match cut"),
    "demo": ("Hands-on demo of the {angle} approach, step by step", "Here is exactly how I do it.", "jump cut"),
    "benefit": ("Show the result; on-screen text lists the selling point", "{selling_point}", "slow zoom"),
    "cta": ("Creator to camera, product in hand", "Link is below — check the details before you buy.", "fade out"),
}


@dataclass
class Shot:
    shot_no: int
    segment: str
    duration: int
    visual: str
    dialogue: str
    subtitle: str
    transition: str


@dataclass
class Storyboard:
    topic_id: str
    theme: str
    total_seconds: int
    structure: str
    shots: list[Shot]
    compliance_notes: list[str] = field(default_factory=list)

    @property
    def total_duration(self) -> int:
        return sum(s.duration for s in self.shots)

    def to_markdown(self) -> str:
        lines = [
            f"# Storyboard: {self.theme} ({self.total_seconds}s, {self.structure})",
            "",
            "| Shot | Segment | Duration (s) | Visual | Dialogue | Subtitle | Transition |",
            "|---|---|---|---|---|---|---|",
        ]
        for s in self.shots:
            lines.append(
                f"| {s.shot_no} | {s.segment} | {s.duration} | {s.visual} | {s.dialogue} | {s.subtitle} | {s.transition} |"
            )
        lines.append("")
        lines.append("Compliance:")
        for note in self.compliance_notes:
            lines.append(f"- {note}")
        return "\n".join(lines)


def generate_storyboard(topic: Topic, duration_seconds: int = 30, structure: str = "ugc_ad") -> Storyboard:
    if duration_seconds not in UGC_DURATIONS:
        raise ValueError(f"duration must be one of {sorted(UGC_DURATIONS)}, got {duration_seconds}")
    if structure != "ugc_ad":
        raise ValueError("only the 'ugc_ad' structure (hook-pain-demo-benefit-CTA) is supported")
    selling_point = "; ".join(topic.selling_points) if topic.selling_points else SELLING_POINT_PLACEHOLDER
    shots: list[Shot] = []
    for index, (segment, seconds) in enumerate(UGC_DURATIONS[duration_seconds], start=1):
        visual_t, dialogue_t, transition = SEGMENT_TEMPLATES[segment]
        visual = visual_t.format(theme=topic.theme, angle=topic.angle or "practical", selling_point=selling_point)
        dialogue = dialogue_t.format(theme=topic.theme, angle=topic.angle or "practical", selling_point=selling_point)
        subtitle = dialogue if len(dialogue) <= 60 else dialogue[:57] + "…"
        shots.append(Shot(index, segment, seconds, visual, dialogue, subtitle, transition))
    notes = [
        AI_DISCLOSURE_LINE,
        "Selling points come only from user-provided topic fields; verify every claim before filming.",
        "Template-generated draft — requires human polish before publishing.",
    ]
    return Storyboard(topic.id, topic.theme, duration_seconds, structure, shots, notes)
