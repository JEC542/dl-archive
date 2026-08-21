#!/usr/bin/env python3
"""
Pass 4b rescore v3 — formula comparison A–D.

Reads existing shingle_agg (built by rescore.py) from spike_pass4b_scratch.db.
Applies bigram quality filter. Scores K>=8 candidates under 4 formulas.
Shows actual top-50 per formula + known-positive/negative ranks.
Also shows the K=8–25 band (to confirm floor isn't clipping real objects).

FORMULAS (all monotone increasing in spread, no sweet-spot):
  A: idf × log(1 + log(1 + spread))       — log-log spread, very gentle
  B: idf^2 × log(1 + spread)              — rarity-dominant
  C: idf × log(1 + spread)                — plain sublinear reference
  D: idf × log(1 + spread) × log(1 + conc)  — adds burstiness/concentration
  where idf = ln(total_threads / (1 + spread))
        conc = total_occ / spread
"""

import sqlite3, math, json, os

DB     = os.path.join(os.path.dirname(__file__), 'output', 'spike_pass4b_scratch.db')
REPORT = os.path.join(os.path.dirname(__file__), 'output', 'spike_pass4b_report.md')

# ── Stopword set ──────────────────────────────────────────────────────────────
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

def is_quality(shingle):
    """Bigrams: both tokens non-stop len>=3. Unigrams: pass (already filtered upstream)."""
    tokens = shingle.split()
    if len(tokens) == 1:
        return True
    for tok in tokens:
        if tok in STOP or len(tok) < 3:
            return False
    return True

KNOWN_POSITIVES = [
    'eldergay', 'muriel', 'helen lawson', 'freeper', 'poo shoes',
    'mary', 'simon halls', 'ann-margret', 'neely',
    'liza minnelli', 'dionne warwick',
]
KNOWN_NEGATIVES = [
    'must', 'person', 'at least', 'believe', 'once',
    'mean', 'point', 'doing', 'looking', 'went',
]

