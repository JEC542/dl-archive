#!/usr/bin/env python3
"""
Phase 2 Stage 0 — Stratified sample of 50k posts from dl_raw_posts.

Samples by record_id range bands (indexed, fast) to cover the full
record_id space, then assigns year labels and caps per-year share so
no single year drowns out older ones.

Output: output/sample_50k.jsonl — one post per line:
  {record_id, thread_id, create_timestamp, year, body, subject}
"""

import json
import os
import re
import sys
import time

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

OUTPUT_DIR  = os.path.join(os.path.dirname(__file__), "output")
SAMPLE_FILE = os.path.join(OUTPUT_DIR, "sample_50k.jsonl")
os.makedirs(OUTPUT_DIR, exist_ok=True)

TARGET_TOTAL = 50_000
RECORD_ID_MIN = 29_058
RECORD_ID_MAX = 36_675_479
# Per-year cap: no year gets more than this fraction of TARGET_TOTAL
YEAR_CAP = 4_000  # ~8% max per year across 26 years
ROWS_PER_BAND = 5000  # fetch up to 5k per band (Supabase max per request)

HEADERS = {
    "apikey":        SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Range-Unit":    "items",
    "Range":         "0-4999",   # request up to 5000 rows; Supabase honours this
}

# ── Fetch by record_id band ───────────────────────────────────────────────────

def fetch_band(id_min, id_max, limit=5000):
    """Fetch posts in a record_id range. Fast — uses primary key index."""
    for attempt in range(4):
        try:
            r = requests.get(
                f"{SUPABASE_URL}/rest/v1/dl_raw_posts"
                f"?select=record_id,thread_id,create_timestamp,body,subject"
                f"&record_id=gte.{id_min}&record_id=lte.{id_max}"
                f"&order=record_id.asc&limit={limit}",
                headers=HEADERS,
                timeout=45,
            )
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
            return r.json()
        except Exception as e:
            wait = 10 * (attempt + 1)
            print(f"  Retry {attempt+1}: {e}, waiting {wait}s", file=sys.stderr)
            time.sleep(wait)
    return []

# ── Text cleaning ─────────────────────────────────────────────────────────────

QUOTE_RE   = re.compile(r'\[quote[^\]]*\].*?\[/quote\]', re.DOTALL | re.IGNORECASE)
RREF_RE    = re.compile(r'\bR\d{1,4}\b')
HTML_TAG   = re.compile(r'<[^>]+>')
WHITESPACE = re.compile(r'\s+')

def clean_body(text):
    if not text:
        return ""
    text = QUOTE_RE.sub('', text)
    text = RREF_RE.sub('', text)
    text = HTML_TAG.sub(' ', text)
    text = WHITESPACE.sub(' ', text).strip()
    return text

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Phase 2 — Stratified sampling", file=sys.stderr)

    # Divide record_id space into 80 equal bands; fetch 5k from each
    # That gives up to 400k raw rows; we then cap by year to get ~50k
    n_bands = 80
    band_size = (RECORD_ID_MAX - RECORD_ID_MIN) // n_bands

    from collections import defaultdict
    year_buckets = defaultdict(list)  # year → list of post dicts

    for i in range(n_bands):
        lo = RECORD_ID_MIN + i * band_size
        hi = lo + band_size - 1
        rows = fetch_band(lo, hi, limit=ROWS_PER_BAND)
        print(f"  Band {i+1}/{n_bands} [{lo}–{hi}]: {len(rows)} rows", file=sys.stderr)

        for row in rows:
            ts = row.get("create_timestamp")
            year = int(ts[:4]) if ts and len(ts) >= 4 else None
            # Fallback: derive year from record_id band (approximate but useful
            # for null-timestamp posts which are mostly 2022-2026)
            if year is None:
                # record_ids roughly correlate with time; use band midpoint
                band_mid = (lo + hi) // 2
                # Very rough linear map: 4M≈2010, 36M≈2026
                year = int(2010 + (band_mid - 4_000_000) / (36_000_000 - 4_000_000) * 16)
                year = max(2001, min(2026, year))
            if year < 2001 or year > 2026:
                continue
            body_raw = row.get("body") or ""
            clean = clean_body(body_raw)
            if len(clean) < 20:  # skip near-empty posts
                continue
            year_buckets[year].append({
                "record_id":        row["record_id"],
                "thread_id":        row.get("thread_id"),
                "create_timestamp": ts,
                "year":             year,
                "body":             clean,
                "subject":          row.get("subject"),
            })

        time.sleep(0.3)  # gentle

    # Report raw year distribution
    print("\nRaw year distribution before capping:", file=sys.stderr)
    for year in sorted(year_buckets):
        print(f"  {year}: {len(year_buckets[year]):,}", file=sys.stderr)

    # Apply per-year cap, build final sample
    import random
    random.seed(42)
    sample = []
    for year in sorted(year_buckets):
        posts = year_buckets[year]
        if len(posts) > YEAR_CAP:
            posts = random.sample(posts, YEAR_CAP)
        sample.extend(posts)

    # If over target, trim proportionally
    if len(sample) > TARGET_TOTAL:
        sample = random.sample(sample, TARGET_TOTAL)

    print(f"\nFinal sample size: {len(sample):,}", file=sys.stderr)

    # Year distribution of final sample
    from collections import Counter
    final_dist = Counter(p["year"] for p in sample)
    print("\nFinal year distribution:", file=sys.stderr)
    for year in sorted(final_dist):
        print(f"  {year}: {final_dist[year]:,}", file=sys.stderr)

    # Write output
    with open(SAMPLE_FILE, "w") as f:
        for post in sample:
            f.write(json.dumps(post) + "\n")

    print(f"\nSaved to {SAMPLE_FILE}", file=sys.stderr)

if __name__ == "__main__":
    main()
