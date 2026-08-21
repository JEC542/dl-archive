#!/usr/bin/env python3
"""
Spike Pass 3 — Seeded body-token sweep.
Searches dl_raw_posts.body for NYT-named personas + proper-name handles from Pass 1.
For each seed: count occurrences, distinct-thread spread, first/last seen, 5 sample record_ids.
Uses ilike on Supabase (index-free but bounded by seed list size).

Output: output/spike_pass3_body.json
"""

import json, os, re, sys, time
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
assert "kcyzvdrtjjshcckosjeb" in SUPABASE_URL, "Wrong project"

OUTPUT_DIR   = os.path.join(os.path.dirname(__file__), "output")
PASS1_FILE   = os.path.join(OUTPUT_DIR, "spike_pass1_authors.json")
OUT_FILE     = os.path.join(OUTPUT_DIR, "spike_pass3_body.json")
CHECKPOINT   = os.path.join(OUTPUT_DIR, "spike_pass3_checkpoint.json")

HEADERS = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}
BATCH   = 1000
MAX_SAMPLES = 10  # body sample posts per seed

# NYT-named and corpus-known personas/phrases (case-insensitive search)
NYT_SEEDS = [
    # Characters named in NYT DL obituary and DL lore
    "Helen Lawson",
    "Poo Shoes",
    "Peg",               # Republican lesbian character — will catch false positives, note them
    "Dionne Warwick",
    "Patsy Ramsey",
    "Boulder Colorado",  # the frame phrase, not the name
    "Lisha",             # phonetic Liza deformation
    "Liza Minelli",
    "Freeper Madness",
    "Freeper",
    "Eldergay",
    "eldergay",
    "Muriel",            # DL's fictional admin character
    "posting as",
    "Valley of the Dolls",
    "Neely O'Hara",
    "Ann-Margret",       # recurring DL obsession
    "Mary!",             # DL exclamation
]

def load_proper_name_handles(min_threads=5):
    """Load handles from Pass 1 that look like proper names (capitalized, multi-word, no noise)."""
    if not os.path.exists(PASS1_FILE):
        print("  Pass 1 output not found — skipping handle seeds", file=sys.stderr)
        return []

    with open(PASS1_FILE) as f:
        handles = json.load(f)

    seeds = []
    for h in handles:
        author = h["author"]
        if h["distinct_threads"] < min_threads:
            continue
        # Proper name heuristic: 2+ words, first letter of each word capitalized, no pure-symbol tokens
        words = author.split()
        if len(words) < 2 or len(words) > 8:
            continue
        # At least one word is Title Case (not all-caps noise)
        proper = any(w[0].isupper() and not w.isupper() and w.isalpha() for w in words if len(w) > 1)
        if not proper:
            continue
        # Skip very long strings (likely not a character name)
        if len(author) > 60:
            continue
        seeds.append({"phrase": author, "source": "pass1_handle",
                       "post_count": h["post_count"],
                       "distinct_threads": h["distinct_threads"]})

    # Deduplicate against NYT_SEEDS
    existing = {s.lower() for s in NYT_SEEDS}
    seeds = [s for s in seeds if s["phrase"].lower() not in existing]
    seeds.sort(key=lambda x: -x["distinct_threads"])
    return seeds[:50]  # cap at 50 most-threaded proper handles

def search_seed(phrase):
    """
    Stream ALL posts by PK, filter client-side for phrase in body (case-insensitive).
    Avoids ilike full-table scan timeout.
    Caps at 5k matching rows.
    """
    phrase_lower = phrase.lower()
    matching = []
    after_id = 0
    pages_scanned = 0

    while True:
        for attempt in range(4):
            try:
                r = requests.get(f"{SUPABASE_URL}/rest/v1/dl_raw_posts", headers=HEADERS,
                    params={"select": "record_id,thread_id,create_timestamp,body",
                            "record_id": f"gt.{after_id}",
                            "order": "record_id.asc",
                            "limit": BATCH}, timeout=45)
                if r.status_code == 200:
                    break
                time.sleep(10 * (attempt + 1))
            except Exception as e:
                time.sleep(10 * (attempt + 1))
        else:
            break

        rows = r.json()
        if not rows:
            break
        pages_scanned += 1

        for row in rows:
            body = (row.get("body") or "").lower()
            if phrase_lower in body:
                matching.append({
                    "record_id":        row["record_id"],
                    "thread_id":        row.get("thread_id"),
                    "create_timestamp": row.get("create_timestamp"),
                })
                if len(matching) >= 5000:
                    break

        if len(matching) >= 5000:
            break
        after_id = rows[-1]["record_id"]
        time.sleep(0.05)

    if not matching:
        return None

    threads = {r["thread_id"] for r in matching if r["thread_id"]}
    timestamps = [r["create_timestamp"] for r in matching if r["create_timestamp"]]
    return {
        "phrase":           phrase,
        "total_posts":      len(matching),
        "distinct_threads": len(threads),
        "first_seen":       min(timestamps) if timestamps else None,
        "last_seen":        max(timestamps) if timestamps else None,
        "sample_ids":       [r["record_id"] for r in matching[:MAX_SAMPLES]],
        "capped":           len(matching) >= 5000,
        "pages_scanned":    pages_scanned,
    }

def load_checkpoint():
    if os.path.exists(CHECKPOINT):
        with open(CHECKPOINT) as f:
            return json.load(f)
    return {"done_phrases": [], "results": []}

def main():
    print("Pass 3 — seeded body sweep", file=sys.stderr)

    cp = load_checkpoint()
    done = set(cp["done_phrases"])
    results = cp["results"]

    # Build seed list
    nyt_seeds = [{"phrase": p, "source": "nyt"} for p in NYT_SEEDS]
    handle_seeds = load_proper_name_handles(min_threads=5)
    all_seeds = nyt_seeds + handle_seeds
    print(f"  Total seeds: {len(all_seeds)} "
          f"({len(nyt_seeds)} NYT + {len(handle_seeds)} handle)", file=sys.stderr)

    for i, seed in enumerate(all_seeds):
        phrase = seed["phrase"]
        if phrase in done:
            continue
        print(f"  [{i+1}/{len(all_seeds)}] Searching: '{phrase}'", file=sys.stderr)
        result = search_seed(phrase)
        if result:
            result["source"] = seed["source"]
            results.append(result)
            print(f"    → {result['total_posts']} posts, "
                  f"{result['distinct_threads']} threads"
                  f"{' [CAPPED]' if result.get('capped') else ''}", file=sys.stderr)
        else:
            print(f"    → 0 hits", file=sys.stderr)
        done.add(phrase)

        cp["done_phrases"] = list(done)
        cp["results"] = results
        with open(CHECKPOINT, "w") as f:
            json.dump(cp, f)
        time.sleep(1.0)  # polite pause between ilike queries

    results.sort(key=lambda x: -x["distinct_threads"])
    with open(OUT_FILE, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved {len(results)} seeds → {OUT_FILE}", file=sys.stderr)
    for r in results:
        print(f"  '{r['phrase']}': {r['total_posts']} posts, "
              f"{r['distinct_threads']} threads", file=sys.stderr)

if __name__ == "__main__":
    main()
