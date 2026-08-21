#!/usr/bin/env python3
"""
CDX Re-check — run weekly to measure Wayback queue drain progress.

Usage:  python3 recheck_cdx.py

Re-pulls the full CDX, diffs against what's already in the manifest,
reports new thread IDs now available, and flags any pre-2015 snapshots
(signal that deep history has appeared).

Does NOT scrape. After reviewing the report, run phase1b_scrape.py
to pick up the delta (it is already resumable and skips done threads).
"""

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone

# ── Supabase client (minimal) ─────────────────────────────────────────────────

def load_env(path=".env"):
    for line in open(path):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

# Script lives in scripts/; .env and output/ live at the repo ROOT.
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_env(os.path.join(REPO_ROOT, ".env"))

import urllib.request as _req

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
assert "kcyzvdrtjjshcckosjeb" in SUPABASE_URL, "Wrong project"

def supa_get_all(table, params):
    import json as _json
    qs = urllib.parse.urlencode(params)
    url = f"{SUPABASE_URL}/rest/v1/{table}?{qs}"
    req = _req.Request(url, headers={
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
    })
    with _req.urlopen(req, timeout=30) as r:
        return _json.loads(r.read())

# ── CDX fetch (same as phase1a_cdx.py) ───────────────────────────────────────

CDX_BASE = "https://web.archive.org/cdx/search/cdx"
PATTERNS = [
    "datalounge.com/thread-view/*",
    "datalounge.com/thread/*",
]
OUTPUT_DIR = os.path.join(REPO_ROOT, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

def cdx_fetch(pattern):
    resume_key = None
    page = 0
    while True:
        params = {
            "url": pattern,
            "output": "json",
            "collapse": "urlkey",
            "fl": "urlkey,timestamp,original,statuscode",
            "limit": "100000",
        }
        if resume_key:
            params["resumeKey"] = resume_key

        qs = urllib.parse.urlencode(params)
        url = f"{CDX_BASE}?{qs}"

        for attempt in range(5):
            try:
                with urllib.request.urlopen(url, timeout=90) as r:
                    import json as _j
                    data = _j.loads(r.read())
                break
            except Exception as e:
                wait = 10 * (attempt + 1)
                print(f"  [retry {attempt+1}] {e} — waiting {wait}s", file=sys.stderr)
                time.sleep(wait)
        else:
            print("  FAILED after 5 attempts", file=sys.stderr)
            return

        rows = data[1:]
        resume_key = None
        clean = []
        i = 0
        while i < len(rows):
            if rows[i] == []:
                if i + 1 < len(rows) and rows[i + 1]:
                    resume_key = rows[i + 1][0]
                break
            clean.append(rows[i])
            i += 1

        page += 1
        print(f"  page {page}: {len(clean)} rows", file=sys.stderr)
        yield from clean

        if not resume_key:
            break
        time.sleep(1.5)

def extract_thread_id(url):
    for prefix in ["/thread/", "/thread-view/"]:
        idx = url.find(prefix)
        if idx != -1:
            rest = url[idx + len(prefix):]
            tid = ""
            for ch in rest:
                if ch.isdigit():
                    tid += ch
                else:
                    break
            if tid:
                return int(tid)
    return None

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("DataLounge CDX Re-check", datetime.now(timezone.utc).isoformat())
    print("=" * 60)

    # 1. Pull fresh CDX
    print("\nPulling CDX...", file=sys.stderr)
    all_rows = []
    seen = set()
    for pattern in PATTERNS:
        print(f"Pattern: {pattern}", file=sys.stderr)
        for row in cdx_fetch(pattern):
            if row[0] not in seen:
                seen.add(row[0])
                all_rows.append(row)

    print(f"Total CDX rows: {len(all_rows)}", file=sys.stderr)

    # Save fresh CDX (overwrites previous — it's the authoritative current snapshot)
    new_cdx_path = os.path.join(OUTPUT_DIR, "cdx_raw.json")
    import json as _j
    with open(new_cdx_path, "w") as f:
        _j.dump(all_rows, f)
    print(f"Saved to {new_cdx_path}", file=sys.stderr)

    # 2. Parse unique thread IDs from CDX
    cdx_ids = set()
    pre2015_threads = []
    year_dist = defaultdict(int)
    thread_best_ts = {}  # tid → earliest timestamp

    for urlkey, timestamp, original, statuscode in all_rows:
        if statuscode != "200":
            continue
        tid = extract_thread_id(original)
        if tid is None:
            continue
        cdx_ids.add(tid)
        if tid not in thread_best_ts or timestamp < thread_best_ts[tid]:
            thread_best_ts[tid] = timestamp

    for tid, ts in thread_best_ts.items():
        year = ts[:4]
        year_dist[year] += 1
        if year < "2015":
            pre2015_threads.append((tid, ts))

    # 3. Load manifest done/failed IDs from Supabase
    print("\nQuerying manifest...", file=sys.stderr)
    try:
        manifest_rows = supa_get_all("dl_scrape_manifest", {"select": "thread_id,status"})
        done_ids   = {r["thread_id"] for r in manifest_rows if r["status"] == "done"}
        failed_ids = {r["thread_id"] for r in manifest_rows if r["status"] == "failed"}
    except Exception as e:
        print(f"Warning: could not reach manifest ({e}) — skipping diff", file=sys.stderr)
        done_ids, failed_ids = set(), set()

    # 4. Delta
    new_ids = cdx_ids - done_ids - failed_ids  # in CDX but not yet scraped

    # ── Report ────────────────────────────────────────────────────────────────
    print(f"\nTotal unique thread IDs in CDX now : {len(cdx_ids):,}")
    print(f"Previously scraped (done)          : {len(done_ids):,}")
    print(f"Failed (retryable)                 : {len(failed_ids):,}")
    print(f"NEW IDs available for scraping     : {len(new_ids):,}")
    print()

    print("Year distribution (earliest 200 snapshot per thread):")
    for year, count in sorted(year_dist.items()):
        bar = "█" * (count // max(1, max(year_dist.values()) // 40))
        print(f"  {year}  {count:>7,}  {bar}")

    print()
    if pre2015_threads:
        print("!" * 60)
        print(f"PRE-2015 SNAPSHOTS DETECTED: {len(pre2015_threads)} threads")
        print("Deep history may be emerging from the upload queue.")
        for tid, ts in sorted(pre2015_threads, key=lambda x: x[1])[:10]:
            print(f"  thread_id={tid}  earliest_ts={ts}")
        print("!" * 60)
    else:
        print("No pre-2015 snapshots found — deep history not yet visible.")

    print()
    if new_ids:
        print(f"Action: {len(new_ids):,} new threads ready. Run phase1b_scrape.py to pick up the delta.")
    else:
        print("No new threads. Queue has not drained further since last check.")

if __name__ == "__main__":
    main()
