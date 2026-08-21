#!/usr/bin/env python3
"""
Spike Seeded Pass — Full-corpus body + author sweep over hand-adjudicated seed list.

Streams all 3.45M posts by record_id (PK paging, no non-PK Supabase filters).
Filters client-side. Body content is searched in process memory and never enters
the assistant's context window.

Two sweep types:
  1. BODY seeds: presence of seed string in cleaned post body.
     Returns per-seed: spread (exact distinct threads, uncapped), occurrence count,
     first/last ts, per-year trajectory, 5 sample record_ids.

  2. AUTHOR templates: author field matched against prefix/suffix/substring patterns.
     Returns per-template: distinct fills + spread per fill.
     (Author-field only — body is the wrong field for handle signatures.)

Corpus coverage denominator: pulled from spike_pass4b_scratch.db (thread_meta,
already built). Every per-year trajectory emits beside it the threads-per-year
denominator so no bare rise/fall is reported.

Output:
  output/spike_seeded.json       — machine-readable results
  output/spike_seeded_report.md  — human-readable report (top table per seed)
  output/spike_seeded_checkpoint.json — resume on interrupt

Project guard: kcyzvdrtjjshcckosjeb only.
"""

import json, math, os, re, sqlite3, sys, time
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
    f"WRONG PROJECT: {SUPABASE_URL} — expected kcyzvdrtjjshcckosjeb"

OUTPUT_DIR  = os.path.join(os.path.dirname(__file__), "output")
SCRATCH_DB  = os.path.join(OUTPUT_DIR, "spike_pass4b_scratch.db")
OUT_FILE    = os.path.join(OUTPUT_DIR, "spike_seeded.json")
REPORT_FILE = os.path.join(OUTPUT_DIR, "spike_seeded_report.md")
CHECKPOINT  = os.path.join(OUTPUT_DIR, "spike_seeded_checkpoint.json")

HEADERS        = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}
BATCH          = 200    # rows per fetch — smaller payload survives marginal connections
EXPECTED_ROWS  = 3_450_000

HTML_TAG = re.compile(r"<[^>]+>")

# ── SEED DEFINITIONS ──────────────────────────────────────────────────────────
#
# BODY seeds: each entry has a label (unique key), a list of match strings
# (any match = hit), and a note.
# Matching is case-insensitive substring on cleaned body text.
#
# AUTHOR templates: matched on the raw author field (lowercased).