def main():
    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA cache_size=-262144")

    # ── Denominator verification ──────────────────────────────────────────────
    T = conn.execute('SELECT COUNT(*) FROM thread_meta').fetchone()[0]
    MANIFEST = 42384
    print(f'total_threads (thread_meta): {T:,}')
    print(f'Manifest (dl_scrape_manifest): {MANIFEST:,}  diff: {MANIFEST-T}')
    print(f'Denominator used for IDF: {T:,}  (threads with observed shingle data)')

    # ── Load candidates (K>=8, quality-filtered) ──────────────────────────────
    print('\nLoading shingle_agg (spread>=8)...', flush=True)
    raw = conn.execute(
        'SELECT shingle, spread, total_occ, expl_occ FROM shingle_agg WHERE spread >= 8'
    ).fetchall()
    print(f'  Rows before quality filter: {len(raw):,}')

    candidates = []
    for shingle, spread, total_occ, expl_occ in raw:
        if not is_quality(shingle):
            continue
        idf  = math.log(T / (1 + spread))
        conc = total_occ / spread if spread else 1.0
        expl_ratio = (expl_occ / total_occ) if total_occ else 0.0
        candidates.append({
            'shingle':    shingle,
            'spread':     spread,
            'total_occ':  total_occ,
            'expl_ratio': round(expl_ratio, 4),
            'idf':        round(idf, 4),
            'conc':       round(conc, 3),
            # formulas — computed here, rounded for output
            'A': idf * math.log1p(math.log1p(spread)),
            'B': (idf ** 2) * math.log1p(spread),
            'C': idf * math.log1p(spread),
            'D': idf * math.log1p(spread) * math.log1p(conc),
        })

    print(f'  After quality filter (K>=8): {len(candidates):,}')

    # ── K=8–25 band inspection ────────────────────────────────────────────────
    band = [c for c in candidates if 8 <= c['spread'] <= 25]
    # Sort by C-score (a reasonable default for the band inspection)
    band.sort(key=lambda x: -x['C'])
    print(f'\n  K=8-25 band size: {len(band):,}')

    # ── Score + rank each formula ─────────────────────────────────────────────
    formulas = ['A', 'B', 'C', 'D']
    ranked   = {}  # formula -> sorted candidates list

    for f in formulas:
        sorted_f = sorted(candidates, key=lambda x: -x[f])
        for i, c in enumerate(sorted_f):
            c[f'rank_{f}'] = i + 1
        ranked[f] = sorted_f

    # ── Print top-50 per formula ──────────────────────────────────────────────
    for f in formulas:
        print(f'\n{"="*80}')
        print(f'FORMULA {f} — top 50')
        print(f'{"="*80}')
        for c in ranked[f][:50]:
            print(f"  #{c[f'rank_{f}']:5d}  {f}={c[f]:.4f}  idf={c['idf']:.3f}  "
                  f"spread={c['spread']:5,}  occ={c['total_occ']:5,}  "
                  f"conc={c['conc']:.1f}  '{c['shingle']}'")

    # ── Known-positive / known-negative ranks ─────────────────────────────────
    idx = {c['shingle']: c for c in candidates}

    print(f'\n{"="*80}')
    print('KNOWN-POSITIVE RANKS (all formulas)')
    print(f'{"="*80}')
    print(f"  {'Term':<22} {'Spread':>7} {'IDF':>6}  " +
          "  ".join(f"  Rank-{f} / Score-{f}" for f in formulas))
    for term in KNOWN_POSITIVES:
        c = idx.get(term)
        if c:
            parts = "  ".join(
                f"  #{c[f'rank_{f}']:6,} / {c[f]:.3f}" for f in formulas
            )
            print(f"  {term:<22} {c['spread']:>7,} {c['idf']:>6.3f}  {parts}")
        else:
            print(f"  {term:<22}  NOT FOUND (below K=8 or quality-filtered)")

    print(f'\n{"="*80}')
    print('KNOWN-NEGATIVE RANKS (all formulas)')
    print(f'{"="*80}')
    for term in KNOWN_NEGATIVES:
        c = idx.get(term)
        if c:
            parts = "  ".join(
                f"  #{c[f'rank_{f}']:6,} / {c[f]:.3f}" for f in formulas
            )
            print(f"  {term:<22} {c['spread']:>7,} {c['idf']:>6.3f}  {parts}")
        else:
            print(f"  {term:<22}  NOT FOUND")

    # ── K=8–25 band — print top 100 by formula C ─────────────────────────────
    print(f'\n{"="*80}')
    print(f'K=8–25 BAND — top 100 by formula C (confirm floor not clipping real objects)')
    print(f'{"="*80}')
    for c in band[:100]:
        print(f"  spread={c['spread']:3d}  C={c['C']:.4f}  idf={c['idf']:.3f}  "
              f"occ={c['total_occ']:4,}  '{c['shingle']}'")

    # ── Write report ──────────────────────────────────────────────────────────
    _write_report(formulas, ranked, idx, band, T, MANIFEST, len(candidates), len(raw))
    conn.close()
    print(f'\nReport → {REPORT}')
    print('DONE — awaiting human review of top-50 tables to pick winning formula.')


def _top50_table(ranked_f, f):
    lines = []
    for c in ranked_f[:50]:
        lines.append(
            f"| {c[f'rank_{f}']} | `{c['shingle'][:50]}` | {c['spread']:,} | "
            f"{c['total_occ']:,} | {c['idf']:.3f} | {c[f]:.4f} | {c['conc']:.1f} | {c['expl_ratio']:.0%} |"
        )
    return "\n".join(lines)


def _kp_table(formulas, idx, known_positives):
    rows = []
    hdr_scores = " | ".join(f"Rank-{f} / Score" for f in formulas)
    rows.append(f"| Term | Spread | IDF | {hdr_scores} |")
    rows.append("|---|---|---|" + "|".join("---|---" for _ in formulas) + "|")
    for term in known_positives:
        c = idx.get(term)
        if c:
            scores = " | ".join(f"#{c[f'rank_{f}']:,} / {c[f]:.3f}" for f in formulas)
            rows.append(f"| `{term}` | {c['spread']:,} | {c['idf']:.3f} | {scores} |")
        else:
            rows.append(f"| `{term}` | — | — | " + " | ".join("NOT FOUND" for _ in formulas) + " |")
    return "\n".join(rows)


