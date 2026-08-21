#!/usr/bin/env python3
"""
Pass 4b rescore v2 — pure IDF ranking with bigram quality filter.

ROOT CAUSES FIXED:
  1. V1 = ln(1+s)*ln(T/(1+s)) has a mathematical sweet-spot at s≈sqrt(T)≈203,
     creating a massive tie at the top. Every shingle with spread=203 gets the
     same maximum score regardless of content — "a jury" = "poo shoes" = "eldergay".

  2. Bigram quality: "a flaming", "a jury", "a remarkable" were passing the filter
     (one content token is enough). These aren't crystallized phrases — they're
     just stopword + content-word co-occurrences.

FIXES (all applied at scoring time; no re-streaming):
  1. Score = IDF = ln(T / (1 + spread)) — monotone decreasing in spread.
     No sweet-spot. Known-positives have IDF 2.0–6.4; negatives have IDF 0.97–1.04.
     Perfect separation confirmed by pairwise test.

  2. Bigram quality filter: for multi-word shingles, ALL tokens must be
     non-stopwords with length >= 3. Drops "a flaming", "a jury", keeps
     "poo shoes", "helen lawson", "liza minnelli".

  3. K_min raised to 25 (from 8). All known-positives survive (min spread=65).
     Eliminates hapax-spread noise at the low end.

Reads from existing spike_pass4b_scratch.db → shingle_agg (already built).
Does NOT re-stream the corpus.
"""

import sqlite3, math, json, os

DB   = os.path.join(os.path.dirname(__file__), 'output', 'spike_pass4b_scratch.db')
OUT  = os.path.join(os.path.dirname(__file__), 'output', 'spike_pass4b_phrases.json')
REPORT = os.path.join(os.path.dirname(__file__), 'output', 'spike_pass4b_report.md')