BODY_SEEDS = [
    # ── Folk-vocab ─────────────────────────────────────────────────────────
    {
        "label":   "eldergay",
        "terms":   ["eldergay"],
        "note":    "folk-vocab; coined DL term for older gay men; expect wide spread, low concentration",
        "class":   "folk-vocab",
    },
    {
        "label":   "mary_exclamation",
        "terms":   ["mary!"],
        "note":    "DL exclamation; lowercase match on 'mary!' — expect very high spread",
        "class":   "folk-vocab",
    },
    {
        "label":   "muriel",
        "terms":   ["muriel"],
        "note":    "Appears in both folk-vocab and persona lists; DL's fictional moderator",
        "class":   "folk-vocab+persona",
    },
    {
        "label":   "peg_term",
        "terms":   ["peg"],
        "note":    "Low-confidence; common word — spread and context will reveal whether it's "
                   "the DL Republican-lesbian character or noise",
        "class":   "folk-vocab?",
    },

    # ── Persona / shared character ─────────────────────────────────────────
    {
        "label":   "helen_lawson",
        "terms":   ["helen lawson"],
        "note":    "Valley of the Dolls character; confirmed shared_character in Pass 3",
        "class":   "persona",
    },
    {
        "label":   "neely",
        "terms":   ["neely", "neely o'hara"],
        "note":    "Neely O'Hara — Valley of the Dolls character",
        "class":   "persona",
    },
    {
        "label":   "judy_garland_constellation",
        "terms":   ["judy garland", "momma"],
        "note":    "Judy Garland / Momma persona cluster",
        "class":   "persona",
    },
    {
        "label":   "liza",
        "terms":   ["liza", "liza minnelli"],
        "note":    "Liza Minnelli — DL obsession and voiced persona",
        "class":   "persona",
    },
    {
        "label":   "dr_lulu_fong",
        "terms":   ["dr lulu fong", "lulu fong"],
        "note":    "Dr Lulu Fong — recurring handle, 10 threads",
        "class":   "persona",
    },
    {
        "label":   "simon_halls",
        "terms":   ["simon halls squirrel", "simon halls"],
        "note":    "Simon Halls Squirrel — recurring handle",
        "class":   "persona",
    },
    {
        "label":   "naughty_nicole",
        "terms":   ["naughty nicole"],
        "note":    "Naughty Nicole — recurring handle",
        "class":   "persona",
    },
    {
        "label":   "voice_of_the_night",
        "terms":   ["the voice of the night", "voice of the night"],
        "note":    "The Voice of the Night — recurring handle",
        "class":   "persona",
    },
    {
        "label":   "ann_margret",
        "terms":   ["ann-margret", "ann margret"],
        "note":    "Recurring DL obsession; confirmed 8 threads in 50k sample",
        "class":   "persona",
    },

    # ── Saga / snowclone ────────────────────────────────────────────────────
    {
        "label":   "poo_shoes",
        "terms":   ["poo shoes"],
        "note":    "Poo Shoes — confirmed shared_character; tight 2016 cluster in 50k sample",
        "class":   "saga",
    },
    {
        "label":   "ruth_madoff_frame",
        "terms":   ["ruth madoff", "living on", "$1.9"],
        "note":    "Ruth Madoff snowclone frame; 'living on $X in Y' — match frame tokens; "
                   "also tested separately for frame extension (see ruth_madoff_frame_ext)",
        "class":   "saga",
    },
    {
        "label":   "ruth_madoff_frame_ext",
        "terms":   [],   # regex only — handled specially below
        "regex":   r"living on \$[\d,\.]+\s+(million\s+)?in\s+[a-z]",
        "note":    "Snowclone frame extension: 'living on $X in [place]' applied to OTHER targets",
        "class":   "saga",
    },
    {
        "label":   "valley_of_the_dolls",
        "terms":   ["valley of the dolls"],
        "note":    "Source text for the Dolls constellation",
        "class":   "saga",
    },
    {
        "label":   "freeper",
        "terms":   ["freeper"],
        "note":    "Confirmed catchphrase; community label",
        "class":   "folk-vocab",
    },
    {
        "label":   "dionne_warwick",
        "terms":   ["dionne warwick"],
        "note":    "Recurring DL voiced-persona obsession",
        "class":   "persona",
    },
    {
        "label":   "posting_as",
        "terms":   ["posting as"],
        "note":    "Meta-acknowledgment of persona performance",
        "class":   "folk-vocab",
    },
]

# Compile regex seeds
for s in BODY_SEEDS:
    if "regex" in s:
        s["_regex"] = re.compile(s["regex"])

# AUTHOR template seeds — matched against lowercased author string
AUTHOR_TEMPLATES = [
    {
        "label":    "troll_suffix",
        "pattern":  "troll",
        "match":    "suffix",   # author.lower().endswith("troll")
        "note":     "Handles ending in 'troll' — e.g. '2015 Poll Troll', 'Drama Troll'",
    },
    {
        "label":    "mrs_prefix",
        "pattern":  "mrs ",
        "match":    "prefix",
        "note":     "Handles beginning 'Mrs ' — honorific pose",
    },
    {
        "label":    "dr_prefix",
        "pattern":  "dr ",
        "match":    "prefix",
        "note":     "Handles beginning 'Dr ' — honorific, Dr Lulu Fong dominant",
    },
    {
        "label":    "miss_prefix",
        "pattern":  "miss ",
        "match":    "prefix",
        "note":     "Handles beginning 'Miss '",
    },
    {
        "label":    "brought_to_you_by",
        "pattern":  "brought to you by",
        "match":    "substring",
        "note":     "Handles containing 'brought to you by' — DL sponsor parody",
    },
]


# ── State: per-seed accumulators ──────────────────────────────────────────────