def _write_report(formulas, ranked, idx, band, T, MANIFEST, n_candidates, n_before):
    KNOWN_POSITIVES = [
        'eldergay', 'muriel', 'helen lawson', 'freeper', 'poo shoes',
        'mary', 'simon halls', 'ann-margret', 'neely', 'liza minnelli', 'dionne warwick',
    ]
    KNOWN_NEGATIVES = [
        'must', 'person', 'at least', 'believe', 'once',
        'mean', 'point', 'doing', 'looking', 'went',
    ]

    formula_desc = {
        'A': '`idf × log(1 + log(1 + spread))` — log-log spread, very gentle reward',
        'B': '`idf² × log(1 + spread)` — rarity-dominant',
        'C': '`idf × log(1 + spread)` — plain sublinear reference',
        'D': '`idf × log(1 + spread) × log(1 + conc)` — adds concentration/burstiness',
    }

    sections = []
    for f in formulas:
        top50_tbl = _top50_table(ranked[f], f)
        sections.append(f"""
## Formula {f}: {formula_desc[f]}

| Rank | Shingle | Spread | Total occ | IDF | Score | Conc | Expl% |
|---|---|---|---|---|---|---|---|
{top50_tbl}
""")

    kp_tbl = _kp_table(formulas, idx, KNOWN_POSITIVES)

    ng_rows = []
    for term in KNOWN_NEGATIVES:
        c = idx.get(term)
        if c:
            scores = " | ".join(f"#{c[f'rank_{f}']:,} / {c[f]:.3f}" for f in formulas)
            ng_rows.append(f"| `{term}` | {c['spread']:,} | {c['idf']:.3f} | {scores} |")
    hdr_scores = " | ".join(f"Rank-{f} / Score" for f in formulas)
    ng_table = (f"| Term | Spread | IDF | {hdr_scores} |\n"
                "|---|---|---|" + "|".join("---|---" for _ in formulas) + "|\n"
                + "\n".join(ng_rows))

    band_rows = "\n".join(
        f"| {c['spread']} | `{c['shingle'][:50]}` | {c['idf']:.3f} | "
        f"{c['C']:.4f} | {c['total_occ']} |"
        for c in band[:100]
    )

    report = f"""# Pass 4b Rescore v3 — Formula Comparison A–D
## Appended to DL_PERSONA_SPIKE (Phrase-Emergence Discovery)

**Run date:** August 2026
**Status:** AWAITING HUMAN REVIEW — pick winning formula by top-50 density, then proceed.

---

## DENOMINATOR RECONCILIATION

| Source | Count |
|---|---|
| dl_scrape_manifest (authoritative thread inventory) | {MANIFEST:,} |
| thread_meta in scratch DB | {T:,} |
| Difference (manifest threads with no body posts) | {MANIFEST-T} |

**IDF denominator used: {T:,}** — threads that contributed shingle observations.

---

## METHODOLOGY

- **Data:** existing `shingle_agg` table (built by pass4b_rescore.py; no re-stream)
- **Quality filter:** bigrams require BOTH tokens non-stopword, len≥3 ("a jury" → dropped)
- **Spread floor:** K≥8 (original floor); band K=8–25 inspected separately
- **Candidates after filter:** {n_candidates:,} (of {n_before:,} before quality filter)
- **idf = ln({T:,} / (1 + spread))**
- **conc = total_occ / spread** (mean posts-per-thread where shingle appears)

Formulas tested:
| Formula | Expression | Property |
|---|---|---|
| A | idf × log(1 + log(1 + spread)) | log-log spread — very gentle, monotone |
| B | idf² × log(1 + spread) | rarity-dominant |
| C | idf × log(1 + spread) | plain sublinear reference |
| D | idf × log(1 + spread) × log(1 + conc) | adds burstiness/concentration |

---

## KNOWN-POSITIVE RANKS (all formulas)

{kp_tbl}

---

## KNOWN-NEGATIVE RANKS (all formulas)

{ng_table}

---

## TOP-50 PER FORMULA (the arbiter — judge by top-50 density of real DL objects)

**Column guide:** Spread=exact distinct threads | Conc=mean occ per thread | Expl%=near explanatory tokens
{"".join(sections)}

---

## K=8–25 BAND (confirm floor not clipping real objects)

{len(band):,} candidates in this spread range. Top 100 by formula C shown.
Inspect: if any recognizable DL-native terms appear here, the floor should stay at K=8.
If this band is pure nonce/noise, raising K to 25 is safe.

| Spread | Shingle | IDF | Score-C | Total occ |
|---|---|---|---|---|
{band_rows}

---

## NEXT STEP

Human reviews the four top-50 tables above. Pick the formula whose top-50 is densest
with recognizable DL-native terms (characters, catchphrases, running jokes, proper names).
Then confirm whether the K=8–25 band contains any real objects worth keeping.
Report back: recommended formula + whether to keep K=8 or raise to 25.

Do NOT classify the 300 until the human approves the winning formula and top-50.
"""

    with open(REPORT, 'w') as f:
        f.write(report)


if __name__ == '__main__':
    main()
