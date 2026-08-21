#!/usr/bin/env python3
"""
Spike Pass 3b — Seeded body sweep against the 50k sample (already on disk).
Uses output/sample_50k.jsonl (fast, no Supabase) for the seed check,
then supplements with Pass 1's sample_ids for handle-seeded lookups.

Output: output/spike_pass3_body.json
"""

import json, os, re, sys
from collections import defaultdict

OUTPUT_DIR  = os.path.join(os.path.dirname(__file__), "output")
SAMPLE_FILE = os.path.join(OUTPUT_DIR, "sample_50k.jsonl")
PASS1_FILE  = os.path.join(OUTPUT_DIR, "spike_pass1_authors.json")
OUT_FILE    = os.path.join(OUTPUT_DIR, "spike_pass3_body.json")

HTML_TAG = re.compile(r"<[^>]+>")

NYT_SEEDS = [
    "Helen Lawson", "Poo Shoes", "Dionne Warwick", "Patsy Ramsey",
    "Boulder Colorado", "Lisha", "Liza Minelli", "Liza Minnelli",
    "Freeper Madness", "Freeper", "Eldergay", "eldergay", "Muriel",
    "posting as", "Valley of the Dolls", "Neely O'Hara", "Ann-Margret",
    "Mary!", "Peg", "Helen lawson", "Brought to you by",
    "smell the stink", "Smell the Stink",
    "Simon Halls", "Dr Lulu Fong", "Naughty Nicole", "Ruth Madoff",
]

def clean_body(text):
    text = HTML_TAG.sub(" ", text or "")
    return text.lower()

def main():
    print("Pass 3b — seeded body sweep (50k sample)", file=sys.stderr)

    # Load 50k sample
    posts = []
    with open(SAMPLE_FILE) as f:
        for line in f:
            p = json.loads(line)
            p["body_clean"] = clean_body(p.get("body") or "")
            posts.append(p)
    print(f"  Sample loaded: {len(posts):,} posts", file=sys.stderr)

    results = []
    for phrase in NYT_SEEDS:
        phrase_lower = phrase.lower()
        hits = [p for p in posts if phrase_lower in p["body_clean"]]
        if not hits:
            print(f"  '{phrase}': 0 hits", file=sys.stderr)
            continue
        threads = {p.get("thread_id") for p in hits if p.get("thread_id")}
        timestamps = [p.get("create_timestamp") for p in hits if p.get("create_timestamp")]
        results.append({
            "phrase":           phrase,
            "source":           "nyt",
            "total_posts":      len(hits),
            "distinct_threads": len(threads),
            "first_seen":       min(timestamps) if timestamps else None,
            "last_seen":        max(timestamps) if timestamps else None,
            "sample_ids":       [p["record_id"] for p in hits[:10]],
            "note":             "50k sample only — extrapolate to full corpus",
        })
        print(f"  '{phrase}': {len(hits)} posts in {len(threads)} threads "
              f"(sample)", file=sys.stderr)

    # Also sweep for handle-shaped seeds from Pass 1 (proper names, 2+ threads)
    if os.path.exists(PASS1_FILE):
        with open(PASS1_FILE) as f:
            handles = json.load(f)
        handle_seeds = [h["author"] for h in handles
                        if h["distinct_threads"] >= 2 and
                        len(h["author"].split()) >= 2 and
                        len(h["author"]) <= 50]
        print(f"\n  Checking {len(handle_seeds)} handle seeds in body...", file=sys.stderr)
        for author in handle_seeds:
            phrase_lower = author.lower()
            hits = [p for p in posts if phrase_lower in p["body_clean"]]
            if not hits:
                continue
            threads = {p.get("thread_id") for p in hits if p.get("thread_id")}
            timestamps = [p.get("create_timestamp") for p in hits if p.get("create_timestamp")]
            results.append({
                "phrase":           author,
                "source":           "pass1_handle",
                "total_posts":      len(hits),
                "distinct_threads": len(threads),
                "first_seen":       min(timestamps) if timestamps else None,
                "last_seen":        max(timestamps) if timestamps else None,
                "sample_ids":       [p["record_id"] for p in hits[:10]],
                "note":             "50k sample only",
            })
            if len(hits) >= 3:
                print(f"  '{author}': {len(hits)} body mentions in {len(threads)} threads",
                      file=sys.stderr)

    results.sort(key=lambda x: -x["distinct_threads"])
    with open(OUT_FILE, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved {len(results)} seeds → {OUT_FILE}", file=sys.stderr)

if __name__ == "__main__":
    main()
