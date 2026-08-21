#!/usr/bin/env python3
"""
Spike Pass 4b — Phrase-emergence discovery, CORRECTED.

FIXES from Pass 4 (all results were garbage due to MAX_CAPS=25):

  1. Exact distinct-thread count: stored in local SQLite scratch DB (spike_pass4b_scratch.db
     in output/). No cap anywhere. SQLite PRIMARY KEY (shingle, thread_id) gives exact
     COUNT(*) = spread without holding sets in Python memory.

  2. IDF-weighted score:  score = spread × log(total_threads / (1 + spread))
     Rare-high-spread DL-native terms (Eldergay, Muriel) outrank common filler
     ("in our office") because common filler has low IDF despite high spread.

  3. Unigrams included (len >= 4, not a stopword). IDF suppresses "the"/"and"
     naturally. Single-word DL crystallized terms surface here for the first time.
     Brief §2b: explicit scope note in report — unigrams + bigrams covered.

  4. Coverage denominator: per-year corpus thread count emitted in report header.
     Per-phrase trajectories are documentable as RATES, not raw counts.
     Brief §3b: no rise/fall inference from raw counts.

  5. Known-positive validation table: Eldergay, Muriel, Helen Lawson, Mary!, Poo Shoes,
     Freeper, Simon Halls, Liza Minnelli, Dionne Warwick, Peg tracked by rank.
     If these are buried below common English, ranking is still broken — said plainly.

  6. Crystallization retained as SECONDARY tiebreaker only; IDF is the primary signal.

Pipeline:
  Phase A — Stream: 3.45M posts from Supabase → shingles → SQLite scratch table.
  Phase B — Aggregate: SQL GROUP BY + IDF scoring in Python.
  Phase C — Enrich: trajectory (with corpus denominator) + first_ts per top candidate.
  Phase D — Sample: 5 sample record_ids per top candidate via Supabase PK fetches.
  Phase E — Report: top 50 pre-classification table + known-positive ranks.

Output:
  output/spike_pass4b_scratch.db   (SQLite scratch — can delete after report)
  output/spike_pass4b_phrases.json
  output/spike_pass4b_report.md

Checkpoint: output/spike_pass4b_checkpoint.json
  stream_complete=True → skips Phase A on re-run.
"""

import json, math, os, re, sqlite3, sys, time
import requests

def load_env(path=".env"):
    for line in open(path):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

load_env(os.path.join(os.path.dirname(__file__), ".env"))

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
assert "kcyzvdrtjjshcckosjeb" in SUPABASE_URL, "Wrong project — expected kcyzvdrtjjshcckosjeb"

OUTPUT_DIR  = os.path.join(os.path.dirname(__file__), "output")
SCRATCH_DB  = os.path.join(OUTPUT_DIR, "spike_pass4b_scratch.db")
OUT_FILE    = os.path.join(OUTPUT_DIR, "spike_pass4b_phrases.json")
REPORT_FILE = os.path.join(OUTPUT_DIR, "spike_pass4b_report.md")
CHECKPOINT  = os.path.join(OUTPUT_DIR, "spike_pass4b_checkpoint.json")

FETCH_HEADERS = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}
FETCH_BATCH   = 500    # rows per Supabase request (body text is large)
FLUSH_EVERY   = 8000   # SQLite executemany batch size (shingle-thread pairs)
K             = 8      # minimum distinct threads to be a candidate
TOP_N         = 300    # candidates in output


# ── Text processing ───────────────────────────────────────────────────────────

# Common English function words + highest-frequency filler.
# Unigrams AND bigram components filtered by this list.
STOP = frozenset("""
a an the is are was were be been being am do does did have has had will would could
should may might shall to of in on at by for with as and or but not it its i you he
she we they them their this that there these those what which who how when where why
so if than then up out no just my your his her our im dont cant wont ive id youre
theyre hes shes also very too from about into over re all one two three four five
can get got go going make makes made take say says said know knew now like oh well
here want wanted come came see seen think thought feel felt look looked use used
need needs good great really only even still some more most much many any few quite
rather while though although because since before after again away back down through
until between during despite whether thus hence already another both either neither
never often always sometimes ever got got get getting put puts putting keep keeps
kept going
""".split())

HTML_TAG    = re.compile(r"<[^>]+>")
CLEAN_RE    = re.compile(r"[^a-z0-9'\-\s]")
MULTI_SPC   = re.compile(r"\s+")