def make_seed_state():
    return {
        "thread_ids": set(),
        "count":      0,
        "min_ts":     None,
        "max_ts":     None,
        "year_counts": defaultdict(int),   # year -> post count
        "sample_ids": [],
    }

def make_template_state():
    # fill_lower -> {thread_ids: set, count: int, sample_ids: []}
    return defaultdict(lambda: {
        "thread_ids": set(),
        "count":      0,
        "sample_ids": [],
    })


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

def load_checkpoint():
    if os.path.exists(CHECKPOINT):
        with open(CHECKPOINT) as f:
            return json.load(f)
    return {"max_id": 0, "rows_processed": 0, "stream_complete": False}


def save_checkpoint(cp, seed_states, template_states):
    # Serialize sets to lists for JSON
    cp_seeds = {}
    for label, st in seed_states.items():
        cp_seeds[label] = {
            "thread_ids":  list(st["thread_ids"]),
            "count":       st["count"],
            "min_ts":      st["min_ts"],
            "max_ts":      st["max_ts"],
            "year_counts": dict(st["year_counts"]),
            "sample_ids":  st["sample_ids"],
        }
    cp_templates = {}
    for tmpl_label, fills in template_states.items():
        cp_templates[tmpl_label] = {}
        for fill, fst in fills.items():
            cp_templates[tmpl_label][fill] = {
                "thread_ids":  list(fst["thread_ids"]),
                "count":       fst["count"],
                "sample_ids":  fst["sample_ids"],
            }
    cp["seeds"]     = cp_seeds
    cp["templates"] = cp_templates
    with open(CHECKPOINT, "w") as f:
        json.dump(cp, f)


def restore_from_checkpoint(cp):
    seed_states     = {s["label"]: make_seed_state() for s in BODY_SEEDS}
    template_states = {t["label"]: make_template_state() for t in AUTHOR_TEMPLATES}

    for label, st in cp.get("seeds", {}).items():
        if label in seed_states:
            seed_states[label]["thread_ids"]  = set(st["thread_ids"])
            seed_states[label]["count"]       = st["count"]
            seed_states[label]["min_ts"]      = st["min_ts"]
            seed_states[label]["max_ts"]      = st["max_ts"]
            seed_states[label]["year_counts"] = defaultdict(int, st["year_counts"])
            seed_states[label]["sample_ids"]  = st["sample_ids"]

    for tmpl_label, fills in cp.get("templates", {}).items():
        if tmpl_label in template_states:
            for fill, fst in fills.items():
                template_states[tmpl_label][fill]["thread_ids"]  = set(fst["thread_ids"])
                template_states[tmpl_label][fill]["count"]       = fst["count"]
                template_states[tmpl_label][fill]["sample_ids"]  = fst["sample_ids"]

    return seed_states, template_states


# ── Text cleaning ─────────────────────────────────────────────────────────────

def clean_body(text):
    if not text:
        return ""
    text = HTML_TAG.sub(" ", text)
    return text.lower()


# ── Per-row matching ──────────────────────────────────────────────────────────

def match_body_seeds(body_clean, seed_states, rid, tid, ts, yr):
    for seed in BODY_SEEDS:
        label = seed["label"]
        hit = False

        # String terms
        for term in seed.get("terms", []):
            if term in body_clean:
                hit = True
                break

        # Regex (e.g. ruth_madoff_frame_ext)
        if not hit and "_regex" in seed:
            if seed["_regex"].search(body_clean):
                hit = True

        if not hit:
            continue

        st = seed_states[label]
        st["count"] += 1
        st["thread_ids"].add(tid)
        if yr:
            st["year_counts"][yr] += 1
        if ts:
            if st["min_ts"] is None or ts < st["min_ts"]:
                st["min_ts"] = ts
            if st["max_ts"] is None or ts > st["max_ts"]:
                st["max_ts"] = ts
        if len(st["sample_ids"]) < 5:
            st["sample_ids"].append(rid)


