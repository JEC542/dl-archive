# Timestamp provenance audit — `dl_raw_posts.create_timestamp`

**Run date:** 2026-08-21
**Scope:** diagnostic only. No nickname decoding, no interpretation.
**Corpus:** `dl_raw_posts` (Supabase `kcyzvdrtjjshcckosjeb`), read-only GET.

---

## VERDICT UP FRONT

Three findings, in descending order of how much they should change what you do:

1. **The zone is wrong.** `create_timestamp` was written by interpreting DL's rendered
   time as **US Eastern**. Measured against Wayback capture times, DL's rendered time is
   **UTC**. Every full-clock row is therefore stamped **4h too late in summer, 5h in
   winter**. This is measured, not inferred — see Q4.
2. **The regime split is on CAPTURE date, not post date.** The date-only vs full-clock
   divide tracks *when Archive.org crawled the page* (cutover **July 2021**), not when the
   post was made. An old post captured late gets a full clock — and the wrong zone with it.
   This contradicts the chat-side "per-era, clean split" reading.
3. **`create_timestamp` is null far more often than the sprint log records.** The Phase-3
   write-up claims ~71 nulls remaining (0.002%). The live table has **786,972 nulls — 22.58% of 3,485,711 rows**, four orders of magnitude more.

Provenance itself is *not* mixed: every write to `create_timestamp` comes from the same
source — DL's rendered date in `raw_html`. Nothing ever falls back to `wayback_ts`. The
mixing is in **zone treatment**, between two writers.

---

## Q1 — Timestamp columns that exist

Introspected via the PostgREST OpenAPI definition. `dl_raw_posts` has 18 columns; three are
timestamps, all `timestamp with time zone`, all nullable:

| Column | Type | Meaning | Non-null |
|---|---|---|---|
| `create_timestamp` | timestamptz | post time, parsed from DL's rendered date in `raw_html` | **2,698,739 / 3,485,711 (77.42%)** |
| `wayback_ts` | timestamptz | Archive.org capture time, from the CDX 14-digit stamp (definitionally UTC) | 100.00% * |
| `scraped_at` | timestamptz | when our scraper wrote the row (ingest bookkeeping, not corpus time) | 100.00% * |

Value format is ISO 8601 with a `+00:00` offset in every row observed.

\* `wayback_ts` and `scraped_at` were non-null in **every** row across the 3,146,308 rows
(90.3% of the corpus) covered before four count windows timed out; the `create_timestamp`
figures above are exact over the full 3,485,711 after re-counting those four windows at
finer granularity — the recovered total reconciles to the corpus size exactly.

**Null distribution for `create_timestamp` is heavily clustered, not uniform.** Sampling
150 rows per 2M-wide `record_id` band:

| band | % null | | band | % null |
|---|---|---|---|---|
| 0–10,000,000 | 0.0% | | 22,000,000–24,000,000 | 44.0% |
| 10,000,000–12,000,000 | 2.7% | | 24,000,000–26,000,000 | 28.7% |
| 12,000,000–14,000,000 | 4.0% | | 26,000,000–32,000,000 | 3–6% |
| 14,000,000–16,000,000 | 9.3% | | 32,000,000–34,000,000 | 26.7% |
| 16,000,000–22,000,000 | 0–3% | | **36,000,000–36,675,479** | **100.0%** |

The top band is entirely undated. This is why the Job-1 co-occurrence TSV shows `—` for
`first_ts` on its highest-volume threads.

> The Phase-3 reparse checkpoint (`data/checkpoints/reparse_checkpoint.json`) records
> `"phase": "null_rp"`, `max_processed_record_id: 28938430`, `rows_ts_updated: 2358922`.
> Four of the five rows the sprint log cites as written are present and correct today;
> `record_id 36675479` — the one it quotes as `2026-07-31T00:12:00+00:00` — is **null** in
> the live table. Whatever the cause, the sprint log's "95.0% dated / ~71 null" no longer
> describes the table.

---

## Q2 — How `create_timestamp` is actually populated

