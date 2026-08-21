#!/usr/bin/env python3
"""
Joey Luft / "I like blue" targeted pull.
Searches BOTH body AND author/attribution field. Labels hits by matched_field.
Flags Garland cross-ref and literal-color noise separately.

Output:
  output/spike_blue_pull.json        — all hits with field labels + flags
  output/spike_blue_pull_report.md   — summary
  output/spike_blue_pull_checkpoint.json

Loads into reading_queue as 'i_like_blue'.
"""

import json, os, re, sqlite3, sys, time
from pathlib import Path

import requests
from run_health_watchdog import RunHealth

def _load_env(path=".env"):
    for line in open(path):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

_load_env(os.path.join(os.path.dirname(__file__), ".env"))

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
assert "kcyzvdrtjjshcckosjeb" in SUPABASE_URL, f"WRONG PROJECT: {SUPABASE_URL}"

HERE        = Path(__file__).parent
OUTPUT_DIR  = HERE / "output"
OUT_FILE    = OUTPUT_DIR / "spike_blue_pull.json"
REPORT_FILE = OUTPUT_DIR / "spike_blue_pull_report.md"
CHECKPOINT  = OUTPUT_DIR / "spike_blue_pull_checkpoint.json"
DB_PATH     = HERE / "reading" / "reading.sqlite"

HEADERS = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}
BATCH   = 200
EXPECTED_ROWS = 3_500_000

HTML_TAG = re.compile(r"<[^>]+>")

# ── Match terms ────────────────────────────────────────────────────────────────

# Author/attribution field matches
ATTR_TERMS = [
    ("i_like_blue",  "i like blue"),
    ("joey_luft",    "joey luft"),
    ("luft",         "luft"),
]

# Body matches
BODY_TERMS = [
    ("i_like_blue",  "i like blue"),
    ("joey_luft",    "joey luft"),
    ("luft",         "luft"),
]

# Garland-cluster cross-ref tokens (body)
GARLAND_TOKENS = ["judy", "liza", "lorna", "momma", "garland"]

# "joey" co-occurrence: joey in body + any cluster token → joey_cluster
JOEY_CLUSTER_TOKENS = ["luft", "garland", "judy", "liza"]

# Literal-color noise indicator (body "i like blue" hit that's probably decor context)
NOISE_TOKENS = ["color", "colour", "paint", "wall", "room", "decor", "favorite",
                "favourite", "shade", "hue", "dress", "shirt", "sky"]


def clean_body(text):
    if not text:
        return ""
    return HTML_TAG.sub(" ", text).lower()


def is_garland_cross_ref(body_clean):
    return any(tok in body_clean for tok in GARLAND_TOKENS)


def is_literal_color_noise(body_clean):
    """Heuristic: 'I like blue' in body + color/decor context → likely literal."""
    return any(tok in body_clean for tok in NOISE_TOKENS)


# ── Hit record ────────────────────────────────────────────────────────────────

def make_hit(record_id, thread_id, author, ts, matched_field, matched_term,
             cross_ref, noise):
    return {
        "record_id":     record_id,
        "thread_id":     thread_id,
        "author":        author,
        "create_timestamp": ts,
        "matched_field": matched_field,   # 'body' | 'attribution'
        "matched_term":  matched_term,    # key from ATTR_TERMS / BODY_TERMS / 'joey_cluster'
        "garland_xref":  cross_ref,       # bool: Garland-cluster token in body
        "noise_flag":    noise,           # bool: likely literal-color hit
    }


# ── Process one row ───────────────────────────────────────────────────────────

def process_row(row, hits, seen_rids):
    rid    = row["record_id"]
    tid    = row.get("thread_id") or rid
    ts     = row.get("create_timestamp") or None
    author = (row.get("author") or "").strip()
    body   = row.get("body") or ""

    author_lc  = author.lower()
    body_clean = clean_body(body)
    xref       = is_garland_cross_ref(body_clean)

    # Attribution field checks
    for term_key, phrase in ATTR_TERMS:
        if phrase in author_lc:
            if rid not in seen_rids:
                seen_rids.add(rid)
                noise = False  # author field: no color-noise context
                hits.append(make_hit(rid, tid, author, ts, "attribution", term_key, xref, noise))
            break  # one attribution match per row is enough

    # Body field checks
    if rid not in seen_rids:
        for term_key, phrase in BODY_TERMS:
            if phrase in body_clean:
                noise = (term_key == "i_like_blue" and is_literal_color_noise(body_clean))
                hits.append(make_hit(rid, tid, author, ts, "body", term_key, xref, noise))
                seen_rids.add(rid)
                break  # first body match wins

    # Joey cluster (body): joey + cluster token, not already matched
    if rid not in seen_rids:
        if "joey" in body_clean and any(tok in body_clean for tok in JOEY_CLUSTER_TOKENS):
            hits.append(make_hit(rid, tid, author, ts, "body", "joey_cluster", xref, False))
            seen_rids.add(rid)


