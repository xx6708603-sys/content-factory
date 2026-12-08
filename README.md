# content-factory

Template-based batch social-content planning for creators and small brands:
a topic pool, a calendar scheduler, per-platform copy variants, short-video
storyboards, duplicate detection, CSV/Markdown export, and performance
analysis with next-cycle topic suggestions. Zero dependencies — Python 3.11+
standard library only.

## Use cases

- **Creators** batch-producing a week (or a month) of posts across TikTok,
  Reels, Instagram, X, LinkedIn and YouTube Shorts from one topic list.
- **Small brands and shops** that need a repeatable pipeline: plan topics,
  generate platform-shaped drafts, film from a storyboard, then feed last
  week's numbers back in to decide what to make next.
- **Content services** (see "Monetisation integration" below) that sell
  content production and want a deterministic planning engine underneath.

Everything the tool writes is a **template-generated draft**. It gives you
structure, hooks and platform-correct shapes; a human still writes the final
words. It does not pretend to be AI-written copy.

## Install

```bash
git clone <your-fork-or-copy> content-factory
cd content-factory
pip install -e .          # optional; or just run from the repo root
python -m unittest discover -s tests
```

No third-party packages are required.

## Quick start

```bash
# 1. Plan a week from a topics file (see examples/topics.json)
python -m content_factory plan --topics examples/topics.json --start 2026-01-05 --days 7 --posts-per-week 5

# 2. Per-platform variants for one topic
python -m content_factory variants --theme "small kitchen storage" --angle how-to \
  --platforms x,instagram,tiktok --selling-points "stackable bamboo boxes;fits a 30 cm shelf"

# 3. A 30-second UGC storyboard
python -m content_factory storyboard --theme "foldable desk lamp" --angle how-to \
  --duration 30 --selling-points "folds flat for storage;USB-C charging"

# 4. Export the schedule
python -m content_factory export --topics examples/topics.json --format csv --out schedule.csv
python -m content_factory export --topics examples/topics.json --format markdown --out calendar.md

# 5. Analyse last week's results
python -m content_factory analyze --csv examples/performance.csv
```

Or use it as a library:

```python
from datetime import date
from content_factory import Topic, TopicPool, SchedulerConfig, generate_schedule, generate_variants

pool = TopicPool([Topic(id="nn-01", theme="small kitchen storage", angle="how-to",
                        platforms=["tiktok", "x"], priority=5,
                        selling_points=["stackable bamboo boxes"])])
entries = generate_schedule(pool, SchedulerConfig(start_date=date(2026, 1, 5), posts_per_week=5))
variants = generate_variants(pool.get("nn-01"))
```

### Topics file format

`examples/topics.json` shows the format: each topic has `id`, `theme`,
`angle`, `platforms`, `priority` (1–5), `status`
(`idea`/`approved`/`scheduled`/`used`/`archived`) and `selling_points`
(user-verified claims only).

### Performance CSV format

`date,platform,topic_id,angle,views,likes,comments,conversions` — see
`examples/performance.csv`.

## Example

`examples/demo.py` runs the full pipeline for NorthNest Home, a fictional
home-goods shop: a one-week schedule, per-platform variants, a 30-second
storyboard, CSV export, a duplicate check, and performance analysis with
next-cycle suggestions. Its real output (verbatim):