**Two writers, one source, two different zone treatments.**

### Writer A — original ingest, `scripts/phase1b_scrape.py` (~963k rows)

```python
# scripts/phase1b_scrape.py:153
def parse_date(text):
    """Parse MM/DD/YYYY → ISO timestamptz string, or None."""
    ...
    dt = datetime(year, month, day, tzinfo=timezone.utc)   # line 161
    return dt.isoformat()
```

Called on the rendered span at line 226:

```python
ts_m = re.search(r'<td class="timestamp"><span>(.+?)</span>', block)
create_ts = parse_date(ts_m.group(1)) if ts_m else None
```

- Regex is `(\d{1,2})/(\d{1,2})/(\d{4})` — **matches only `MM/DD/YYYY`**. Any clock time in
  the span is ignored, and the post-2021 rendered format (`September 26, 2023 1:51 AM`)
  does not match at all, which is exactly why 2.49M rows were left null.
- Result: **date only, stamped midnight UTC.**

### Writer B — Phase-3 reparse, `scripts/phase3_reparse.py` (2,358,922 rows)

```python
# scripts/phase3_reparse.py:50-51
# Eastern Time — DL's timezone
ET = ZoneInfo("America/New_York")

# scripts/phase3_reparse.py:88-96
DATE_FORMATS = ["%B %d, %Y %I:%M %p", "%B %-d, %Y %I:%M %p"]
...
dt = datetime.strptime(text, fmt)
dt = dt.replace(tzinfo=ET)        # <-- the assumption
return dt.isoformat()
```

- Parses **only** clock formats; no date-only format in the list.
- Applies `America/New_York` via `zoneinfo`, so the UTC value written is DST-dependent:
  displayed +4h in EDT, +5h in EST.
- Targets `create_timestamp=is.null` only (line 158) and never overwrites a non-null value,
  so the two writers' rows are disjoint.

### The COALESCE question

**No.** Neither writer ever falls back to `wayback_ts` or `scraped_at` for
`create_timestamp`. `wayback_ts` is written from the CDX stamp on a separate line
(`phase1b_scrape.py:238-245`) and is never consulted when deriving post time. Provenance of
`create_timestamp` is uniformly "DL's rendered date".

**The comment on line 50 is the entire basis for the zone.** It is an assertion, not a
measurement. Q3/Q4 measure it.

---

## Q3 — Single-source or mixed? And where the split actually falls

### The split is driven by capture date, not post date

Sampling rows with both timestamps and bucketing by *capture* year:

| capture year | n | % midnight (date-only) |
|---|---|---|
| 2015–2020 | 2,690 | **100.0%** |
| 2021 | 1,570 | 49.1% |
| 2022 | 1,764 | 0.1% |
| 2023–2026 | 1,939 | 0.0–0.3% |

By capture **month**, the cutover is sharp — DL changed its rendering template in
**July 2021**:

| capture month | 2021-05 | 2021-06 | **2021-07** | 2021-08 | 2021-09 |
|---|---|---|---|---|---|
| % midnight | 100.0% | 100.0% | **44.4%** | 0.0% | 0.0% |

Crosstab of post era against capture era settles it:

| post era | capture era | n | % midnight |
|---|---|---|---|
| post ≤2021 | capture ≤2020 | 2,690 | 100.0% |
| post ≤2021 | capture ≥2021 | 3,668 | **21.1%** |
| post ≥2022 | capture ≥2021 | 1,605 | 0.0% |

**Read the middle row.** Old posts crawled after the template change get a full clock 79% of
the time — and every one of those went through Writer B's ET stamping. The regime is a
property of the *snapshot*, not the era. A 2009 post captured in 2023 carries a real (and
mis-zoned) clock.

### Correction to the chat-side finding

The chat side reported a clean per-era split with no within-thread mixing. Both halves need
amending:

- The **9/11 thread (29058)** is all-midnight because it was captured **2020-09-12**, before
  the cutover — not because it is old. Tennis thread 032 (2018) and thread 170 (2024) fit the
  same capture-date explanation.
