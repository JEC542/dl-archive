#!/usr/bin/env python3
"""
Peg — lesbian-venue probe.

Tests hypothesis: "Peg is a major recurring lesbian-culture figure."
Method: find all \\bpeg\\b body hits whose thread also contains a lesbian-culture
venue/register term (dinah, michfest, nutloaf, republican/gop, "let's be X" titles).

Negative result is a valid outcome; report it plainly.

ALSO: nutloaf mini-pull — all occurrences of 'nutloaf'/'nut loaf' as a folk-vocab
candidate (spread, thread titles, earliest-first).

Output:
  output/spike_peg_venue.json
  output/spike_peg_venue_report.md
  output/spike_peg_venue_checkpoint.json

Loads venue-matched peg hits into reading_queue as 'peg_venue'.
Project guard: kcyzvdrtjjshcckosjeb READ-ONLY.
"""

import json, os, re, sqlite3, sys, time
from pathlib import Path
from collections import defaultdict

import requests
from run_health_watchdog import RunHealth

# Script lives in scripts/; .env and all data dirs are repo-root-relative.
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def _load_env():
    for line in open(os.path.join(REPO_ROOT, ".env")):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

_load_env()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
assert "kcyzvdrtjjshcckosjeb" in SUPABASE_URL, f"WRONG PROJECT: {SUPABASE_URL}"

ROOT        = Path(REPO_ROOT)
OUTPUT_DIR  = ROOT / "data"                       # analysis JSON
REPORT_DIR  = ROOT / "reports"                    # generated prose reports
CP_DIR      = ROOT / "data" / "checkpoints"       # resumable run state
OUT_FILE    = OUTPUT_DIR / "spike_peg_venue.json"
REPORT_FILE = REPORT_DIR / "spike_peg_venue_report.md"
CHECKPOINT  = CP_DIR / "spike_peg_venue_checkpoint.json"
DB_PATH     = ROOT / "reading" / "reading.sqlite"

HEADERS = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}
BATCH   = 200
EXPECTED_ROWS = 3_500_000

HTML_TAG = re.compile(r"<[^>]+>")
PEG_RE   = re.compile(r"\bpeg\b", re.IGNORECASE)

# ── Venue / culture terms ──────────────────────────────────────────────────────

# Body terms: any of these in the same post body as \bpeg\b = venue match
BODY_VENUE = [
    "dinah shore", "the dinah", "dinah",
    "michfest", "michigan womyn", "michigan women's music",
    "nutloaf", "nut loaf",
    "republican", "gop", "conservative", "log cabin",
]

# Title terms: any of these in the thread title = venue match for peg hits
TITLE_VENUE = [
    "dinah shore", "the dinah", "dinah",
    "michfest", "michigan womyn", "michigan women's music",
    "nutloaf", "nut loaf",
    "republican", "gop", "conservative", "log cabin",
]

# "Let's be X" thread titles are venue-matched regardless of other terms
LETS_BE_RE = re.compile(r"let'?s be\b", re.IGNORECASE)

NUTLOAF_RE = re.compile(r"\bnut\s*loaf\b", re.IGNORECASE)


def clean_body(text):
    if not text:
        return ""
    return HTML_TAG.sub(" ", text).lower()


def body_snippet(body_clean, n=150):
    """Return a snippet centered on first peg match."""
    m = PEG_RE.search(body_clean)
    if not m:
        return body_clean[:n]
    start = max(0, m.start() - 60)
    end   = min(len(body_clean), m.end() + 90)
    snip  = body_clean[start:end].replace("\n", " ").strip()
    if start > 0:
        snip = "…" + snip
    if end < len(body_clean):
        snip = snip + "…"
    return snip


def body_venue_match(body_clean):
    for term in BODY_VENUE:
        if term in body_clean:
            return term
    return None


def title_venue_match(title):
    if not title:
        return None
    title_lc = title.lower()
    if LETS_BE_RE.search(title_lc):
        return "let's be X thread"
    for term in TITLE_VENUE:
        if term in title_lc:
            return term
    return None


# ── State ─────────────────────────────────────────────────────────────────────

