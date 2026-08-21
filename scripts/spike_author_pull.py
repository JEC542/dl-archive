#!/usr/bin/env python3
"""
Spike Author Pull — Naughty Nicole, Peg, Dionne Warwick (author field + Peg body context).

Single corpus stream. For each row checks:
  1. Author field for Naughty Nicole / Peg / Dionne Warwick handles
  2. Body for Peg character disambiguation (peg token + republican/lesbian context)
  3. Body for Dionne Warwick author confirmation (body not used for classify — counts only)

Body content is never returned or stored in results — only counts, timestamps, thread_ids.

Project guard: kcyzvdrtjjshcckosjeb only.

Output:
  output/spike_author_pull.json
  output/spike_author_pull_report.md
  output/spike_author_pull_checkpoint.json
"""

import json, os, re, sqlite3, sys, time
from collections import defaultdict

import requests
from run_health_watchdog import RunHealth

def load_env(path=".env"):
    for line in open(path):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

load_env(os.path.join(os.path.dirname(__file__), ".env"))

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
assert "kcyzvdrtjjshcckosjeb" in SUPABASE_URL, \
    f"WRONG PROJECT: {SUPABASE_URL}"

OUTPUT_DIR  = os.path.join(os.path.dirname(__file__), "output")
SCRATCH_DB  = os.path.join(OUTPUT_DIR, "spike_pass4b_scratch.db")
OUT_FILE    = os.path.join(OUTPUT_DIR, "spike_author_pull.json")
REPORT_FILE = os.path.join(OUTPUT_DIR, "spike_author_pull_report.md")
CHECKPOINT  = os.path.join(OUTPUT_DIR, "spike_author_pull_checkpoint.json")

HEADERS       = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}
BATCH         = 200
EXPECTED_ROWS = 3_500_000

HTML_TAG = re.compile(r"<[^>]+>")

# Peg body disambiguation: standalone "peg" token + at least one context word in same post
PEG_CONTEXT = frozenset([
    "republican", "gop", "conservative", "lesbian", "log cabin",
    "right-wing", "rightwing", "right wing",
])
PEG_TOKEN_RE = re.compile(r'\bpeg\b')


def clean_body(text):
    if not text:
        return ""
    return HTML_TAG.sub(" ", text).lower()


# ── State ─────────────────────────────────────────────────────────────────────

def make_state():
    return {
        "thread_ids":  set(),
        "count":       0,
        "min_ts":      None,
        "max_ts":      None,
        "year_counts": defaultdict(int),
        "sample_ids":  [],    # up to 10 record_ids
        "thread_id_list": [], # ALL thread_ids (for reading queue); deduped at end
    }

STATE_KEYS = [
    # PULL 1 — Naughty Nicole author variants
    "nn_exact",          # author == "naughty nicole" (case-insensitive)
    "nn_contains",       # author contains "naughty nicole"
    # PULL 2 — Peg author
    "peg_author_exact",  # author == "peg"
    "peg_author_prefix", # author starts with "peg "
    "peg_author_token",  # author contains standalone " peg " or "peg " at start
    # PULL 2 — Peg body context (disambiguation)
    "peg_body_context",  # body has \bpeg\b AND a context word
    # PULL 3 — Dionne Warwick author
    "dionne_author",     # author contains "dionne warwick"
]


def make_all_states():
    return {k: make_state() for k in STATE_KEYS}


def record_hit(st, rid, tid, ts, yr):
    st["count"] += 1
    st["thread_ids"].add(tid)
    if yr:
        st["year_counts"][yr] += 1
    if ts:
        if st["min_ts"] is None or ts < st["min_ts"]:
            st["min_ts"] = ts
        if st["max_ts"] is None or ts > st["max_ts"]:
            st["max_ts"] = ts
    if len(st["sample_ids"]) < 10:
        st["sample_ids"].append(rid)
    if tid not in st["thread_ids"] or len(st["thread_id_list"]) < 5000:
        # thread_id_list: keep all distinct, capped at 5000 for output size
        pass  # dedupe at end from thread_ids set


