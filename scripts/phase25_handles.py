#!/usr/bin/env python3
"""
Phase 2.5 — Methods B & C: Handle/signature detection + voice scatter check.

Method B:
  - Query dl_raw_posts.author for non-"Anonymous" handles in the sample + full corpus
  - Count distinct handles, frequencies, first/last record_id seen
  - Search dl_sample_embeddings.clean_body for known persona names and signature phrases
  - Report: how many personas surface from handles/signatures vs. semantic clustering

Method C (voice scatter):
  - Take top 5 non-Anonymous handles (by post count in sample)
  - Look up their cluster assignments in output/clusters.jsonl
  - Report: are their posts concentrated (1-2 clusters) or scattered (many clusters + noise)?
  - Verdict: if scattered → persona is a voice phenomenon, not detectable by content embedding

Reads:  output/sample_50k.jsonl, output/clusters.jsonl
Writes: output/handles_report.json
"""

import json
import os
import sys
import time
from collections import Counter, defaultdict

import requests

# ── Config ────────────────────────────────────────────────────────────────────

def load_env(path=".env"):
    for line in open(path):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

load_env(os.path.join(os.path.dirname(__file__), ".env"))

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
assert "kcyzvdrtjjshcckosjeb" in SUPABASE_URL, "Wrong project"

OUTPUT_DIR   = os.path.join(os.path.dirname(__file__), "output")
SAMPLE_FILE  = os.path.join(OUTPUT_DIR, "sample_50k.jsonl")
CLUSTERS_FILE= os.path.join(OUTPUT_DIR, "clusters.jsonl")
REPORT_FILE  = os.path.join(OUTPUT_DIR, "handles_report.json")

HEADERS = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}

# Persona names mentioned in the NYT obituary and known DL lore.
# These are names we search for in post bodies to detect in-character writing.
PERSONA_NAMES = [
    "Helen Lawson",
    "Helen lawson",
    "helen lawson",
    "Peg",       # Republican lesbian character (search with context)
    "Dionne Warwick",
    "dionne warwick",
    "Dionne",
    "Freeper",
    "freeper",
    "Miss Warwick",
    "posting as",
    "Posting as",
    "I am Peg",
    "as Peg",
    "Valley of the Dolls",
    "valley of the dolls",
]

# ── Load sample record_ids ────────────────────────────────────────────────────

def load_sample_ids():
    ids = []
    with open(SAMPLE_FILE) as f:
        for line in f:
            p = json.loads(line)
            ids.append(p["record_id"])
    return ids

# ── Load cluster assignments ──────────────────────────────────────────────────

def load_cluster_map():
    """Returns {record_id: cluster_id}"""
    m = {}
    with open(CLUSTERS_FILE) as f:
        for line in f:
            row = json.loads(line)
            m[row["record_id"]] = row["cluster_id"]
    return m

# ── Query author field for sample ─────────────────────────────────────────────

def fetch_sample_authors(record_ids):
    """
    Fetch author field for all sample record_ids.
    Batches into chunks of 500 to stay under URL length limits.
    Returns list of {record_id, author} dicts.
    """
    all_rows = []
    chunk_size = 500
    for i in range(0, len(record_ids), chunk_size):
        chunk = record_ids[i:i + chunk_size]
        id_list = ",".join(str(r) for r in chunk)
        r = requests.get(
            f"{SUPABASE_URL}/rest/v1/dl_raw_posts",
            headers=HEADERS,
            params={
                "select": "record_id,author",
                "record_id": f"in.({id_list})",
                "limit": chunk_size,
            },
            timeout=30,
        )
        if r.status_code != 200:
            print(f"  Author fetch chunk {i//chunk_size} failed: {r.status_code}", file=sys.stderr)
            time.sleep(5)
            continue
        all_rows.extend(r.json())
        if i % 5000 == 0 and i > 0:
            print(f"  Author fetch: {i:,}/{len(record_ids):,}...", file=sys.stderr)
        time.sleep(0.2)
    return all_rows

# ── Query full corpus for non-Anonymous authors ───────────────────────────────

