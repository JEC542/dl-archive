# DataLounge Archive — Sprint DL Phase 1 Report

**Completed:** August 2026
**Project:** DataLounge Recovery (Wayback Machine → Supabase)
**Supabase project:** `kcyzvdrtjjshcckosjeb` (dedicated DL archive — separate from the-pier)

---

## Background

DataLounge (datalounge.com), a 31-year gay forum, shut down permanently on 2026-07-31. Archive Team volunteers (JAA, arkiver) captured the site into the Internet Archive Wayback Machine before shutdown. Two independent volunteer thread-ID lists (~263k and ~272k IDs) confirmed the index was near-complete, but it was unknown how many threads had actual Wayback snapshots and how deep the historical coverage was.

Phase 1 was a measure-then-build operation: establish what actually exists in Wayback before committing to a full scrape.

---

## Phase 1A — CDX Coverage Measurement

**Method:** Queried the Wayback CDX API for all captured DataLounge thread URLs, deduplicated by URL key, parsed thread IDs, and analyzed snapshot depth by year.

**Key findings:**

| Metric | Result |
|---|---|
| Unique thread IDs with ≥1 Wayback snapshot | 43,398 |
| Threads with at least one HTTP 200 | 42,471 |
| Threads with no 200 at all | 927 |
| Earliest capture | 2015-06-03 |
| Latest capture | 2026-07-31 (shutdown day) |
| Coverage vs ~272k known IDs | ~16% |

**Year distribution of earliest snapshot per thread:**

```
2015    3,790
2016      141
2017    1,025
2018      123
2019      632
2020    3,828
2021    7,248
2022    4,320
2023    5,162
2024    6,783
2025    7,844
2026    2,502
```

**Interpretation:** Only ~16% of the known thread corpus had Wayback snapshots at measurement time — the Archive Team upload queue had not fully drained. No pre-2015 content exists in Wayback (DL launched 1995; Wayback never crawled it systematically before June 2015). The decision was made to scrape the available 42k threads immediately as a recoverable-so-far corpus, and re-check the CDX weekly as the queue drains.

---

## Phase 1B — Scrape

**Target:** `dl_raw_posts` and `dl_scrape_manifest` tables in Supabase project `kcyzvdrtjjshcckosjeb`.

### Schema created

```sql
dl_raw_posts (
  record_id, thread_id, parent_ref, author, body, subject,
  create_timestamp, posting_count, flag_score, mod_score_positive,
  mod_score_negative, permalink, url, wayback_url, wayback_ts,
  raw_html, scraped_at
)

dl_scrape_manifest (
  thread_id, status, wayback_url, wayback_ts, post_count, error, scraped_at
)
```

### Final results

| Metric | Count |
|---|---|
| Threads attempted | 42,384 |
| **Threads successfully scraped (done)** | **42,041** |
| Failed | 224 |
| Skipped | 119 |
| **Total posts in dl_raw_posts** | **3,454,812** |
| Scrape window | 2026-08-15 → 2026-08-16 |

**Success rate: 99.2%**

The 224 failed and 119 skipped are primarily 2025–2026 era snapshots whose content Wayback hadn't finished serving from the upload queue. They are logged in the manifest and can be retried in a future pass once the queue drains.

### What's in dl_raw_posts

Each row represents one post (reply or OP) with:
- Raw HTML block (`raw_html`) — enables re-parsing without re-fetching
- Parsed body text, author, timestamp, reply count, subject (OP only)
- External links extracted from post bodies (`url`) — these are content, not decoration (DL had no native image posting)
- Wayback snapshot provenance (`wayback_url`, `wayback_ts`)
- `flag_score`, `mod_score_positive`, `mod_score_negative` — columns exist but are NULL; these fields were not present in DL's captured HTML. Stored for forward compatibility.
- `parent_ref` — NULL; R### reply-reference parsing is deferred to Tier 2

**The corpus covers 2010–2026** based on post `create_timestamp` values. DL posts from before Wayback's crawl window (pre-2015 threads) survived in Wayback only because they appeared in threads that were re-crawled after 2015.

### What's NOT in the corpus

- **Pre-2015 deep history** — not in Wayback at all. This is a separate acquisition problem (no known public mirror exists).
- **The remaining ~84% of known thread IDs** — the upload queue has not fully drained. The `recheck_cdx.py` script measures this weekly.
- **Images** — DL had no native image posting. External image links in post bodies are preserved in the `url` field and in `raw_html`.
- **Argument graph (R### reply refs)** — stored as raw text in `body`. Tier 2 work.

---

## Deliverables

| File | Purpose |
|---|---|
| `phase1a_cdx.py` | CDX measurement script (Phase 1A) |
| `phase1b_scrape.py` | Scraper — resumable, manifest-checkpointed |
| `recheck_cdx.py` | Weekly CDX re-check — diffs against manifest, flags new IDs and any pre-2015 snapshots |
| `setup.sql` | Schema DDL for both tables |
| `output/cdx_raw.json` | Full CDX snapshot at measurement time |
| `SCRAPER_LEARNINGS.md` | Operational best practices accumulated during the sprint |

---

## Operational lessons (summary — full detail in SCRAPER_LEARNINGS.md)

1. **CDX ≠ availability** — 2025–2026 snapshots appear in CDX before Wayback finishes serving them. Sort oldest-first.
2. **Slug URLs required** — `/thread/<id>-<slug>` serves HTML. `/thread/<id>` and `/thread-view/<id>` do not.
3. **Rate-limit yourself** — 1.5s inter-request delay prevents Wayback throttle storms. Full speed (~100/min) triggers hard throttling within an hour.
4. **Wayback throttle windows are unpredictable** — ranged from 1–16 hours during this sprint. The scraper's exponential backoff handles it; just let it sit.
5. **Resumability is essential** — the manifest checkpoint meant multiple process deaths and restarts lost zero data.

---

## Next steps (not yet started)

- **Weekly CDX re-check** — run `python3 recheck_cdx.py` to measure queue drain and pick up new thread IDs. Run `phase1b_scrape.py` to scrape the delta.
- **Retry failed/skipped threads** — once the 2025–2026 uploads finish serving, re-run the scraper. The manifest will skip the 42k already done.
- **Tier 2 — argument graph** — parse R### reply-refs from `body` to build the reply tree. This is a pass over `dl_raw_posts` only; no re-fetching required.
- **Pre-2015 deep history** — separate acquisition problem. Requires a direct source (dump, third-party mirror, or individual contributor archives).
- **Search / query layer** — `dl_raw_posts` is raw and unindexed beyond `thread_id`. Full-text search, author aggregation, and thread reconstruction are downstream work.
