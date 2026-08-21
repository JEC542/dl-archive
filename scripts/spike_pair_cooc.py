#!/usr/bin/env python3
"""
Targeted pair co-occurrence — verificatia <-> sizemeat.

WHY TARGETED: concentration-ranking scores each token on its own, so a pair
that almost always travels together is invisible to it — both tokens just look
like ordinary mid-spread folk vocab. This asks the pair question directly:
when one of them fires, is the other there?

METHOD: no 3.5M-row stream. Supabase statement timeout kills an unwindowed
ilike over the whole table, so each surface form is swept in record_id windows
(auto-split on timeout), which keeps every query inside the timeout.

RETRIEVAL/EXTRACTION ONLY — counts, spans, dates, verbatim snippets.
No decoding, no classification, no interpretation. Joshua reads.

Outputs:
  data/verificatia_sizemeat_cooccurrence.tsv   one row per thread containing either term
  reports/verificatia_sizemeat_cooccurrence.md prose report + verbatim samples
"""

import json
import os
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

import requests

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

ROOT       = Path(REPO_ROOT)
DATA_DIR   = ROOT / "data"
REPORT_DIR = ROOT / "reports"
OUT_TSV    = DATA_DIR / "verificatia_sizemeat_cooccurrence.tsv"
REPORT     = REPORT_DIR / "verificatia_sizemeat_cooccurrence.md"

HEADERS = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}

# Surface forms, grouped into the two TERMS being tested against each other.
# 'size meat' is a real second spelling — it shows up in the folk-vocab contexts
# ("Verificatia of size meat?"), so it must count as sizemeat, not be missed.
FORMS = {
    "verificatia": ["verificatia"],
    "sizemeat":    ["sizemeat", "size meat"],
}

# Word-boundary regexes for measuring inside a fetched body.
TERM_RE = {
    "verificatia": re.compile(r"\bverificatia\w*", re.IGNORECASE),
    "sizemeat":    re.compile(r"\bsize\s?meat\w*", re.IGNORECASE),
}

HTML_TAG   = re.compile(r"<[^>]+>")
WS         = re.compile(r"\s+")
WINDOW     = 1_000_000     # record_id span per query
PAGE       = 1000          # rows per page inside a window


def clean(text):
    return WS.sub(" ", HTML_TAG.sub(" ", text or "")).strip()


def get(params, timeout=120):
    for attempt in range(5):
        try:
            r = requests.get(f"{SUPABASE_URL}/rest/v1/dl_raw_posts",
                             headers=HEADERS, params=params, timeout=timeout)
            if r.status_code == 200:
                return r.json(), None
            if r.status_code == 500 and "57014" in r.text:
                return None, "timeout"          # caller splits the window
            wait = min(5 * 2 ** attempt, 60)
            print(f"    HTTP {r.status_code}, retry in {wait}s", flush=True)
            time.sleep(wait)
        except Exception as e:
            wait = min(5 * 2 ** attempt, 60)
            print(f"    {type(e).__name__}: {e}, retry in {wait}s", flush=True)
            time.sleep(wait)
    raise SystemExit("fetch failed 5x")


def max_record_id():
    rows, _ = get({"select": "record_id", "order": "record_id.desc", "limit": 1})
    return rows[0]["record_id"]