# ── Supabase fetch ────────────────────────────────────────────────────────────

def fetch_page(after_id, health):
    for attempt in range(6):
        try:
            r = requests.get(
                f"{SUPABASE_URL}/rest/v1/dl_raw_posts",
                headers=HEADERS,
                params={
                    "select":    "record_id,thread_id,author,create_timestamp,body",
                    "record_id": f"gt.{after_id}",
                    "order":     "record_id.asc",
                    "limit":     BATCH,
                },
                timeout=60,
            )
            if r.status_code == 200:
                return r.json()
            wait = min(15 * 2 ** attempt, 240)
            print(f"  HTTP {r.status_code}, waiting {wait}s...", flush=True)
            health.note_retry()
            time.sleep(wait)
        except Exception as e:
            wait = min(15 * 2 ** attempt, 240)
            print(f"  Fetch error: {e}, waiting {wait}s...", flush=True)
            health.note_retry()
            time.sleep(wait)
    health._die(f"fetch failed 6x at record_id>{after_id}")


# ── Checkpoint ────────────────────────────────────────────────────────────────

def load_checkpoint():
    if CHECKPOINT.exists():
        return json.loads(CHECKPOINT.read_text())
    return {"max_id": 0, "rows_processed": 0, "stream_complete": False, "hits": []}


def save_checkpoint(cp, hits, after_id, rows_processed, complete=False):
    cp["max_id"]          = after_id
    cp["rows_processed"]  = rows_processed
    cp["stream_complete"] = complete
    cp["hits"]            = hits
    CHECKPOINT.write_text(json.dumps(cp))


# ── Stream ────────────────────────────────────────────────────────────────────

def stream(cp, hits, seen_rids):
    after_id       = cp["max_id"]
    rows_processed = cp["rows_processed"]
    health         = RunHealth(total_target=EXPECTED_ROWS)

    print(f"Streaming from record_id {after_id:,} ({rows_processed:,} rows done)", flush=True)

    while True:
        rows = fetch_page(after_id, health)
        if not rows:
            break

        for row in rows:
            process_row(row, hits, seen_rids)

        rows_processed += len(rows)
        after_id = rows[-1]["record_id"]

        if rows_processed % 50_000 < BATCH:
            n_attr = sum(1 for h in hits if h["matched_field"] == "attribution")
            n_body = sum(1 for h in hits if h["matched_field"] == "body")
            print(f"  {rows_processed:,} rows | hits: {len(hits)} total "
                  f"(attr={n_attr} body={n_body})", flush=True)
            save_checkpoint(cp, hits, after_id, rows_processed)
            health.note_progress(rows_processed)

        time.sleep(0.05)

    save_checkpoint(cp, hits, after_id, rows_processed, complete=True)
    print(f"\nStream complete: {rows_processed:,} rows, {len(hits)} hits.", flush=True)


# ── Report ────────────────────────────────────────────────────────────────────