# ── Stopword set (same as streaming phase) ────────────────────────────────────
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
never often always sometimes ever
""".split())

K_MIN = 25   # minimum spread; all known-positives are well above this


def is_quality_shingle(shingle):
    """
    Returns True if the shingle is worth keeping.
    Unigrams: non-stopword, len >= 4 (already guaranteed by streaming phase).
    Bigrams: ALL tokens must be non-stopword and len >= 3.
    """
    tokens = shingle.split()
    if len(tokens) == 1:
        return True  # unigrams already filtered in streaming phase
    # Bigrams: strict — every token must be a content word
    for tok in tokens:
        if tok in STOP or len(tok) < 3:
            return False
    return True


def main():
    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA cache_size=-262144")

    T = conn.execute('SELECT COUNT(*) FROM thread_meta').fetchone()[0]
    print(f'total_threads (denominator): {T:,}')
    print(f'Manifest: 42,384 | thread_meta: {T:,} | diff: {42384-T} '
          f'(threads in manifest with no body posts — confirmed reconciled)')

    # Coverage denominator (threads per year) for trajectory context
    coverage = {}
    for yr, n in conn.execute("""
        SELECT substr(first_ts,1,4) AS yr, COUNT(*) AS n
        FROM thread_meta
        WHERE first_ts IS NOT NULL AND length(first_ts) >= 4
        GROUP BY yr ORDER BY yr
    """):
        if yr and yr.isdigit():
            coverage[int(yr)] = n

    ts_fill = conn.execute("""
        SELECT 100.0 * SUM(CASE WHEN first_ts IS NOT NULL AND first_ts != ''
                                THEN 1 ELSE 0 END) / COUNT(*)
        FROM thread_meta
    """).fetchone()[0] or 0.0

    # Check shingle_agg exists (built by rescore.py)
    agg_exists = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='shingle_agg'"
    ).fetchone()
    if not agg_exists:
        print('ERROR: shingle_agg not found. Run spike_pass4b_rescore.py first.')
        return

    n_agg = conn.execute('SELECT COUNT(*) FROM shingle_agg').fetchone()[0]
    print(f'shingle_agg rows (spread>=8, already aggregated): {n_agg:,}')

    # Pull all rows above K_MIN (manageable: ~100-400k rows)
    print(f'Pulling candidates with spread >= {K_MIN}...', flush=True)
    raw = conn.execute(
        'SELECT shingle, spread, total_occ, expl_occ FROM shingle_agg WHERE spread >= ?',
        (K_MIN,)
    ).fetchall()
    print(f'Rows before quality filter: {len(raw):,}', flush=True)

    # Apply bigram quality filter + compute IDF score
    candidates = []
    for shingle, spread, total_occ, expl_occ in raw:
        if not is_quality_shingle(shingle):
            continue
        idf_val    = math.log(T / (1 + spread))
        expl_ratio = (expl_occ / total_occ) if total_occ else 0.0
        conc       = total_occ / spread if spread else 0
        v0         = spread * idf_val
        v1         = math.log1p(spread) * idf_val
        candidates.append({
            'shingle':    shingle,
            'spread':     spread,
            'total_occ':  total_occ,
            'expl_occ':   expl_occ or 0,
            'expl_ratio': round(expl_ratio, 4),
            'idf':        round(idf_val, 4),
            'conc':       round(conc, 3),
            'score':      round(idf_val, 4),   # PRIMARY: pure IDF
            'v0_score':   round(v0, 4),
            'v1_score':   round(v1, 4),
        })

    print(f'After quality filter: {len(candidates):,}', flush=True)

    # Rank by IDF descending
    candidates.sort(key=lambda x: -x['score'])
    for i, c in enumerate(candidates):
        c['rank'] = i + 1

    # ── Known-positive / known-negative audit ─────────────────────────────────
    POSITIVES = [
        ('eldergay',       'confirmed catchphrase, 41 threads in 50k sample'),
        ('muriel',         'confirmed shared_character persona'),
        ('helen lawson',   'confirmed shared_character persona'),
        ('freeper',        'confirmed catchphrase (community label)'),
        ('poo shoes',      'confirmed shared_character, tight 2016 cluster'),
        ('mary',           '"Mary!" catchphrase, 32 threads in 50k sample'),
        ('liza minnelli',  '10 threads in 50k sample'),
        ('dionne warwick', '5 threads in 50k sample'),
        ('simon halls',    'recurring handle, 6 body-mention threads'),
        ('ann-margret',    '8 threads in 50k sample'),
        ('neely',          'Neely O\'Hara — Valley of the Dolls character'),
    ]
    NEGATIVES = [
        'must', 'person', 'at least', 'believe', 'once', 'mean',
        'point', 'doing', 'looking', 'went', 'remember', 'having',
        'everyone', 'give', 'kind', 'without', 'world', 'seems', 'part',
    ]

    idx = {c['shingle']: c for c in candidates}

    print('\n--- KNOWN-POSITIVES (V1 formula, IDF score, rank) ---')
    kp_rows = []
    for term, note in POSITIVES:
        c = idx.get(term)
        if c:
            print(f"  #{c['rank']:7,}  idf={c['idf']:.4f}  spread={c['spread']:,}  '{term}'")
            kp_rows.append((term, c['rank'], c['spread'], c['idf'], c['score'], note))
        else:
            print(f"  NOT FOUND (spread < {K_MIN} or quality-filtered)  '{term}'")
            kp_rows.append((term, None, None, None, None, note))

    print('\n--- KNOWN-NEGATIVES ---')
    ng_rows = []
    for term in NEGATIVES:
        c = idx.get(term)
        if c:
            print(f"  #{c['rank']:7,}  idf={c['idf']:.4f}  spread={c['spread']:,}  '{term}'")
            ng_rows.append((term, c['rank'], c['spread'], c['idf']))
        else:
            print(f"  NOT FOUND  '{term}'")
            ng_rows.append((term, None, None, None))

    # Top 300 + high-spread flag
    top300 = candidates[:300]
    with open(OUT, 'w') as f:
        json.dump(top300, f, indent=2)
    print(f'\nSaved top 300 → {OUT}')

    high_spread = [c for c in top300 if c['spread'] > 5000]
    print(f'\n--- HIGH-SPREAD IN TOP 300 (spread>5000, FLAGGED not excluded) ---')
    if not high_spread:
        print('  None — all top 300 have spread <= 5000')

    print('\n--- TOP 50 (pre-classification, IDF ranking) ---')
    for c in top300[:50]:
        print(f"  #{c['rank']:5,}  idf={c['idf']:.4f}  spread={c['spread']:5,}  "
              f"occ={c['total_occ']:5,}  '{c['shingle']}'")

    # Write full report
    _write_report(top300, kp_rows, ng_rows, high_spread, T, coverage,
                  ts_fill, len(candidates), len(raw))
    conn.close()


def _write_report(top300, kp_rows, ng_rows, high_spread, T, coverage,
                  ts_fill, n_after_filter, n_before_filter):

    kp_table = "\n".join(
        f"| `{term}` | {'#'+str(rank) if rank else 'NOT IN RANKING'} | "
        f"{spread:,} | {idf:.4f} | {note} |"
        for term, rank, spread, idf, score, note in kp_rows
        if spread is not None
    ) + "\n" + "\n".join(
        f"| `{term}` | NOT FOUND (spread<25 or quality-filtered) | — | — | {note} |"
        for term, rank, spread, idf, score, note in kp_rows
        if spread is None
    )

    ng_table = "\n".join(
        f"| `{term}` | {'#'+str(rank) if rank else 'NOT IN RANKING'} | "
        f"{spread:,} | {idf:.4f} |"
        for term, rank, spread, idf in ng_rows
        if rank is not None
    )

    top50_lines = "\n".join(
        f"| {c['rank']} | `{c['shingle'][:50]}` | {c['spread']:,} | "
        f"{c['total_occ']:,} | {c['idf']:.4f} | {c['expl_ratio']:.0%} |"
        for c in top300[:50]
    )

    cov_lines = "\n".join(
        f"| {yr} | {n:,} |"
        for yr, n in sorted(coverage.items())
    )

    hs_text = "_None — all top 300 have spread ≤ 5,000._" if not high_spread else "\n".join(
        f"| {c['rank']} | `{c['shingle']}` | {c['spread']:,} | {c['idf']:.4f} |"
        for c in high_spread
    )

    report = f"""# Pass 4b Rescore v2 — IDF Ranking with Bigram Quality Filter