- **Within-thread mixing exists but is rare:** 19 of 1,900 sampled multi-post threads
  (~1%) contain both midnight and real-clock rows — threads assembled across more than one
  snapshot. Examples: `3975809`, `3831484`, `6427435`, `8250702`.

### Offset distribution (5,200 post-2021 rows with both timestamps)

`gap = wayback_ts − create_timestamp`. A capture cannot precede the post it contains, so
**gap must be ≥ 0** if the zone is right.

| statistic | value |
|---|---|
| n | 5,200 |
| **negative gaps (post "created after" its own capture)** | **145 (2.8%)** |
| min | **−4.89 h** |
| p1 | −3.13 h |
| p5 | +36.12 h |
| median | +494.18 h |

The median is large and meaningless — it is just crawl lag. **The left tail is the
measurement.** 2.8% impossible rows is a falsification of the current zone.

---

## Q3b — Zone measured mechanically, not assumed

### 1. Is the rendered time server-side or client-side? (the poison case)

Ruled out. The moment.js in the captured markup is **inside an HTML comment** and never
executes:

```html
<td class="timestamp"><span>July 30, 2026 8:12 PM</span>
  <!--
  if(moment().diff(moment(time),'hours') > 24)
  	span= moment(time).calendar()
  else
  	span= moment(time).fromNow()
  --></td>
```

The span text is static, server-rendered, and carries no embedded epoch or ISO value. So the
stored time reflects **DL's server render**, not the crawler's or a viewer's browser. No
capture-batch-correlated scatter is possible from this mechanism, and none is observed.

### 2. Fixed-offset test — minimum gap by month of post

| month | n | min gap (h) | | month | n | min gap (h) |
|---|---|---|---|---|---|---|
| Mar | 405 | **−3.93** | | Sep | 402 | **−3.96** |
| May | 400 | **−3.94** | | Nov | 801 | **−4.89** |
| Aug | 398 | −3.35 | | Dec | 3 | −4.07 |

The four well-sampled **EDT** months floor at **≈ −4h**. **November**, which contains EST
days, floors at **≈ −5h**. That is a clean whole-hour offset, not scatter.

### 3. What the seasonal shift means

The +1h winter shift is **ours, not DL's**. It is `zoneinfo` applying EDT/EST while
converting — the signature of the error we introduced, not evidence that DL's server
observes DST. DL's rendered clock shows no seasonal behaviour at all, which is what a
UTC-configured server looks like.

---

## Q4 — The zone, and the proof

**DL renders in UTC. `create_timestamp` is 4–5 hours too late for every full-clock row.**

Rows whose stored `create_timestamp` falls *after* their own capture — reading the same span
as UTC instead of ET:

| record_id | DL span (rendered) | stored `create_timestamp` | `wayback_ts` | gap as ET | gap as UTC |
|---|---|---|---|---|---|
| 31100198 | `June 25, 2022 3:59 PM` | 2022-06-25T19:59:00Z | 2022-06-25T16:14:50Z | **−3.74 h** | **+15.8 min** |
| 31100142 | `June 25, 2022 3:49 PM` | 2022-06-25T19:49:00Z | 2022-06-25T16:14:50Z | −3.57 h | +25.8 min |
| 31100107 | `June 25, 2022 3:44 PM` | 2022-06-25T19:44:00Z | 2022-06-25T16:14:50Z | −3.49 h | +30.8 min |
| 31100084 | `June 25, 2022 3:41 PM` | 2022-06-25T19:41:00Z | 2022-06-25T16:14:50Z | −3.44 h | +33.8 min |
| 31100009 | `June 25, 2022 3:26 PM` | 2022-06-25T19:26:00Z | 2022-06-25T16:14:50Z | −3.19 h | +48.8 min |

Under ET these posts appear up to 3.7 hours **after** the crawl that captured them —
impossible. Under UTC every one lands **16 to 49 minutes before** its capture, which is
exactly what a live thread crawled shortly after activity looks like. Ten of ten
most-negative rows behave this way.