<!-- demo-output-start -->
```
=== 1. Weekly schedule (5 posts/week, platform rotation) ===
# NorthNest Home — week of 2026-01-05

## 2026-01-05

| Platform | Topic | Theme | Angle | Priority |
|---|---|---|---|---|
| tiktok | nn-01 | small kitchen storage | how-to | 5 |

## 2026-01-06

| Platform | Topic | Theme | Angle | Priority |
|---|---|---|---|---|
| instagram | nn-02 | foldable desk lamp | how-to | 5 |

## 2026-01-07

| Platform | Topic | Theme | Angle | Priority |
|---|---|---|---|---|
| x | nn-03 | entryway shoe clutter | mistakes | 4 |

## 2026-01-09

| Platform | Topic | Theme | Angle | Priority |
|---|---|---|---|---|
| linkedin | nn-05 | cable mess behind the desk | how-to | 4 |

## 2026-01-10

| Platform | Topic | Theme | Angle | Priority |
|---|---|---|---|---|
| youtube_shorts | nn-04 | balcony herb corner | story | 3 |

Total: 5 scheduled post(s).
=== 2. Per-platform variants for nn-01 ===
--- tiktok (351 chars) ---
[0-3s Hook] I tested small kitchen storage for a week — here is what changed.
[3-10s Problem] Most people approach small kitchen storage the hard way.
[10-25s Demo] Show the how-to way, step by step.
[25-35s Proof] stackable bamboo boxes; fits a 30 cm shelf
[35-40s CTA] Save this for later and follow for the next part.

#small #kitchen #storage #how
[Template-generated draft — requires human polish before publishing. Not AI-written copy.]

--- instagram (367 chars) ---
I tested small kitchen storage for a week — here is what changed.

Here is the how-to take on small kitchen storage:
1) Start with the basics.
2) stackable bamboo boxes; fits a 30 cm shelf
3) Keep it consistent for a week.

Structure used: Hook → Problem → Step-by-step → Result → CTA.

Save this for later and follow for the next part.

#small #kitchen #storage #how
[Template-generated draft — requires human polish before publishing. Not AI-written copy.]

--- x (124 chars) ---
I tested small kitchen storage for a week — here is what changed. stackable bamboo boxes; fits a 30 cm shelf #small #kitchen
[Template-generated draft — requires human polish before publishing. Not AI-written copy.]

--- linkedin (528 chars) ---
I tested small kitchen storage for a week — here is what changed.

In our work on small kitchen storage, one pattern keeps repeating: people optimise the visible details and skip the fundamentals.

Our how-to approach:
- Start from the real constraint, not the trend.
- stackable bamboo boxes; fits a 30 cm shelf
- Measure for a week before changing anything else.

The takeaway: small, consistent systems beat occasional big efforts.

What has worked in your experience? Share it in the comments.

#small #kitchen #storage #how
[Template-generated draft — requires human polish before publishing. Not AI-written copy.]

--- youtube_shorts (335 chars) ---
small kitchen storage: how-to in 60 seconds

I tested small kitchen storage for a week — here is what changed.

stackable bamboo boxes; fits a 30 cm shelf

Chapters: 0:00 Hook · 0:10 Demo · 0:40 Result
AI-generated or AI-assisted content must be disclosed per platform policy.

Subscribe for the next episode.

#small #kitchen #storage
[Template-generated draft — requires human polish before publishing. Not AI-written copy.]

=== 3. Storyboard: nn-02, 30 seconds, UGC ad structure ===
# Storyboard: foldable desk lamp (30s, ugc_ad)

| Shot | Segment | Duration (s) | Visual | Dialogue | Subtitle | Transition |
|---|---|---|---|---|---|---|
| 1 | hook | 5 | Creator faces camera, product/problem in frame | Stop — if foldable desk lamp frustrates you, watch this. | Stop — if foldable desk lamp frustrates you, watch this. | hard cut |
| 2 | pain | 6 | Show the everyday problem up close | This is the part nobody warns you about. | This is the part nobody warns you about. | match cut |
| 3 | demo | 9 | Hands-on demo of the how-to approach, step by step | Here is exactly how I do it. | Here is exactly how I do it. | jump cut |
| 4 | benefit | 6 | Show the result; on-screen text lists the selling point | folds flat for storage; USB-C charging | folds flat for storage; USB-C charging | slow zoom |
| 5 | cta | 4 | Creator to camera, product in hand | Link is below — check the details before you buy. | Link is below — check the details before you buy. | fade out |

Compliance:
- AI-generated content must be disclosed: add the platform's AI label and a spoken/written disclosure.
- Selling points come only from user-provided topic fields; verify every claim before filming.
- Template-generated draft — requires human polish before publishing.

=== 4. CSV export ===
date,platform,topic_id,theme,angle,priority
2026-01-05,tiktok,nn-01,small kitchen storage,how-to,5
2026-01-06,instagram,nn-02,foldable desk lamp,how-to,5
2026-01-07,x,nn-03,entryway shoe clutter,mistakes,4
2026-01-09,linkedin,nn-05,cable mess behind the desk,how-to,4
2026-01-10,youtube_shorts,nn-04,balcony herb corner,story,3
=== 5. Duplicate check (threshold 0.5) ===
nn-01 ~ nn-06: similarity 0.7576

=== 6. Performance analysis (last week's results) ===
# Performance analysis (6 records)

## By platform

| Platform | Posts | Avg views | Avg likes | Avg comments | Avg conversions | Engagement rate | Conversion rate |
|---|---|---|---|---|---|---|---|
| youtube_shorts | 1 | 5100.0 | 460.0 | 55.0 | 31.0 | 10.10% | 0.61% |
| tiktok | 2 | 3400.0 | 265.0 | 27.0 | 14.5 | 8.14% | 0.37% |
| instagram | 1 | 1800.0 | 120.0 | 18.0 | 6.0 | 7.67% | 0.33% |
| x | 1 | 900.0 | 40.0 | 5.0 | 2.0 | 5.00% | 0.22% |
| linkedin | 1 | 650.0 | 22.0 | 9.0 | 1.0 | 4.77% | 0.15% |

## By angle

| Angle | Posts | Avg views | Engagement rate | Conversion rate |
|---|---|---|---|---|
| how-to | 3 | 3400.0 | 8.38% | 0.48% |
| mistakes | 1 | 1800.0 | 7.67% | 0.33% |
| comparison | 1 | 2600.0 | 6.23% | 0.15% |
| story | 1 | 650.0 | 4.77% | 0.15% |

## Top by views

- nn-02 on youtube_shorts: 5100 views, 31 conversions
- nn-01 on tiktok: 4200 views, 25 conversions
- nn-07 on tiktok: 2600 views, 4 conversions
- nn-03 on instagram: 1800 views, 6 conversions
- nn-05 on x: 900 views, 2 conversions

## Next-cycle topic suggestions

- Weight the 'how-to' angle higher next cycle: it averaged 8.38% engagement over 3 post(s).
- Reduce or rework the 'story' angle: lowest average engagement (4.77%) across 1 post(s).
- Prioritise youtube_shorts for conversion-focused posts: highest average conversion rate (0.61%).
- Use youtube_shorts for reach tests: highest average views (5100) per post.
```
<!-- demo-output-end -->

