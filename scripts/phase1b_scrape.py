#!/usr/bin/env python3
"""
Phase 1B — Scrape DataLounge threads from Wayback Machine → Supabase.

Target project: kcyzvdrtjjshcckosjeb  (DataLounge archive — NOT the-pier)
Run detached:  nohup python3 phase1b_scrape.py >> output/scrape.log 2>&1 &

Resumable: threads already in dl_scrape_manifest with status='done' are skipped.
"""

import json
import logging
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

import requests

# ── Config ───────────────────────────────────────────────────────────────────

def load_env(path=".env"):
    for line in open(path):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

load_env(os.path.join(os.path.dirname(__file__), ".env"))

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]

# Confirm project ref from URL
assert "kcyzvdrtjjshcckosjeb" in SUPABASE_URL, \
    f"WRONG PROJECT: {SUPABASE_URL} — this must be the DL archive project"

CDX_CACHE    = os.path.join(os.path.dirname(__file__), "output", "cdx_raw.json")
OUTPUT_DIR   = os.path.join(os.path.dirname(__file__), "output")
CONCURRENCY  = 3       # parallel Wayback fetches
INTER_REQUEST_DELAY = 1.5  # seconds between requests per worker — keeps us under Wayback throttle
BATCH_SIZE   = 50      # posts per Supabase upsert
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Logging ──────────────────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger("dl-scrape")

# ── Supabase REST client ──────────────────────────────────────────────────────

SUPA_HEADERS = {
    "apikey":        SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type":  "application/json",
}

def supa_get(table, params=None):
    r = requests.get(f"{SUPABASE_URL}/rest/v1/{table}",
                     headers=SUPA_HEADERS, params=params, timeout=30)
    r.raise_for_status()
    return r.json()

def supa_upsert(table, rows):
    """Upsert a list of row dicts. Noop on conflict (merge-duplicates)."""
    if not rows:
        return
    headers = {**SUPA_HEADERS, "Prefer": "return=minimal,resolution=merge-duplicates"}
    r = requests.post(f"{SUPABASE_URL}/rest/v1/{table}",
                      headers=headers, json=rows, timeout=60)
    if r.status_code not in (200, 201):
        raise RuntimeError(f"Supabase upsert failed {r.status_code}: {r.text[:300]}")

def check_tables():
    """Verify both tables exist. Returns True if ready."""
    for table in ("dl_raw_posts", "dl_scrape_manifest"):
        r = requests.get(f"{SUPABASE_URL}/rest/v1/{table}?limit=0",
                         headers=SUPA_HEADERS, timeout=15)
        if r.status_code == 404:
            log.error(f"Table '{table}' not found — run setup.sql in Supabase SQL editor first.")
            return False
    return True

def load_done_ids():
    """Return set of thread_ids already marked 'done' in the manifest."""
    rows = supa_get("dl_scrape_manifest", {"select": "thread_id", "status": "eq.done"})
    return {r["thread_id"] for r in rows}

# ── CDX data processing ───────────────────────────────────────────────────────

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

def build_thread_map(cdx_rows):
    """
    Returns dict: thread_id → {'ts': timestamp, 'url': original_url, 'wayback_url': str}
    Picks the latest 200 snapshot per thread. Prefers /thread/ slug over /thread-view/ format.
    Skips thread-view URLs (they return JSON, not HTML).
    """
    best = {}  # thread_id → (timestamp, original_url, is_slug)

    for urlkey, timestamp, original, statuscode in cdx_rows:
        if statuscode != "200":
            continue
        tid = extract_thread_id(original)
        if tid is None:
            continue
        is_slug = "/thread/" in original and "/thread-view/" not in original

        if tid not in best:
            best[tid] = (timestamp, original, is_slug)
        else:
            prev_ts, prev_url, prev_slug = best[tid]
            # Prefer slug format; within same format prefer latest timestamp
            if is_slug and not prev_slug:
                best[tid] = (timestamp, original, is_slug)
            elif is_slug == prev_slug and timestamp > prev_ts:
                best[tid] = (timestamp, original, is_slug)

    result = {}
    for tid, (ts, url, is_slug) in best.items():
        if not is_slug:
            continue  # skip thread-view — JSON only, no post content
        wayback_url = f"https://web.archive.org/web/{ts}/{url}"
        result[tid] = {"ts": ts, "url": url, "wayback_url": wayback_url}

    return result