Independently, `record_id 36675479` — the corpus's last post — renders
`July 30, 2026 8:12 PM` and was captured at `2026-07-30T20:22:27Z`: **10 minutes 27 seconds**
later read as UTC, or 3h50m before it existed read as ET.

### The 9/11 cross-check (thread 29058)

Not usable, as anticipated — but for the capture-date reason, not the post-date one. The
thread was captured **2020-09-12**, pre-cutover, so every row is date-only midnight:

```
R1  rid=29059  create_ts=2001-09-11T00:00:00+00:00  "what the fuck ?! I can't get into CNN or MSNBC."
R3  rid=29061  create_ts=2001-09-11T00:00:00+00:00  "It's shocking!!! The first plane was a mid-size plane..."
```

There is no hour to compare against 08:46 ET / 12:46 UTC. The zone finding rests on Q3b/Q4,
which do not need it.

*(Side note, unrelated to zone: the `[OP]` row `rid=29058` carries `2003-12-16` — the
known thread-last-activity artefact, visible here in the raw data.)*

---

## What this means for the corpus

| Row class | Zone status | Usable for |
|---|---|---|
| Captured ≤ Jun 2021 (date-only, midnight UTC) | **Correct as a UTC date.** No clock. | Day-level dating only |
| Captured ≥ Jul 2021 (full clock, ET-stamped) | **4h late (EDT) / 5h late (EST)** | Nothing hour-level until corrected |
| `create_timestamp` null (large clustered slice) | absent | nothing |

**Day-boundary exposure, restated correctly.** Date-only rows store DL's rendered date, which
is a **UTC** date, as UTC midnight — so the stored date is right in UTC terms. The exposure is
that a US-evening event reads as the *next* UTC day. Anything anchored to US clock time in the
date-only regime can be one day late.

**Tennis relevance.** The date-anchored decodes sit in the full-clock regime, so they are
precisely correctable — but they are currently anchored to timestamps 4–5h late. A decode
that keyed on "posted the evening of match X" may have been reading a post that actually
landed in the late afternoon, and one keyed near midnight may be attributed to the wrong day.

**The match-finish probe was not run.** It needs a specific match with a verified finish
time, and I am not willing to supply one from memory into a dating audit. Name a match and
thread and I will run it — though the June-2022 rows above already fix the offset to the
minute without it.

---

## DISPLAY CONTRACT

Governing principle: **store truth once, as UTC.** ET is a render-time lens, computed
from true UTC when needed, never stored. The original bug was a display zone frozen
into stored data; do not repeat it.

**(A) Store UTC, render EST — one house zone.** Every post renders in
`America/New_York` regardless of where the poster was. Do not localise per poster: a
post made 9 AM Pacific renders as **12 noon EST**, and that is correct. Always show
canonical **UTC alongside** the EST conversion, so the transform can be checked:

```
2023-09-29 18:22 UTC (2:22 PM EDT)
```

A real-clock post late in UTC may legitimately render on the previous calendar day in
EST (02:00 UTC = the prior evening EST). That is correct for a real clock.

**(B) Never dress a date-only artefact as a real time.** A stored `00:00` is ambiguous:
a genuine midnight post, or a crawl artefact where only the date survived. Hence the
precision flag.

| `timestamp_precision` | Render as |
|---|---|
| `clock` | UTC + EST per rule (A) |
| `day_only` | date only, marked: `2001-09-11 (date only — clock time not preserved in the data)` — no fake HH:MM, and **never** let an EST conversion shift it to the previous calendar day |
| `null` | say plainly the post has no recorded timestamp |

---

## MIGRATION SPEC (corrected — gated, not applied)

Job 0 was run and **failed the gate as briefed**, twice over. Both corrections below are
measured, not argued.

### 1. The transform direction is inverted in the brief

The brief specifies `naive.replace(tzinfo=ET).astimezone(UTC)` — localise the stored
clock as ET, convert to UTC. That **adds** ~4–5h. But the stored value is already 4–5h
**late**; adding more doubles the error. Gate result on the 10 worst rows:

