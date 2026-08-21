#!/usr/bin/env python3
"""
Phase 1A — Measure Wayback CDX coverage for DataLounge threads.
Hits the public CDX API only. No Supabase. Output to ./output/.
"""

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

CDX_BASE = "https://web.archive.org/cdx/search/cdx"
PATTERNS = [
    "datalounge.com/thread-view/*",
    "datalounge.com/thread/*",
]
LIMIT = 100000


def cdx_fetch(pattern):
    """Paginate CDX for a given URL pattern. Yields rows as [urlkey, timestamp, original, statuscode]."""
    resume_key = None
    page = 0
    while True:
        params = {
            "url": pattern,
            "output": "json",
            "collapse": "urlkey",
            "fl": "urlkey,timestamp,original,statuscode",
            "limit": str(LIMIT),
        }
        if resume_key:
            params["resumeKey"] = resume_key

        qs = urllib.parse.urlencode(params)
        url = f"{CDX_BASE}?{qs}"

        for attempt in range(5):
            try:
                with urllib.request.urlopen(url, timeout=90) as r:
                    data = json.loads(r.read())
                break
            except Exception as e:
                wait = 10 * (attempt + 1)
                print(f"  [retry {attempt+1}] {e} — waiting {wait}s", file=sys.stderr)
                time.sleep(wait)
        else:
            print(f"  FAILED after 5 attempts, giving up on this page.", file=sys.stderr)
            return

        rows = data[1:]  # skip header row

        # Detect resume sentinel: [...real rows..., [], [resumeKey]]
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
        print(f"  page {page}: {len(clean)} rows (resume={'yes' if resume_key else 'no'})", file=sys.stderr)
        yield from clean

        if not resume_key:
            break
        time.sleep(1.5)


def extract_thread_id(original_url):
    """Pull the numeric thread ID from a thread-view or thread URL."""
    # /thread-view/12345678  or  /thread-view/12345678/some-slug
    # /thread/12345678-some-slug
    for prefix in ["/thread-view/", "/thread/"]:
        idx = original_url.find(prefix)
        if idx != -1:
            rest = original_url[idx + len(prefix):]
            # grab the leading digits
            tid = ""
            for ch in rest:
                if ch.isdigit():
                    tid += ch
                else:
                    break
            if tid:
                return int(tid)
    return None


def main():
    all_rows = []
    seen_urlkeys = set()

    for pattern in PATTERNS:
        print(f"\nPulling: {pattern}", file=sys.stderr)
        for row in cdx_fetch(pattern):
            urlkey = row[0]
            if urlkey in seen_urlkeys:
                continue
            seen_urlkeys.add(urlkey)
            all_rows.append(row)

    print(f"\nTotal deduped CDX rows: {len(all_rows)}", file=sys.stderr)

    # Save raw CDX output
    raw_path = os.path.join(OUTPUT_DIR, "cdx_raw.json")
    with open(raw_path, "w") as f:
        json.dump(all_rows, f)
    print(f"Saved raw CDX to {raw_path}", file=sys.stderr)

    # ── Analysis ─────────────────────────────────────────────────────────────

    # Per thread: collect all snapshots
    thread_snapshots = defaultdict(list)  # tid -> [(timestamp, statuscode)]
    no_id_rows = 0

    for urlkey, timestamp, original, statuscode in all_rows:
        tid = extract_thread_id(original)
        if tid is None:
            no_id_rows += 1
            continue
        thread_snapshots[tid].append((timestamp, statuscode))

    print(f"Rows with no parseable thread ID: {no_id_rows}", file=sys.stderr)

    # Per thread: pick earliest and latest snapshot, best status
    thread_earliest = {}   # tid -> timestamp string
    thread_latest   = {}
    status_200      = set()
    status_other    = set()

    for tid, snaps in thread_snapshots.items():
        snaps_sorted = sorted(snaps, key=lambda x: x[0])
        thread_earliest[tid] = snaps_sorted[0][0]
        thread_latest[tid]   = snaps_sorted[-1][0]
        for ts, sc in snaps:
            if sc == "200":
                status_200.add(tid)
            else:
                status_other.add(tid)

    only_non200 = status_other - status_200

    # Year distribution of EARLIEST snapshot per thread
    year_dist = defaultdict(int)
    for tid, ts in thread_earliest.items():
        year = ts[:4]
        year_dist[year] += 1

    all_timestamps = list(thread_earliest.values()) + list(thread_latest.values())
    min_ts = min(all_timestamps) if all_timestamps else "N/A"
    max_ts = max(all_timestamps) if all_timestamps else "N/A"

    # ── Report ────────────────────────────────────────────────────────────────
    report = {
        "total_unique_thread_ids": len(thread_snapshots),
        "threads_with_any_200": len(status_200),
        "threads_with_no_200_at_all": len(only_non200),
        "earliest_snapshot": min_ts,
        "latest_snapshot": max_ts,
        "year_distribution_of_earliest_snapshot": dict(sorted(year_dist.items())),
    }

    report_path = os.path.join(OUTPUT_DIR, "coverage_report.json")
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)

    print("\n" + "=" * 60)
    print("PHASE 1A — COVERAGE REPORT")
    print("=" * 60)
    print(f"Total unique thread IDs with ≥1 snapshot : {report['total_unique_thread_ids']:,}")
    print(f"Threads with at least one HTTP 200        : {report['threads_with_any_200']:,}")
    print(f"Threads with NO 200 (3xx/4xx only)        : {report['threads_with_no_200_at_all']:,}")
    print(f"Earliest capture timestamp                : {min_ts}")
    print(f"Latest capture timestamp                  : {max_ts}")
    print()
    print("Year distribution (earliest snapshot per thread):")
    for year, count in sorted(year_dist.items()):
        bar = "█" * (count // max(1, max(year_dist.values()) // 40))
        print(f"  {year}  {count:>7,}  {bar}")
    print("=" * 60)


if __name__ == "__main__":
    main()
