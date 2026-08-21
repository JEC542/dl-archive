#!/usr/bin/env python3
"""
Sprint DL — Phase 3: Timestamp & Reply-Position Reparse

Streams over dl_raw_posts WHERE create_timestamp IS NULL AND raw_html IS NOT NULL,
parses the timestamp span and reply count from raw_html, writes back to Supabase.

Also picks up rows where reply_position IS NULL but raw_html IS NOT NULL (even if
create_timestamp is already set), completing the reply_position column.

Safe to re-run: checkpoints by max processed record_id in output/reparse_checkpoint.json.
Never overwrites a non-null create_timestamp with null.
Never touches body, subject, author, or raw_html.

NOTE (2026-08-21): per reports/timestamp_provenance_audit.md this script now stamps
the parsed clock as UTC rather than Eastern. The brief's create_timestamp_utc column
split is NOT yet wired in here — that column does not exist on dl_raw_posts, and
adding it needs DDL this script's PostgREST credentials cannot execute. Until it
exists, corrected values are written to create_timestamp as before.
"""

import json
import os
import re
import sys
import time
from datetime import datetime
from zoneinfo import ZoneInfo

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
assert "kcyzvdrtjjshcckosjeb" in SUPABASE_URL, "Wrong project — aborting"

OUTPUT_DIR       = os.path.join(os.path.dirname(__file__), "output")
CHECKPOINT_FILE  = os.path.join(OUTPUT_DIR, "reparse_checkpoint.json")
PROGRESS_FILE    = os.path.join(OUTPUT_DIR, "reparse_progress.json")

os.makedirs(OUTPUT_DIR, exist_ok=True)

FETCH_BATCH   = 1000   # rows fetched per page (raw_html is large; keep modest)
UPSERT_BATCH  = 250    # rows per Supabase upsert call

# DL renders its post clock in UTC, not Eastern. The original code asserted
# ZoneInfo("America/New_York") here and stamped every parsed clock with it, which
# put 2.36M rows 4h late in EDT / 5h late in EST. Measured against wayback_ts (true
# UTC capture time): see reports/timestamp_provenance_audit.md, Q3b/Q4.
# Store truth once, as UTC. ET is a render-time lens, never a stored value.
POST_CLOCK_TZ = ZoneInfo("UTC")

HEADERS = {
    "apikey":        SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type":  "application/json",
    "Prefer":        "return=minimal,resolution=merge-duplicates",
}
FETCH_HEADERS = {
    "apikey":        SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
}

# ── Parsing ───────────────────────────────────────────────────────────────────

# Match the first <span> inside <td class="timestamp"> — stops at </span>.
# The moment.js comment comes AFTER the span; this regex never touches it.
TS_RE  = re.compile(
    r'<td\s[^>]*class="timestamp"[^>]*>\s*<span>([^<]+)</span>',
    re.IGNORECASE,
)
# Match reply position: <td class="count">reply 53</td>
CNT_RE = re.compile(
    r'<td\s[^>]*class="count"[^>]*>\s*reply\s+(\d+)\s*</td>',
    re.IGNORECASE,
)

# Date formats DL uses in the rendered span.
# "September 26, 2023 1:51 AM"   ← the format DL rendered after the July-2021
#                                  template change; note this tracks CAPTURE date,
#                                  not post age — an old post crawled after the
#                                  cutover renders this way too.
# "June 23, 2009 5:49 AM"        ← pre-cutover captures (already dated in DB)
DATE_FORMATS = [
    "%B %d, %Y %I:%M %p",   # September 26, 2023 1:51 AM
    "%B %-d, %Y %I:%M %p",  # September 6, 2023 1:51 AM (no zero-pad — same fmt on Linux)
]

def parse_timestamp(text: str):
    """
    Parse 'Month D, YYYY H:MM AM/PM' → ISO 8601 string in UTC.

    The rendered clock IS UTC (audit Q4), so it is stamped as UTC directly —
    no zone conversion happens here and none should ever be added.
    Returns None if unparseable.
    """
    text = text.strip()
    for fmt in DATE_FORMATS:
        try:
            dt = datetime.strptime(text, fmt)
            dt = dt.replace(tzinfo=POST_CLOCK_TZ)
            return dt.isoformat()
        except ValueError:
            continue
    # Last resort: try with zero-padded day variants
    # e.g. "September 06, 2023 ..." — the format above should catch this already.
    return None

def extract_fields(raw_html: str):
    """
    Parse raw_html and return (timestamp_iso | None, reply_position | None).
    Timestamp span text is read literally; moment.js comment is never touched.
    """
    ts_match  = TS_RE.search(raw_html)
    cnt_match = CNT_RE.search(raw_html)

    ts = None
    if ts_match:
        ts_text = ts_match.group(1).strip()
        ts = parse_timestamp(ts_text)

    rp = None
    if cnt_match:
        try:
            rp = int(cnt_match.group(1))
        except ValueError:
            pass

    return ts, rp