def write_report(hits):
    attr_hits  = [h for h in hits if h["matched_field"] == "attribution"]
    body_hits  = [h for h in hits if h["matched_field"] == "body"]
    noise_hits = [h for h in hits if h["noise_flag"]]
    xref_hits  = [h for h in hits if h["garland_xref"]]

    by_term = {}
    for h in hits:
        by_term.setdefault(h["matched_term"], []).append(h)

    term_rows = "\n".join(
        f"| {k} | {len(v)} | {sum(1 for h in v if h['matched_field']=='attribution')} | "
        f"{sum(1 for h in v if h['matched_field']=='body')} |"
        for k, v in sorted(by_term.items())
    )

    earliest = min((h["create_timestamp"] for h in hits if h.get("create_timestamp")), default="—")
    latest   = max((h["create_timestamp"] for h in hits if h.get("create_timestamp")), default="—")

    report = f"""# Joey Luft / "I like blue" Pull
## Appended to DL_PERSONA_SPIKE

**Run date:** August 2026
**Corpus:** kcyzvdrtjjshcckosjeb ({EXPECTED_ROWS:,} rows)
**Total hits:** {len(hits)} across both fields

---

## FIELD SPLIT

| Field | Hits |
|---|---|
| Attribution (author handle) | {len(attr_hits)} |
| Body (post text) | {len(body_hits)} |
| Garland cross-ref (any field) | {len(xref_hits)} |
| Literal-color noise (body, flagged) | {len(noise_hits)} ({len(noise_hits)/max(1,len(body_hits))*100:.0f}% of body hits) |

---

## BY TERM

| Term | Total | Attribution | Body |
|---|---|---|---|
{term_rows}

---

## TIMELINE

Earliest hit: {earliest[:10] if earliest != '—' else '—'}
Latest hit:   {latest[:10] if latest != '—' else '—'}

---

## READING QUEUE

Loaded as `i_like_blue` in reading_queue. All {len(hits)} hits, sorted earliest-first.
Noise-flagged hits included — Joshua filters while reading.
Detailed per-hit metadata in spike_blue_pull.json.

---

## NEXT STEP

Joshua reads. Key questions:
1. What is the EARLIEST "i like blue" hit? In what register (said or worn as handle)?
2. Does it reference Joey Luft explicitly, or is the Garland connection already implicit?
3. When/if it detaches from Joey — is there a drift point?
4. Ratio of attribution vs. body: does it live as a catchphrase (body) or a persona (handle)?
"""
    REPORT_FILE.write_text(report)
    print(f"Report → {REPORT_FILE}", flush=True)


# ── Load into reading queue ───────────────────────────────────────────────────

def load_reading_queue(hits):
    # Sort earliest-first (nulls last)
    sorted_hits = sorted(hits, key=lambda h: h.get("create_timestamp") or "9999")
    record_ids  = [h["record_id"] for h in sorted_hits]

    lens = (
        "Suspected Joey Luft catchphrase. Origin = a cruel bit imputing cognitive impairment "
        "(fetal alcohol syndrome) to Judy Garland's son Joey; likely DRIFTED into a free-floating "
        "deflation line. Reading to find: the ORIGIN (earliest, in what register) and whether/when "
        "it detached from Joey. Watch body-vs-attribution — is it said or worn? "
        f"Field split: {sum(1 for h in hits if h['matched_field']=='attribution')} attribution / "
        f"{sum(1 for h in hits if h['matched_field']=='body')} body. "
        f"Noise-flagged (literal color): {sum(1 for h in hits if h['noise_flag'])}."
    )

    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("""
        INSERT INTO reading_queue (object_id, label, note_in, record_ids, status)
        VALUES (?, ?, ?, ?, 'open')
        ON CONFLICT(object_id) DO UPDATE SET
            label=excluded.label, note_in=excluded.note_in, record_ids=excluded.record_ids
    """, ("i_like_blue", "I like blue / Joey Luft", lens, json.dumps(record_ids)))
    conn.commit()
    conn.close()
    print(f"Loaded i_like_blue: {len(record_ids)} record_ids into reading queue.", flush=True)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Joey Luft / I like blue pull", flush=True)
    print(f"Project: {SUPABASE_URL}", flush=True)
    OUTPUT_DIR.mkdir(exist_ok=True)

    cp = load_checkpoint()
    hits     = cp.get("hits", [])
    seen_rids = set(h["record_id"] for h in hits)

    if cp.get("stream_complete"):
        print("Stream already complete — rebuilding from checkpoint.", flush=True)
    else:
        stream(cp, hits, seen_rids)

    # Save final JSON
    OUT_FILE.write_text(json.dumps(hits, indent=2))
    print(f"Results → {OUT_FILE} ({len(hits)} hits)", flush=True)

    write_report(hits)
    load_reading_queue(hits)

    # Console summary
    print("\n=== SUMMARY ===", flush=True)
    from collections import Counter
    by_term_field = Counter((h["matched_term"], h["matched_field"]) for h in hits)
    for (term, field), n in sorted(by_term_field.items()):
        print(f"  {term:<20} {field:<15} {n:4d}", flush=True)
    print(f"\n  Garland cross-ref: {sum(1 for h in hits if h['garland_xref'])}", flush=True)
    print(f"  Noise-flagged:     {sum(1 for h in hits if h['noise_flag'])}", flush=True)
    print("\nDone. i_like_blue loaded. Joshua reads.", flush=True)


if __name__ == "__main__":
    main()