def match_author_templates(author_raw, template_states, rid, tid):
    if not author_raw or author_raw.lower() == "anonymous":
        return
    author_lc = author_raw.lower().strip()
    for tmpl in AUTHOR_TEMPLATES:
        label = tmpl["label"]
        pat   = tmpl["pattern"]
        match = tmpl["match"]

        fill = None
        if match == "suffix" and author_lc.endswith(pat):
            fill = author_raw[:-(len(pat))].strip()
        elif match == "prefix" and author_lc.startswith(pat):
            fill = author_raw[len(pat):].strip()
        elif match == "substring" and pat in author_lc:
            idx  = author_lc.index(pat)
            fill = author_raw[idx + len(pat):].strip()

        if fill is None or not fill:
            continue

        fst = template_states[label][fill]
        fst["count"] += 1
        fst["thread_ids"].add(tid)
        if len(fst["sample_ids"]) < 5:
            fst["sample_ids"].append(rid)


# ── Coverage denominator from scratch DB ─────────────────────────────────────

def load_coverage():
    if not os.path.exists(SCRATCH_DB):
        print("WARNING: scratch DB not found — trajectory denominators unavailable",
              file=sys.stderr)
        return {}, 0
    conn = sqlite3.connect(SCRATCH_DB)
    total = conn.execute("SELECT COUNT(*) FROM thread_meta").fetchone()[0]
    cov   = {}
    for yr, n in conn.execute("""
        SELECT substr(first_ts, 1, 4) AS yr, COUNT(*) AS n
        FROM thread_meta
        WHERE first_ts IS NOT NULL AND length(first_ts) >= 4
        GROUP BY yr ORDER BY yr
    """):
        if yr and yr.isdigit():
            cov[yr] = n
    conn.close()
    return cov, total


# ── Stream phase ──────────────────────────────────────────────────────────────

def stream(cp, seed_states, template_states):
    after_id       = cp["max_id"]
    rows_processed = cp["rows_processed"]

    health = RunHealth(total_target=EXPECTED_ROWS)

    print(f"  Streaming from record_id {after_id:,} ({rows_processed:,} rows done)",
          file=sys.stderr)

    while True:
        rows = fetch_page(after_id, health)
        if not rows:
            break

        for row in rows:
            rid    = row["record_id"]
            tid    = row.get("thread_id") or rid
            ts     = row.get("create_timestamp") or None
            author = row.get("author") or ""
            body   = row.get("body") or ""
            yr     = (ts[:4] if ts and len(ts) >= 4 else None)

            body_clean = clean_body(body)
            match_body_seeds(body_clean, seed_states, rid, tid, ts, yr)
            match_author_templates(author, template_states, rid, tid)

        rows_processed += len(rows)
        after_id = rows[-1]["record_id"]

        if rows_processed % 50_000 < BATCH:
            e_spread  = len(seed_states["eldergay"]["thread_ids"])
            m_spread  = len(seed_states["muriel"]["thread_ids"])
            hl_spread = len(seed_states["helen_lawson"]["thread_ids"])
            print(f"  {rows_processed:,} rows | "
                  f"eldergay:{e_spread} muriel:{m_spread} helen_lawson:{hl_spread}",
                  file=sys.stderr)
            # Checkpoint BEFORE note_progress (watchdog exit must never lose a batch)
            save_checkpoint(
                {"max_id": after_id, "rows_processed": rows_processed,
                 "stream_complete": False},
                seed_states, template_states,
            )
            health.note_progress(rows_processed)

        time.sleep(0.05)

    cp["max_id"]          = after_id
    cp["rows_processed"]  = rows_processed
    cp["stream_complete"] = True
    save_checkpoint(cp, seed_states, template_states)
    print(f"\n  Stream complete: {rows_processed:,} rows.", file=sys.stderr)


# ── Serialize + report ────────────────────────────────────────────────────────

