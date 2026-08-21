#!/usr/bin/env python3
"""
Spike Pass 1 — Author-literal sweep.
Full corpus, deterministic. Pages through all non-Anonymous author strings,
counts frequency, distinct-thread spread, first_seen/last_seen, 5 sample record_ids.

Output: output/spike_pass1_authors.json
"""

import json, os, sys, time
from collections import defaultdict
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
OUT_FILE     = os.path.join(OUTPUT_DIR, "spike_pass1_authors.json")
CHECKPOINT   = os.path.join(OUTPUT_DIR, "spike_pass1_checkpoint.json")
HEADERS      = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}
# Page ALL rows by PK (always indexed) and filter client-side — avoids table scan timeout
BATCH        = 2000
MIN_THREADS  = 1

def fetch_page(after_id):
    for attempt in range(5):
        try:
            r = requests.get(f"{SUPABASE_URL}/rest/v1/dl_raw_posts", headers=HEADERS,
                params={"select": "record_id,thread_id,author,create_timestamp",
                        "record_id": f"gt.{after_id}",
                        "order":  "record_id.asc",
                        "limit":  BATCH}, timeout=45)
            if r.status_code == 200:
                return r.json()
            if r.status_code == 500:
                wait = 20 * (attempt + 1)
                print(f"  500 on fetch, waiting {wait}s...", file=sys.stderr)
                time.sleep(wait)
                continue
            raise RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
        except Exception as e:
            wait = 15 * (attempt + 1)
            print(f"  Fetch error: {e}, waiting {wait}s...", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError("Fetch failed after 5 attempts")

def load_checkpoint():
    if os.path.exists(CHECKPOINT):
        with open(CHECKPOINT) as f:
            return json.load(f)
    return {"after_id": 0, "total_rows": 0,
            "authors": {}}  # author -> {count, threads:[], min_ts, max_ts, sample_ids}

def save_checkpoint(cp):
    with open(CHECKPOINT, "w") as f:
        json.dump(cp, f)

def main():
    print("Pass 1 — author-literal sweep (pages ALL rows by PK, filters client-side)", file=sys.stderr)

    cp = load_checkpoint()
    after_id   = cp["after_id"]
    total_rows = cp["total_rows"]

    # Restore authors from checkpoint (threads stored as lists, convert back to sets)
    authors = defaultdict(lambda: {"count": 0, "threads": set(), "min_ts": None,
                                   "max_ts": None, "sample_ids": []})
    for a, d in cp.get("authors", {}).items():
        authors[a]["count"]      = d["count"]
        authors[a]["threads"]    = set(d["threads"])
        authors[a]["min_ts"]     = d["min_ts"]
        authors[a]["max_ts"]     = d["max_ts"]
        authors[a]["sample_ids"] = d["sample_ids"]

    start = time.time()
    print(f"  Resuming from record_id {after_id:,}", file=sys.stderr)

    while True:
        rows = fetch_page(after_id)
        if not rows:
            break
        total_rows += len(rows)

        for row in rows:
            a  = row.get("author") or ""
            if not a or a == "Anonymous":
                continue
            tid = row.get("thread_id")
            ts  = row.get("create_timestamp")
            rid = row["record_id"]
            d   = authors[a]
            d["count"] += 1
            if tid:
                d["threads"].add(tid)
            if ts:
                if d["min_ts"] is None or ts < d["min_ts"]:
                    d["min_ts"] = ts
                if d["max_ts"] is None or ts > d["max_ts"]:
                    d["max_ts"] = ts
            if len(d["sample_ids"]) < 5:
                d["sample_ids"].append(rid)

        after_id = rows[-1]["record_id"]
        elapsed  = time.time() - start

        if total_rows % 100_000 < BATCH:
            non_anon = len(authors)
            print(f"  {total_rows:,} total rows | {non_anon:,} handles | {elapsed:.0f}s",
                  file=sys.stderr)
            # Checkpoint: serialize sets to lists
            cp_authors = {a: {**d, "threads": list(d["threads"])}
                          for a, d in authors.items()}
            save_checkpoint({"after_id": after_id, "total_rows": total_rows,
                             "authors": cp_authors})
        time.sleep(0.05)

    print(f"\nTotal rows scanned: {total_rows:,}", file=sys.stderr)
    print(f"Distinct non-Anonymous handles: {len(authors):,}", file=sys.stderr)

    # Serialize (sets aren't JSON-serializable)
    out = []
    for author, d in authors.items():
        n_threads = len(d["threads"])
        if n_threads < MIN_THREADS:
            continue
        out.append({
            "author":        author,
            "post_count":    d["count"],
            "distinct_threads": n_threads,
            "first_seen":    d["min_ts"],
            "last_seen":     d["max_ts"],
            "sample_ids":    d["sample_ids"],
        })

    out.sort(key=lambda x: -x["distinct_threads"])
    with open(OUT_FILE, "w") as f:
        json.dump(out, f, indent=2)
    print(f"Saved {len(out)} handles → {OUT_FILE}", file=sys.stderr)

    # Quick summary
    for threshold in [10, 5, 3, 2, 1]:
        n = sum(1 for x in out if x["distinct_threads"] >= threshold)
        print(f"  Handles in >= {threshold} distinct threads: {n}", file=sys.stderr)

if __name__ == "__main__":
    main()