# Crystallization secondary signal: shingles near these tokens score as "explained"
EXPLANATORY = frozenset(["called", "means", "known", "aka", "spelled", "nicknamed",
                          "saying", "phrase", "term", "quote", "quoting", "refers",
                          "meaning", "expression", "character"])


def clean_body(text):
    if not text:
        return ""
    text = HTML_TAG.sub(" ", text)
    text = text.lower()
    text = CLEAN_RE.sub(" ", text)
    return MULTI_SPC.sub(" ", text).strip()


def extract_shingles(body_clean):
    """
    Return (all_shingles: set[str], explained_shingles: set[str]).
    Deduplicates per-post (each shingle in all_shingles appears once per post).

    Unigrams:   len >= 4, not a stopword, not purely digits.
    Bigrams:    at least one non-stop token with len >= 4 in the pair.
    """
    toks = body_clean.split()
    n    = len(toks)

    unigrams = set()
    bigrams  = set()

    for tok in toks:
        if len(tok) >= 4 and tok not in STOP and not tok.isdigit():
            unigrams.add(tok)

    for i in range(n - 1):
        t0, t1 = toks[i], toks[i + 1]
        content = (
            (len(t0) >= 4 and t0 not in STOP) or
            (len(t1) >= 4 and t1 not in STOP)
        )
        if content:
            bigrams.add(f"{t0} {t1}")

    all_shingles = unigrams | bigrams

    # Crystallization: find shingles near explanatory tokens
    expl_idx = set()
    for i, tok in enumerate(toks):
        if tok in EXPLANATORY:
            for j in range(max(0, i - 5), min(n, i + 6)):
                expl_idx.add(j)

    explained = set()
    for i in expl_idx:
        tok = toks[i]
        if tok in unigrams:
            explained.add(tok)
        if i < n - 1:
            bg = f"{tok} {toks[i + 1]}"
            if bg in bigrams:
                explained.add(bg)

    return all_shingles, explained


# ── SQLite setup ──────────────────────────────────────────────────────────────

def init_db(conn):
    """
    shingle_occ: one row per (shingle, thread_id). PRIMARY KEY deduplicates; SQLite
    COUNT(*) per shingle = exact distinct-thread spread. No caps anywhere.
    post_count: posts-in-this-thread containing the shingle (via UPSERT).
    expl_count: posts where the shingle was near an explanatory token.

    thread_meta: first timestamp seen per thread (for trajectory and coverage).
    """
    conn.executescript("""
        PRAGMA journal_mode=WAL;
        PRAGMA synchronous=NORMAL;
        PRAGMA cache_size=-131072;

        CREATE TABLE IF NOT EXISTS shingle_occ (
            shingle    TEXT    NOT NULL,
            thread_id  INTEGER NOT NULL,
            post_count INTEGER NOT NULL DEFAULT 1,
            expl_count INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (shingle, thread_id)
        );

        CREATE TABLE IF NOT EXISTS thread_meta (
            thread_id INTEGER PRIMARY KEY,
            first_ts  TEXT
        );
    """)
    conn.commit()


# ── Checkpoint ────────────────────────────────────────────────────────────────

def load_checkpoint():
    if os.path.exists(CHECKPOINT):
        with open(CHECKPOINT) as f:
            return json.load(f)
    return {"max_id": 0, "rows_processed": 0, "stream_complete": False}


def save_checkpoint(cp):
    with open(CHECKPOINT, "w") as f:
        json.dump(cp, f)


# ── Supabase fetch ────────────────────────────────────────────────────────────