def build_results(seed_states, template_states):
    results = {"body_seeds": {}, "author_templates": {}}

    for seed in BODY_SEEDS:
        label = seed["label"]
        st    = seed_states[label]
        spread = len(st["thread_ids"])
        results["body_seeds"][label] = {
            "label":        label,
            "class":        seed["class"],
            "note":         seed["note"],
            "terms":        seed.get("terms", []),
            "regex":        seed.get("regex"),
            "spread":       spread,
            "count":        st["count"],
            "first_ts":     st["min_ts"],
            "last_ts":      st["max_ts"],
            "year_counts":  dict(st["year_counts"]),
            "sample_ids":   st["sample_ids"],
        }

    for tmpl in AUTHOR_TEMPLATES:
        label = tmpl["label"]
        fills = template_states[label]
        fills_list = []
        for fill, fst in fills.items():
            spread = len(fst["thread_ids"])
            fills_list.append({
                "fill":       fill,
                "spread":     spread,
                "count":      fst["count"],
                "sample_ids": fst["sample_ids"],
            })
        fills_list.sort(key=lambda x: -x["spread"])
        results["author_templates"][label] = {
            "label":   label,
            "pattern": tmpl["pattern"],
            "match":   tmpl["match"],
            "note":    tmpl["note"],
            "fills":   fills_list,
        }

    return results


