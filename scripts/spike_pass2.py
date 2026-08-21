#!/usr/bin/env python3
"""
Spike Pass 2 — Author-template sweep.
Reads Pass 1 output. Finds invariant k-word prefix/suffix shingles (k=2..4)
that appear across >= N distinct full author strings whose variable middle differs.
These are TEMPLATES (frames with a variable slot).

Output: output/spike_pass2_templates.json
"""

import json, os, re, sys
from collections import defaultdict

OUTPUT_DIR    = os.path.join(os.path.dirname(__file__), "output")
PASS1_FILE    = os.path.join(OUTPUT_DIR, "spike_pass1_authors.json")
OUT_FILE      = os.path.join(OUTPUT_DIR, "spike_pass2_templates.json")

MIN_FILLS     = 5     # minimum distinct author strings sharing the scaffold
MAX_SCAFFOLD_WORDS = 4

def tokenize(s):
    return re.findall(r"[A-Za-z0-9']+", s)

def prefix_shingles(tokens, max_k):
    """All prefix shingles of length 1..max_k"""
    return [tuple(tokens[:k]) for k in range(1, min(max_k + 1, len(tokens)))]

def suffix_shingles(tokens, max_k):
    """All suffix shingles of length 1..max_k"""
    return [tuple(tokens[-k:]) for k in range(1, min(max_k + 1, len(tokens)))]

def main():
    print("Pass 2 — author template sweep", file=sys.stderr)

    with open(PASS1_FILE) as f:
        handles = json.load(f)

    print(f"  Loaded {len(handles)} handles from Pass 1", file=sys.stderr)

    # prefix_candidates[shingle_tuple] -> list of full author strings with this prefix
    prefix_candidates = defaultdict(list)
    suffix_candidates = defaultdict(list)

    for h in handles:
        author = h["author"]
        tokens = tokenize(author)
        if len(tokens) < 2:
            continue
        for shingle in prefix_shingles(tokens, MAX_SCAFFOLD_WORDS):
            # Only add if the shingle isn't the entire author string
            if len(shingle) < len(tokens):
                prefix_candidates[shingle].append(h)
        for shingle in suffix_shingles(tokens, MAX_SCAFFOLD_WORDS):
            if len(shingle) < len(tokens):
                suffix_candidates[shingle].append(h)

    # Now find scaffolds with >= MIN_FILLS distinct full author strings
    # and whose variable part (the remainder after removing the scaffold) actually differs
    templates = {}

    def process_candidates(candidates, kind):
        for shingle, handle_list in candidates.items():
            # Deduplicate by author string
            seen = {}
            for h in handle_list:
                if h["author"] not in seen:
                    seen[h["author"]] = h

            unique_fills = list(seen.values())
            if len(unique_fills) < MIN_FILLS:
                continue

            scaffold = " ".join(shingle)
            scaffold_len = len(shingle)

            # Extract the variable "fill" part from each author string
            fills = []
            for h in unique_fills:
                tokens = tokenize(h["author"])
                if kind == "prefix":
                    fill = " ".join(tokens[scaffold_len:])
                else:  # suffix
                    fill = " ".join(tokens[:-scaffold_len]) if scaffold_len < len(tokens) else ""
                fills.append({"fill": fill, "full_author": h["author"],
                               "post_count": h["post_count"],
                               "distinct_threads": h["distinct_threads"],
                               "sample_ids": h["sample_ids"]})

            # All fills must be distinct (variable part must vary)
            fill_texts = [f["fill"] for f in fills if f["fill"]]
            if len(set(fill_texts)) < MIN_FILLS:
                continue

            key = f"{kind}:{scaffold}"
            if key not in templates or len(fills) > len(templates[key]["fills"]):
                templates[key] = {
                    "scaffold": scaffold,
                    "kind": kind,
                    "n_fills": len(unique_fills),
                    "fills": fills,
                    "total_post_count": sum(h["post_count"] for h in unique_fills),
                    "total_distinct_threads": sum(h["distinct_threads"] for h in unique_fills),
                    "first_seen": min((h["first_seen"] for h in unique_fills if h.get("first_seen")),
                                      default=None),
                    "last_seen": max((h["last_seen"] for h in unique_fills if h.get("last_seen")),
                                     default=None),
                }

    process_candidates(prefix_candidates, "prefix")
    process_candidates(suffix_candidates, "suffix")

    out = sorted(templates.values(), key=lambda x: -x["n_fills"])

    with open(OUT_FILE, "w") as f:
        json.dump(out, f, indent=2)

    print(f"Templates found: {len(out)}", file=sys.stderr)
    print(f"Saved → {OUT_FILE}", file=sys.stderr)
    for t in out[:20]:
        print(f"  [{t['kind']}] '{t['scaffold']}' — {t['n_fills']} fills, "
              f"{t['total_distinct_threads']} threads", file=sys.stderr)

if __name__ == "__main__":
    main()
