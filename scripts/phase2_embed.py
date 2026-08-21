#!/usr/bin/env python3
"""
Phase 2 Stage 1 — Embed sample posts via OpenAI text-embedding-3-small.
Stores vectors in dl_sample_embeddings via Supabase REST (pgvector).

Model: text-embedding-3-small  ($0.02 / 1M tokens)
Estimated cost for 50k posts @ ~120 tokens avg: ~$0.12

Run after phase2_sample.py.
Resumable: skips record_ids already in dl_sample_embeddings.
"""

import json
import os
import sys
import time
from collections import defaultdict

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
OPENAI_KEY   = os.environ["OPENAI_API_KEY"]
assert "kcyzvdrtjjshcckosjeb" in SUPABASE_URL, "Wrong project"

SAMPLE_FILE    = os.path.join(os.path.dirname(__file__), "output", "sample_50k.jsonl")
EMBED_MODEL    = "text-embedding-3-small"
EMBED_DIM      = 1536
BATCH_SIZE     = 100    # posts per OpenAI API call
SUPA_BATCH     = 50     # rows per Supabase upsert
MAX_TOKENS     = 8000   # model limit; truncate body if needed

SUPA_HEADERS = {
    "apikey":        SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type":  "application/json",
    "Prefer":        "return=minimal,resolution=merge-duplicates",
}
OAI_HEADERS = {
    "Authorization": f"Bearer {OPENAI_KEY}",
    "Content-Type":  "application/json",
}

# ── Helpers ───────────────────────────────────────────────────────────────────

def load_sample():
    posts = []
    with open(SAMPLE_FILE) as f:
        for line in f:
            posts.append(json.loads(line))
    return posts

def load_done_ids():
    """Return set of record_ids already in dl_sample_embeddings."""
    done = set()
    offset = 0
    while True:
        r = requests.get(
            f"{SUPABASE_URL}/rest/v1/dl_sample_embeddings",
            headers={"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"},
            params={"select": "record_id", "limit": 1000, "offset": offset},
            timeout=30,
        )
        rows = r.json()
        if not rows:
            break
        for row in rows:
            done.add(row["record_id"])
        if len(rows) < 1000:
            break
        offset += 1000
    return done

def truncate(text, max_chars=30000):
    """Rough char-based truncation before token counting."""
    return text[:max_chars]

def embed_batch(texts):
    """Call OpenAI embeddings API. Returns list of vectors."""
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
            if r.status_code != 200:
                raise RuntimeError(f"OpenAI HTTP {r.status_code}: {r.text[:200]}")
            data = r.json()
            # Sort by index to maintain order
            items = sorted(data["data"], key=lambda x: x["index"])
            return [item["embedding"] for item in items], data["usage"]["total_tokens"]
        except Exception as e:
            wait = 10 * (attempt + 1)
            print(f"  Embed error attempt {attempt+1}: {e}, waiting {wait}s", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError("Embedding failed after 6 attempts")

def supa_upsert(rows):
    r = requests.post(
        f"{SUPABASE_URL}/rest/v1/dl_sample_embeddings",
        headers=SUPA_HEADERS,
        json=rows,
        timeout=60,
    )
    if r.status_code not in (200, 201):
        raise RuntimeError(f"Supabase upsert failed {r.status_code}: {r.text[:300]}")

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Phase 2 — Embedding", file=sys.stderr)

    posts = load_sample()
    print(f"Sample loaded: {len(posts):,} posts", file=sys.stderr)

    done_ids = load_done_ids()
    print(f"Already embedded: {len(done_ids):,}", file=sys.stderr)

    todo = [p for p in posts if p["record_id"] not in done_ids]
    print(f"To embed: {len(todo):,}", file=sys.stderr)

    if not todo:
        print("Nothing to do.", file=sys.stderr)
        return

    total_tokens = 0
    embedded = 0
    start = time.time()

    for i in range(0, len(todo), BATCH_SIZE):
        batch = todo[i:i + BATCH_SIZE]
        texts = [truncate(p["body"]) for p in batch]

        vectors, tokens = embed_batch(texts)
        total_tokens += tokens

        # Build rows for Supabase
        rows = []
        for post, vector in zip(batch, vectors):
            rows.append({
                "record_id":        post["record_id"],
                "thread_id":        post["thread_id"],
                "create_timestamp": post["create_timestamp"],
                "year":             post["year"],
                "clean_body":       post["body"],
                "embedding":        vector,
            })

        # Upsert in sub-batches
        for j in range(0, len(rows), SUPA_BATCH):
            supa_upsert(rows[j:j + SUPA_BATCH])

        embedded += len(batch)

        if embedded % 1000 == 0 or embedded == len(todo):
            elapsed = time.time() - start
            rate = embedded / elapsed * 60
            cost = total_tokens / 1_000_000 * 0.02
            print(
                f"  {embedded:,}/{len(todo):,} embedded | "
                f"{total_tokens:,} tokens | ${cost:.4f} | {rate:.0f}/min",
                file=sys.stderr,
            )

        time.sleep(0.1)  # gentle

    elapsed = time.time() - start
    cost = total_tokens / 1_000_000 * 0.02
    print(f"\nDone. {embedded:,} posts embedded.", file=sys.stderr)
    print(f"Total tokens: {total_tokens:,}", file=sys.stderr)
    print(f"Total cost: ${cost:.4f}", file=sys.stderr)
    print(f"Elapsed: {elapsed/60:.1f}min", file=sys.stderr)

if __name__ == "__main__":
    main()
