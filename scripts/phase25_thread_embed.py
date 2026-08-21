#!/usr/bin/env python3
"""
Phase 2.5 — Q2 Check B: Thread-level embedding test.

Test: does embedding at THREAD level (concatenated posts) produce lower noise
and more coherent cultural units than post-level embedding?

Method:
  1. Load sample_50k.jsonl, group by thread_id
  2. Select threads with ≥3 posts in the sample (more representative threads)
  3. Concatenate their clean_body up to 3,000 chars per thread
  4. Embed ~2,000 threads via OpenAI text-embedding-3-small
  5. UMAP + HDBSCAN with proportional settings
  6. Compare: noise rate, cluster count, coherence vs. post-level baseline

Only NEW embeddings: thread-level (not re-embedding the 50k posts).

Writes: output/thread_clusters.jsonl, output/thread_summary.json
"""

import json
import os
import random
import sys
import time
from collections import Counter, defaultdict

import numpy as np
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
OPENAI_KEY = os.environ["OPENAI_API_KEY"]

OUTPUT_DIR      = os.path.join(os.path.dirname(__file__), "output")
SAMPLE_FILE     = os.path.join(OUTPUT_DIR, "sample_50k.jsonl")
THREAD_CLUSTERS = os.path.join(OUTPUT_DIR, "thread_clusters.jsonl")
THREAD_SUMMARY  = os.path.join(OUTPUT_DIR, "thread_summary.json")

OAI_HEADERS = {"Authorization": f"Bearer {OPENAI_KEY}", "Content-Type": "application/json"}

EMBED_MODEL = "text-embedding-3-small"
TARGET_THREADS   = 2000
MIN_POSTS_THREAD = 3       # min posts per thread in sample to include
MAX_CHARS_THREAD = 3000    # max chars per concatenated thread
BATCH_SIZE = 50            # threads per embed call

# ── Load and group sample ─────────────────────────────────────────────────────

def load_grouped_sample():
    """Load sample_50k.jsonl, group by thread_id. Returns {thread_id: [posts]}."""
    threads = defaultdict(list)
    with open(SAMPLE_FILE) as f:
        for line in f:
            p = json.loads(line)
            tid = p.get("thread_id")
            if tid:
                threads[tid].append(p)
    return threads

# ── Build thread texts ────────────────────────────────────────────────────────

def build_thread_text(posts):
    """Concatenate post bodies for a thread, sorted by record_id (proxy for order)."""
    sorted_posts = sorted(posts, key=lambda p: p["record_id"])
    parts = []
    total_chars = 0
    for p in sorted_posts:
        body = (p.get("body") or "").strip()
        if not body:
            continue
        # Add subject for first post as context
        subj = p.get("subject") or ""
        if parts == [] and subj:
            body = f"[{subj}] {body}"
        remaining = MAX_CHARS_THREAD - total_chars
        if remaining <= 0:
            break
        chunk = body[:remaining]
        parts.append(chunk)
        total_chars += len(chunk)
    return " | ".join(parts)

# ── Embed batch ───────────────────────────────────────────────────────────────

