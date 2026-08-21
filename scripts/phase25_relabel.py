#!/usr/bin/env python3
"""
Phase 2.5 — Method A: Re-label 166 clusters with explicit persona definition.

Key changes from v1:
- bit-persona has explicit definition + concrete examples (Helen Lawson, Peg, Dionne Warwick)
- Fan shipping / stan wars are dl-native, NOT bit-persona
- Neutral label rule: use DL's own language, flag political editorializing
- label_flagged field for any label that carries the labeler's framing

Reads:  output/cluster_summary.json, output/cluster_labels.json
Writes: output/cluster_labels_v2.json, output/relabel_summary.json
"""

import json
import os
import sys
import time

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
assert "kcyzvdrtjjshcckosjeb" in SUPABASE_URL, "Wrong project"

OPENAI_KEY = os.environ["OPENAI_API_KEY"]

OUTPUT_DIR    = os.path.join(os.path.dirname(__file__), "output")
SUMMARY_FILE  = os.path.join(OUTPUT_DIR, "cluster_summary.json")
LABELS_V1     = os.path.join(OUTPUT_DIR, "cluster_labels.json")
LABELS_V2     = os.path.join(OUTPUT_DIR, "cluster_labels_v2.json")
RELABEL_SUMM  = os.path.join(OUTPUT_DIR, "relabel_summary.json")

FETCH_HEADERS = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}
OAI_HEADERS   = {"Authorization": f"Bearer {OPENAI_KEY}", "Content-Type": "application/json"}

LABEL_PROMPT = """You are analyzing posts from DataLounge (DL), a gay men's internet forum that ran 1995–2026.
DataLounge had its own culture: camp registers, celebrity obsessions, recurring running bits, and collaborative
fiction — including maintained PERSONAS that posters voiced across many threads.

Below are {n} posts sampled from a single semantic cluster. Your job: characterize what this cluster IS.

═══ DEFINITIONS — read carefully ═══

"subject"
  A real-world topic DL discussed: celebrities, politics, sex, health, TV, film, sports, etc.
  The subject exists outside DL. DL is just talking about it.

"dl-native"
  A recurring DL theme, tradition, or genre that is SPECIFIC to the DataLounge community.
  Examples: Oscar shade threads, potluck drama, celeb body-odor obsession, thread resurrections,
  stan wars over who is hotter, speculation about celebrity sexuality, inside jokes about the forum itself.
  NOTE: Fan shipping and "who would you do" threads are dl-native, NOT bit-persona.

"bit-persona"
  A recurring CHARACTER or collaborative fiction that DL maintained across many threads.
  Posters VOICE the character — they write AS the persona, sustain it, respond in-character.
  This is roleplay / collaborative fiction, not just discussion about a real or fictional person.
  Concrete examples of bit-persona:
  - "Helen Lawson" threads: posters roleplay characters from Valley of the Dolls across threads
  - "Peg" threads: a recurring Republican lesbian character that DL invented and maintained
  - "Dionne Warwick" threads: collective fiction in Dionne's voice ("I am not a slot machine")
  - Any thread where someone writes AS a persona and others respond in-character
  KEY: if posters are DISCUSSING a person (even obsessively), that is subject or dl-native.
       If posters are VOICING a persona, that is bit-persona.

═══ LABEL RULES — mandatory ═══

1. Use DL's OWN language. Derive labels from phrases that actually appear in the posts.
2. NEVER use the labeler's political framing. Examples:
   BAD:  "Trump derangement syndrome threads"  ← editorializing
   GOOD: "anti-Trump rant threads" or whatever DL actually called it
   BAD:  "Woke Wars"  ← culture-war framing from outside DL
   GOOD: "cancel culture call-out threads" or whatever appears in the posts
3. If you are uncertain whether a label carries political framing, set "label_flagged": true
4. Labels must be max 8 words.

═══ POSTS ═══
{posts}

Respond with a JSON object — ONLY the JSON, no other text:
{{
  "label": "short name max 8 words, in DL's own language",
  "description": "one neutral sentence describing what this cluster contains",
  "kind": "subject" | "dl-native" | "bit-persona",
  "label_flagged": true | false,
  "persona_evidence": "brief note if you see actual roleplay/character-voice in posts, else null"
}}"""

# ── Helpers ───────────────────────────────────────────────────────────────────

def fetch_posts_by_ids(record_ids):
    id_list = ",".join(str(i) for i in record_ids)
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/dl_raw_posts",
        headers=FETCH_HEADERS,
        params={
            "select": "record_id,body,subject,create_timestamp",
            "record_id": f"in.({id_list})",
            "limit": len(record_ids),
        },
        timeout=30,
    )
    if r.status_code != 200:
        return []
    return r.json()

