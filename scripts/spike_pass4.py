#!/usr/bin/env python3
"""
Spike Pass 4 — Phrase-emergence discovery (unseeded, bottom-up).
Streams all 3.45M post bodies. Extracts 2–4 word shingles. Tracks distinct-thread
recurrence. Applies a crystallization heuristic. Outputs top ~300 candidates.

Memory strategy: two-dict approach.
  single_thread[shingle] = thread_id   (seen in exactly one thread so far)
  multi_thread[shingle]  = set(thread_ids, capped at 25)  (seen in 2+ threads)
This naturally deduplicates per-thread without storing all occurrences.

Checkpoint: output/spike_pass4_checkpoint.json (max processed record_id).
Output: output/spike_pass4_phrases.json

Runtime estimate: ~3–5 hours for full 3.45M corpus. Run detached.
"""

import json, os, re, sys, time
from collections import defaultdict

import requests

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

OUTPUT_DIR    = os.path.join(os.path.dirname(__file__), "output")
OUT_FILE      = os.path.join(OUTPUT_DIR, "spike_pass4_phrases.json")
CHECKPOINT    = os.path.join(OUTPUT_DIR, "spike_pass4_checkpoint.json")

HEADERS  = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}
BATCH    = 500       # rows per fetch (body text is large-ish)
K        = 8         # minimum distinct threads to be a candidate
MAX_CAPS = 25        # max thread_ids we track per shingle (we only need >= K)
TOP_N    = 300       # candidates in output

# ── Shingle extraction ────────────────────────────────────────────────────────

STOP = frozenset("""
a an the is are was were be been being am do does did have has had will would could
should may might shall to of in on at by for with as and or but not it its i you he
she we they them their this that there these those what which who how when where why
so if than then up out no just my your his her our im dont cant wont ive id youre
theyre hes shes ive also very too from about into over re all one two three can get
got go going make makes made take say says said know knew now like just oh well here
""".split())

# Strip HTML tags and normalize
HTML_TAG  = re.compile(r"<[^>]+>")
CLEAN_RE  = re.compile(r"[^a-z0-9'\s-]")
MULTI_SPC = re.compile(r"\s+")

EXPLANATORY = frozenset(["called", "means", "known", "aka", "spelled", "written",
                          "nicknamed", "saying", "phrase", "term", "quote", "quoting"])

def clean(text):
    if not text:
        return ""
    text = HTML_TAG.sub(" ", text)
    text = text.lower()
    text = CLEAN_RE.sub(" ", text)
    text = MULTI_SPC.sub(" ", text).strip()
    return text

def tokens(text):
    return [w for w in text.split() if len(w) >= 2]

def shingles(tok_list):
    """Yield 2–4 word shingles, skipping all-stop-word shingles."""
    n = len(tok_list)
    for size in range(2, 5):
        for i in range(n - size + 1):
            gram = tok_list[i:i + size]
            # At least one non-stop token >= 3 chars
            has_content = any(t not in STOP and len(t) >= 3 for t in gram)
            if not has_content:
                continue
            yield " ".join(gram)

def has_explanatory_context(body, shingle):
    """
    Check if the shingle is near an explanatory token in this body.
    Cheap heuristic: any explanatory word within 50 chars of the shingle.
    """
    idx = body.find(shingle)
    if idx < 0:
        return False
    window = body[max(0, idx - 50): idx + len(shingle) + 50]
    return any(w in window for w in EXPLANATORY)

# ── Fetch + checkpoint ────────────────────────────────────────────────────────

def load_checkpoint():
    if os.path.exists(CHECKPOINT):
        with open(CHECKPOINT) as f:
            return json.load(f)
    return {"max_id": 0, "rows_processed": 0}

def save_checkpoint(cp):
    with open(CHECKPOINT, "w") as f:
        json.dump(cp, f)