# ── Checkpoint ────────────────────────────────────────────────────────────────

def load_checkpoint():
    if os.path.exists(CHECKPOINT_FILE):
        with open(CHECKPOINT_FILE) as f:
            return json.load(f)
    return {
        "max_processed_record_id": 0,
        "phase": "null_ts",  # "null_ts" then "null_rp"
        "rows_fetched":  0,
        "rows_ts_updated": 0,
        "rows_rp_updated": 0,
        "rows_skipped":  0,
        "parse_errors":  0,
        "start_time":    None,
    }

def save_checkpoint(cp):
    with open(CHECKPOINT_FILE, "w") as f:
        json.dump(cp, f, indent=2)

# ── Supabase I/O ──────────────────────────────────────────────────────────────

def fetch_page_null_ts(after_id: int, limit: int):
    """
    Fetch rows WHERE create_timestamp IS NULL AND raw_html IS NOT NULL,
    ordered by record_id ASC, keyset paginated from after_id.
    """
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/dl_raw_posts",
        headers=FETCH_HEADERS,
        params={
            "select":           "record_id,create_timestamp,reply_position,raw_html",
            "create_timestamp": "is.null",
            "raw_html":         "not.is.null",
            "record_id":        f"gt.{after_id}",
            "order":            "record_id.asc",
            "limit":            limit,
        },
        timeout=120,
    )
    if r.status_code != 200:
        raise RuntimeError(f"Fetch failed {r.status_code}: {r.text[:300]}")
    return r.json()

def fetch_page_null_rp(after_id: int, limit: int):
    """
    Fetch rows WHERE reply_position IS NULL AND raw_html IS NOT NULL,
    even if create_timestamp is set. Covers any stragglers.
    """
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/dl_raw_posts",
        headers=FETCH_HEADERS,
        params={
            "select":         "record_id,create_timestamp,reply_position,raw_html",
            "reply_position": "is.null",
            "raw_html":       "not.is.null",
            "record_id":      f"gt.{after_id}",
            "order":          "record_id.asc",
            "limit":          limit,
        },
        timeout=120,
    )
    if r.status_code != 200:
        raise RuntimeError(f"Fetch failed {r.status_code}: {r.text[:300]}")
    return r.json()