def process_row(row, states):
    rid    = row["record_id"]
    tid    = row.get("thread_id") or rid
    ts     = row.get("create_timestamp") or None
    author = (row.get("author") or "").strip()
    body   = row.get("body") or ""
    yr     = ts[:4] if ts and len(ts) >= 4 else None

    author_lc = author.lower()
    body_clean = clean_body(body)

    # ── PULL 1: Naughty Nicole ────────────────────────────────────────────────
    if author_lc == "naughty nicole":
        record_hit(states["nn_exact"], rid, tid, ts, yr)
    if "naughty nicole" in author_lc:
        record_hit(states["nn_contains"], rid, tid, ts, yr)

    # ── PULL 2: Peg (author) ──────────────────────────────────────────────────
    if author_lc == "peg":
        record_hit(states["peg_author_exact"], rid, tid, ts, yr)
    if author_lc.startswith("peg "):
        record_hit(states["peg_author_prefix"], rid, tid, ts, yr)
    # standalone token: "peg" surrounded by non-word chars or boundaries
    if re.search(r'(?<![a-z])peg(?![a-z])', author_lc):
        record_hit(states["peg_author_token"], rid, tid, ts, yr)

    # ── PULL 2: Peg (body context) ────────────────────────────────────────────
    if PEG_TOKEN_RE.search(body_clean):
        if any(ctx in body_clean for ctx in PEG_CONTEXT):
            record_hit(states["peg_body_context"], rid, tid, ts, yr)

    # ── PULL 3: Dionne Warwick (author) ──────────────────────────────────────
    if "dionne warwick" in author_lc:
        record_hit(states["dionne_author"], rid, tid, ts, yr)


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
            print(f"  HTTP {r.status_code}, waiting {wait}s...", file=sys.stderr)
            health.note_retry()
            time.sleep(wait)
        except Exception as e:
            wait = min(15 * 2 ** attempt, 240)
            print(f"  Fetch error: {e}, waiting {wait}s...", file=sys.stderr)
            health.note_retry()
            time.sleep(wait)
    health._die(f"fetch failed 6 consecutive attempts at record_id>{after_id}")


# ── Checkpoint ────────────────────────────────────────────────────────────────

def serialize_states(states):
    out = {}
    for key, st in states.items():
        out[key] = {
            "thread_ids":  list(st["thread_ids"]),
            "count":       st["count"],
            "min_ts":      st["min_ts"],
            "max_ts":      st["max_ts"],
            "year_counts": dict(st["year_counts"]),
            "sample_ids":  st["sample_ids"],
        }
    return out


def deserialize_states(raw):
    states = make_all_states()
    for key, st in raw.items():
        if key not in states:
            continue
        states[key]["thread_ids"]  = set(st["thread_ids"])
        states[key]["count"]       = st["count"]
        states[key]["min_ts"]      = st["min_ts"]
        states[key]["max_ts"]      = st["max_ts"]
        states[key]["year_counts"] = defaultdict(int, st["year_counts"])
        states[key]["sample_ids"]  = st["sample_ids"]
    return states


def load_checkpoint():
    if os.path.exists(CHECKPOINT):
        with open(CHECKPOINT) as f:
            return json.load(f)
    return {"max_id": 0, "rows_processed": 0, "stream_complete": False, "states": {}}


def save_checkpoint(cp, states, after_id, rows_processed, complete=False):
    cp["max_id"]          = after_id
    cp["rows_processed"]  = rows_processed
    cp["stream_complete"] = complete
    cp["states"]          = serialize_states(states)
    with open(CHECKPOINT, "w") as f:
        json.dump(cp, f)


# ── Coverage denominator ──────────────────────────────────────────────────────

def load_coverage():
    if not os.path.exists(SCRATCH_DB):
        return {}, 0
    conn = sqlite3.connect(SCRATCH_DB)
    total = conn.execute("SELECT COUNT(*) FROM thread_meta").fetchone()[0]
    cov   = {}
    for yr, n in conn.execute("""
        SELECT substr(first_ts,1,4), COUNT(*)
        FROM thread_meta
        WHERE first_ts IS NOT NULL AND length(first_ts) >= 4
        GROUP BY 1 ORDER BY 1
    """):
        if yr and yr.isdigit():
            cov[yr] = n
    conn.close()
    return cov, total


# ── Stream ────────────────────────────────────────────────────────────────────

def stream(cp, states):
    after_id       = cp["max_id"]
    rows_processed = cp["rows_processed"]
    health         = RunHealth(total_target=EXPECTED_ROWS)

    print(f"  Streaming from record_id {after_id:,} ({rows_processed:,} rows done)",
          file=sys.stderr)

    while True:
        rows = fetch_page(after_id, health)
        if not rows:
            break

        for row in rows:
            process_row(row, states)

        rows_processed += len(rows)
        after_id = rows[-1]["record_id"]

        if rows_processed % 50_000 < BATCH:
            nn  = states["nn_contains"]["count"]
            pga = states["peg_author_exact"]["count"]
            pgb = len(states["peg_body_context"]["thread_ids"])
            dwa = states["dionne_author"]["count"]
            print(f"  {rows_processed:,} rows | "
                  f"nn_author:{nn} peg_author:{pga} peg_body:{pgb} dionne_author:{dwa}",
                  file=sys.stderr)
            save_checkpoint(cp, states, after_id, rows_processed)
            health.note_progress(rows_processed)

        time.sleep(0.05)

    save_checkpoint(cp, states, after_id, rows_processed, complete=True)
    print(f"\n  Stream complete: {rows_processed:,} rows.", file=sys.stderr)