def fetch_page(after_id):
    for attempt in range(4):
        try:
            r = requests.get(f"{SUPABASE_URL}/rest/v1/dl_raw_posts", headers=HEADERS,
                params={"select": "record_id,thread_id,body,create_timestamp",
                        "record_id": f"gt.{after_id}",
                        "body":      "not.is.null",
                        "order":     "record_id.asc",
                        "limit":     BATCH}, timeout=60)
            if r.status_code == 200:
                return r.json()
            time.sleep(10 * (attempt + 1))
        except Exception as e:
            print(f"  Fetch error: {e}, retrying...", file=sys.stderr)
            time.sleep(10 * (attempt + 1))
    raise RuntimeError("Fetch failed after 4 attempts")

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Pass 4 — phrase emergence discovery", file=sys.stderr)
    cp = load_checkpoint()
    after_id       = cp["max_id"]
    rows_processed = cp["rows_processed"]

    # Two-dict tracking
    single_thread  = {}              # shingle -> thread_id (one unique thread)
    multi_thread   = defaultdict(set)  # shingle -> set of thread_ids

    # First/last occurrence tracking (only for multi_thread candidates)
    first_seen     = {}   # shingle -> min create_timestamp
    last_seen      = {}   # shingle -> max create_timestamp
    first_thread   = {}   # shingle -> thread_id of first occurrence
    sample_ids     = defaultdict(list)   # shingle -> list of record_ids (up to 10)

    # Crystallization: count early-explained vs late-explained occurrences
    explained_count = defaultdict(int)    # shingle -> explained occurrences
    total_count     = defaultdict(int)    # shingle -> total occurrences

    start = time.time()

    print(f"  Resuming from record_id {after_id:,}, {rows_processed:,} rows done",
          file=sys.stderr)

    while True:
        rows = fetch_page(after_id)
        if not rows:
            break

        for row in rows:
            rid  = row["record_id"]
            tid  = row.get("thread_id") or rid
            ts   = row.get("create_timestamp") or ""
            body = clean(row.get("body") or "")
            tok  = tokens(body)

            for shingle in shingles(tok):
                total_count[shingle] += 1

                # Track whether this occurrence is "explained"
                if has_explanatory_context(body, shingle):
                    explained_count[shingle] += 1

                # Update thread tracking
                if shingle in multi_thread:
                    s = multi_thread[shingle]
                    if len(s) < MAX_CAPS:
                        s.add(tid)
                    if ts:
                        if shingle not in first_seen or ts < first_seen[shingle]:
                            first_seen[shingle] = ts
                            first_thread[shingle] = tid
                        if shingle not in last_seen or ts > last_seen[shingle]:
                            last_seen[shingle] = ts
                    if len(sample_ids[shingle]) < 10:
                        sample_ids[shingle].append(rid)

                elif shingle in single_thread:
                    existing_tid = single_thread[shingle]
                    if existing_tid != tid:
                        # Promote to multi_thread
                        multi_thread[shingle] = {existing_tid, tid}
                        del single_thread[shingle]
                        if ts:
                            if shingle not in first_seen or ts < first_seen.get(shingle, ts):
                                first_seen[shingle] = ts
                                first_thread[shingle] = tid
                            if shingle not in last_seen or ts > last_seen.get(shingle, ts):
                                last_seen[shingle] = ts
                        sample_ids[shingle].append(rid)

                else:
                    single_thread[shingle] = tid
                    if ts:
                        first_seen[shingle] = ts
                        first_thread[shingle] = tid
                    sample_ids[shingle].append(rid)

        rows_processed += len(rows)
        after_id = rows[-1]["record_id"]

        if rows_processed % 50_000 < BATCH:
            elapsed = time.time() - start
            rate    = rows_processed / elapsed * 60 if elapsed > 0 else 0
            n_multi = len(multi_thread)
            n_candidates_K = sum(1 for s, tids in multi_thread.items() if len(tids) >= K)
            print(f"  {rows_processed:,} rows | multi-thread shingles: {n_multi:,} | "
                  f">= {K} threads: {n_candidates_K:,} | {rate:.0f} rows/min",
                  file=sys.stderr)
            save_checkpoint({"max_id": after_id, "rows_processed": rows_processed})

        time.sleep(0.1)

    print(f"\nStream complete. {rows_processed:,} rows processed.", file=sys.stderr)
    save_checkpoint({"max_id": after_id, "rows_processed": rows_processed,
                     "complete": True})

    # ── Build candidate list ──────────────────────────────────────────────────
    print("Building candidate list...", file=sys.stderr)
    candidates = []

    for shingle, tids in multi_thread.items():
        n_threads = len(tids)
        if n_threads < K:
            continue

        total    = total_count.get(shingle, n_threads)
        explained = explained_count.get(shingle, 0)
        # Crystallization score: low explained-ratio = more crystallized
        # Scale by thread spread for ranking
        explained_ratio = explained / total if total > 0 else 0.0
        cryst_score     = n_threads * (1.0 - explained_ratio)

        candidates.append({
            "shingle":           shingle,
            "distinct_threads":  n_threads,
            "total_occurrences": total,
            "explained_count":   explained,
            "explained_ratio":   round(explained_ratio, 3),
            "crystallization_score": round(cryst_score, 2),
            "first_seen":        first_seen.get(shingle),
            "last_seen":         last_seen.get(shingle),
            "first_thread_id":   first_thread.get(shingle),
            "sample_ids":        sample_ids.get(shingle, [])[:10],
        })

    # Sort by crystallization score (thread-spread penalized by explained ratio)
    candidates.sort(key=lambda x: -x["crystallization_score"])
    top = candidates[:TOP_N]

    with open(OUT_FILE, "w") as f:
        json.dump(top, f, indent=2)

    print(f"Candidates with >= {K} distinct threads: {len(candidates):,}", file=sys.stderr)
    print(f"Top {TOP_N} by crystallization score saved → {OUT_FILE}", file=sys.stderr)
    print("\nTop 20 candidates:", file=sys.stderr)
    for c in top[:20]:
        print(f"  '{c['shingle']}': {c['distinct_threads']} threads, "
              f"score={c['crystallization_score']}, "
              f"explained={c['explained_ratio']:.0%}", file=sys.stderr)

if __name__ == "__main__":
    main()