## Platform rules

The variant generator adapts to these built-in rules (`PLATFORM_RULES` in
`content_factory/platforms.py`). Platform limits change over time — always
confirm against each platform's official documentation before publishing.

| Platform | Char limit | Title limit | Hashtags (max) | Shape | CTA position |
|---|---|---|---|---|---|
| TikTok | 2200 | — | 5 | short-video script (hook/problem/demo/proof/CTA) | end of caption |
| Reels | 2200 | — | 5 | short-video script | end of caption |
| Instagram | 2200 | — | 10 | photo/carousel caption, first line is the hook | end of caption |
| X / Twitter | 280 | — | 2 (inline) | single short post | final sentence |
| LinkedIn | 3000 | — | 5 | long-form professional post | closing paragraph |
| YouTube Shorts | 5000 (description) | 100 | 3 | title + description with chapters | description |

Scheduling rules: `posts_per_week` slots are spread evenly across each week,
platforms rotate in the order you configure, topics marked `used` or
`archived` are skipped, and a topic is scheduled at most once per plan by
default. Higher-priority topics are picked first.

Duplicate detection uses character n-gram Jaccard similarity (implemented in
`content_factory/dedupe.py`, default n=3, threshold configurable) over topic
text or any `(id, text)` pairs.

Storyboards support 15/30/60 seconds with the UGC ad structure
hook → pain → demo → benefit → CTA; shot durations always sum to the total.

## Compliance

- **AI disclosure:** if you produce or assist content with AI tools, disclose
  it the way each platform requires. Storyboards include an explicit
  disclosure line, and YouTube Shorts variants remind you in the description.
- **Selling points must be real:** templates only insert claims from the
  topic's `selling_points` field, which you supply. If the field is empty,
  the output contains a placeholder telling you to add a verified claim —
  the tool never invents product claims. Verify every claim (specs, prices,
  results) before publishing, and follow advertising rules in your market.
- **Platform rules:** limits and policies change; the official platform
  documentation and terms always win over the defaults in this repo.
- **No automation of posting:** this tool plans and drafts. It does not log
  in to platforms, post, or engage on your behalf.

## Limitations

- Copy is **template-generated, not AI writing**: hooks come from a sentence
  bank and structures from fixed templates filled with your topic fields.
  Expect repetitive phrasing across topics until a human polishes each draft.
- Hashtags are derived mechanically from theme/angle words; review them.
- Analytics suggestions are simple rules over averages (best/worst angle by
  engagement rate, best platform by conversion rate and views). With few
  posts they are noisy — treat them as prompts for judgement, not proof.
- Duplicate detection is lexical (character n-grams), not semantic: two
  posts saying the same thing in different words may score low.
- No scheduling-to-platform integration, no media generation, no trend data.

## Monetisation integration

This package is designed to sit inside paid content services:

- **AI UGC ad production pipeline:** a service selling short UGC-style ads
  can use the topic pool + scheduler to plan a client's month, the
  storyboard generator to produce filmable 15/30/60-second shot lists in the
  hook–pain–demo–benefit–CTA structure, and the analytics loop to show the
  client which angles and platforms earned conversions — then weight the
  next batch accordingly. The compliance lines (AI disclosure, verified
  selling points only) map directly onto ad-platform and advertising-law
  requirements for sponsored content.
- **Prompt-pack / template products:** the hook bank, angle structures and
  platform rules are plain Python data in `platforms.py`. A digital product
  (e.g. a "30 days of content" pack) can ship this engine with its own hook
  banks and topic libraries, generating a personalised calendar per buyer
  instead of a static PDF.
- **Content retainers for small brands:** the CSV/Markdown calendar export
  drops into a client's spreadsheet or Notion page for approval, and the
  performance report gives a data-backed agenda for the next planning call.

In all cases the human layer — final copy, filming, claim verification,
publishing — stays with the service provider; this tool removes the blank
page and the spreadsheet arithmetic.

## Roadmap

- Per-platform posting-time hints from the user's own performance data.
- Semantic duplicate detection as an optional extra (kept out of the
  zero-dependency core).
- Additional storyboard structures (tutorial, unboxing, before/after).
- Import topics from CSV as well as JSON; export variants in bulk to a
  folder of Markdown files.
- Localised hook banks (the template data is already separated from code).

## Licence

MIT — see `LICENSE`. Changelog: `CHANGELOG.md`.