def process_row(row, peg_hits, nutloaf_hits, thread_title_cache, seen_peg, seen_nutloaf):
    rid    = row["record_id"]
    tid    = row.get("thread_id") or rid
    ts     = row.get("create_timestamp") or None
    author = (row.get("author") or "").strip()
    body   = row.get("body") or ""
    subj   = (row.get("subject") or "").strip()

    body_clean = clean_body(body)

    # Cache title when we see it (OP posts have subject)
    if subj and tid not in thread_title_cache:
        thread_title_cache[tid] = subj

    # Peg hit
    if rid not in seen_peg and PEG_RE.search(body_clean):
        seen_peg.add(rid)
        bvm = body_venue_match(body_clean)
        peg_hits.append({
            "record_id":    rid,
            "thread_id":    tid,
            "author":       author,
            "create_timestamp": ts,
            "snippet":      body_snippet(body_clean),
            "body_venue":   bvm,         # matched venue term in body, or None
            "title_cached": thread_title_cache.get(tid),  # title at time of hit
        })

    # Nutloaf hit
    if rid not in seen_nutloaf and NUTLOAF_RE.search(body_clean):
        seen_nutloaf.add(rid)
        nutloaf_hits.append({
            "record_id":    rid,
            "thread_id":    tid,
            "author":       author,
            "create_timestamp": ts,
            "title_cached": thread_title_cache.get(tid),
        })


# ── Supabase fetch ────────────────────────────────────────────────────────────

def fetch_page(after_id, health):
    for attempt in range(6):
        try:
            r = requests.get(
                f"{SUPABASE_URL}/rest/v1/dl_raw_posts",
                headers=HEADERS,
                params={
                    "select":    "record_id,thread_id,author,create_timestamp,body,subject",
                    "record_id": f"gt.{after_id}",
                    "order":     "record_id.asc",
                    "limit":     BATCH,
                },
                timeout=60,
            )
            if r.status_code == 200:
                return r.json()
            wait = min(15 * 2 ** attempt, 240)
            print(f"  HTTP {r.status_code}, retrying in {wait}s…", flush=True)
            health.note_retry()
            time.sleep(wait)
        except Exception as e:
            wait = min(15 * 2 ** attempt, 240)
            print(f"  Fetch error: {e}, retrying in {wait}s…", flush=True)
            health.note_retry()
            time.sleep(wait)
    health._die(f"fetch failed 6x at record_id>{after_id}")


# ── Title backfill ────────────────────────────────────────────────────────────