def embed_batch(texts):
    for attempt in range(6):
        try:
            r = requests.post(
                "https://api.openai.com/v1/embeddings",
                headers=OAI_HEADERS,
                json={"model": EMBED_MODEL, "input": texts},
                timeout=60,
            )
            if r.status_code == 429:
                wait = 20 * (attempt + 1)
                print(f"  Rate limited, waiting {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            r.raise_for_status()
            data = r.json()
            items = sorted(data["data"], key=lambda x: x["index"])
            return [item["embedding"] for item in items], data["usage"]["total_tokens"]
        except Exception as e:
            wait = 10 * (attempt + 1)
            print(f"  Embed error attempt {attempt+1}: {e}, waiting {wait}s", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError("Embedding failed after 6 attempts")

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    import umap
    import hdbscan

    print("Phase 2.5 — Thread-level embedding test", file=sys.stderr)
    random.seed(42)

    # Load and group
    print("Loading sample...", file=sys.stderr)
    grouped = load_grouped_sample()
    print(f"  Total unique thread_ids in sample: {len(grouped):,}", file=sys.stderr)

    # Filter to threads with ≥ MIN_POSTS_THREAD posts in sample
    multi_post_threads = {tid: posts for tid, posts in grouped.items()
                         if len(posts) >= MIN_POSTS_THREAD}
    print(f"  Threads with ≥{MIN_POSTS_THREAD} posts in sample: {len(multi_post_threads):,}", file=sys.stderr)

    # If we have fewer than TARGET_THREADS, lower the threshold
    if len(multi_post_threads) < TARGET_THREADS:
        multi_post_threads = {tid: posts for tid, posts in grouped.items()
                             if len(posts) >= 2}
        print(f"  Relaxed to ≥2 posts: {len(multi_post_threads):,}", file=sys.stderr)

    if len(multi_post_threads) < TARGET_THREADS:
        # Include all threads with ≥1 post
        multi_post_threads = grouped
        print(f"  Using all threads: {len(multi_post_threads):,}", file=sys.stderr)

    # Sample TARGET_THREADS threads
    thread_ids = list(multi_post_threads.keys())
    if len(thread_ids) > TARGET_THREADS:
        thread_ids = random.sample(thread_ids, TARGET_THREADS)
    print(f"  Selected {len(thread_ids):,} threads for embedding", file=sys.stderr)

    # Build thread texts
    thread_data = []
    for tid in thread_ids:
        posts = multi_post_threads[tid]
        text = build_thread_text(posts)
        if len(text) < 20:
            continue
        years = [p["year"] for p in posts if p.get("year")]
        thread_data.append({
            "thread_id":   tid,
            "n_posts":     len(posts),
            "text":        text,
            "year_min":    min(years) if years else None,
            "year_max":    max(years) if years else None,
        })
    print(f"  Thread texts built: {len(thread_data):,}", file=sys.stderr)

    # Embed
    print("\nEmbedding threads...", file=sys.stderr)
    total_tokens = 0
    vectors = []
    start = time.time()
    for i in range(0, len(thread_data), BATCH_SIZE):
        batch = thread_data[i:i + BATCH_SIZE]
        texts = [t["text"] for t in batch]
        batch_vectors, tokens = embed_batch(texts)
        vectors.extend(batch_vectors)
        total_tokens += tokens
        if (i // BATCH_SIZE) % 10 == 0:
            elapsed = time.time() - start
            cost = total_tokens / 1_000_000 * 0.02
            print(f"  {len(vectors)}/{len(thread_data)} threads | {total_tokens:,} tokens | ${cost:.4f}", file=sys.stderr)
        time.sleep(0.1)

    elapsed = time.time() - start
    cost = total_tokens / 1_000_000 * 0.02
    print(f"\nEmbedding done: {len(vectors)} threads, {total_tokens:,} tokens, ${cost:.4f}, {elapsed/60:.1f}min", file=sys.stderr)

    X = np.array(vectors, dtype=np.float32)
    print(f"Matrix shape: {X.shape}", file=sys.stderr)

    # ── UMAP ──────────────────────────────────────────────────────────────────
    # Scale n_neighbors to dataset size (post-level used 15 for 50k;
    # for 2k threads, use 10)
    print("\nUMAP 5D reduction...", file=sys.stderr)
    reducer_5d = umap.UMAP(
        n_components=5,
        n_neighbors=10,
        min_dist=0.0,
        metric="cosine",
        random_state=42,
        verbose=False,
    )
    X_5d = reducer_5d.fit_transform(X)

    print("UMAP 2D reduction...", file=sys.stderr)
    reducer_2d = umap.UMAP(
        n_components=2,
        n_neighbors=10,
        min_dist=0.1,
        metric="cosine",
        random_state=42,
        verbose=False,
    )
    X_2d = reducer_2d.fit_transform(X)

    # ── HDBSCAN ───────────────────────────────────────────────────────────────
    # For 2k threads, min_cluster_size=15 is proportional to 50k-post min_cluster_size=40
    # (ratio ~2:50 = 0.04; 40*0.04=1.6 → use 15 as practical floor)
    print("HDBSCAN clustering...", file=sys.stderr)
    clusterer = hdbscan.HDBSCAN(
        min_cluster_size=15,
        min_samples=5,
        metric="euclidean",
        cluster_selection_method="eom",
    )
    labels = clusterer.fit_predict(X_5d)

    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
    n_noise    = int((labels == -1).sum())
    total      = len(labels)
    noise_pct  = n_noise / total * 100

    print(f"\nThread-level clustering results:", file=sys.stderr)
    print(f"  Total threads: {total}", file=sys.stderr)
    print(f"  Clusters found: {n_clusters}", file=sys.stderr)
    print(f"  Noise: {n_noise} ({noise_pct:.1f}%)", file=sys.stderr)
    print(f"  Clustered: {total - n_noise} ({100-noise_pct:.1f}%)", file=sys.stderr)

    # Cluster size distribution
    cluster_sizes = Counter(int(l) for l in labels if l != -1)
    sizes_sorted = sorted(cluster_sizes.values(), reverse=True)
    print(f"  Top 10 cluster sizes: {sizes_sorted[:10]}", file=sys.stderr)

    # Post-level baseline for comparison
    POST_LEVEL_TOTAL     = 50000
    POST_LEVEL_CLUSTERED = 21682
    POST_LEVEL_NOISE_PCT = 56.6

    # ── Write outputs ─────────────────────────────────────────────────────────
    with open(THREAD_CLUSTERS, "w") as f:
        for i, td in enumerate(thread_data):
            f.write(json.dumps({
                "thread_id":  td["thread_id"],
                "n_posts":    td["n_posts"],
                "cluster_id": int(labels[i]),
                "umap_x":     float(X_2d[i, 0]),
                "umap_y":     float(X_2d[i, 1]),
            }) + "\n")

    # Sample thread IDs per cluster (top clusters)
    cluster_thread_ids = defaultdict(list)
    for i, td in enumerate(thread_data):
        cluster_thread_ids[int(labels[i])].append(td["thread_id"])

    summary = {
        "embedding_cost_usd": round(cost, 4),
        "total_tokens":       total_tokens,
        "n_threads_embedded": len(thread_data),
        "min_posts_per_thread_threshold": MIN_POSTS_THREAD,
        "umap_settings": {"n_components": 5, "n_neighbors": 10, "metric": "cosine"},
        "hdbscan_settings": {"min_cluster_size": 15, "min_samples": 5},
        "thread_level_results": {
            "n_clusters":   n_clusters,
            "n_noise":      n_noise,
            "noise_pct":    round(noise_pct, 1),
            "clustered_pct": round(100 - noise_pct, 1),
            "top_10_cluster_sizes": sizes_sorted[:10],
        },
        "post_level_baseline": {
            "n_posts":    POST_LEVEL_TOTAL,
            "n_clusters": 166,
            "noise_pct":  POST_LEVEL_NOISE_PCT,
            "clustered_pct": round(100 - POST_LEVEL_NOISE_PCT, 1),
        },
        "comparison": {
            "noise_reduction": round(POST_LEVEL_NOISE_PCT - noise_pct, 1),
            "verdict": (
                "Thread-level embedding REDUCES noise significantly — thread is the better unit."
                if noise_pct < POST_LEVEL_NOISE_PCT - 10 else
                "Thread-level embedding does not substantially reduce noise — post-level is viable."
            ),
        },
        "top_clusters": [
            {"cluster_id": cid, "size": sz, "sample_thread_ids": cluster_thread_ids[cid][:5]}
            for cid, sz in sorted(cluster_sizes.items(), key=lambda x: -x[1])[:20]
        ],
    }

    with open(THREAD_SUMMARY, "w") as f:
        json.dump(summary, f, indent=2)

    print(f"\n── Comparison ──", file=sys.stderr)
    print(f"  Post-level: 56.6% noise, 166 clusters (50k posts)", file=sys.stderr)
    print(f"  Thread-level: {noise_pct:.1f}% noise, {n_clusters} clusters ({len(thread_data)} threads)", file=sys.stderr)
    print(f"  {summary['comparison']['verdict']}", file=sys.stderr)
    print(f"\nSaved: {THREAD_CLUSTERS}", file=sys.stderr)
    print(f"Saved: {THREAD_SUMMARY}", file=sys.stderr)

if __name__ == "__main__":
    main()
