#!/usr/bin/env python3
"""
Spike Classification — Claude judgment over bounded candidate set.
Reads Passes 1–4 outputs. Builds a unified candidate list (capped ~200).
For each candidate, fetches 5 sample post bodies, then calls Claude to classify.

Classification:
  object_type : persona | catchphrase | saga | none
  if persona  : kind = shared_character | recurring_handle
  epithet     : if the phrase is a nickname bound to a real person, name the referent
  invocation  : performance | invocation | discussion (per occurrence split)
  neutral_label: a neutral descriptive label (no editorializing)

Uses Anthropic claude-sonnet-4-6.
Requires ANTHROPIC_API_KEY in .env.

Output: output/spike_classify.json
"""

import json, os, re, sys, time
import requests

def load_env(path=".env"):
    for line in open(path):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

load_env(os.path.join(os.path.dirname(__file__), ".env"))

SUPABASE_URL  = os.environ["SUPABASE_URL"]
SUPABASE_KEY  = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
ANTHROPIC_KEY = os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("OPENAI_API_KEY")
assert "kcyzvdrtjjshcckosjeb" in SUPABASE_URL, "Wrong project"

USE_ANTHROPIC = "ANTHROPIC_API_KEY" in os.environ and os.environ["ANTHROPIC_API_KEY"]
if not USE_ANTHROPIC:
    print("WARNING: No ANTHROPIC_API_KEY — falling back to OpenAI gpt-4o", file=sys.stderr)

OUTPUT_DIR  = os.path.join(os.path.dirname(__file__), "output")
PASS1_FILE  = os.path.join(OUTPUT_DIR, "spike_pass1_authors.json")
PASS2_FILE  = os.path.join(OUTPUT_DIR, "spike_pass2_templates.json")
PASS3_FILE  = os.path.join(OUTPUT_DIR, "spike_pass3_body.json")
PASS4_FILE  = os.path.join(OUTPUT_DIR, "spike_pass4_phrases.json")
OUT_FILE    = os.path.join(OUTPUT_DIR, "spike_classify.json")
CHECKPOINT  = os.path.join(OUTPUT_DIR, "spike_classify_checkpoint.json")

FETCH_HEADERS = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}

CLASSIFY_PROMPT = """You are analyzing candidates from DataLounge, a gay men's internet forum (1995–2026).
DataLounge had a rich culture of shared characters, catchphrases, and running narratives.

CANDIDATE: "{candidate}"
SOURCE: {source}
STATS: {stats}

SAMPLE OCCURRENCES (from actual posts):
{samples}

Classify this candidate. Definitions:

persona / shared_character — A recurring CHARACTER that posters VOICED across many threads.
  Posters write AS the character or invoke the character's established persona.
  Examples: Helen Lawson (Valley of the Dolls character), Peg (fictional Republican lesbian),
  Dionne Warwick (collective DL fiction in her voice).
  DIFFERENT FROM: merely discussing a celebrity, or a fan obsession with a real person.

persona / recurring_handle — A non-Anonymous author signature that one (or more) posters
  used consistently. The costume, not the identity — never claim single authorship.

catchphrase — A fixed or semi-fixed phrase that DL circulated as shared cultural currency.
  Deployed rather than performed. Examples: "Smell the Stink", "posting as".

saga — A running narrative arc that DL collectively authored across many threads.
  Characters, plot developments, recurring events.

none — Common English, false positive, or a real person's name used straightforwardly
  (discussion, not performance).

epithet — If this phrase is a NICKNAME for a real documented person (e.g. celebrity),
  name the referent. If not an epithet, set to null.

INVOCATION SPLIT — For a sample of the occurrences above, estimate:
  performance: poster is actively voicing/performing the character
  invocation: poster references the character/phrase without performing it
  discussion: poster discusses the phenomenon meta-ly

NEUTRALITY RULE: neutral_label must use DL's own language or neutral description.
  Never write labels that carry the classifier's political framing.
  BAD: "Trump derangement syndrome" — GOOD: "anti-Trump thread tradition"

Respond with a JSON object ONLY:
{{
  "object_type": "persona" | "catchphrase" | "saga" | "none",
  "kind": "shared_character" | "recurring_handle" | null,
  "epithet_referent": "real person name if epithet, else null",
  "invocation_split": {{"performance": 0.0, "invocation": 0.0, "discussion": 0.0}},
  "neutral_label": "short neutral label for this cultural object",
  "description": "one neutral sentence describing what this is in DL's culture",
  "confidence": "high" | "medium" | "low",
  "notes": "anything surprising or ambiguous; null if nothing notable"
}}"""