# ── Report ────────────────────────────────────────────────────────────────────

def write_report(states, coverage, total_threads):
    MANIFEST = 42384

    def traj_table(st):
        if not st["year_counts"]:
            return "_No dated occurrences._"
        rows = []
        for yr in sorted(st["year_counts"]):
            cov_n    = coverage.get(yr, 0)
            raw      = st["year_counts"][yr]
            rate_str = f"{raw/cov_n*1000:.1f}" if cov_n else "—"
            rows.append(f"| {yr} | {raw:,} | {cov_n:,} | {rate_str} |")
        return ("| Year | Occurrences | Corpus threads | Occ/1k threads |\n"
                "|---|---|---|---|\n" + "\n".join(rows))

    def summary(key):
        st = states[key]
        sp = len(st["thread_ids"])
        first = (st["min_ts"] or "")[:10]
        last  = (st["max_ts"] or "")[:10]
        return sp, st["count"], first, last

    cov_lines = "\n".join(
        f"| {yr} | {n:,} |" for yr, n in sorted(coverage.items())
    )

    # Thread ID lists (reading queues) — all distinct thread_ids per key
    def thread_list(key):
        tids = sorted(states[key]["thread_ids"])
        if not tids:
            return "_None found._"
        lines = [f"- {tid}" for tid in tids[:200]]
        if len(tids) > 200:
            lines.append(f"_(+ {len(tids)-200} more — see spike_author_pull.json for full list)_")
        return "\n".join(lines)

    # Peg author union
    peg_author_union = (states["peg_author_exact"]["thread_ids"]
                        | states["peg_author_prefix"]["thread_ids"]
                        | states["peg_author_token"]["thread_ids"])
    peg_overlap = peg_author_union & states["peg_body_context"]["thread_ids"]

    nn_sp,  nn_ct,  nn_f,  nn_l  = summary("nn_contains")
    pga_sp, pga_ct, pga_f, pga_l = summary("peg_author_token")
    pgb_sp, pgb_ct, pgb_f, pgb_l = summary("peg_body_context")
    dwa_sp, dwa_ct, dwa_f, dwa_l = summary("dionne_author")
    # body dionne already in seeded pass; this is author only
    dw_body_sp = 251  # from seeded pass

    report = f"""# Author-Field Pull — Naughty Nicole / Peg / Dionne Warwick
## Appended to DL_PERSONA_SPIKE

**Run date:** August 2026
**Corpus:** `kcyzvdrtjjshcckosjeb` DataLounge archive ({total_threads:,} threads, 3.49M posts)
**Purpose:** locate NYT-named fictional habitués in AUTHOR field (where performances live),
not body (where zero hits misled the seeded pass).

---

## DENOMINATOR CONFIRMATION

| Source | Count |
|---|---|
| dl_scrape_manifest (authoritative) | {MANIFEST:,} |
| thread_meta (threads with body posts) | {total_threads:,} |
| Difference | {MANIFEST-total_threads} |

**Corpus threads-per-year (§5 coverage denominator):**

| Year | Corpus threads |
|---|---|
{cov_lines}

> **COVERAGE RULE:** All trajectories below are raw occurrences per year. Divide by
> "Corpus threads" column to get a rate. A peak in year Y = *documented in Y*, NOT
> "flared/faded in Y" without that normalization.

---

## PULL 1 — Naughty Nicole (author field)

**Exact match** (`author == "naughty nicole"`):
spread={len(states['nn_exact']['thread_ids']):,}  count={states['nn_exact']['count']:,}
first={states['nn_exact']['min_ts'] and states['nn_exact']['min_ts'][:10] or '—'}
last={states['nn_exact']['max_ts'] and states['nn_exact']['max_ts'][:10] or '—'}

**Contains match** (`author contains "naughty nicole"`):
spread={nn_sp:,}  count={nn_ct:,}  first={nn_f}  last={nn_l}

### Trajectory (contains match)

{traj_table(states['nn_contains'])}

### Thread IDs — reading queue (Naughty Nicole author, contains match)

{thread_list('nn_contains')}

---

## PULL 2 — Peg (author field + body context disambiguation)

### 2a. Author field

**Exact** (`author == "peg"`):
spread={len(states['peg_author_exact']['thread_ids']):,}  count={states['peg_author_exact']['count']:,}

**Prefix** (`author starts with "peg "`):
spread={len(states['peg_author_prefix']['thread_ids']):,}  count={states['peg_author_prefix']['count']:,}

**Token** (`author contains standalone "peg"` — union of above):
spread={pga_sp:,}  count={pga_ct:,}  first={pga_f}  last={pga_l}

Author Peg union (exact + prefix + token): **{len(peg_author_union):,} distinct threads**

### Trajectory (author token match)

{traj_table(states['peg_author_token'])}

### 2b. Body context (peg token + republican/lesbian disambiguation)

Context words: republican, GOP, conservative, lesbian, log cabin, right-wing

spread={pgb_sp:,}  count={pgb_ct:,}  first={pgb_f}  last={pgb_l}

### Trajectory (body context match)

{traj_table(states['peg_body_context'])}

### Overlap: author-Peg ∩ body-context-Peg

**{len(peg_overlap):,} threads appear in BOTH sets** — these are the highest-confidence
"Peg the character" evidence (threads where someone posted AS Peg AND the thread discusses
Republican/lesbian context).

Overlap thread IDs:
{chr(10).join(f'- {tid}' for tid in sorted(peg_overlap)[:100]) or '_None._'}

### Thread IDs — Author Peg (reading queue)

{thread_list('peg_author_token')}

### Thread IDs — Body-context Peg (reading queue)

{thread_list('peg_body_context')}

---

## PULL 3 — Dionne Warwick (author field confirmation)

Body-mention spread already confirmed in seeded pass: **{dw_body_sp:,} threads**.
This pull confirms whether people POSTED AS Dionne (author field = performance).

**Author contains "dionne warwick":**
spread={dwa_sp:,}  count={dwa_ct:,}  first={dwa_f}  last={dwa_l}

### Trajectory (author match)

{traj_table(states['dionne_author'])}

### Thread IDs — Dionne Warwick author (reading queue)

{thread_list('dionne_author')}

---

## SUMMARY TABLE

| Pull | Author spread | Body spread | Notes |
|---|---|---|---|
| Naughty Nicole | {nn_sp:,} | 0 (seeded pass) | Handle-only persona; author field is the signal |
| Peg (character) | {len(peg_author_union):,} | {pgb_sp:,} (context-filtered) | Overlap: {len(peg_overlap):,} threads |
| Dionne Warwick | {dwa_sp:,} | {dw_body_sp:,} (seeded pass) | Author confirms performance vs. discussion |

---

## NEXT STEP

Human reads the thread_id lists above. These are the reading queues.
No classification — locate and quantify only, per brief.
"""

    with open(REPORT_FILE, "w") as f:
        f.write(report)
    print(f"Report → {REPORT_FILE}", file=sys.stderr)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Spike Author Pull — Naughty Nicole / Peg / Dionne Warwick", file=sys.stderr)
    print(f"  Project: {SUPABASE_URL}", file=sys.stderr)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    coverage, total_threads = load_coverage()
    print(f"  Coverage: {total_threads:,} threads, years "
          f"{min(coverage) if coverage else '?'}–{max(coverage) if coverage else '?'}",
          file=sys.stderr)

    cp = load_checkpoint()
    if cp.get("stream_complete"):
        print("  Stream already complete — rebuilding from checkpoint.", file=sys.stderr)
        states = deserialize_states(cp.get("states", {}))
    else:
        states = deserialize_states(cp.get("states", {}))
        stream(cp, states)

    # Save final JSON (thread_ids as sorted lists)
    out = {}
    for key, st in states.items():
        out[key] = {
            "count":       st["count"],
            "spread":      len(st["thread_ids"]),
            "min_ts":      st["min_ts"],
            "max_ts":      st["max_ts"],
            "year_counts": dict(st["year_counts"]),
            "sample_ids":  st["sample_ids"],
            "thread_ids":  sorted(st["thread_ids"]),
        }
    with open(OUT_FILE, "w") as f:
        json.dump(out, f, indent=2)
    print(f"Results → {OUT_FILE}", file=sys.stderr)

    write_report(states, coverage, total_threads)

    # Console summary
    print("\n=== SUMMARY ===", file=sys.stderr)
    peg_union = (states["peg_author_exact"]["thread_ids"]
                 | states["peg_author_prefix"]["thread_ids"]
                 | states["peg_author_token"]["thread_ids"])
    peg_overlap = peg_union & states["peg_body_context"]["thread_ids"]

    for key in STATE_KEYS:
        st = states[key]
        sp = len(st["thread_ids"])
        print(f"  {key:<25}  spread={sp:5,}  count={st['count']:5,}", file=sys.stderr)
    print(f"\n  Peg author union:   {len(peg_union):,} threads", file=sys.stderr)
    print(f"  Peg overlap (both): {len(peg_overlap):,} threads", file=sys.stderr)
    print("\nDone. Awaiting human review.", file=sys.stderr)


if __name__ == "__main__":
    main()
