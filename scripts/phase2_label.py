#!/usr/bin/env python3
"""
Phase 2 Stage 3 — Label clusters via Claude.

For each cluster (except noise/-1), fetch 20 sample posts from dl_raw_posts,
send to Claude with a tight prompt, get back: label, description, kind.
Stores results in dl_sample_clusters and output/cluster_labels.json.

Run after phase2_cluster.py.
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

OUTPUT_DIR    = os.path.join(os.path.dirname(__file__), "output")
SUMMARY_FILE  = os.path.join(OUTPUT_DIR, "cluster_summary.json")
LABELS_FILE   = os.path.join(OUTPUT_DIR, "cluster_labels.json")

OPENAI_KEY = os.environ["OPENAI_API_KEY"]

SUPA_HEADERS = {
    "apikey":        SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type":  "application/json",
    "Prefer":        "return=minimal,resolution=merge-duplicates",
}
FETCH_HEADERS = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}
OAI_HEADERS = {
    "Authorization": f"Bearer {OPENAI_KEY}",
    "Content-Type":  "application/json",
}

LABEL_PROMPT = """You are analyzing posts from DataLounge, a gay men's internet forum that ran 1995–2026. \
DataLounge had its own distinct culture: camp registers, celebrity obsessions, recurring bits, personas, \
and threads that were effectively collaborative fiction. It was blunt, funny, often cruel, sometimes profound.

Below are {n} posts sampled from a single semantic cluster. Your job is to characterize what this cluster IS \
in DataLounge's own register — not in clinical or academic language.

Posts:
{posts}

Respond with a JSON object with exactly these fields:
{{
  "label": "short name for this cluster IN DL'S OWN LANGUAGE (e.g. 'Helen Lawson threads', 'gay bar blind items', 'Mariah vs Whitney stan wars') — max 8 words",
  "description": "one sentence describing what this cluster actually contains",
  "kind": one of "subject" (a real-world topic), "dl-native" (a DL-specific theme or tradition), or "bit-persona" (a recurring character/collective fiction/running joke)
}}

Return ONLY the JSON object, no other text."""

# ── Helpers ───────────────────────────────────────────────────────────────────

def fetch_posts_by_ids(record_ids):
    """Fetch post bodies for a list of record_ids."""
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

def label_cluster(cluster_id, sample_ids, size):
    """Fetch sample posts and get Claude to label the cluster."""
    posts = fetch_posts_by_ids(sample_ids[:20])
    if not posts:
        return None

    # Format posts for prompt — body only, truncated, no record_ids in prompt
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
                    "max_tokens": 300,
                    "temperature": 0.3,
                    "messages": [{"role": "user", "content": prompt}],
                },
                timeout=30,
            )
            if r.status_code == 429:
                time.sleep(20 * (attempt + 1))
                continue
            r.raise_for_status()
            text = r.json()["choices"][0]["message"]["content"].strip()
            # Parse JSON — strip markdown fences if present
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            result = json.loads(text)
            result["cluster_id"] = cluster_id
            result["size"] = size
            result["sample_record_ids"] = sample_ids[:20]
            return result
        except Exception as e:
            wait = 10 * (attempt + 1)
            print(f"  Cluster {cluster_id} attempt {attempt+1} error: {e}, waiting {wait}s", file=sys.stderr)
            time.sleep(wait)
    return None

def supa_upsert_cluster(row):
    r = requests.post(
        f"{SUPABASE_URL}/rest/v1/dl_sample_clusters",
        headers=SUPA_HEADERS,
        json=[{
            "cluster_id":        row["cluster_id"],
            "label":             row.get("label", "unlabeled"),
            "description":       row.get("description", ""),
            "kind":              row.get("kind", "subject"),
            "size":              row["size"],
            "sample_record_ids": row["sample_record_ids"],
        }],
        timeout=30,
    )
    if r.status_code not in (200, 201):
        print(f"  Supabase upsert failed {r.status_code}: {r.text[:200]}", file=sys.stderr)

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Phase 2 — Labeling clusters", file=sys.stderr)

    with open(SUMMARY_FILE) as f:
        summary = json.load(f)

    # Skip noise cluster (-1)
    clusters = {int(k): v for k, v in summary.items() if int(k) >= 0}
    clusters_sorted = sorted(clusters.items(), key=lambda x: -x[1]["size"])
    print(f"Clusters to label: {len(clusters_sorted)}", file=sys.stderr)

    labels = {}

    for i, (cluster_id, info) in enumerate(clusters_sorted):
        print(f"  [{i+1}/{len(clusters_sorted)}] cluster {cluster_id} (size={info['size']})", file=sys.stderr)
        result = label_cluster(cluster_id, info["sample_record_ids"], info["size"])
        if result:
            result["year_distribution"] = info.get("year_distribution", {})
            labels[cluster_id] = result
            supa_upsert_cluster(result)
            print(f"    → {result.get('label')} [{result.get('kind')}]", file=sys.stderr)
        else:
            print(f"    → FAILED to label", file=sys.stderr)
        time.sleep(1)  # gentle

    with open(LABELS_FILE, "w") as f:
        json.dump(labels, f, indent=2)

    print(f"\nDone. {len(labels)} clusters labeled.", file=sys.stderr)
    print(f"Saved to {LABELS_FILE}", file=sys.stderr)

if __name__ == "__main__":
    main()