def backfill_titles(peg_hits, nutloaf_hits, cache):
    """For hits whose thread title wasn't cached during stream, fetch it now."""
    missing = set()
    for h in peg_hits + nutloaf_hits:
        tid = h["thread_id"]
        if tid not in cache:
            missing.add(tid)

    if not missing:
        return

    print(f"\nBackfilling titles for {len(missing)} threads…", flush=True)
    import urllib.request, urllib.parse
    for tid in sorted(missing):
        params = urllib.parse.urlencode({
            "thread_id": f"eq.{tid}",
            "order":     "record_id.asc",
            "limit":     10,
            "select":    "subject",
        })
        req = urllib.request.Request(
            f"{SUPABASE_URL}/rest/v1/dl_raw_posts?{params}",
            headers={"apikey": SUPABASE_KEY,
                     "Authorization": f"Bearer {SUPABASE_KEY}",
                     "Accept": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                posts = json.loads(resp.read())
            for p in posts:
                if p.get("subject"):
                    cache[tid] = p["subject"]
                    break
        except Exception as e:
            print(f"  title backfill failed for {tid}: {e}", flush=True)
        time.sleep(0.1)

    # Apply cache to hits
    for h in peg_hits + nutloaf_hits:
        if h["title_cached"] is None:
            h["title_cached"] = cache.get(h["thread_id"])


# ── Checkpoint ────────────────────────────────────────────────────────────────

def load_checkpoint():
    if CHECKPOINT.exists():
        return json.loads(CHECKPOINT.read_text())
    return {"max_id": 0, "rows_processed": 0, "stream_complete": False,
            "peg_hits": [], "nutloaf_hits": [], "thread_title_cache": {}}


def save_checkpoint(cp, peg_hits, nutloaf_hits, cache, after_id, rows_processed, complete=False):
    cp["max_id"]             = after_id
    cp["rows_processed"]     = rows_processed
    cp["stream_complete"]    = complete
    cp["peg_hits"]           = peg_hits
    cp["nutloaf_hits"]       = nutloaf_hits
    # Only cache titles for threads we actually have hits in (keep checkpoint small)
    hit_tids = {h["thread_id"] for h in peg_hits + nutloaf_hits}
    cp["thread_title_cache"] = {str(tid): v for tid, v in cache.items() if tid in hit_tids}
    CHECKPOINT.write_text(json.dumps(cp))


# ── Stream ────────────────────────────────────────────────────────────────────

def stream(cp, peg_hits, nutloaf_hits, cache):
    after_id       = cp["max_id"]
    rows_processed = cp["rows_processed"]
    seen_peg       = {h["record_id"] for h in peg_hits}
    seen_nutloaf   = {h["record_id"] for h in nutloaf_hits}
    health         = RunHealth(total_target=EXPECTED_ROWS)

    print(f"Streaming from record_id {after_id:,} ({rows_processed:,} rows done)", flush=True)

    while True:
        rows = fetch_page(after_id, health)
        if not rows:
            break

        for row in rows:
            process_row(row, peg_hits, nutloaf_hits, cache, seen_peg, seen_nutloaf)

        rows_processed += len(rows)
        after_id = rows[-1]["record_id"]

        if rows_processed % 50_000 < BATCH:
            print(f"  {rows_processed:,} rows | peg_hits={len(peg_hits)} nutloaf={len(nutloaf_hits)}",
                  flush=True)
            save_checkpoint(cp, peg_hits, nutloaf_hits, cache, after_id, rows_processed)
            health.note_progress(rows_processed)

        time.sleep(0.05)

    save_checkpoint(cp, peg_hits, nutloaf_hits, cache, after_id, rows_processed, complete=True)
    print(f"\nStream complete: {rows_processed:,} rows | "
          f"peg_hits={len(peg_hits)} nutloaf={len(nutloaf_hits)}", flush=True)


# ── Report + verdict ──────────────────────────────────────────────────────────

def write_report_and_verdict(peg_hits, nutloaf_hits, cache):
    # Apply cached titles
    for h in peg_hits:
        if h.get("title_cached") is None:
            h["title_cached"] = cache.get(str(h["thread_id"]))

    # Separate venue-matched from total
    venue_hits = []
    for h in peg_hits:
        title = h.get("title_cached") or ""
        bvm   = h.get("body_venue")
        tvm   = title_venue_match(title)
        if bvm or tvm:
            h["matched_venue"] = bvm or tvm
            venue_hits.append(h)
        else:
            h["matched_venue"] = None

    venue_hits.sort(key=lambda h: h.get("create_timestamp") or "9999")
    peg_hits.sort(key=lambda h: h.get("create_timestamp") or "9999")

    # Distinct thread titles across all peg hits
    seen_titles = {}
    for h in peg_hits:
        tid   = h["thread_id"]
        title = h.get("title_cached") or f"[no title — thread {tid}]"
        seen_titles[tid] = title

    # Which venues appeared?
    venue_counts = defaultdict(int)
    for h in venue_hits:
        venue_counts[h["matched_venue"]] += 1

    # Distinct threads with venue hits
    venue_threads = len({h["thread_id"] for h in venue_hits})

    # Earliest venue hit
    earliest_venue_ts = venue_hits[0].get("create_timestamp") if venue_hits else None
    earliest_all_ts   = peg_hits[0].get("create_timestamp") if peg_hits else None

    # Corpus floor (~2003-01-01)
    CORPUS_FLOOR = "2007-01-01"
    near_floor = earliest_venue_ts and earliest_venue_ts < CORPUS_FLOOR

    # ── VERDICT ──────────────────────────────────────────────────────────────
    n_venue = len(venue_hits)
    n_total = len(peg_hits)

    if n_venue >= 20 and venue_threads >= 5:
        verdict = "SUPPORTED"
        verdict_body = (
            f"Peg appears in {n_venue} hits across {venue_threads} lesbian-venue threads "
            f"({', '.join(f'{k} ({v})' for k, v in sorted(venue_counts.items(), key=lambda x: -x[1]))}). "
            f"Hypothesis supported. Hits loaded for reading."
        )
    elif n_venue >= 5:
        verdict = "WEAK"
        venue_list = ", ".join(f"{k} ({v})" for k, v in sorted(venue_counts.items(), key=lambda x: -x[1]))
        verdict_body = (
            f"Peg is thin in the expected habitat: {n_venue} venue-matched hits across "
            f"{venue_threads} threads (venues: {venue_list or 'none'}). "
            f"Out of {n_total} total \\bpeg\\b hits, most are not in lesbian-culture threads. "
        )
        if near_floor:
            verdict_body += (
                "NOTE: earliest hit is near the corpus floor — her prime may predate coverage. "
                "Absence may reflect corpus gap, not absence of the character."
            )
        else:
            verdict_body += (
                "The data does not support 'major lesbian-culture figure' — she is marginal or "
                "pre-coverage. Load the handful of venue hits for reading to assess register."
            )
    else:
        verdict = "WEAK / ABSENT"
        verdict_body = (
            f"Tested against Dinah / Michfest / nutloaf / republican / 'Let's be X' threads. "
            f"Found {n_venue} venue-matched hits across {venue_threads} threads "
            f"(out of {n_total} total \\bpeg\\b body hits). "
            f"Peg is absent or marginal where a major lesbian character should appear. "
        )
        if earliest_all_ts and earliest_all_ts < CORPUS_FLOOR:
            verdict_body += (
                "Earliest \\bpeg\\b hit is near corpus floor — pre-coverage is the likely "
                "explanation: her prime predates our snapshot. We may have only her tail."
            )
        else:
            verdict_body += (
                "Pre-coverage is possible but not confirmed by the timeline. "
                "Data favors: minor or mis-framed by NYT framing."
            )

    # ── Venue hits table ──────────────────────────────────────────────────────
    vh_rows = "\n".join(
        f"| {(h.get('create_timestamp') or '')[:10] or '—'} | {h['thread_id']} | "
        f"`{(h.get('title_cached') or '')[:60]}` | "
        f"{h.get('matched_venue','')} | {h.get('author','')} | `{h.get('snippet','')[:80]}` |"
        for h in venue_hits[:100]
    )

    # ── All thread titles ─────────────────────────────────────────────────────
    title_rows = "\n".join(
        f"| {tid} | `{title[:80]}` |"
        for tid, title in sorted(seen_titles.items())
    )

    # ── Nutloaf mini-pull ─────────────────────────────────────────────────────
    nutloaf_hits.sort(key=lambda h: h.get("create_timestamp") or "9999")
    nutloaf_threads = len({h["thread_id"] for h in nutloaf_hits})
    nl_titles = {}
    for h in nutloaf_hits:
        tid   = h["thread_id"]
        title = h.get("title_cached") or cache.get(str(tid)) or f"[no title — {tid}]"
        nl_titles[tid] = title

    nl_rows = "\n".join(
        f"| {(h.get('create_timestamp') or '')[:10] or '—'} | {h['thread_id']} | "
        f"`{(nl_titles.get(h['thread_id']) or '')[:60]}` | {h.get('author','')} |"
        for h in nutloaf_hits[:100]
    )

    report = f"""# Peg — Lesbian-Venue Probe
## Appended to DL_PERSONA_SPIKE

**Run date:** August 2026
**Hypothesis tested:** "Peg is a major recurring lesbian-culture figure"
**Method:** All \\bpeg\\b body hits whose thread also contains a lesbian-venue/register term
(Dinah, Michfest, nutloaf, republican/gop, "Let's be X" titles)

---

## VERDICT: {verdict}

{verdict_body}

---

## COUNTS

| Metric | Value |
|---|---|
| Total \\bpeg\\b body hits | {n_total:,} |
| Venue-matched hits | {n_venue:,} |
| Venue-matched distinct threads | {venue_threads:,} |
| Earliest \\bpeg\\b hit | {earliest_all_ts[:10] if earliest_all_ts else '—'} |
| Earliest venue-matched hit | {earliest_venue_ts[:10] if earliest_venue_ts else '—'} |

### Venue breakdown
{chr(10).join(f'- {k}: {v} hits' for k, v in sorted(venue_counts.items(), key=lambda x: -x[1])) or '_No venue hits._'}

---

## VENUE-MATCHED HITS (sorted earliest-first, max 100 shown)

| Date | Thread | Title | Venue | Author | Snippet |
|---|---|---|---|---|---|
{vh_rows or '_None._'}

---

## ALL THREAD TITLES WHERE \\bpeg\\b APPEARS
*(for Joshua's eyeball scan — may surface venues not in the list)*

| Thread ID | Title |
|---|---|
{title_rows or '_No peg hits found._'}

---

## NUTLOAF MINI-PULL — folk-vocab candidate

**`nutloaf` / `nut loaf` spread: {len(nutloaf_hits):,} hits across {nutloaf_threads:,} distinct threads**
Earliest: {((nutloaf_hits[0].get('create_timestamp') or '')[:10] or '—') if nutloaf_hits else '—'}

| Date | Thread | Title | Author |
|---|---|---|---|
{nl_rows or '_No nutloaf hits._'}

### All nutloaf thread titles
{chr(10).join(f'- {tid}: {t}' for tid, t in sorted(nl_titles.items())) or '_None._'}

---

## NEXT STEP

{"Load venue-matched hits for reading as 'peg_venue'." if n_venue >= 5 else
 "Result is negative — do not load. Record the verdict. Move to next object."}
"""

    REPORT_FILE.write_text(report)
    print(f"Report → {REPORT_FILE}", flush=True)

    # Console verdict
    print(f"\n{'='*60}", flush=True)
    print(f"VERDICT: {verdict}", flush=True)
    print(verdict_body, flush=True)
    print(f"  peg body hits total:   {n_total}", flush=True)
    print(f"  venue-matched:         {n_venue}", flush=True)
    print(f"  nutloaf hits:          {len(nutloaf_hits)} across {nutloaf_threads} threads", flush=True)
    print(f"{'='*60}", flush=True)

    return venue_hits, nutloaf_hits


# ── Load reading queue ────────────────────────────────────────────────────────

def load_reading_queue(venue_hits):
    if not venue_hits:
        print("No venue hits — skipping reading queue load.", flush=True)
        return

    sorted_hits = sorted(venue_hits, key=lambda h: h.get("create_timestamp") or "9999")
    record_ids  = [h["record_id"] for h in sorted_hits]

    lens = (
        "NYT-verified fictional habitué, 'outspoken Republican lesbian.' Lives in lesbian-culture "
        "saga threads (the Dinah, Michfest, lesbian 'Let\\'s be X'). May predate our corpus — we "
        "may have only her tail. Reading to see her register: what did posters DO as Peg?"
    )

    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("""
        INSERT INTO reading_queue (object_id, label, note_in, record_ids, status)
        VALUES (?, ?, ?, ?, 'open')
        ON CONFLICT(object_id) DO UPDATE SET
            label=excluded.label, note_in=excluded.note_in, record_ids=excluded.record_ids,
            status='open'
    """, ("peg_venue", "Peg — Republican-lesbian costume (NYT-named)", lens, json.dumps(record_ids)))
    conn.commit()
    conn.close()
    print(f"Loaded peg_venue: {len(record_ids)} record_ids.", flush=True)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Peg — lesbian-venue probe", flush=True)
    print(f"Project: {SUPABASE_URL}", flush=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    CP_DIR.mkdir(parents=True, exist_ok=True)

    cp           = load_checkpoint()
    peg_hits     = cp.get("peg_hits", [])
    nutloaf_hits = cp.get("nutloaf_hits", [])
    cache        = {int(k): v for k, v in cp.get("thread_title_cache", {}).items()}

    if cp.get("stream_complete"):
        print("Stream already complete — rebuilding from checkpoint.", flush=True)
    else:
        stream(cp, peg_hits, nutloaf_hits, cache)

    # Backfill any missing titles
    backfill_titles(peg_hits, nutloaf_hits, cache)

    # Save final JSON
    OUT_FILE.write_text(json.dumps({
        "peg_hits":     peg_hits,
        "nutloaf_hits": nutloaf_hits,
    }, indent=2))

    venue_hits, _ = write_report_and_verdict(peg_hits, nutloaf_hits, cache)
    load_reading_queue(venue_hits)
    print("\nDone.", flush=True)


if __name__ == "__main__":
    main()
