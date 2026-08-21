#!/usr/bin/env python3
"""
Pass 4b rescore — computes V1 = ln(1+spread) * ln(T/(1+spread)) in SQLite.
Creates shingle_agg materialized table for fast top-N extraction.
"""
import sqlite3, math, json, os, sys

DB   = os.path.join(os.path.dirname(__file__), 'output', 'spike_pass4b_scratch.db')
OUT  = os.path.join(os.path.dirname(__file__), 'output', 'spike_pass4b_phrases.json')

conn = sqlite3.connect(DB)
conn.execute("PRAGMA cache_size=-262144")

T = conn.execute('SELECT COUNT(*) FROM thread_meta').fetchone()[0]
print(f'total_threads: {T:,}', flush=True)

print('Creating shingle_agg table (this takes several minutes)...', flush=True)
conn.execute("DROP TABLE IF EXISTS shingle_agg")
conn.execute(f"""
    CREATE TABLE shingle_agg AS
    SELECT
        shingle,
        COUNT(*)        AS spread,
        SUM(post_count) AS total_occ,
        SUM(expl_count) AS expl_occ,
        ln(1.0 + COUNT(*)) * ln({T}.0 / (1.0 + COUNT(*))) AS v1_score
    FROM shingle_occ
    GROUP BY shingle
    HAVING COUNT(*) >= 8
""")
conn.execute("CREATE INDEX idx_agg_v1 ON shingle_agg(v1_score DESC)")
conn.commit()

n = conn.execute('SELECT COUNT(*) FROM shingle_agg').fetchone()[0]
print(f'shingle_agg rows (spread>=8): {n:,}', flush=True)

print('Pulling top 300...', flush=True)
top300_rows = conn.execute("""
    SELECT shingle, spread, total_occ, expl_occ, v1_score
    FROM shingle_agg
    ORDER BY v1_score DESC
    LIMIT 300
""").fetchall()

candidates = []
for i, (shingle, spread, total_occ, expl_occ, v1_score) in enumerate(top300_rows):
    idf_val    = math.log(T / (1 + spread))
    conc       = total_occ / spread if spread else 0
    expl_ratio = (expl_occ / total_occ) if total_occ else 0.0
    v0         = spread * idf_val
    v2         = spread * idf_val ** 2
    candidates.append({
        'rank':       i + 1,
        'shingle':    shingle,
        'spread':     spread,
        'total_occ':  total_occ,
        'expl_occ':   expl_occ or 0,
        'expl_ratio': round(expl_ratio, 4),
        'idf':        round(idf_val, 4),
        'conc':       round(conc, 3),
        'v0_score':   round(v0, 4),
        'v1_score':   round(v1_score, 4),
        'v2_score':   round(v2, 4),
        'sample_ids': [],
    })

with open(OUT, 'w') as f:
    json.dump(candidates, f, indent=2)
print(f'Top 300 saved → {OUT}', flush=True)

# ── Known-positive / known-negative audit ─────────────────────────────────────
POSITIVES = [
    'eldergay', 'muriel', 'helen lawson', 'freeper', 'poo shoes',
    'mary', 'liza minnelli', 'dionne warwick', 'simon halls', 'ann-margret', 'neely',
    # additional confirmed DL objects
    'peg', 'lulu fong', 'neely ohara',
]
NEGATIVES = [
    'must', 'person', 'at least', 'believe', 'once', 'mean', 'point',
    'doing', 'looking', 'went', 'remember', 'having', 'everyone',
    'give', 'kind', 'without', 'world', 'seems', 'part',
]

def lookup(term):
    row = conn.execute(
        'SELECT spread, total_occ, v1_score FROM shingle_agg WHERE shingle=?', (term,)
    ).fetchone()
    if not row:
        return None
    sp, occ, v1 = row
    rank = conn.execute(
        'SELECT COUNT(*)+1 FROM shingle_agg WHERE v1_score > ?', (v1,)
    ).fetchone()[0]
    return {'spread': sp, 'total_occ': occ, 'v1': v1, 'rank': rank}

print('\n--- KNOWN-POSITIVES (must rank high) ---')
for term in POSITIVES:
    r = lookup(term)
    if r:
        print(f"  #{r['rank']:6,}  v1={r['v1']:.4f}  spread={r['spread']:,}  '{term}'")
    else:
        print(f"  NOT FOUND  '{term}'")

print('\n--- KNOWN-NEGATIVES (must rank low) ---')
for term in NEGATIVES:
    r = lookup(term)
    if r:
        print(f"  #{r['rank']:6,}  v1={r['v1']:.4f}  spread={r['spread']:,}  '{term}'")
    else:
        print(f"  NOT FOUND  '{term}'")

# High-spread flag: spread > 5000 in top 300 (visible, not excluded)
high_spread = [c for c in candidates if c['spread'] > 5000]
print(f'\n--- HIGH-SPREAD IN TOP 300 (spread>5000, flagged not excluded) ---')
for c in high_spread:
    print(f"  #{c['rank']:3d}  v1={c['v1_score']:.4f}  spread={c['spread']:,}  '{c['shingle']}'")

print('\n--- TOP 50 (V1 ranking) ---')
for c in candidates[:50]:
    print(f"  #{c['rank']:3d}  v1={c['v1_score']:.4f}  spread={c['spread']:5,}  "
          f"idf={c['idf']:.3f}  occ={c['total_occ']:,}  '{c['shingle']}'")

conn.close()
print('\nDone.')