def upsert_batch(rows: list):
    """
    Batch upsert. All rows must have the same keys.
    Uses merge-duplicates to only touch the columns provided.
    """
    if not rows:
        return
    for attempt in range(4):
        try:
            r = requests.post(
                f"{SUPABASE_URL}/rest/v1/dl_raw_posts",
                headers=HEADERS,
                json=rows,
                timeout=60,
            )
            if r.status_code in (200, 201):
                return
            if r.status_code == 429:
                time.sleep(15 * (attempt + 1))
                continue
            raise RuntimeError(f"Upsert failed {r.status_code}: {r.text[:300]}")
        except RuntimeError:
            raise
        except Exception as e:
            wait = 10 * (attempt + 1)
            print(f"  Upsert error attempt {attempt+1}: {e}, waiting {wait}s", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError("Upsert failed after 4 attempts")

def flush_upserts(ts_rows, rp_rows, both_rows):
    """
    Flush three upsert queues in batch chunks.
    Each group has uniform keys — PostgREST batch requirement.
    """
    for i in range(0, len(both_rows), UPSERT_BATCH):
        upsert_batch(both_rows[i:i + UPSERT_BATCH])
        time.sleep(0.05)
    for i in range(0, len(ts_rows), UPSERT_BATCH):
        upsert_batch(ts_rows[i:i + UPSERT_BATCH])
        time.sleep(0.05)
    for i in range(0, len(rp_rows), UPSERT_BATCH):
        upsert_batch(rp_rows[i:i + UPSERT_BATCH])
        time.sleep(0.05)

# ── Progress display ──────────────────────────────────────────────────────────

def print_progress(cp, elapsed):
    rate = cp["rows_fetched"] / elapsed * 60 if elapsed > 0 else 0
    print(
        f"  fetched={cp['rows_fetched']:,} "
        f"ts_updated={cp['rows_ts_updated']:,} "
        f"rp_updated={cp['rows_rp_updated']:,} "
        f"skipped={cp['rows_skipped']:,} "
        f"errors={cp['parse_errors']:,} "
        f"rate={rate:.0f}/min "
        f"max_id={cp['max_processed_record_id']:,}",
        file=sys.stderr,
    )

# ── Phase 1: backfill create_timestamp (and reply_position where found) ───────

def run_phase_null_ts(cp):
    print("\n[Phase null_ts] Streaming rows with null create_timestamp...", file=sys.stderr)
    start = time.time()

    while True:
        rows = fetch_page_null_ts(cp["max_processed_record_id"], FETCH_BATCH)
        if not rows:
            print("  No more rows. Phase null_ts complete.", file=sys.stderr)
            break

        cp["rows_fetched"] += len(rows)
        max_id = rows[-1]["record_id"]

        ts_only_rows  = []   # have ts but no rp
        rp_only_rows  = []   # have rp but no ts (shouldn't happen in this phase but handle it)
        both_rows     = []   # have both

        for row in rows:
            rid  = row["record_id"]
            html = row.get("raw_html") or ""
            existing_ts = row.get("create_timestamp")
            existing_rp = row.get("reply_position")

            ts, rp = extract_fields(html)

            # Safety: never overwrite an existing non-null timestamp with null
            # (shouldn't happen since we filter IS NULL, but defensive)
            if existing_ts and not ts:
                ts = None  # leave it

            has_ts_update = ts is not None and existing_ts is None
            has_rp_update = rp is not None and existing_rp is None

            if not has_ts_update and not has_rp_update:
                cp["rows_skipped"] += 1
                if not ts:
                    cp["parse_errors"] += 1
                continue

            if has_ts_update and has_rp_update:
                both_rows.append({"record_id": rid, "create_timestamp": ts, "reply_position": rp})
            elif has_ts_update:
                ts_only_rows.append({"record_id": rid, "create_timestamp": ts})
            elif has_rp_update:
                rp_only_rows.append({"record_id": rid, "reply_position": rp})

        # Count updates
        cp["rows_ts_updated"] += len(both_rows) + len(ts_only_rows)
        cp["rows_rp_updated"] += len(both_rows) + len(rp_only_rows)

        # Flush
        flush_upserts(ts_only_rows, rp_only_rows, both_rows)

        cp["max_processed_record_id"] = max_id
        save_checkpoint(cp)

        elapsed = time.time() - start
        if cp["rows_fetched"] % 20_000 < FETCH_BATCH:
            print_progress(cp, elapsed)
        time.sleep(0.2)

    return cp

# ── Phase 2: mop up reply_position nulls even where ts is set ─────────────────

def run_phase_null_rp(cp):
    print("\n[Phase null_rp] Streaming rows with null reply_position...", file=sys.stderr)
    cp["max_processed_record_id"] = 0  # reset cursor for this phase
    start = time.time()

    while True:
        rows = fetch_page_null_rp(cp["max_processed_record_id"], FETCH_BATCH)
        if not rows:
            print("  No more rows. Phase null_rp complete.", file=sys.stderr)
            break

        cp["rows_fetched"] += len(rows)
        max_id = rows[-1]["record_id"]

        rp_rows = []
        for row in rows:
            rid  = row["record_id"]
            html = row.get("raw_html") or ""
            _, rp = extract_fields(html)
            if rp is not None:
                rp_rows.append({"record_id": rid, "reply_position": rp})
                cp["rows_rp_updated"] += 1
            else:
                cp["rows_skipped"] += 1

        for i in range(0, len(rp_rows), UPSERT_BATCH):
            upsert_batch(rp_rows[i:i + UPSERT_BATCH])
            time.sleep(0.05)

        cp["max_processed_record_id"] = max_id
        save_checkpoint(cp)

        elapsed = time.time() - start
        if cp["rows_fetched"] % 20_000 < FETCH_BATCH:
            print_progress(cp, elapsed)
        time.sleep(0.2)

    return cp

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Phase 3 — Timestamp & reply_position reparse", file=sys.stderr)
    print(f"Project: {SUPABASE_URL}", file=sys.stderr)

    cp = load_checkpoint()
    if cp["start_time"] is None:
        cp["start_time"] = datetime.utcnow().isoformat()

    phase = cp.get("phase", "null_ts")

    if phase == "null_ts":
        cp = run_phase_null_ts(cp)
        cp["phase"] = "null_rp"
        save_checkpoint(cp)

    if cp["phase"] == "null_rp":
        cp = run_phase_null_rp(cp)
        cp["phase"] = "done"
        save_checkpoint(cp)

    print("\n── Final counts ──", file=sys.stderr)
    print(f"  Rows fetched total:    {cp['rows_fetched']:,}", file=sys.stderr)
    print(f"  Timestamps updated:    {cp['rows_ts_updated']:,}", file=sys.stderr)
    print(f"  Reply_pos updated:     {cp['rows_rp_updated']:,}", file=sys.stderr)
    print(f"  Skipped (no parse):    {cp['rows_skipped']:,}", file=sys.stderr)
    print(f"  Parse errors:          {cp['parse_errors']:,}", file=sys.stderr)
    print("\nDone. Run phase3_report.py to compile the final report.", file=sys.stderr)

if __name__ == "__main__":
    main()
