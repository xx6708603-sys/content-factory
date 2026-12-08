"""content_factory: template-based batch social-content planning.

Topic pool -> schedule -> per-platform variants -> storyboards -> export ->
performance analysis. All copy is template-generated and needs human polish.
"""
from .analytics import analyze, load_performance_csv, parse_performance_csv
from .dedupe import find_duplicates, find_topic_duplicates, similarity
from .export import export_schedule_csv, export_schedule_markdown, schedule_to_markdown
from .platforms import PLATFORM_RULES, generate_variant, generate_variants
from .scheduler import SchedulerConfig, generate_schedule
from .storyboard import generate_storyboard
from .topics import Topic, TopicPool, load_topics_json

__version__ = "0.1.0"

__all__ = [
    "PLATFORM_RULES",
    "SchedulerConfig",
    "Topic",
    "TopicPool",
    "__version__",
    "analyze",
    "export_schedule_csv",
    "export_schedule_markdown",
    "find_duplicates",
    "find_topic_duplicates",
    "generate_schedule",
    "generate_storyboard",
    "generate_variant",
    "generate_variants",
    "load_performance_csv",
    "load_topics_json",
    "parse_performance_csv",
    "schedule_to_markdown",
    "similarity",
]