def fetch_full_corpus_non_anon():
    """
    Get all non-Anonymous author posts from the full corpus.
    First checks the count; paginates if manageable (< 200k).
    Returns list of {record_id, author} or None if corpus too large to paginate.
    """
    # Get count first
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/dl_raw_posts",
        headers={**HEADERS, "Prefer": "count=exact"},
        params={
            "select": "record_id",
            "author": "neq.Anonymous",
            "limit": 1,
        },
        timeout=30,
    )
    content_range = r.headers.get("Content-Range", "")
    total_non_anon = None
    if "/" in content_range:
        try:
            total_non_anon = int(content_range.split("/")[1])
        except ValueError:
            pass

    print(f"  Full corpus non-Anonymous posts: {total_non_anon}", file=sys.stderr)

    if total_non_anon is None or total_non_anon > 200_000:
        print(f"  Corpus too large to paginate fully — sampling first 50k non-anon posts", file=sys.stderr)
        max_fetch = 50_000
    else:
        max_fetch = total_non_anon

    all_rows = []
    offset = 0
    while len(all_rows) < max_fetch:
        r = requests.get(
            f"{SUPABASE_URL}/rest/v1/dl_raw_posts",
            headers=HEADERS,
            params={
                "select": "record_id,author",
                "author": "neq.Anonymous",
                "order": "record_id.asc",
                "limit": 1000,
                "offset": offset,
            },
            timeout=30,
        )
        if r.status_code != 200:
            print(f"  Corpus non-anon fetch failed at offset {offset}: {r.status_code}", file=sys.stderr)
            break
        rows = r.json()
        if not rows:
            break
        all_rows.extend(rows)
        if len(rows) < 1000:
            break
        offset += 1000
        if offset % 10000 == 0:
            print(f"  Non-anon corpus: fetched {len(all_rows):,}...", file=sys.stderr)
        time.sleep(0.2)

    return all_rows, total_non_anon

# ── Persona body search in sample embeddings ──────────────────────────────────

def search_persona_bodies():
    """
    Search dl_sample_embeddings.clean_body for known persona names/phrases.
    Uses ilike filter. Returns dict: {phrase: list of record_ids}.
    """
    results = {}
    key_phrases = [
        "Helen Lawson",
        "Peg the",       # avoid false positives on "peg" alone
        "as Peg,",
        "Dionne Warwick",
        "posting as",
        "Valley of the Dolls",
        "Freeper Madness",
    ]
    for phrase in key_phrases:
        r = requests.get(
            f"{SUPABASE_URL}/rest/v1/dl_sample_embeddings",
            headers=HEADERS,
            params={
                "select": "record_id",
                "clean_body": f"ilike.*{phrase}*",
                "limit": 1000,
            },
            timeout=30,
        )
        if r.status_code != 200:
            results[phrase] = {"count": 0, "record_ids": []}
            continue
        rows = r.json()
        results[phrase] = {
            "count": len(rows),
            "record_ids": [r2["record_id"] for r2 in rows],
        }
        print(f"  Body search '{phrase}': {len(rows)} hits", file=sys.stderr)
        time.sleep(0.5)
    return results

# ── Method C: scatter analysis for top handles ────────────────────────────────