def fetch_page(after_id):
    for attempt in range(5):
        try:
            r = requests.get(
                f"{SUPABASE_URL}/rest/v1/dl_raw_posts",
                headers=FETCH_HEADERS,
                params={
                    "select":    "record_id,thread_id,create_timestamp,body",
                    "record_id": f"gt.{after_id}",
                    "body":      "not.is.null",
                    "order":     "record_id.asc",
                    "limit":     FETCH_BATCH,
                },
                timeout=60,
            )
            if r.status_code == 200:
                return r.json()
            wait = 15 * (attempt + 1)
            print(f"  HTTP {r.status_code} on fetch, waiting {wait}s...", file=sys.stderr)
            time.sleep(wait)
        except Exception as e:
            wait = 15 * (attempt + 1)
            print(f"  Fetch error: {e}, waiting {wait}s...", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError("Fetch failed after 5 attempts")


# ── Phase A: stream ───────────────────────────────────────────────────────────

def phase_stream(conn, cp):
    after_id       = cp["max_id"]
    rows_processed = cp["rows_processed"]

    buf_occ  = []   # (shingle, thread_id, expl_flag) tuples to INSERT
    buf_meta = []   # (thread_id, ts) tuples to INSERT OR IGNORE
    start    = time.time()

    print(f"  Phase A: streaming from record_id {after_id:,} "
          f"({rows_processed:,} rows already done)", file=sys.stderr)

    def flush():
        if buf_meta:
            conn.executemany(
                "INSERT OR IGNORE INTO thread_meta (thread_id, first_ts) VALUES (?, ?)",
                buf_meta,
            )
        if buf_occ:
            conn.executemany(
                """
                INSERT INTO shingle_occ (shingle, thread_id, post_count, expl_count)
                VALUES (?, ?, 1, ?)
                ON CONFLICT(shingle, thread_id) DO UPDATE SET
                    post_count = post_count + 1,
                    expl_count = expl_count + excluded.expl_count
                """,
                buf_occ,
            )
        conn.commit()

    while True:
        rows = fetch_page(after_id)
        if not rows:
            break

        for row in rows:
            rid  = row["record_id"]
            tid  = row.get("thread_id") or rid
            ts   = row.get("create_timestamp") or None
            body = clean_body(row.get("body") or "")

            shingles, explained = extract_shingles(body)
            for sh in shingles:
                buf_occ.append((sh, tid, 1 if sh in explained else 0))
            buf_meta.append((tid, ts))

        rows_processed += len(rows)
        after_id = rows[-1]["record_id"]

        if len(buf_occ) >= FLUSH_EVERY:
            flush()
            buf_occ  = []
            buf_meta = []

        if rows_processed % 50_000 < FETCH_BATCH:
            elapsed  = time.time() - start
            rate     = rows_processed / elapsed * 60 if elapsed else 0
            db_mb    = os.path.getsize(SCRATCH_DB) // 1024 // 1024
            print(f"  {rows_processed:,} rows | {rate:.0f} rows/min | "
                  f"SQLite: {db_mb}MB", file=sys.stderr)
            save_checkpoint({
                "max_id": after_id,
                "rows_processed": rows_processed,
                "stream_complete": False,
            })

        time.sleep(0.05)

    flush()
    buf_occ  = []
    buf_meta = []

    print(f"\n  Phase A complete: {rows_processed:,} rows.", file=sys.stderr)
    save_checkpoint({
        "max_id": after_id,
        "rows_processed": rows_processed,
        "stream_complete": True,
    })


# ── Phase B: aggregate + score ────────────────────────────────────────────────

def phase_aggregate(conn):
    print("\n  Phase B: aggregating spread in SQLite...", file=sys.stderr)

    total_threads = conn.execute("SELECT COUNT(*) FROM thread_meta").fetchone()[0]
    print(f"  Total distinct threads: {total_threads:,}", file=sys.stderr)

    # Corpus coverage: threads per year (denominator for all trajectories)
    coverage = {}
    for yr, n in conn.execute("""
        SELECT substr(first_ts, 1, 4) AS yr, COUNT(*) AS n
        FROM thread_meta
        WHERE first_ts IS NOT NULL AND first_ts != '' AND length(first_ts) >= 4
        GROUP BY yr ORDER BY yr
    """):
        if yr and yr.isdigit():
            coverage[int(yr)] = n

    ts_fill_pct = conn.execute("""
        SELECT 100.0 * SUM(CASE WHEN first_ts IS NOT NULL AND first_ts != ''
                                THEN 1 ELSE 0 END) / COUNT(*)
        FROM thread_meta
    """).fetchone()[0] or 0.0

    # Aggregate: COUNT(*) per shingle = exact distinct-thread spread (by PRIMARY KEY).
    # SUM(post_count) = total posts containing this shingle (across all threads).
    print("  Computing candidates (this may take a few minutes)...", file=sys.stderr)

    candidates = []
    for row in conn.execute("""
        SELECT
            shingle,
            COUNT(*)        AS spread,
            SUM(post_count) AS total_occ,
            SUM(expl_count) AS expl_occ
        FROM shingle_occ
        GROUP BY shingle
        HAVING COUNT(*) >= ?
        ORDER BY COUNT(*) DESC
    """, (K,)):
        shingle, spread, total_occ, expl_occ = row

        # PRIMARY ranking: IDF-weighted spread.
        # Common phrases (high spread, high total_threads denominator) have lower idf.
        # Distinctive DL-native terms: high spread relative to how rarely they appear.
        idf   = math.log(total_threads / (1.0 + spread))
        score = spread * idf

        # Secondary: crystallization (unexplained usage ratio)
        expl_ratio  = (expl_occ / total_occ) if total_occ > 0 else 0.0
        cryst_score = spread * (1.0 - expl_ratio)

        candidates.append({
            "shingle":        shingle,
            "spread":         spread,           # EXACT distinct-thread count
            "total_occ":      total_occ,
            "expl_occ":       expl_occ,
            "expl_ratio":     round(expl_ratio, 4),
            "idf":            round(idf, 4),
            "score":          round(score, 4),  # PRIMARY ranking signal
            "cryst_score":    round(cryst_score, 2),
        })

    n_candidates = len(candidates)
    print(f"  Candidates with >= {K} distinct threads: {n_candidates:,}", file=sys.stderr)

    # Sort by IDF-weighted score
    candidates.sort(key=lambda x: -x["score"])
    top = candidates[:TOP_N]

    return top, total_threads, coverage, ts_fill_pct, n_candidates


# ── Phase C: enrich with trajectory + first_ts ────────────────────────────────

def phase_enrich(top, conn):
    print(f"\n  Phase C: enriching top {len(top)} with trajectory + first_ts...",
          file=sys.stderr)

    for i, c in enumerate(top):
        # Occurrences by year for this shingle (not normalized — normalization is
        # done at report-read time using the corpus coverage denominator)
        traj = {}
        for yr, cnt in conn.execute("""
            SELECT substr(m.first_ts, 1, 4) AS yr, SUM(o.post_count) AS cnt
            FROM shingle_occ o
            JOIN thread_meta m ON o.thread_id = m.thread_id
            WHERE o.shingle = ? AND m.first_ts IS NOT NULL AND m.first_ts != ''
              AND length(m.first_ts) >= 4
            GROUP BY yr ORDER BY yr
        """, (c["shingle"],)):
            if yr and yr.isdigit():
                traj[yr] = cnt
        c["trajectory"] = traj

        # First occurrence: earliest thread timestamp
        row = conn.execute("""
            SELECT MIN(m.first_ts), o.thread_id
            FROM shingle_occ o
            JOIN thread_meta m ON o.thread_id = m.thread_id
            WHERE o.shingle = ? AND m.first_ts IS NOT NULL AND m.first_ts != ''
        """, (c["shingle"],)).fetchone()
        c["first_ts"]        = row[0] if row and row[0] else None
        c["first_thread_id"] = row[1] if row else None
        c["sample_ids"]      = []   # filled in Phase D

        if (i + 1) % 50 == 0:
            print(f"    enriched {i+1}/{len(top)}", file=sys.stderr)

    return top


# ── Phase D: fetch sample record_ids ─────────────────────────────────────────

def phase_sample_ids(top, conn):
    print(f"\n  Phase D: fetching sample record_ids ({len(top)} candidates)...",
          file=sys.stderr)

    for i, c in enumerate(top):
        # Get up to 3 thread_ids that contain this shingle
        thread_ids = [row[0] for row in conn.execute(
            "SELECT thread_id FROM shingle_occ WHERE shingle = ? LIMIT 3",
            (c["shingle"],)
        )]

        rids = []
        for tid in thread_ids:
            r = requests.get(
                f"{SUPABASE_URL}/rest/v1/dl_raw_posts",
                headers=FETCH_HEADERS,
                params={"select": "record_id", "thread_id": f"eq.{tid}", "limit": 2},
                timeout=20,
            )
            if r.status_code == 200:
                rids.extend(row["record_id"] for row in r.json())
            if len(rids) >= 5:
                break
            time.sleep(0.05)

        c["sample_ids"] = rids[:5]

        if (i + 1) % 50 == 0:
            print(f"    {i+1}/{len(top)} done", file=sys.stderr)

    return top


# ── Phase E: report ───────────────────────────────────────────────────────────

# Terms confirmed as real DL objects in Passes 1–3.
# A correctly-tuned Pass 4b ranking MUST surface these near the top.
KNOWN_POSITIVES = [
    ("eldergay",      "unigram — confirmed catchphrase, 41 threads in 50k sample"),
    ("muriel",        "unigram — confirmed shared_character persona"),
    ("helen lawson",  "bigram — confirmed shared_character persona"),
    ("mary",          "unigram — 'Mary!' catchphrase, 32 threads in 50k sample"),
    ("poo shoes",     "bigram — confirmed shared_character, tight 2016 cluster"),
    ("freeper",       "unigram — confirmed catchphrase (community label)"),
    ("simon halls",   "bigram — recurring handle, 6 body-mention threads"),
    ("liza minnelli", "bigram — 10 threads in 50k sample"),
    ("dionne warwick","bigram — 5 threads in 50k sample"),
    ("peg",           "unigram — 46 threads but noisy (common name)"),
    ("lulu fong",     "bigram — 'Dr Lulu Fong' handle, 10 threads"),
    ("helen",         "unigram — partial match for Helen Lawson"),
]


def write_report(top, total_threads, coverage, ts_fill_pct, n_candidates):
    # Known-positive ranking
    kp_rows = []
    for kp, kp_note in KNOWN_POSITIVES:
        matched = None
        for i, c in enumerate(top):
            if kp in c["shingle"].lower():
                if matched is None or i < matched[0]:
                    matched = (i + 1, c["shingle"], c["spread"], c["score"])
        if matched:
            rank, sh, spr, sc = matched
            kp_rows.append(
                f"| `{kp}` | **#{rank}** as `{sh}` | "
                f"spread={spr:,}, score={sc:.1f} | {kp_note} |"
            )
        else:
            kp_rows.append(
                f"| `{kp}` | **NOT IN TOP {TOP_N}** | — | {kp_note} |"
            )

    # Coverage table
    cov_lines = [f"| {yr} | {n:,} |" for yr, n in sorted(coverage.items())]

    # Top 50 table (pre-classification, raw)
    top50_lines = [
        f"| {i+1} | `{c['shingle'][:45]}` | {c['spread']:,} | {c['total_occ']:,} | "
        f"{c['score']:.1f} | {c['idf']:.3f} | {c['expl_ratio']:.0%} |"
        for i, c in enumerate(top[:50])
    ]

    report = f"""# Pass 4b — Phrase-Emergence Discovery (Corrected Run)
## Appended to DL_PERSONA_SPIKE

**Run date:** August 2026
**Corpus:** `kcyzvdrtjjshcckosjeb` DataLounge archive
**Scratch DB:** `output/spike_pass4b_scratch.db` (can delete after review)
**Status:** **AWAITING HUMAN REVIEW — do not finalize go/no-go until human eyeballs top 50**

---

## WHAT WAS FIXED FROM PASS 4

Pass 4 returned garbage: top 300 were all common English ("in our office", "for few days"),
all scored identically at 25.0. Root cause: `MAX_CAPS=25` capped every shingle's thread
tracking at 25, collapsing all high-spread shingles to the same score. IDF weighting was
also absent — raw spread was the sole ranking signal, which rewards common English.

Pass 4b fixes:
1. No cap on distinct-thread counting. SQLite PRIMARY KEY gives exact cardinality on disk.
2. Score = spread × log(total_threads / (1 + spread)) — IDF rewards rare-high-spread terms.
3. Unigrams included (len ≥ 4, non-stopword). First pass to cover the highest-value class.

---

## SCOPE NOTE — BRIEF §2b

This pass covers **unigrams (len ≥ 4, non-stopword) and bigrams**. Trigrams and 4-grams
excluded to limit scratch-table size. Go/no-go from this pass covers unigrams + bigrams only.
Unigrams ARE the most important class (Eldergay, Muriel, Freeper are all single words);
including them here closes the §2b coverage gap in Pass 4.

---

## COVERAGE NOTE — BRIEF §3b (NON-NEGOTIABLE)

Per-phrase trajectories in this output are RAW POST COUNTS per year. They MUST be read
alongside the corpus denominator below.

> **RULE:** A raw-count peak in year Y is *"documented* in Y", NOT "flared/faded in Y."
> The latter is an unsupported inference until divided by threads-per-year.

`create_timestamp` fill rate: **{ts_fill_pct:.1f}%** of thread_meta rows
(column filled by Phase 3 reparse; 4.4% of posts remain null after reparse).
Any min/max/range in this report is over the populated fraction only.

**Corpus threads-per-year (denominator for all trajectory rates):**

| Year | Corpus threads |
|---|---|
{chr(10).join(cov_lines)}

**Total distinct threads:** {total_threads:,}

---

## METHODOLOGY

| Parameter | Value |
|---|---|
| Candidate shingle types | Unigrams (len ≥ 4, non-stop) + Bigrams (≥1 non-stop token len ≥ 4) |
| K threshold | {K} distinct threads minimum |
| Primary ranking | `spread × log({total_threads:,} / (1 + spread))` (IDF-weighted spread) |
| Secondary ranking | Crystallization score: `spread × (1 − explained_ratio)` |
| Total candidates (K ≥ {K}) | {n_candidates:,} |
| Top N output | {TOP_N} |

---

## VALIDATION — KNOWN-POSITIVE TERMS (the actual go/no-go test)

These terms were confirmed as real DL objects in Passes 1–3.
A correctly-tuned Pass 4b MUST surface terms of this kind near the top.
If confirmed DL objects are buried below common English, the ranking is **STILL BROKEN**.

| Term | Rank in top {TOP_N} | Stats | Notes |
|---|---|---|---|
{chr(10).join(kp_rows)}

---

## TOP 50 CANDIDATES — PRE-CLASSIFICATION (human eyeball required)

**Human review task:** of these 50, how many are plausibly real DL objects vs. common English?
That precision estimate determines whether to classify all {TOP_N} or retune K / add filters.

**Column guide:**
- **Spread:** exact distinct threads (uncapped)
- **Total occ:** total posts containing shingle across those threads
- **Score:** IDF-weighted spread (PRIMARY ranking — higher = more distinctive)
- **IDF:** log({total_threads:,} / (1 + spread)); approaches 0 for ubiquitous phrases
- **Expl%:** fraction of occurrences near explanatory tokens (crystallization proxy)

| Rank | Shingle | Spread | Total occ | Score | IDF | Expl% |
|---|---|---|---|---|---|---|
{chr(10).join(top50_lines)}

---

## NEXT STEP (DO NOT SKIP)

Human reviews the **Top 50** table above and the **Known-Positive** table.

**If known-positives rank high AND top-50 contains recognizable DL-native terms:**
→ Proceed to classify all {TOP_N} candidates using spike_classify.py.

**If known-positives are absent OR top-50 is still dominated by common English:**
→ Report that Pass 4b ranking is STILL BROKEN. Retune before classifying.
→ Options: raise K threshold, add POS filter, extend stopword list, tune IDF formula.

Do NOT write a go/no-go verdict for Pass 4 discovery until this human review is done.
Do NOT run classification on these {TOP_N} until the human says to proceed.
"""

    with open(REPORT_FILE, "w") as f:
        f.write(report)
    print(f"Report written → {REPORT_FILE}", file=sys.stderr)


# ── Entry point ────────────────────────────────────────────────────────────────

def main():
    print("Pass 4b — phrase emergence discovery (corrected)", file=sys.stderr)
    print(f"  Project: {SUPABASE_URL}", file=sys.stderr)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    conn = sqlite3.connect(SCRATCH_DB)
    init_db(conn)

    cp = load_checkpoint()

    if not cp.get("stream_complete"):
        phase_stream(conn, cp)
    else:
        print(f"  Stream already complete ({cp['rows_processed']:,} rows). "
              "Skipping to aggregation.", file=sys.stderr)

    top, total_threads, coverage, ts_fill_pct, n_candidates = phase_aggregate(conn)
    top = phase_enrich(top, conn)
    top = phase_sample_ids(top, conn)

    with open(OUT_FILE, "w") as f:
        json.dump(top, f, indent=2)
    print(f"\nSaved top {len(top)} candidates → {OUT_FILE}", file=sys.stderr)

    write_report(top, total_threads, coverage, ts_fill_pct, n_candidates)

    conn.close()

    print("\nTop 20 by score:", file=sys.stderr)
    for i, c in enumerate(top[:20]):
        print(f"  #{i+1:3d}  score={c['score']:.1f}  idf={c['idf']:.3f}  "
              f"spread={c['spread']:5,}  '{c['shingle']}'", file=sys.stderr)

    print(f"\nPass 4b complete. STOP — awaiting human review of top 50 in report.",
          file=sys.stderr)


if __name__ == "__main__":
    main()
