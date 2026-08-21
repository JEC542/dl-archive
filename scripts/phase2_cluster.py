#!/usr/bin/env python3
"""
Phase 2 Stage 2 — Cluster embeddings via UMAP + HDBSCAN.

Pulls vectors from dl_sample_embeddings, reduces to 2D and 5D with UMAP,
clusters with HDBSCAN, writes cluster assignments to output/clusters.jsonl
and a summary to output/cluster_summary.json.

Run after phase2_embed.py.
"""

import json
import os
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

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

HEADERS = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}

# ── Load embeddings from Supabase ─────────────────────────────────────────────

def load_embeddings():
    print("Loading embeddings from Supabase...", file=sys.stderr)
    all_rows = []
    offset = 0
    while True:
        r = requests.get(
            f"{SUPABASE_URL}/rest/v1/dl_sample_embeddings",
            headers=HEADERS,
            params={
                "select": "record_id,thread_id,create_timestamp,year,clean_body,embedding",
                "limit": 1000,
                "offset": offset,
            },
            timeout=60,
        )
        rows = r.json()
        if not rows or not isinstance(rows, list):
            break
        all_rows.extend(rows)
        print(f"  Loaded {len(all_rows):,}...", file=sys.stderr)
        if len(rows) < 1000:
            break
        offset += 1000
        time.sleep(0.2)
    return all_rows

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    import umap
    import hdbscan

    rows = load_embeddings()
    print(f"Total embeddings loaded: {len(rows):,}", file=sys.stderr)

    record_ids   = [r["record_id"] for r in rows]
    years        = [r["year"] for r in rows]
    bodies       = [r["clean_body"] for r in rows]
    threads      = [r["thread_id"] for r in rows]
    timestamps   = [r["create_timestamp"] for r in rows]

    # Parse embedding vectors — Supabase returns them as strings like "[0.1,0.2,...]"
    print("Parsing vectors...", file=sys.stderr)
    vectors = []
    for r in rows:
        emb = r["embedding"]
        if isinstance(emb, str):
            emb = json.loads(emb)
        vectors.append(emb)
    X = np.array(vectors, dtype=np.float32)
    print(f"Matrix shape: {X.shape}", file=sys.stderr)

    # ── UMAP: reduce to 5D for clustering, 2D for viz ─────────────────────────
    print("UMAP 5D reduction for clustering...", file=sys.stderr)
    reducer_5d = umap.UMAP(
        n_components=5,
        n_neighbors=15,
        min_dist=0.0,
        metric="cosine",
        random_state=42,
        verbose=False,
    )
    X_5d = reducer_5d.fit_transform(X)
    np.save(os.path.join(OUTPUT_DIR, "umap_5d.npy"), X_5d)
    print("5D done.", file=sys.stderr)

    print("UMAP 2D reduction for visualization...", file=sys.stderr)
    reducer_2d = umap.UMAP(
        n_components=2,
        n_neighbors=15,
        min_dist=0.1,
        metric="cosine",
        random_state=42,
        verbose=False,
    )
    X_2d = reducer_2d.fit_transform(X)
    np.save(os.path.join(OUTPUT_DIR, "umap_2d.npy"), X_2d)
    print("2D done.", file=sys.stderr)

    # ── HDBSCAN clustering on 5D ──────────────────────────────────────────────
    print("HDBSCAN clustering...", file=sys.stderr)
    clusterer = hdbscan.HDBSCAN(
        min_cluster_size=40,
        min_samples=10,
        metric="euclidean",
        cluster_selection_method="eom",
    )
    labels = clusterer.fit_predict(X_5d)

    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
    n_noise    = int((labels == -1).sum())
    print(f"Clusters found: {n_clusters}", file=sys.stderr)
    print(f"Noise points:   {n_noise:,} ({n_noise/len(labels)*100:.1f}%)", file=sys.stderr)

    # ── Build cluster assignments ─────────────────────────────────────────────
    cluster_posts = defaultdict(list)
    for i, (rid, tid, year, body, ts, label) in enumerate(
        zip(record_ids, threads, years, bodies, timestamps, labels)
    ):
        cluster_posts[int(label)].append({
            "record_id":        rid,
            "thread_id":        tid,
            "year":             year,
            "create_timestamp": ts,
            "body":             body,
            "umap_x":           float(X_2d[i, 0]),
            "umap_y":           float(X_2d[i, 1]),
        })

    # Write per-post cluster assignments
    out_path = os.path.join(OUTPUT_DIR, "clusters.jsonl")
    with open(out_path, "w") as f:
        for i, (rid, label) in enumerate(zip(record_ids, labels)):
            f.write(json.dumps({
                "record_id": rid,
                "cluster_id": int(label),
                "umap_x": float(X_2d[i, 0]),
                "umap_y": float(X_2d[i, 1]),
            }) + "\n")

    # Write cluster summary (sizes + sample record_ids, no full bodies)
    summary = {}
    for cluster_id, posts in cluster_posts.items():
        import random
        sample_ids = [p["record_id"] for p in random.sample(posts, min(30, len(posts)))]
        year_dist  = Counter(p["year"] for p in posts)
        summary[cluster_id] = {
            "cluster_id":       cluster_id,
            "size":             len(posts),
            "sample_record_ids": sample_ids,
            "year_distribution": dict(sorted(year_dist.items())),
        }

    summary_path = os.path.join(OUTPUT_DIR, "cluster_summary.json")
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)

    # Print size distribution
    sizes = sorted([v["size"] for k, v in summary.items() if k != -1], reverse=True)
    print(f"\nCluster size distribution (top 20):", file=sys.stderr)
    for i, s in enumerate(sizes[:20]):
        print(f"  #{i}: {s:,} posts", file=sys.stderr)
    print(f"  ... ({n_clusters} clusters total)", file=sys.stderr)
    print(f"\nNoise (cluster -1): {summary.get(-1, {}).get('size', 0):,} posts", file=sys.stderr)
    print(f"\nSaved clusters.jsonl and cluster_summary.json", file=sys.stderr)

if __name__ == "__main__":
    main()