def check_voice_scatter(top_handles, sample_author_map, cluster_map):
    """
    For each top handle, get their record_ids in the sample,
    look up cluster assignments, compute scatter.
    Returns dict: {handle: {record_ids, cluster_distribution, scattered}}
    """
    results = {}
    for handle, count in top_handles:
        rids = [rid for rid, auth in sample_author_map.items() if auth == handle]
        if not rids:
            continue
        cluster_ids = [cluster_map.get(rid, "missing") for rid in rids]
        cluster_counts = Counter(cluster_ids)
        noise_count = cluster_counts.get(-1, 0)
        n_distinct_clusters = len([c for c in cluster_counts if c != -1])
        is_scattered = n_distinct_clusters > 2 or (n_distinct_clusters > 0 and noise_count > len(rids) * 0.4)
        results[handle] = {
            "post_count_in_sample": count,
            "cluster_distribution": dict(cluster_counts.most_common()),
            "n_distinct_clusters": n_distinct_clusters,
            "noise_count": noise_count,
            "scattered": is_scattered,
            "verdict": (
                "SCATTERED — voice phenomenon, not detectable by content embedding"
                if is_scattered else
                "CONCENTRATED — possibly detectable by content clustering"
            ),
        }
    return results

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Phase 2.5 — Methods B & C: Handle detection + voice scatter", file=sys.stderr)

    # Load data
    sample_ids  = load_sample_ids()
    cluster_map = load_cluster_map()
    print(f"Sample: {len(sample_ids):,} posts, cluster map: {len(cluster_map):,}", file=sys.stderr)

    # ── Method B: sample author analysis ─────────────────────────────────────
    print("\n[Method B] Fetching author field for sample...", file=sys.stderr)
    author_rows = fetch_sample_authors(sample_ids)
    sample_author_map = {row["record_id"]: row.get("author") or "Anonymous" for row in author_rows}

    all_authors = list(sample_author_map.values())
    author_counter = Counter(all_authors)
    total_non_anon_sample = sum(v for k, v in author_counter.items() if k != "Anonymous")
    distinct_handles_sample = len([k for k in author_counter if k != "Anonymous"])
    top_handles = [(k, v) for k, v in author_counter.most_common(50) if k != "Anonymous"]

    print(f"  Total posts with author data: {len(author_rows):,}", file=sys.stderr)
    print(f"  Non-Anonymous posts in sample: {total_non_anon_sample:,}", file=sys.stderr)
    print(f"  Distinct non-Anonymous handles in sample: {distinct_handles_sample:,}", file=sys.stderr)
    print(f"  Top handles: {top_handles[:10]}", file=sys.stderr)

    # ── Method B: full corpus non-Anonymous ──────────────────────────────────
    print("\n[Method B] Querying full corpus for non-Anonymous authors...", file=sys.stderr)
    corpus_rows, total_non_anon_corpus = fetch_full_corpus_non_anon()
    corpus_author_counter = Counter(row.get("author") for row in corpus_rows if row.get("author") != "Anonymous")
    top_corpus_handles = corpus_author_counter.most_common(50)
    print(f"  Distinct handles in corpus fetch: {len(corpus_author_counter):,}", file=sys.stderr)
    print(f"  Top corpus handles: {top_corpus_handles[:10]}", file=sys.stderr)

    # ── Method B: body signature search ──────────────────────────────────────
    print("\n[Method B] Searching post bodies for persona signatures...", file=sys.stderr)
    body_hits = search_persona_bodies()

    # ── Method C: voice scatter for top handles ───────────────────────────────
    print("\n[Method C] Checking voice scatter for top handles...", file=sys.stderr)
    top5 = [(k, v) for k, v in top_handles[:10]]
    scatter = check_voice_scatter(top5, sample_author_map, cluster_map)
    for handle, info in scatter.items():
        print(f"  {handle}: {info['post_count_in_sample']} posts, "
              f"{info['n_distinct_clusters']} clusters, {info['noise_count']} noise — {info['verdict']}", file=sys.stderr)

    # ── Verdict ───────────────────────────────────────────────────────────────
    n_scattered = sum(1 for v in scatter.values() if v["scattered"])
    verdict_b = (
        f"Sample: {total_non_anon_sample} non-Anonymous posts across {distinct_handles_sample} distinct handles. "
        f"Full corpus: {total_non_anon_corpus} total non-Anonymous posts (fetched {len(corpus_rows)}). "
        f"Top handles: {[h for h, c in top_handles[:5]]}. "
        f"Body signature hits: { {k: v['count'] for k, v in body_hits.items()} }."
    )
    verdict_c = (
        f"{n_scattered}/{len(scatter)} of top handles are scatter-distributed across clusters. "
        + ("Personas are a VOICE phenomenon — content embedding alone cannot surface them. "
           "Full build needs separate signature/stylometric detection."
           if n_scattered > 0 else
           "Handles are concentrated in clusters — may be detectable by content embedding.")
    )

    report = {
        "sample_author_stats": {
            "total_posts_with_author_data": len(author_rows),
            "non_anonymous_posts_in_sample": total_non_anon_sample,
            "distinct_handles_in_sample": distinct_handles_sample,
            "top_handles_in_sample": top_handles[:30],
        },
        "corpus_author_stats": {
            "total_non_anonymous_in_corpus": total_non_anon_corpus,
            "corpus_rows_fetched": len(corpus_rows),
            "distinct_handles_in_corpus_fetch": len(corpus_author_counter),
            "top_handles_in_corpus": top_corpus_handles[:30],
        },
        "body_signature_hits": body_hits,
        "method_c_voice_scatter": scatter,
        "verdict_method_b": verdict_b,
        "verdict_method_c": verdict_c,
    }

    with open(REPORT_FILE, "w") as f:
        json.dump(report, f, indent=2)

    print(f"\nVerdict B: {verdict_b}", file=sys.stderr)
    print(f"Verdict C: {verdict_c}", file=sys.stderr)
    print(f"\nSaved: {REPORT_FILE}", file=sys.stderr)

if __name__ == "__main__":
    main()