| transform | rows landing at/before capture |
|---|---|
| brief's (`replace(ET).astimezone(UTC)`) | **0 / 10** — pushes gaps from +4h to **+9.9h** |
| correct (`astimezone(ET).replace(tzinfo=UTC)`) | **10 / 10** — lands 2.4–58.3 min before capture |

The correct transform recovers the originally-rendered wall clock and relabels it UTC,
which is what "re-reading the span as UTC" means. Confirmed against `raw_html`:

| record_id | rendered span | corrected | capture |
|---|---|---|---|
| 35000547 | `November 19, 2024 3:46 AM` | 2024-11-19 03:46 UTC | 2024-11-19 03:52 UTC |
| 35000542 | `November 19, 2024 3:43 AM` | 2024-11-19 03:43 UTC | 2024-11-19 03:52 UTC |

`zoneinfo` computes the DST offset per date; nothing is hardcoded.

### 2. The migration must NOT touch date-only rows

The brief's Job 1 populates every non-null row. That would corrupt the date-only
population, which was written by a *different* writer (`phase1b_scrape.py`, stamped
`timezone.utc` at midnight) and is **already correct as a UTC date**. Shifting those by
the ET offset moves every one to 19:00/20:00 on the **previous calendar day** — the 9/11
thread included.

Exact windowed count over the whole corpus — the non-null buckets reconcile to
2,698,739 with **zero delta**, and the four buckets sum to 3,485,711:

| bucket (regime by `wayback_ts`) | rows | % corpus | `timestamp_precision` | correct treatment |
|---|---|---|---|---|
| capture ≥ 2021-08-01 | **1,721,159** | 49.38% | `clock` | shift by −ET offset |
| **capture < 2021-07-01** | **947,942** | **27.20%** | `day_only` | **do not shift** — already correct UTC dates |
| capture in July 2021 | 29,638 | 0.85% | per-row | midnight-vs-clock tiebreak |
| `create_timestamp` null | 786,972 | 22.58% | `null` | leave null, exclude from `dl_dateable` |
| non-null with no `wayback_ts` | **0** | 0.00% | — | none exist |

Two things fall out of this. **Every dateable row has a `wayback_ts`** (the last row is
zero), so regime is determinable for 100% of them — no fallback branch is needed. And
the July-2021 ambiguous band is small enough (29,638 rows) to resolve by midnight-ness
without materially affecting the result either way.

Within-bucket note from sampling: pre-cutover captures were 100% midnight (2,690/2,690),
and post-cutover captures are ~0.1% midnight — those few are `clock` rows whose rendered
time was 19:00/20:00, and must be shifted, not flagged `day_only`.

So regime must be decided by **`wayback_ts` against the July-2021 cutover**, not by
midnight-ness alone: a post-cutover row *can* legitimately store as midnight UTC when
the rendered clock was 19:00/20:00, and treating that as `day_only` would be wrong.

### 3. Blocked on credentials

`.env` holds only `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY`. PostgREST cannot run
DDL, so `alter table … add column`, the `dl_dateable` view, and the
`timestamp_precision` column all need either the Supabase SQL editor or a direct
Postgres connection string that this repo does not have.

---

## Recommended follow-ups (not started — your call)

1. **Correct the zone.** For rows written by Writer B, subtract the ET offset that was
   applied and re-stamp as UTC. Identifiable as: full clock (not midnight) — cross-checkable
   against `wayback_ts` per row. Reversible arithmetic; no re-scrape needed.
2. **Fix the assumption in the code** before any re-run: `phase3_reparse.py:51`.
3. **Exact-count the nulls** and reconcile against the Phase-3 write-up, then decide whether
   a reparse pass is worth re-running over the undated slice (`raw_html` is still there).
4. **Re-check date-anchored decodes** once 1 lands.

**STOPPING HERE for your review, per brief.** Jobs 2 and 3 are not date-dependent and
proceed separately.
