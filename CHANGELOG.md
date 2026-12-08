# Changelog

## 0.1.0 — 2026-12-08

Initial release.

- Topic pool (`topics.py`): theme, angle, target platforms, priority, status,
  user-verified selling points; JSON load/save.
- Scheduler (`scheduler.py`): posts-per-week frequency spread over each week,
  platform rotation, used topics avoided, no topic reuse by default.
- Platform variants (`platforms.py`): TikTok/Reels script-style captions,
  Instagram captions with hashtags, X posts capped at 280 characters,
  LinkedIn long-form posts, YouTube Shorts title + description. All output is
  template-generated and labelled as requiring human polish.
- Storyboards (`storyboard.py`): 15/30/60-second shot tables with the UGC ad
  structure (hook → pain → demo → benefit → CTA), AI-disclosure compliance
  line, and selling points taken only from user-provided fields.
- Dedupe (`dedupe.py`): character n-gram Jaccard similarity with a
  configurable threshold.
- Export (`export.py`): schedule CSV (utf-8-sig) and Markdown calendar.
- Analytics (`analytics.py`): performance CSV import, per-platform and
  per-angle averages, top lists, and rule-based next-cycle suggestions.
- CLI (`cli.py`): `plan`, `variants`, `storyboard`, `export`, `analyze`.