# ── HTML parser ───────────────────────────────────────────────────────────────

DATE_RE  = re.compile(r'(\d{1,2})/(\d{1,2})/(\d{4})')
HREF_RE  = re.compile(r'href="(https?://(?!web\.archive\.org/)[^"]+)"')

def parse_date(text):
    """Parse MM/DD/YYYY → ISO timestamptz string, or None."""
    if not text:
        return None
    m = DATE_RE.search(text)
    if not m:
        return None
    month, day, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
    try:
        dt = datetime(year, month, day, tzinfo=timezone.utc)
        return dt.isoformat()
    except ValueError:
        return None

def strip_wayback_toolbar(html):
    """Remove Wayback Machine injected toolbar/scripts from captured HTML."""
    # WBM injects a block between <!-- BEGIN WAYBACK TOOLBAR INSERT --> comments
    html = re.sub(r'<!-- BEGIN WAYBACK TOOLBAR INSERT -->.*?<!-- END WAYBACK TOOLBAR INSERT -->',
                  '', html, flags=re.DOTALL)
    return html

def parse_thread_html(html, thread_id, wayback_url, wayback_ts_str):
    """
    Parse a DL thread page into a list of post dicts ready for dl_raw_posts.
    Stores the per-post HTML block in raw_html for re-parsing.
    """
    html = strip_wayback_toolbar(html)

    # Subject from OP h1
    h1_m = re.search(r'<h1>(.+?)</h1>', html)
    subject = h1_m.group(1).strip() if h1_m else None

    # Split into post blocks on post div boundaries
    # Each post starts: <div id="post-NNN" data-row="NNN" ...
    blocks = re.split(r'(?=<div\s+id="post-\d+"\s)', html)

    posts = []
    for block in blocks:
        # Attribute order differs between OP and replies — use separate searches
        # OP:    <div id="post-NNN" data-row="NNN" class="post op">
        # Reply: <div id="post-NNN" data-thread="NNN" data-row="NNN" class="post">
        if not block.startswith('<div id="post-'):
            continue

        # Parse opening tag (first 300 chars is enough for all attributes)
        tag_head = block[:300]
        row_m    = re.search(r'data-row="(\d+)"', tag_head)
        thread_m = re.search(r'data-thread="(\d+)"', tag_head)
        id_m     = re.search(r'id="post-(\d+)"', tag_head)

        if not row_m or not id_m:
            continue

        record_id    = int(row_m.group(1))
        is_op        = thread_m is None
        effective_tid = int(thread_m.group(1)) if thread_m else record_id

        # Post body HTML
        body_m = re.search(
            r'<div class="(?:lead )?post-body">(.*?)</div>\s*<table',
            block, re.DOTALL
        )
        body_html = body_m.group(1).strip() if body_m else None

        # Author
        author_m = re.search(r'<td class="by">by <span>(.+?)</span>', block)
        author = author_m.group(1).strip() if author_m else None

        # Reply count / posting count
        count_m = re.search(r'<td class="count">reply (\d+)</td>', block)
        posting_count = int(count_m.group(1)) if count_m else None

        # Timestamp
        ts_m = re.search(r'<td class="timestamp"><span>(.+?)</span>', block)
        create_ts = parse_date(ts_m.group(1)) if ts_m else None

        # First external URL in body
        ext_url = None
        if body_html:
            url_m = HREF_RE.search(body_html)
            ext_url = url_m.group(1) if url_m else None

        # raw_html: the post block HTML (enables re-parsing without re-fetching full page)
        raw_block = block[:8000]  # cap at 8k — post bodies rarely exceed this

        wayback_ts = None
        if wayback_ts_str and len(wayback_ts_str) >= 14:
            try:
                wayback_ts = datetime(
                    int(wayback_ts_str[0:4]), int(wayback_ts_str[4:6]),
                    int(wayback_ts_str[6:8]), int(wayback_ts_str[8:10]),
                    int(wayback_ts_str[10:12]), int(wayback_ts_str[12:14]),
                    tzinfo=timezone.utc
                ).isoformat()
            except ValueError:
                pass

        posts.append({
            "record_id":          record_id,
            "thread_id":          effective_tid,
            "parent_ref":         None,   # Tier 2 — R### refs parsed later
            "author":             author,
            "body":               body_html,
            "subject":            subject if is_op else None,
            "create_timestamp":   create_ts,
            "posting_count":      posting_count,
            "flag_score":         None,   # Not present in DL HTML
            "mod_score_positive": None,
            "mod_score_negative": None,
            "permalink":          f"https://www.datalounge.com/thread/{effective_tid}#{record_id}",
            "url":                ext_url,
            "wayback_url":        wayback_url,
            "wayback_ts":         wayback_ts,
            "raw_html":           raw_block,
        })

    return posts

