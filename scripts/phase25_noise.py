#!/usr/bin/env python3
"""
Phase 2.5 — Q2: Noise diagnosis.

Check A — Read the noise:
  Pull 100 random noise posts. Auto-categorize with GPT-4o-mini:
    "one_liner" = short ack, bump, R-ref, "this", "bump", "what R47 said"
    "substantive" = real content that arguably should have clustered
  Report the split.

Check B — Thread-as-unit hypothesis:
  Of all noise posts (~28k), what % belong to threads that ALSO contain
  ≥1 clustered post? If high → noise posts are just diffuse replies inside
  otherwise-coherent threads. The meaningful unit may be the THREAD, not the post.

Reads:  output/clusters.jsonl, output/sample_50k.jsonl
Writes: output/noise_sample.json, output/noise_summary.json
"""

import json
import os
import random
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
OPENAI_KEY = os.environ["OPENAI_API_KEY"]

OUTPUT_DIR    = os.path.join(os.path.dirname(__file__), "output")
CLUSTERS_FILE = os.path.join(OUTPUT_DIR, "clusters.jsonl")
SAMPLE_FILE   = os.path.join(OUTPUT_DIR, "sample_50k.jsonl")
NOISE_SAMPLE  = os.path.join(OUTPUT_DIR, "noise_sample.json")
NOISE_SUMM    = os.path.join(OUTPUT_DIR, "noise_summary.json")

FETCH_HEADERS = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}
OAI_HEADERS   = {"Authorization": f"Bearer {OPENAI_KEY}", "Content-Type": "application/json"}

CATEGORIZE_PROMPT = """You are analyzing posts from DataLounge, a gay men's internet forum (1995–2026).

Below are {n} posts that were NOT assigned to any semantic cluster. For EACH post, categorize it:

"one_liner" — Very short, contentless, or purely conversational:
  examples: "this", "bump", "R47 is right", "lol", "agree", "thanks OP", "what he said",
  a reference to another reply number like "see R12", a simple "yes/no/me too", a bump.
  Also: posts so short (< 15 words) they carry no stand-alone content.

"substantive" — Has real content, an opinion, a story, information, or a take that
  arguably should have been grouped with similar posts. Even if conversational in tone,
  it's saying something actual.

"meta" — Posts about the forum mechanics, pagination artifacts, Wayback capture artifacts,
  broken formatting, or off-topic noise from the scraper.

Posts (format: POST_ID | body):
{posts}

Respond with a JSON array of exactly {n} objects, one per post, in the SAME ORDER:
[
  {{"post_id": 123, "category": "one_liner" | "substantive" | "meta", "reason": "brief note"}},
  ...
]

Return ONLY the JSON array."""

# ── Load cluster assignments ──────────────────────────────────────────────────

def load_cluster_data():
    """Returns (noise_ids set, clustered_ids set, {record_id: cluster_id})"""
    noise_ids    = set()
    clustered_ids= set()
    cluster_map  = {}
    with open(CLUSTERS_FILE) as f:
        for line in f:
            row = json.loads(line)
            rid = row["record_id"]
            cid = row["cluster_id"]
            cluster_map[rid] = cid
            if cid == -1:
                noise_ids.add(rid)
            else:
                clustered_ids.add(rid)
    return noise_ids, clustered_ids, cluster_map

# ── Load thread_id map from sample ────────────────────────────────────────────

def load_thread_map():
    """Returns {record_id: thread_id} from sample_50k.jsonl"""
    m = {}
    with open(SAMPLE_FILE) as f:
        for line in f:
            p = json.loads(line)
            m[p["record_id"]] = p.get("thread_id")
    return m

# ── Fetch bodies for noise sample ─────────────────────────────────────────────

def fetch_bodies(record_ids):
    """Fetch clean_body from dl_sample_embeddings for a list of record_ids."""
    id_list = ",".join(str(i) for i in record_ids)
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/dl_sample_embeddings",
        headers=FETCH_HEADERS,
        params={
            "select": "record_id,clean_body,year",
            "record_id": f"in.({id_list})",
            "limit": len(record_ids),
        },
        timeout=30,
    )
    if r.status_code != 200:
        print(f"  Body fetch failed: {r.status_code}", file=sys.stderr)
        return []
    return r.json()

# ── GPT categorization ────────────────────────────────────────────────────────

