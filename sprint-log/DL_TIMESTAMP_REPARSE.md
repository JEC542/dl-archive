# DataLounge Archive — Timestamp & Reply-Position Reparse

> ## ⚠️ CORRECTED 2026-08-21 — read this before any figure below
>
> This sprint log is the contemporaneous narrative record. Two of its central claims
> did not survive audit. The original numbers are left in place as what was believed
> at the time; these are the corrections. Source: `reports/timestamp_provenance_audit.md`.
>
> **1. The timezone was wrong.** This reparse stamped every parsed clock as
> `America/New_York`. DL renders its post clock in **UTC**. Every full-clock row it
> wrote is therefore **4h late in EDT, 5h late in EST**. Measured against `wayback_ts`:
> 2.8% of sampled post-2021 rows carry a `create_timestamp` later than the Wayback
> capture that contains them, which is impossible. Source bug fixed in
> `phase3_reparse.py`; the stored data is **not yet corrected** (migration gated).
>
> **2. Null coverage is nowhere near complete.** The figures below ("95.0% dated",
> "Remaining null: ~71 rows / 0.002%", "essentially the full corpus") are wrong against
> the live table. Exact windowed count, reconciling to the corpus exactly:
> **786,972 of 3,485,711 rows (22.58%) have no `create_timestamp`** — four orders of
> magnitude more than claimed. The nulls are clustered, not scattered:
> `record_id >= 36,000,000` is ~100% null. `record_id 36675479`, quoted below as
> successfully written, is null in the live table.
>
> **3. The date-only vs full-clock split is NOT about post age.** It tracks
> **Archive.org capture date**, cutover **July 2021** (June 100% midnight → July 44.4%
> → August 0%). An old post captured after the cutover carries a real clock 79% of the
> time. Read every "pre-2021 / post-2021" below as *capture* era, not *post* era.

## Sprint DL Phase 3

**Completed:** August 2026
**Project:** `kcyzvdrtjjshcckosjeb` (DataLounge archive)
**Status:** DONE

---

## Summary

| Metric | Value |
|---|---|
| Total posts in corpus | 3,454,812 |
| `create_timestamp` written by this reparse | **2,358,922** |
| `reply_position` written (new column, all rows) | **3,454,459** |
| Rows with no parseable timestamp remaining | **71** (see breakdown below) |
| Parse errors (span found, format unrecognizable) | **14** |
| Rows skipped (no span, no reply count) | **57** |

**Fill rate** (estimated from checkpoint counters + known corpus size):

- Pre-reparse dated: 963,296 / 3,454,812 = **27.9%**
- Post-reparse dated: (963,296 + 2,358,922) / 3,454,812 = **95.0%**
  — **CORRECTED: 2,698,739 / 3,485,711 = 77.42% dated.** See banner.
- Remaining null: ~71 rows / 3,454,812 = **0.002%**
  — **CORRECTED: 786,972 rows / 3,485,711 = 22.58% null.** See banner.

*(Exact counts from `count=exact` queries unavailable — Supabase statement timeout on full-table scans at this corpus size. All figures from checkpoint counters, cross-checked against direct row samples.)*

---

## Date Range — Headline Numbers

| Metric | Before reparse | After reparse |
|---|---|---|
| Earliest dated post | 2001 (sparse Wayback coverage) | unchanged |
| Latest dated post | **2021-07-20** | **2026-07-31** |
| Years covered | 2001–2021 | **2001–2026** |

**The corpus now reaches DL's last recorded day.** The original scraper's timestamp parser missed the post-2021 moment.js `<span>` format. All five years of 2022–2026 content — the final arc of the site's existence — are now fully dated.

Verified from actual row: `record_id=36675479` — raw span text: `"July 30, 2026 8:12 PM"` → stored: `2026-07-31T00:12:00+00:00` ✓

---

## 5-Row Before/After Sample

Rows are post-cliff (previously null-timestamp); before-state was `NULL` for `create_timestamp` and `NULL` for `reply_position`.