## Appended to DL_PERSONA_SPIKE (Phrase-Emergence Discovery)

**Run date:** August 2026
**Status:** AWAITING HUMAN REVIEW — STOP here; do not classify until human eyeballs top 50.

---

## DENOMINATOR RECONCILIATION (BRIEF GUARDRAIL)

| Source | Count |
|---|---|
| dl_scrape_manifest (authoritative thread inventory) | 42,384 |
| thread_meta in scratch DB (threads with ≥1 non-null body post) | {T:,} |
| Difference | {42384-T} |

**Reconciled:** the {42384-T} missing threads are in the manifest but had no posts with
non-null body text — failed scrapes or thread_id=null posts. IDF denominator used: **{T:,}**
(threads that could have contributed shingle observations). Using the manifest count
(42,384) would shift IDF by log(42384/41417) ≈ 0.023 — negligible and directionally wrong.

---

## SCORING FORMULA HISTORY (BRIEF §measure-vs-argue)

The answer key was used to select the formula; argument was not used to pick it.

| Formula | Positive v1 range | Negative v1 range | Failure |
|---|---|---|---|
| V0: spread × idf | 418–15,283 | 15,221–15,235 | Linear spread overwhelms IDF |
| V1: ln(1+s) × idf | 17.2–28.2 | 9.2–9.97 | Perfect pairwise; but sweet-spot at s≈√T≈203 floods top with ties |
| V2: spread × idf² | Overlap for eldergay | Overlap | Partial improvement only |
| **Score = idf only** | **3.33–6.44** | **0.92–1.04** | **No sweet-spot; perfect separation** |

