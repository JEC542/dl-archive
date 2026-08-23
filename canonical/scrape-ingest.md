# Methodology Playbook

> Seeded from `SCRAPER_LEARNINGS.md` during the 2026-08-21 reorg. TODO: expand by consolidation pass (chat side).

# DataLounge / Wayback Scraper — Learnings & Best Practices

Accumulated during Sprint DL Phase 1 (August 2026). Update as new runs surface new findings.

---

## 1. CDX index ≠ snapshot availability

The Wayback CDX API reports a URL as `statuscode=200` based on what was captured at crawl time. But Wayback's upload queue means **recently-captured snapshots can appear in the CDX before the actual content is accessible**. In practice:

- Snapshots from 2015–2024: serve reliably.
- Snapshots from 2025–2026 (the Archive Team bulk upload): frequently 404 on retrieval even though CDX lists them as 200. The content is in the queue but not yet available via the web interface.

**Rule:** CDX is a reliable index. It is not a reliable availability guarantee for recent captures.

---

## 2. Sort oldest-first

Direct consequence of #1. The scraper originally processed threads in arbitrary dict order, which happened to front-load the 2025–2026 captures. This produced hundreds of consecutive 404s and zero successful scrapes after the first 1,000.

**Fix:** Sort `todo` by snapshot timestamp ascending before dispatching to the thread pool. Oldest snapshots serve reliably; newest snapshots can be retried later after the queue drains.

```python
todo = dict(sorted(todo_raw.items(), key=lambda x: x[1]["ts"]))
```

---

## 3. Wayback URL format: slug required

DL thread URLs come in two CDX patterns:
- `/thread/<id>` — redirects (301), or 404s
- `/thread/<id>-<slug>` — the 200 that actually serves content

The scraper must use the **full slug URL** from the CDX `original` field, not reconstruct a bare-ID URL. The `build_thread_map()` function handles this by preferring slug-format entries and carrying the full original URL through.

---

## 4. `/thread-view/<id>` returns JSON, not HTML

Early DL had a `/thread-view/<id>` endpoint that returns `{"count": N}` — a JSON API response, not a thread page. These are indexed in CDX but contain no post content. The scraper filters them out entirely (`build_thread_map` skips non-slug entries).

---

## 5. Wayback throttles hard under sustained load — rate-limit yourself first

- Initial rate at full speed: ~67–118 threads/min (3 workers, no delay)
- After ~1 hour at full speed: drops to ~14/min as Wayback throttles the IP
- Sustained 503 storms will eventually kill the process

**Wayback's throttle window is unpredictable — typically 1–4 hours — and they don't publish it.**

The fix is to throttle yourself before they do: add a **1.5s per-worker inter-request delay** (`INTER_REQUEST_DELAY` in the scraper). This yields ~30–40 threads/min sustained — slower than full speed but faster than being throttled to 14/min or killed with 503s. At 30–40/min the full 42k job completes in ~18–24h without interruption.

Reducing concurrency below 3 workers does NOT help — the bottleneck is Wayback's per-IP rate limit, not our connection count.

503 = rate limited (back off, exponential). 404 on a slug URL = queue not drained yet or snapshot genuinely gone.

---

## 6. DL HTML structure (stable across 2015–2026)

Post container: `<div id="post-{record_id}" data-row="{record_id}" [data-thread="{thread_id}"] class="post [op]">`

Key fields and where they live:

| Field | Location |
|---|---|
| `record_id` | `data-row` attribute |
| `thread_id` | `data-thread` attribute (absent on OP — use `record_id`) |
| `body` | `<div class="[lead ]post-body">` |
| `author` | `<td class="by">by <span>…</span>` (almost always "Anonymous") |
| `posting_count` | `<td class="count">reply N</td>` |
| `create_timestamp` | `<td class="timestamp"><span>MM/DD/YYYY</span>` |
| `subject` | `<h1>` inside the OP block only |

**No flag/mod scores in the HTML.** The schema columns exist for forward compatibility but will stay null unless a separate data source surfaces them.

**Attribute order differs between OP and replies** — do not rely on a fixed regex that expects `id` then `data-row`. Parse each attribute independently with `re.search`.

---

## 7. Wayback toolbar injection

Wayback injects a toolbar block between `<!-- BEGIN WAYBACK TOOLBAR INSERT -->` and `<!-- END WAYBACK TOOLBAR INSERT -->`. Strip it before parsing or it interferes with class/attribute counts and can match spuriously in structural searches.

---

## 8. Resumability is non-negotiable

The `dl_scrape_manifest` table is the checkpoint. On every restart the scraper loads done IDs from the manifest and skips them. This means:

- A crash, throttle death, or manual kill loses zero progress.
- A second run after the Wayback queue drains picks up only the delta.
- `recheck_cdx.py` diffs the fresh CDX against the manifest to show exactly what's new.

Never remove the manifest check. Never re-scrape done threads.

---

## 9. Wayback 2026-era snapshots — revisit later

The ~8,000 threads with 2026 timestamps (the final Archive Team capture before DL shutdown) are mostly 404ing now. These should be retried after the upload queue fully drains — likely weeks to months. `recheck_cdx.py` will flag when they start serving. Run `phase1b_scrape.py` again at that point; the manifest will skip everything already done and only retry the failed/skipped set.

---

## 10. Pre-2015 deep history: not in Wayback

DL launched 1995. The earliest CDX snapshot is June 2015. Nothing before that date is in the Wayback index. This is not a queue issue — Wayback simply never crawled DL systematically before 2015. The pre-2015 corpus is a separate acquisition problem (requires a direct dump or a third-party mirror if one exists).

`recheck_cdx.py` specifically flags any pre-2015 timestamps if they ever appear — that would be a significant find.

---

## Quick reference — commands

```bash
# Check progress
python3 -c "
import os, requests
..."  # see scrape.log or query dl_scrape_manifest directly

# Restart scraper (resumable, skips done threads)
nohup python3 phase1b_scrape.py >> output/scrape.log 2>&1 &

# Weekly CDX re-check (measure queue drain, flag new IDs)
python3 recheck_cdx.py

# Schema setup (run once in Supabase SQL editor, project kcyzvdrtjjshcckosjeb)
# setup.sql
```