# ── Wayback fetcher ───────────────────────────────────────────────────────────

SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
})

def fetch_wayback(wayback_url, max_retries=6):
    """Fetch a Wayback URL with exponential backoff. Returns (html_str, status_code)."""
    time.sleep(INTER_REQUEST_DELAY)  # polite delay — prevents triggering Wayback throttle
    for attempt in range(max_retries):
        try:
            r = SESSION.get(wayback_url, timeout=45, allow_redirects=True)
            if r.status_code in (429, 503):
                wait = 15 * (2 ** attempt)
                log.warning(f"Rate-limited ({r.status_code}), waiting {wait}s")
                time.sleep(wait)
                continue
            return r.text, r.status_code
        except requests.RequestException as e:
            wait = 10 * (attempt + 1)
            log.warning(f"Fetch error attempt {attempt+1}: {e}, waiting {wait}s")
            time.sleep(wait)
    return None, 0

# ── Per-thread worker ─────────────────────────────────────────────────────────

def process_thread(thread_id, info):
    wayback_url = info["wayback_url"]
    ts_str      = info["ts"]

    html, status = fetch_wayback(wayback_url)

    if status != 200 or not html:
        manifest = {
            "thread_id":   thread_id,
            "status":      "failed",
            "wayback_url": wayback_url,
            "wayback_ts":  None,
            "post_count":  0,
            "error":       f"HTTP {status}",
        }
        supa_upsert("dl_scrape_manifest", [manifest])
        return "failed", thread_id, 0, f"HTTP {status}"

    # Detect Wayback error pages (they return 200 but contain error content)
    if len(html) < 5000 or "Wayback Machine has not archived that URL" in html:
        manifest = {
            "thread_id":   thread_id,
            "status":      "skipped",
            "wayback_url": wayback_url,
            "wayback_ts":  None,
            "post_count":  0,
            "error":       "wayback_no_content",
        }
        supa_upsert("dl_scrape_manifest", [manifest])
        return "skipped", thread_id, 0, "wayback_no_content"

    try:
        posts = parse_thread_html(html, thread_id, wayback_url, ts_str)
    except Exception as e:
        manifest = {
            "thread_id":   thread_id,
            "status":      "failed",
            "wayback_url": wayback_url,
            "wayback_ts":  None,
            "post_count":  0,
            "error":       f"parse_error: {e}",
        }
        supa_upsert("dl_scrape_manifest", [manifest])
        return "failed", thread_id, 0, f"parse_error: {e}"

    if not posts:
        manifest = {
            "thread_id":   thread_id,
            "status":      "skipped",
            "wayback_url": wayback_url,
            "wayback_ts":  None,
            "post_count":  0,
            "error":       "no_posts_parsed",
        }
        supa_upsert("dl_scrape_manifest", [manifest])
        return "skipped", thread_id, 0, "no_posts_parsed"

    # Batch-insert posts
    try:
        for i in range(0, len(posts), BATCH_SIZE):
            supa_upsert("dl_raw_posts", posts[i:i + BATCH_SIZE])
    except Exception as e:
        manifest = {
            "thread_id":   thread_id,
            "status":      "failed",
            "wayback_url": wayback_url,
            "wayback_ts":  None,
            "post_count":  len(posts),
            "error":       f"db_write_error: {e}",
        }
        supa_upsert("dl_scrape_manifest", [manifest])
        return "failed", thread_id, len(posts), f"db_write_error: {e}"

    # Mark done in manifest
    manifest = {
        "thread_id":   thread_id,
        "status":      "done",
        "wayback_url": wayback_url,
        "wayback_ts":  posts[0].get("wayback_ts"),
        "post_count":  len(posts),
        "error":       None,
    }
    supa_upsert("dl_scrape_manifest", [manifest])
    return "done", thread_id, len(posts), None

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    log.info("DataLounge Phase 1B scraper starting")
    log.info(f"Target Supabase: {SUPABASE_URL}")

    if not check_tables():
        sys.exit(1)

    log.info("Loading CDX cache...")
    cdx_rows = json.load(open(CDX_CACHE))
    thread_map = build_thread_map(cdx_rows)
    log.info(f"CDX: {len(thread_map)} threads with slug-format 200 snapshots")

    log.info("Loading already-done thread IDs from manifest...")
    done_ids = load_done_ids()
    log.info(f"Already done: {len(done_ids)}")

    todo_raw = {tid: info for tid, info in thread_map.items() if tid not in done_ids}
    # Sort oldest snapshot first — 2026 snapshots 404 from Wayback's upload queue;
    # 2015-2024 snapshots serve reliably. Process old first.
    todo = dict(sorted(todo_raw.items(), key=lambda x: x[1]["ts"]))
    log.info(f"To scrape: {len(todo)} (sorted oldest-first)")

    if not todo:
        log.info("Nothing to do — all threads already scraped.")
        return

    # Stats
    counts = {"done": 0, "failed": 0, "skipped": 0}
    total_posts = 0
    start = time.time()

    def progress_log():
        elapsed = time.time() - start
        total = sum(counts.values())
        rate = total / elapsed * 60 if elapsed else 0
        log.info(
            f"Progress: {total}/{len(todo)} | done={counts['done']} "
            f"failed={counts['failed']} skipped={counts['skipped']} "
            f"posts={total_posts} rate={rate:.0f}/min"
        )

    with ThreadPoolExecutor(max_workers=CONCURRENCY) as pool:
        futures = {pool.submit(process_thread, tid, info): tid
                   for tid, info in todo.items()}

        for i, fut in enumerate(as_completed(futures), 1):
            status, tid, n_posts, err = fut.result()
            counts[status] += 1
            total_posts += n_posts

            if err:
                log.warning(f"tid={tid} {status}: {err}")

            if i % 100 == 0:
                progress_log()
                time.sleep(1)  # brief pause every 100 threads

    elapsed = time.time() - start
    log.info("=" * 60)
    log.info("PHASE 1B COMPLETE")
    log.info(f"Threads attempted : {len(todo)}")
    log.info(f"Done (landed)     : {counts['done']}")
    log.info(f"Failed            : {counts['failed']}")
    log.info(f"Skipped           : {counts['skipped']}")
    log.info(f"Total posts       : {total_posts}")
    log.info(f"Elapsed           : {elapsed/3600:.1f}h")
    log.info("=" * 60)

if __name__ == "__main__":
    main()