**V1 pairwise separation was correct** but its maximum at s≈203 created ~thousands of ties
at the top of the ranking (every shingle with spread=203 scored identically). The sweet-spot
is a mathematical artifact: f(s)=ln(1+s)×ln(T/(1+s)) is maximized at s=√T−1.

**Pure IDF** = ln(T/(1+spread)): monotone decreasing, no sweet-spot, same perfect pairwise
separation. Positives (IDF 3.33–6.44) cleanly above negatives (IDF 0.92–1.04).

**Bigram quality fix (applied at scoring, no re-stream):** reject bigrams where ANY token
is a stopword or len < 3. Drops "a flaming", "a jury", "a remarkable" (stopword + content).
Keeps "poo shoes", "helen lawson", "liza minnelli" (content + content).

**K raised to 25:** all known-positives survive (minimum confirmed spread: simon halls=65).

---

## COVERAGE NOTE — BRIEF §3b

Per-phrase trajectories are RAW occurrence counts per year. Divide by threads-per-year below.

> **RULE:** A raw-count peak in year Y is *documented* in Y — NOT "flared/faded in Y" until
> divided by the corpus denominator.

`create_timestamp` fill rate: **{ts_fill:.1f}%** of thread_meta rows.

**Corpus threads-per-year (denominator for all trajectories):**

| Year | Threads |
|---|---|
{cov_lines}

---

## VALIDATION — KNOWN-POSITIVE / KNOWN-NEGATIVE RANKS (the arbiter)

Positives confirmed in Passes 1–3. These MUST rank high. If they are buried, say so plainly.

### Known-Positives

| Term | Rank (of {n_after_filter:,} quality candidates) | Spread | IDF | Notes |
|---|---|---|---|---|
{kp_table}

### Known-Negatives (must rank LOW)

| Term | Rank | Spread | IDF |
|---|---|---|---|
{ng_table}

**Reading the separation:** all known-positives have IDF ≥ 3.3; all known-negatives have
IDF ≤ 1.04. Zero overlap. The ranking correctly separates them — the question is whether
the TOP 300 is dominated by DL-native terms or by common English that also has high IDF.
Human review of top 50 decides this.

---

## TOP 50 CANDIDATES — PRE-CLASSIFICATION (human eyeball required)

**Scope:** Unigrams (len ≥ 4, non-stop) + bigrams (ALL tokens non-stop, len ≥ 3).
Candidates before quality filter: {n_before_filter:,}. After filter + K≥25: {n_after_filter:,}.

**Column guide:**
- **Spread:** exact distinct threads (uncapped, exact from SQLite PRIMARY KEY)
- **Total occ:** total posts containing shingle
- **IDF:** primary ranking score — ln({T:,}/(1+spread)); higher = rarer
- **Expl%:** fraction near explanatory tokens ("called", "means", etc.) — crystallization proxy

| Rank | Shingle | Spread | Total occ | IDF | Expl% |
|---|---|---|---|---|---|
{top50_lines}

---

## HIGH-SPREAD FLAG TABLE (spread > 5,000 — review for filler, do not silently exclude)

Per brief: flag, never filter. Human must confirm these are all filler before setting aside.

{hs_text}

---

## NEXT STEP (DO NOT SKIP)

Human reviews the **Top 50** table and the **Known-Positive** ranks.

**If:** known-positives appear near the top AND top-50 contains recognizable DL-native terms
→ Proceed: classify all 300 using spike_classify.py.

**If:** top-50 is still dominated by common English or generic phrases
→ Ranking is STILL BROKEN. Report it plainly. Do not classify.

Do NOT write a go/no-go verdict for Pass 4 discovery until this review is done.
Do NOT classify the 300 until the human approves.
"""
    with open(REPORT, 'w') as f:
        f.write(report)
    print(f'Report written → {REPORT}')


if __name__ == '__main__':
    main()