def sweep(form, lo, hi, sink):
    """All posts whose body ILIKEs *form*, record_id in [lo, hi). Splits on timeout."""
    after = lo - 1
    while True:
        rows, err = get({
            "select":    "record_id,thread_id,author,create_timestamp,subject,body",
            "body":      f"ilike.*{form}*",
            "record_id": f"gt.{after}",
            "and":       f"(record_id.lt.{hi})",
            "order":     "record_id.asc",
            "limit":     PAGE,
        })
        if err == "timeout":
            if hi - lo <= 2000:
                raise SystemExit(f"cannot narrow window below {lo}-{hi}")
            mid = (lo + hi) // 2
            print(f"    timeout — splitting {lo:,}-{hi:,}", flush=True)
            sweep(form, lo, mid, sink)
            sweep(form, mid, hi, sink)
            return
        if not rows:
            return
        for row in rows:
            sink[row["record_id"]] = row
        after = rows[-1]["record_id"]
        if len(rows) < PAGE:
            return


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    print("Targeted pair co-occurrence: verificatia <-> sizemeat", flush=True)
    print(f"Project: {SUPABASE_URL}", flush=True)

    top = max_record_id()
    print(f"max record_id: {top:,}\n", flush=True)

    posts = {}                                    # record_id -> row (deduped)
    for term, forms in FORMS.items():
        for form in forms:
            t0 = time.time()
            before = len(posts)
            for lo in range(0, top + 1, WINDOW):
                sweep(form, lo, min(lo + WINDOW, top + 1), posts)
            print(f"  '{form}': +{len(posts)-before} posts "
                  f"({time.time()-t0:.0f}s)", flush=True)

    print(f"\nFetched {len(posts):,} distinct posts containing either term.", flush=True)

    # ── Measure ───────────────────────────────────────────────────────────────
    per_post = {}
    for rid, row in posts.items():
        body = clean(row.get("body"))
        hits = {t: [m.group(0) for m in rx.finditer(body)] for t, rx in TERM_RE.items()}
        if not any(hits.values()):
            continue                              # ilike matched inside markup only
        per_post[rid] = {"row": row, "body": body, "hits": hits}

    v_posts  = {r for r, d in per_post.items() if d["hits"]["verificatia"]}
    s_posts  = {r for r, d in per_post.items() if d["hits"]["sizemeat"]}
    both     = v_posts & s_posts
    v_only   = v_posts - s_posts
    s_only   = s_posts - v_posts

    threads = defaultdict(lambda: {"v": 0, "s": 0, "both": 0, "posts": 0,
                                   "first_ts": None, "last_ts": None,
                                   "subject": "", "rids": []})
    for rid, d in per_post.items():
        tid = d["row"].get("thread_id") or rid
        t = threads[tid]
        t["posts"] += 1
        t["rids"].append(rid)
        if d["hits"]["verificatia"]:
            t["v"] += 1
        if d["hits"]["sizemeat"]:
            t["s"] += 1
        if d["hits"]["verificatia"] and d["hits"]["sizemeat"]:
            t["both"] += 1
        ts = d["row"].get("create_timestamp") or None
        if ts:
            if t["first_ts"] is None or ts < t["first_ts"]:
                t["first_ts"] = ts
            if t["last_ts"] is None or ts > t["last_ts"]:
                t["last_ts"] = ts
        if not t["subject"]:
            t["subject"] = clean(d["row"].get("subject"))[:80]

    v_threads = {t for t, d in threads.items() if d["v"]}
    s_threads = {t for t, d in threads.items() if d["s"]}
    both_threads = v_threads & s_threads

    # Character distance between the two terms inside co-occurring posts
    spans = []
    for rid in sorted(both):
        d = per_post[rid]
        body = d["body"]
        vm = [m.span() for m in TERM_RE["verificatia"].finditer(body)]
        sm = [m.span() for m in TERM_RE["sizemeat"].finditer(body)]
        best = min(
            (abs(a[0] - b[0]), a, b) for a in vm for b in sm
        )
        spans.append((rid, best[0], best[1][0] < best[2][0]))

    # Yearly histogram of co-occurring posts
    years = defaultdict(int)
    for rid in both:
        ts = per_post[rid]["row"].get("create_timestamp")
        if ts and len(ts) >= 4:
            years[ts[:4]] += 1

    # ── TSV: one row per thread ───────────────────────────────────────────────
    with open(OUT_TSV, "w") as f:
        f.write("thread_id\tsubject\tposts_with_either\tverificatia_posts\tsizemeat_posts\t"
                "both_in_same_post\tfirst_ts\tlast_ts\trecord_ids\n")
        for tid in sorted(threads, key=lambda t: (-threads[t]["both"], -threads[t]["posts"])):
            d = threads[tid]
            f.write(f"{tid}\t{d['subject']}\t{d['posts']}\t{d['v']}\t{d['s']}\t"
                    f"{d['both']}\t{(d['first_ts'] or '')[:10] or '—'}\t"
                    f"{(d['last_ts'] or '')[:10] or '—'}\t"
                    f"{','.join(str(r) for r in sorted(d['rids'])[:20])}\n")
    print(f"TSV → {OUT_TSV}", flush=True)

    # ── Verbatim samples ──────────────────────────────────────────────────────
    def sample_rows(rids, n=25):
        out = []
        for rid in sorted(rids, key=lambda r: (per_post[r]["row"].get("create_timestamp") or "9999"))[:n]:
            d = per_post[rid]
            ts = (d["row"].get("create_timestamp") or "")[:10] or "—"
            body = d["body"]
            m = TERM_RE["verificatia"].search(body) or TERM_RE["sizemeat"].search(body)
            start = max(0, m.start() - 90)
            snip = body[start:m.start() + 150].replace("|", "\\|")
            out.append(f"| {ts} | {d['row'].get('thread_id')} | `{snip}` |")
        return "\n".join(out)

    pct = lambda a, b: (100.0 * a / b) if b else 0.0

    report = f"""# verificatia <-> sizemeat — targeted pair co-occurrence

**Run date:** {time.strftime('%Y-%m-%d')}
**Question:** do these two travel together, or are they independent?
**Why targeted:** concentration-ranking scores tokens individually, so a pair that
co-fires is invisible to it — each term just reads as ordinary mid-spread vocab.
**Method:** windowed Supabase `ilike` sweep over all {len(posts):,} posts matching either
surface form, then word-boundary regex measured on the cleaned body. Surface forms
swept: `verificatia`; `sizemeat`, `size meat`.
**Scope:** retrieval and counting only. No decoding, no classification.

---

## POST-LEVEL

| Metric | Posts | % of that term's posts |
|---|---|---|
| Contains `verificatia` | {len(v_posts):,} | — |
| Contains `sizemeat` | {len(s_posts):,} | — |
| **Both in the same post** | **{len(both):,}** | v: {pct(len(both), len(v_posts)):.1f}% · s: {pct(len(both), len(s_posts)):.1f}% |
| `verificatia` with no `sizemeat` | {len(v_only):,} | {pct(len(v_only), len(v_posts)):.1f}% of verificatia |
| `sizemeat` with no `verificatia` | {len(s_only):,} | {pct(len(s_only), len(s_posts)):.1f}% of sizemeat |

**Directional asymmetry:** {pct(len(both), len(v_posts)):.1f}% of `verificatia` posts also carry
`sizemeat`, against {pct(len(both), len(s_posts)):.1f}% the other way.

## THREAD-LEVEL

| Metric | Threads |
|---|---|
| Threads with `verificatia` | {len(v_threads):,} |
| Threads with `sizemeat` | {len(s_threads):,} |
| **Threads with both** | **{len(both_threads):,}** |
| `verificatia` threads that also have `sizemeat` | {len(both_threads):,} / {len(v_threads):,} ({pct(len(both_threads), len(v_threads)):.1f}%) |
| `sizemeat` threads that also have `verificatia` | {len(both_threads):,} / {len(s_threads):,} ({pct(len(both_threads), len(s_threads)):.1f}%) |

## ADJACENCY (within co-occurring posts)

| Metric | Value |
|---|---|
| Co-occurring posts measured | {len(spans):,} |
| Median char distance between the two terms | {sorted(s[1] for s in spans)[len(spans)//2] if spans else '—'} |
| Within 40 chars of each other | {sum(1 for s in spans if s[1] <= 40):,} ({pct(sum(1 for s in spans if s[1] <= 40), len(spans)):.1f}%) |
| `verificatia` appears first | {sum(1 for s in spans if s[2]):,} ({pct(sum(1 for s in spans if s[2]), len(spans)):.1f}%) |

## CO-OCCURRENCE BY YEAR

{' | '.join(f'{y}:{years[y]}' for y in sorted(years)) or '_none dated_'}

---

## VERBATIM — co-occurring posts (earliest {min(25, len(both))})

| Date | Thread | Snippet |
|---|---|---|
{sample_rows(both) or '_none_'}

## VERBATIM — `verificatia` WITHOUT `sizemeat` (earliest {min(25, len(v_only))})

| Date | Thread | Snippet |
|---|---|---|
{sample_rows(v_only) or '_none_'}

---

## NEXT STEP

Joshua reads. Per-thread counts are in `data/verificatia_sizemeat_cooccurrence.tsv`.
No interpretation applied here — the solo-rate and adjacency numbers are the evidence,
the frozen-template call is yours.
"""
    REPORT.write_text(report)
    print(f"Report → {REPORT}", flush=True)

    print(f"\n{'='*60}")
    print(f"posts: verificatia={len(v_posts)} sizemeat={len(s_posts)} both={len(both)}")
    print(f"  verificatia solo: {len(v_only)} ({pct(len(v_only), len(v_posts)):.1f}%)")
    print(f"  sizemeat    solo: {len(s_only)} ({pct(len(s_only), len(s_posts)):.1f}%)")
    print(f"threads: v={len(v_threads)} s={len(s_threads)} both={len(both_threads)}")
    print(f"{'='*60}\nDone.")


if __name__ == "__main__":
    main()