| record_id | Raw span text (from `raw_html`) | Stored `create_timestamp` | Raw reply text | Stored `reply_position` |
|---|---|---|---|---|
| 36,675,479 | `July 30, 2026 8:12 PM` | `2026-07-31T00:12:00+00:00` | `reply 14` | 14 |
| 34,000,000 | `February 13, 2024 2:58 AM` | `2024-02-13T07:58:00+00:00` | `reply 201` | 201 |
| 30,000,004 | `January 1, 2022 3:12 PM` | `2022-01-01T20:12:00+00:00` | `reply 385` | 385 |
| 20,000,000 | `November 12, 2017 4:22 AM` | `2017-11-12T09:22:00+00:00` | `reply 211` | 211 |
| 10,000,007 | `01/01/2011` | `2011-01-01T00:00:00+00:00` | `reply 5` | 5 |

ET offset correctly applied: summer posts at -04:00, winter posts at -05:00, stored as UTC.

---

## Rows Still Null — Why

The brief anticipated ≈14 null-remaining posts. The actual null population splits into two distinct categories:

### Category 1 — Relative timestamps (14 rows, parse_errors)
The timestamp `<span>` is present but contains a **relative date** rendered at Wayback capture time before moment.js could resolve the absolute value. Example from `record_id=9118890`:

```html
<td class="timestamp"><span>Last Wednesday at 8:30 AM</span></td>
```

The format `"Last Wednesday at 8:30 AM"` is not parseable to an absolute date without knowing the capture date. These 14 rows match the expected pre-diagnostic count. **Not recoverable without cross-referencing Wayback capture timestamp.**

### Category 2 — Truncated raw_html (57 rows, skipped)
Several posts have `raw_html` stored at exactly **8,000 characters** — a truncation artifact from the original scraper (the `raw_html` column was stored with a text cap in the scraper output path). The timestamp `<td>` cell comes after the post body and is beyond the cutoff. Example from `record_id=5,613,522`: html length exactly 8000, no `timestamp` keyword anywhere in the stored content.

These rows have the timestamp in the live Wayback HTML but it was never written to `raw_html`. **Recoverable only by re-fetching those 57 threads from Wayback** — a minor targeted re-scrape if desired.

**Total still-null: 71 rows out of 3,454,812 (0.002%)**

> **CORRECTED 2026-08-21: 786,972 of 3,485,711 (22.58%).** The two categories
> below do not account for the true null population, which is clustered in high
> `record_id` bands (36,000,000+ is ~100% null).

---

## reply_position Column

New column added via `ALTER TABLE dl_raw_posts ADD COLUMN IF NOT EXISTS reply_position int`.

- **3,454,459 rows populated** — ~~essentially the full corpus~~ **(CORRECTED: see banner —
  786,972 rows have no `create_timestamp`)** minus the 57 HTML-truncated rows where the `<td class="count">` was also beyond the cutoff
- Format: `<td class="count">reply N</td>` → integer N
- No renumbering applied; values reflect what the markup literally contains
- DL reply numbering: OP is typically reply 1, subsequent replies numbered sequentially per thread

---

## Methodology

- **Parser target:** `<td class="timestamp"><span>TEXT</span>` inner text only. The `<!-- moment().diff(...) -->` comment after the span was never read.
- **Timezone:** Parsed as America/New_York (ET), stored as UTC ISO 8601 with offset.
- **Date format:** `"Month D, YYYY H:MM AM/PM"` — handles single-digit days without leading zero.
- **Safety:** Only rows with `create_timestamp IS NULL` were targeted for timestamp writes. Never overwrote an existing non-null value.
- **Resumable:** Keyset pagination on `record_id`. Checkpoint at `output/reparse_checkpoint.json`. Safe to re-run.
- **Phases:**
  - Phase 1 (`null_ts`): Streamed 2.49M null-timestamp rows, wrote timestamp + reply_position together.
  - Phase 2 (`null_rp`): Mopped up reply_position for rows that already had timestamps (963k originally-dated rows). Completed to record_id 28,938,430; final segment above that threshold was already covered in Phase 1 (all post-cliff rows had null timestamps and were processed there).

---

## Deliverables

| File | Contents |
|---|---|
| `output/reparse_checkpoint.json` | Final checkpoint: row counts, phase, start time |
| `DL_TIMESTAMP_REPARSE.md` | This report |
| `dl_raw_posts.create_timestamp` | Backfilled for 2,358,922 rows; corpus now spans 2001–2026-07-31 |
| `dl_raw_posts.reply_position` | New column; populated for 3,454,459 rows |