# ── Fetch sample post bodies ──────────────────────────────────────────────────

def fetch_samples(record_ids, n=5):
    """Fetch body text for a list of record_ids."""
    ids = record_ids[:n]
    if not ids:
        return []
    id_list = ",".join(str(i) for i in ids)
    r = requests.get(f"{SUPABASE_URL}/rest/v1/dl_raw_posts", headers=FETCH_HEADERS,
        params={"select": "record_id,body,subject,create_timestamp",
                "record_id": f"in.({id_list})", "limit": n}, timeout=20)
    if r.status_code != 200:
        return []
    return r.json()

def format_samples(rows):
    """Format sample rows for the prompt."""
    HTML_TAG = re.compile(r"<[^>]+>")
    out = []
    for row in rows:
        body = HTML_TAG.sub(" ", row.get("body") or "").strip()[:400]
        subj = row.get("subject") or ""
        ts   = (row.get("create_timestamp") or "")[:10]
        line = f"[{ts}] {('[' + subj[:40] + '] ') if subj else ''}{body}"
        out.append(f"---\n{line}")
    return "\n".join(out) if out else "(no samples found)"

# ── LLM call ──────────────────────────────────────────────────────────────────

def call_claude(prompt):
    headers = {
        "x-api-key":    os.environ["ANTHROPIC_API_KEY"],
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    for attempt in range(4):
        try:
            r = requests.post("https://api.anthropic.com/v1/messages", headers=headers,
                json={"model": "claude-sonnet-4-6",
                      "max_tokens": 600,
                      "messages": [{"role": "user", "content": prompt}]},
                timeout=30)
            if r.status_code == 429:
                time.sleep(20 * (attempt + 1))
                continue
            r.raise_for_status()
            text = r.json()["content"][0]["text"].strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            return json.loads(text)
        except Exception as e:
            print(f"  Claude error attempt {attempt+1}: {e}", file=sys.stderr)
            time.sleep(10 * (attempt + 1))
    return None

def call_openai_fallback(prompt):
    headers = {"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}",
               "Content-Type": "application/json"}
    for attempt in range(4):
        try:
            r = requests.post("https://api.openai.com/v1/chat/completions",
                headers=headers,
                json={"model": "gpt-4o",
                      "max_tokens": 600,
                      "temperature": 0.2,
                      "messages": [{"role": "user", "content": prompt}]},
                timeout=30)
            if r.status_code == 429:
                time.sleep(20 * (attempt + 1))
                continue
            r.raise_for_status()
            text = r.json()["choices"][0]["message"]["content"].strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            return json.loads(text)
        except Exception as e:
            print(f"  OpenAI error attempt {attempt+1}: {e}", file=sys.stderr)
            time.sleep(10 * (attempt + 1))
    return None

def call_llm(prompt):
    if USE_ANTHROPIC:
        return call_claude(prompt)
    return call_openai_fallback(prompt)

# ── Build candidate list ──────────────────────────────────────────────────────

def load_candidates():
    candidates = []

    # Pass 1: recurring handles (distinct_threads >= 3)
    if os.path.exists(PASS1_FILE):
        with open(PASS1_FILE) as f:
            handles = json.load(f)
        for h in handles:
            if h["distinct_threads"] >= 3:
                candidates.append({
                    "candidate":      h["author"],
                    "source":         "pass1_handle",
                    "stats":          f"post_count={h['post_count']}, "
                                      f"distinct_threads={h['distinct_threads']}, "
                                      f"first={h.get('first_seen','?')[:10] if h.get('first_seen') else '?'}, "
                                      f"last={h.get('last_seen','?')[:10] if h.get('last_seen') else '?'}",
                    "sample_ids":     h["sample_ids"],
                    "distinct_threads": h["distinct_threads"],
                })

    # Pass 2: author templates (top 30 by fills)
    if os.path.exists(PASS2_FILE):
        with open(PASS2_FILE) as f:
            templates = json.load(f)
        for t in templates[:30]:
            fills_preview = ", ".join(f["fill"] for f in t["fills"][:5])
            candidates.append({
                "candidate":  t["scaffold"],
                "source":     f"pass2_template ({t['kind']})",
                "stats":      f"n_fills={t['n_fills']}, "
                              f"total_threads={t['total_distinct_threads']}, "
                              f"example fills: {fills_preview}",
                "sample_ids": [rid for fill in t["fills"][:5]
                               for rid in fill.get("sample_ids", [])[:2]],
                "distinct_threads": t["total_distinct_threads"],
            })

    # Pass 3: seeded body hits (distinct_threads >= 5)
    if os.path.exists(PASS3_FILE):
        with open(PASS3_FILE) as f:
            body_hits = json.load(f)
        for b in body_hits:
            if b["distinct_threads"] >= 5:
                candidates.append({
                    "candidate":  b["phrase"],
                    "source":     f"pass3_body ({b.get('source','nyt')})",
                    "stats":      f"posts={b['total_posts']}, "
                                  f"threads={b['distinct_threads']}, "
                                  f"first={b.get('first_seen','?')[:10] if b.get('first_seen') else '?'}",
                    "sample_ids": b["sample_ids"],
                    "distinct_threads": b["distinct_threads"],
                })

    # Pass 4: emergent phrases (top 100 by crystallization score)
    if os.path.exists(PASS4_FILE):
        with open(PASS4_FILE) as f:
            phrases = json.load(f)
        for p in phrases[:100]:
            candidates.append({
                "candidate":  p["shingle"],
                "source":     "pass4_emergent",
                "stats":      f"threads={p['distinct_threads']}, "
                              f"total={p['total_occurrences']}, "
                              f"cryst_score={p['crystallization_score']}, "
                              f"explained={p['explained_ratio']:.0%}",
                "sample_ids": p["sample_ids"],
                "distinct_threads": p["distinct_threads"],
            })

    # Deduplicate by candidate string (lowercase)
    seen = set()
    deduped = []
    for c in candidates:
        key = c["candidate"].lower()
        if key not in seen:
            seen.add(key)
            deduped.append(c)

    # Sort: handles and seeded first (most legible), then emergent
    deduped.sort(key=lambda x: (
        0 if "pass1" in x["source"] or "pass3" in x["source"] else
        1 if "pass2" in x["source"] else 2,
        -x["distinct_threads"]
    ))

    print(f"  Total candidates (after dedup): {len(deduped)}", file=sys.stderr)
    return deduped[:200]  # hard cap at 200

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Spike Classification — Claude over bounded candidates", file=sys.stderr)
    print(f"  Model: {'claude-sonnet-4-6' if USE_ANTHROPIC else 'gpt-4o (fallback)'}", file=sys.stderr)

    cp = {}
    if os.path.exists(CHECKPOINT):
        with open(CHECKPOINT) as f:
            cp = json.load(f)

    done_candidates = set(cp.get("done", []))
    results = cp.get("results", [])

    candidates = load_candidates()

    for i, cand in enumerate(candidates):
        key = cand["candidate"]
        if key in done_candidates:
            continue

        print(f"  [{i+1}/{len(candidates)}] '{key}' [{cand['source']}]", file=sys.stderr)

        # Fetch sample posts
        rows = fetch_samples(cand["sample_ids"], n=5)
        sample_text = format_samples(rows)

        prompt = CLASSIFY_PROMPT.format(
            candidate=key,
            source=cand["source"],
            stats=cand["stats"],
            samples=sample_text,
        )

        result = call_llm(prompt)
        if result:
            result["candidate"]       = key
            result["source"]          = cand["source"]
            result["distinct_threads"]= cand["distinct_threads"]
            result["sample_ids"]      = cand["sample_ids"]
            results.append(result)
            print(f"    → {result.get('object_type')} / {result.get('kind')} "
                  f"[{result.get('confidence')}] — {result.get('neutral_label')}", file=sys.stderr)
        else:
            print(f"    → FAILED", file=sys.stderr)

        done_candidates.add(key)
        cp = {"done": list(done_candidates), "results": results}
        with open(CHECKPOINT, "w") as f:
            json.dump(cp, f)

        time.sleep(1.0)

    with open(OUT_FILE, "w") as f:
        json.dump(results, f, indent=2)

    # Summary
    from collections import Counter
    type_counts = Counter(r.get("object_type") for r in results)
    kind_counts = Counter(r.get("kind") for r in results if r.get("kind"))
    print(f"\nClassification complete: {len(results)} candidates", file=sys.stderr)
    print(f"  Object types: {dict(type_counts)}", file=sys.stderr)
    print(f"  Persona kinds: {dict(kind_counts)}", file=sys.stderr)
    print(f"Saved → {OUT_FILE}", file=sys.stderr)

if __name__ == "__main__":
    main()