def relabel_cluster(cluster_id, sample_ids, size, v1_label):
    posts = fetch_posts_by_ids(sample_ids[:20])
    if not posts:
        return None

    post_texts = []
    for p in posts:
        body = (p.get("body") or "").strip()[:400]
        subj = p.get("subject") or ""
        text = f"[{subj[:60]}] {body}" if subj else body
        post_texts.append(f"---\n{text}")

    prompt = LABEL_PROMPT.format(n=len(posts), posts="\n".join(post_texts))

    for attempt in range(4):
        try:
            r = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=OAI_HEADERS,
                json={
                    "model": "gpt-4o-mini",
                    "max_tokens": 400,
                    "temperature": 0.2,
                    "messages": [{"role": "user", "content": prompt}],
                },
                timeout=30,
            )
            if r.status_code == 429:
                time.sleep(20 * (attempt + 1))
                continue
            r.raise_for_status()
            text = r.json()["choices"][0]["message"]["content"].strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            result = json.loads(text)
            result["cluster_id"]        = cluster_id
            result["size"]              = size
            result["sample_record_ids"] = sample_ids[:20]
            result["v1_label"]          = v1_label
            return result
        except Exception as e:
            wait = 10 * (attempt + 1)
            print(f"  Cluster {cluster_id} attempt {attempt+1} error: {e}, waiting {wait}s", file=sys.stderr)
            time.sleep(wait)
    return None

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Phase 2.5 — Method A: Re-labeling 166 clusters", file=sys.stderr)

    with open(SUMMARY_FILE) as f:
        summary = json.load(f)
    with open(LABELS_V1) as f:
        labels_v1 = json.load(f)

    clusters = {int(k): v for k, v in summary.items() if int(k) >= 0}
    clusters_sorted = sorted(clusters.items(), key=lambda x: -x[1]["size"])
    print(f"Clusters to re-label: {len(clusters_sorted)}", file=sys.stderr)

    labels_v2 = {}
    kind_counts = {"subject": 0, "dl-native": 0, "bit-persona": 0, "unknown": 0}
    flagged     = []
    persona_clusters = []
    kind_changes     = []

    for i, (cluster_id, info) in enumerate(clusters_sorted):
        v1 = labels_v1.get(str(cluster_id), {})
        v1_label = v1.get("label", "")
        v1_kind  = v1.get("kind", "")
        print(f"  [{i+1}/{len(clusters_sorted)}] cluster {cluster_id} (size={info['size']}) v1='{v1_label}'", file=sys.stderr)

        result = relabel_cluster(cluster_id, info["sample_record_ids"], info["size"], v1_label)
        if result:
            result["year_distribution"] = info.get("year_distribution", {})
            labels_v2[cluster_id] = result
            kind = result.get("kind", "unknown")
            kind_counts[kind] = kind_counts.get(kind, 0) + 1
            if result.get("label_flagged"):
                flagged.append({"cluster_id": cluster_id, "label": result.get("label"), "v1_label": v1_label})
            if kind == "bit-persona":
                persona_clusters.append({
                    "cluster_id": cluster_id,
                    "label": result.get("label"),
                    "size": info["size"],
                    "persona_evidence": result.get("persona_evidence"),
                    "v1_label": v1_label,
                    "v1_kind": v1_kind,
                })
            if kind != v1_kind:
                kind_changes.append({
                    "cluster_id": cluster_id,
                    "v1_kind": v1_kind,
                    "v2_kind": kind,
                    "v1_label": v1_label,
                    "v2_label": result.get("label"),
                })
            print(f"    → '{result.get('label')}' [{kind}]{'  *** PERSONA ***' if kind=='bit-persona' else ''}{'  [FLAGGED]' if result.get('label_flagged') else ''}", file=sys.stderr)
        else:
            print(f"    → FAILED", file=sys.stderr)
        time.sleep(0.8)

    with open(LABELS_V2, "w") as f:
        json.dump(labels_v2, f, indent=2)

    relabel_summary = {
        "total_clusters": len(labels_v2),
        "kind_counts": kind_counts,
        "flagged_labels": flagged,
        "kind_changes": kind_changes,
        "bit_persona_clusters": persona_clusters,
        "verdict_method_a": (
            f"{kind_counts.get('bit-persona', 0)} bit-persona clusters found via re-labeling. "
            f"{len(kind_changes)} clusters changed kind from v1. "
            f"{len(flagged)} labels flagged for political framing."
        )
    }
    with open(RELABEL_SUMM, "w") as f:
        json.dump(relabel_summary, f, indent=2)

    print(f"\n── Re-label summary ──", file=sys.stderr)
    print(f"Kind distribution: {kind_counts}", file=sys.stderr)
    print(f"bit-persona clusters found: {kind_counts.get('bit-persona', 0)}", file=sys.stderr)
    print(f"Kind changes from v1: {len(kind_changes)}", file=sys.stderr)
    print(f"Labels flagged: {len(flagged)}", file=sys.stderr)
    print(f"\nSaved: {LABELS_V2}", file=sys.stderr)
    print(f"Saved: {RELABEL_SUMM}", file=sys.stderr)

if __name__ == "__main__":
    main()