def write_report(results, coverage, total_threads):
    MANIFEST = 42384
    cov_lines = "\n".join(
        f"| {yr} | {n:,} |" for yr, n in sorted(coverage.items())
    )

    sections = []

    # ── Body seeds ────────────────────────────────────────────────────────
    sections.append("## BODY SEED RESULTS\n")
    sections.append(
        "| Label | Class | Spread | Count | First seen | Last seen |\n"
        "|---|---|---|---|---|---|\n"
    )
    for seed in BODY_SEEDS:
        label = seed["label"]
        r = results["body_seeds"][label]
        first = (r["first_ts"] or "")[:10]
        last  = (r["last_ts"]  or "")[:10]
        sections.append(
            f"| `{label}` | {r['class']} | **{r['spread']:,}** | {r['count']:,} "
            f"| {first} | {last} |\n"
        )

    sections.append("\n### Per-Seed Detail + Trajectory\n")
    sections.append(
        "> **COVERAGE RULE (§5):** Trajectory counts are raw post occurrences per year. "
        "Read each against 'Corpus threads that year' to get a RATE, not a raw count. "
        "A peak in year Y means 'documented in Y', NOT 'flared/faded in Y' without normalization.\n\n"
    )
    sections.append(
        f"`create_timestamp` fill rate: see thread_meta denominator below. "
        f"Trajectories cover the {sum(coverage.values()):,} threads with dated posts "
        f"(of {total_threads:,} total).\n\n"
    )

    for seed in BODY_SEEDS:
        label = seed["label"]
        r     = results["body_seeds"][label]

        # per-year table with denominator
        yr_rows = []
        if r["year_counts"]:
            for yr in sorted(r["year_counts"].keys()):
                cov_n = coverage.get(yr, 0)
                rate  = (r["year_counts"][yr] / cov_n * 1000) if cov_n else None
                rate_str = f"{rate:.1f}" if rate is not None else "—"
                yr_rows.append(
                    f"| {yr} | {r['year_counts'][yr]:,} | {cov_n:,} | {rate_str} |"
                )

        traj_table = (
            "| Year | Occurrences | Corpus threads | Occ/1k threads |\n"
            "|---|---|---|---|\n"
            + "\n".join(yr_rows)
        ) if yr_rows else "_No dated occurrences._"

        terms_str = ", ".join(f"`{t}`" for t in r["terms"]) or f"regex: `{r.get('regex','')}`"
        sections.append(
            f"#### `{label}` — {r['class']}\n\n"
            f"**Match terms:** {terms_str}  \n"
            f"**Spread:** {r['spread']:,} distinct threads  \n"
            f"**Total occurrences:** {r['count']:,}  \n"
            f"**First seen:** {(r['first_ts'] or '')[:10]}  \n"
            f"**Last seen:** {(r['last_ts'] or '')[:10]}  \n"
            f"**Note:** {r['note']}  \n\n"
            f"{traj_table}\n\n"
        )

    # ── Author templates ──────────────────────────────────────────────────
    sections.append("---\n\n## AUTHOR TEMPLATE RESULTS\n\n")
    sections.append(
        "_Author-field only — body is the wrong field for handle signatures._\n\n"
    )

    for tmpl in AUTHOR_TEMPLATES:
        label = tmpl["label"]
        r     = results["author_templates"][label]
        fills = r["fills"]
        n_fills = len(fills)

        fills_table_rows = "\n".join(
            f"| `{f['fill'][:60]}` | {f['spread']:,} | {f['count']:,} |"
            for f in fills[:40]
        )
        fills_table = (
            f"| Fill | Spread | Count |\n|---|---|---|\n{fills_table_rows}"
            if fills_table_rows else "_No hits._"
        )

        sections.append(
            f"#### `{label}` — pattern: `{r['pattern']}` ({r['match']})\n\n"
            f"**Note:** {r['note']}  \n"
            f"**Distinct fills:** {n_fills:,}  \n\n"
            f"{fills_table}\n\n"
        )

    report = f"""# Spike Seeded Pass — Full Corpus Results
## Appended to DL_PERSONA_SPIKE

**Run date:** August 2026
**Corpus:** `kcyzvdrtjjshcckosjeb` DataLounge archive (3.45M posts, 41,417 threads)
**Method:** Full-corpus stream by record_id PK; client-side string matching.

---

## DENOMINATOR CONFIRMATION

| Source | Count |
|---|---|
| dl_scrape_manifest (authoritative) | {MANIFEST:,} |
| thread_meta in scratch DB | {total_threads:,} |
| Difference (manifest threads w/ no body posts) | {MANIFEST - total_threads} |

IDF denominator (where used): **{total_threads:,}**

**Corpus threads-per-year (§5 coverage denominator for all trajectories):**

| Year | Corpus threads |
|---|---|
{cov_lines}

---

{"".join(sections)}
---

## KNOWN-POSITIVE ANSWER KEY

These seeds are hand-adjudicated real objects. Flag any with spread < 10 as a data gap.
`peg` is the one genuine uncertain — report its spread and let a human judge.
"""

    with open(REPORT_FILE, "w") as f:
        f.write(report)
    print(f"Report → {REPORT_FILE}", file=sys.stderr)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Spike Seeded Pass — full corpus body + author sweep", file=sys.stderr)
    print(f"  Project: {SUPABASE_URL}", file=sys.stderr)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Load coverage denominator first
    coverage, total_threads = load_coverage()
    print(f"  Coverage: {total_threads:,} threads, "
          f"{len(coverage)} years ({min(coverage.keys()) if coverage else '?'}"
          f"–{max(coverage.keys()) if coverage else '?'})", file=sys.stderr)

    # Load or init checkpoint + state
    cp = load_checkpoint()
    if cp.get("stream_complete"):
        print("  Stream already complete — rebuilding results from checkpoint.", file=sys.stderr)
        seed_states, template_states = restore_from_checkpoint(cp)
    else:
        seed_states, template_states = restore_from_checkpoint(cp)
        stream(cp, seed_states, template_states)

    # Build + write results
    results = build_results(seed_states, template_states)
    with open(OUT_FILE, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Results → {OUT_FILE}", file=sys.stderr)

    write_report(results, coverage, total_threads)

    # Quick console summary
    print("\n=== BODY SEEDS — FINAL SPREAD ===", file=sys.stderr)
    for seed in BODY_SEEDS:
        label = seed["label"]
        r     = results["body_seeds"][label]
        print(f"  {label:<30}  spread={r['spread']:6,}  count={r['count']:6,}  "
              f"first={(r['first_ts'] or '')[:10]}", file=sys.stderr)

    print("\n=== AUTHOR TEMPLATES — DISTINCT FILLS ===", file=sys.stderr)
    for tmpl in AUTHOR_TEMPLATES:
        label = tmpl["label"]
        r     = results["author_templates"][label]
        print(f"  {label:<30}  fills={len(r['fills']):4,}  "
              f"top3: {', '.join(repr(f['fill']) for f in r['fills'][:3])}",
              file=sys.stderr)

    print("\nDone. Awaiting human review.", file=sys.stderr)


if __name__ == "__main__":
    main()