def categorize_posts(posts):
    """
    Send 100 posts to GPT-4o-mini for categorization.
    Posts: list of {record_id, clean_body}
    Returns: list of {post_id, category, reason}
    """
    post_lines = []
    for p in posts:
        body = (p.get("clean_body") or "").strip()[:300]
        post_lines.append(f"{p['record_id']} | {body}")

    prompt = CATEGORIZE_PROMPT.format(n=len(posts), posts="\n\n".join(post_lines))

    for attempt in range(4):
        try:
            r = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=OAI_HEADERS,
                json={
                    "model": "gpt-4o-mini",
                    "max_tokens": 3000,
                    "temperature": 0.1,
                    "messages": [{"role": "user", "content": prompt}],
                },
                timeout=60,
            )
            if r.status_code == 429:
                time.sleep(30 * (attempt + 1))
                continue
            r.raise_for_status()
            text = r.json()["choices"][0]["message"]["content"].strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            result = json.loads(text)
            return result
        except Exception as e:
            wait = 10 * (attempt + 1)
            print(f"  Categorize attempt {attempt+1} error: {e}, waiting {wait}s", file=sys.stderr)
            time.sleep(wait)
    return []

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Phase 2.5 — Q2: Noise diagnosis", file=sys.stderr)
    random.seed(99)

    noise_ids, clustered_ids, cluster_map = load_cluster_data()
    thread_map = load_thread_map()
    print(f"Noise posts: {len(noise_ids):,}", file=sys.stderr)
    print(f"Clustered posts: {len(clustered_ids):,}", file=sys.stderr)

    # ── Check A: categorize 100 random noise posts ────────────────────────────
    print("\n[Check A] Fetching 100 random noise posts...", file=sys.stderr)
    sample_noise_ids = random.sample(list(noise_ids), min(100, len(noise_ids)))
    noise_posts = fetch_bodies(sample_noise_ids)
    print(f"  Fetched {len(noise_posts)} posts", file=sys.stderr)

    print("  Categorizing with GPT-4o-mini...", file=sys.stderr)
    categories = categorize_posts(noise_posts)

    # Build annotated records
    cat_by_id = {item["post_id"]: item for item in categories}
    annotated  = []
    for p in noise_posts:
        rid = p["record_id"]
        cat = cat_by_id.get(rid, {})
        annotated.append({
            "record_id":  rid,
            "year":       p.get("year"),
            "body":       (p.get("clean_body") or "")[:300],
            "category":   cat.get("category", "unknown"),
            "reason":     cat.get("reason", ""),
        })

    cat_counts = Counter(a["category"] for a in annotated)
    print(f"  Category split: {dict(cat_counts)}", file=sys.stderr)

    # ── Check B: thread overlap hypothesis ────────────────────────────────────
    print("\n[Check B] Thread overlap hypothesis...", file=sys.stderr)

    # Build sets: thread_ids of clustered posts vs thread_ids of all noise posts
    clustered_thread_ids = set()
    for rid in clustered_ids:
        tid = thread_map.get(rid)
        if tid:
            clustered_thread_ids.add(tid)

    # Check every noise post's thread_id
    noise_in_clustered_thread   = 0
    noise_in_unclustered_thread = 0
    noise_no_thread             = 0
    noise_thread_ids = set()

    for rid in noise_ids:
        tid = thread_map.get(rid)
        if tid is None:
            noise_no_thread += 1
        elif tid in clustered_thread_ids:
            noise_in_clustered_thread += 1
            noise_thread_ids.add(tid)
        else:
            noise_in_unclustered_thread += 1
            noise_thread_ids.add(tid)

    total_noise = len(noise_ids)
    pct_in_clustered_thread = noise_in_clustered_thread / total_noise * 100 if total_noise else 0

    print(f"  Total noise posts: {total_noise:,}", file=sys.stderr)
    print(f"  Noise posts in a thread that ALSO has clustered posts: {noise_in_clustered_thread:,} ({pct_in_clustered_thread:.1f}%)", file=sys.stderr)
    print(f"  Noise posts in fully-unclustered threads: {noise_in_unclustered_thread:,}", file=sys.stderr)
    print(f"  Noise posts with no thread_id: {noise_no_thread:,}", file=sys.stderr)
    print(f"  Distinct thread_ids in noise: {len(noise_thread_ids):,}", file=sys.stderr)
    print(f"  Distinct thread_ids in clustered: {len(clustered_thread_ids):,}", file=sys.stderr)

    # Verdict
    check_a_verdict = (
        f"Of 100 random noise posts: {cat_counts.get('one_liner',0)} one-liners, "
        f"{cat_counts.get('substantive',0)} substantive, {cat_counts.get('meta',0)} meta. "
        + ("Noise is GENUINE — mostly one-liners and acks. Post-level is correct unit."
           if cat_counts.get('one_liner', 0) >= 55 else
           "SIGNIFICANT SIGNAL LOSS — many substantive posts in noise. Method is losing content.")
    )
    check_b_verdict = (
        f"{pct_in_clustered_thread:.1f}% of noise posts ({noise_in_clustered_thread:,}) share a thread_id with ≥1 clustered post. "
        + ("HIGH OVERLAP — noise posts are diffuse replies inside coherent threads. "
           "Thread-level embedding is likely to improve coverage and reduce effective noise rate."
           if pct_in_clustered_thread >= 40 else
           "LOW OVERLAP — noise posts are mostly in fully-unclustered threads. "
           "Thread-level embedding unlikely to dramatically change the picture.")
    )

    # Save
    noise_sample_out = {
        "sample_size": len(annotated),
        "category_counts": dict(cat_counts),
        "annotated_posts": annotated,
    }
    with open(NOISE_SAMPLE, "w") as f:
        json.dump(noise_sample_out, f, indent=2)

    noise_summary = {
        "total_noise_posts": total_noise,
        "total_clustered_posts": len(clustered_ids),
        "noise_rate_pct": round(total_noise / (total_noise + len(clustered_ids)) * 100, 1),
        "check_a": {
            "sample_size": len(annotated),
            "category_counts": dict(cat_counts),
            "verdict": check_a_verdict,
        },
        "check_b": {
            "noise_in_clustered_thread": noise_in_clustered_thread,
            "noise_in_unclustered_thread": noise_in_unclustered_thread,
            "noise_no_thread": noise_no_thread,
            "pct_noise_in_clustered_thread": round(pct_in_clustered_thread, 1),
            "distinct_noise_thread_ids": len(noise_thread_ids),
            "distinct_clustered_thread_ids": len(clustered_thread_ids),
            "verdict": check_b_verdict,
        },
    }
    with open(NOISE_SUMM, "w") as f:
        json.dump(noise_summary, f, indent=2)

    print(f"\nCheck A verdict: {check_a_verdict}", file=sys.stderr)
    print(f"Check B verdict: {check_b_verdict}", file=sys.stderr)
    print(f"\nSaved: {NOISE_SAMPLE}", file=sys.stderr)
    print(f"Saved: {NOISE_SUMM}", file=sys.stderr)

if __name__ == "__main__":
    main()
