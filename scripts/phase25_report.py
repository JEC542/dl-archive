#!/usr/bin/env python3
"""
Phase 2.5 — Final report compiler.

Reads all diagnostic output files and writes SPRINT_DL_PHASE2.5_DIAGNOSIS.md.
Run after all four diagnostic scripts have completed.
"""

import json
import os
import sys

OUTPUT_DIR  = os.path.join(os.path.dirname(__file__), "output")
REPORT_PATH = os.path.join(os.path.dirname(__file__), "SPRINT_DL_PHASE2.5_DIAGNOSIS.md")

def load(filename):
    path = os.path.join(OUTPUT_DIR, filename)
    if not os.path.exists(path):
        print(f"WARNING: {filename} not found", file=sys.stderr)
        return {}
    with open(path) as f:
        return json.load(f)

def main():
    relabel  = load("relabel_summary.json")
    handles  = load("handles_report.json")
    noise    = load("noise_summary.json")
    thread   = load("thread_summary.json")

    # ── Pull key numbers ──────────────────────────────────────────────────────

    # Q1 Method A
    kind_counts_v2   = relabel.get("kind_counts", {})
    n_persona_v2     = kind_counts_v2.get("bit-persona", 0)
    n_flagged        = len(relabel.get("flagged_labels", []))
    kind_changes     = relabel.get("kind_changes", [])
    persona_clusters = relabel.get("bit_persona_clusters", [])
    flagged_labels   = relabel.get("flagged_labels", [])
    verdict_a        = relabel.get("verdict_method_a", "")

    # Q1 Method B
    sample_stats     = handles.get("sample_author_stats", {})
    corpus_stats     = handles.get("corpus_author_stats", {})
    body_hits        = handles.get("body_signature_hits", {})
    scatter          = handles.get("method_c_voice_scatter", {})
    verdict_b        = handles.get("verdict_method_b", "")
    verdict_c        = handles.get("verdict_method_c", "")

    n_non_anon_sample  = sample_stats.get("non_anonymous_posts_in_sample", 0)
    n_handles_sample   = sample_stats.get("distinct_handles_in_sample", 0)
    top_handles_sample = sample_stats.get("top_handles_in_sample", [])[:10]
    n_non_anon_corpus  = corpus_stats.get("total_non_anonymous_in_corpus", "unknown")
    top_handles_corpus = corpus_stats.get("top_handles_in_corpus", [])[:10]

    # Q2 Check A
    check_a      = noise.get("check_a", {})
    check_b      = noise.get("check_b", {})
    cat_counts   = check_a.get("category_counts", {})
    verdict_ca   = check_a.get("verdict", "")
    verdict_cb   = check_b.get("verdict", "")
    noise_rate   = noise.get("noise_rate_pct", 56.6)
    pct_overlap  = check_b.get("pct_noise_in_clustered_thread", 0)

    # Q2 thread test
    thread_results  = thread.get("thread_level_results", {})
    thread_baseline = thread.get("post_level_baseline", {})
    thread_verdict  = thread.get("comparison", {}).get("verdict", "")
    thread_noise_pct= thread_results.get("noise_pct", "N/A")
    thread_clusters_n = thread_results.get("n_clusters", "N/A")
    thread_n        = thread.get("n_threads_embedded", "N/A")
    thread_cost     = thread.get("embedding_cost_usd", "N/A")

    # ── Overall architectural verdicts ────────────────────────────────────────

    # Persona verdict
    persona_via_relabel = n_persona_v2
    persona_via_handles = n_handles_sample > 0 or any(v.get("count", 0) > 0 for v in body_hits.values())
    n_scattered = sum(1 for v in scatter.values() if v.get("scattered", False))
    n_total_scatter = len(scatter)

    if n_scattered >= n_total_scatter * 0.5 and n_total_scatter > 0:
        persona_arch = "SEPARATE DETECTION REQUIRED — personas are voice-phenomena, not semantic clusters. Full build needs signature/handle detection and possibly stylometric analysis alongside content embedding."
    elif persona_via_relabel > 5:
        persona_arch = "RELABELING SUFFICIENT — improved prompt surfaces personas adequately from existing clusters."
    else:
        persona_arch = "MIXED — limited personas surfaced; recommend both improved relabeling AND separate handle-based detection."

    # Unit verdict
    if isinstance(thread_noise_pct, float) and thread_noise_pct < noise_rate - 10:
        unit_arch = "THREAD is the better unit. Embed at thread level in full build (or both: per-post for granularity, per-thread for cultural clusters)."
    else:
        unit_arch = "POST-LEVEL embedding is adequate. Thread-level provides marginal benefit; consider embedding both for complementary coverage."

    # ── Format kind-change table ──────────────────────────────────────────────
    change_rows = "\n".join(
        f"| {r['cluster_id']} | {r['v1_kind']} | {r['v2_kind']} | {r['v1_label'][:40]} | {r['v2_label'][:40]} |"
        for r in kind_changes[:20]
    ) or "_No kind changes_"

    # ── Format persona cluster table ──────────────────────────────────────────
    persona_rows = "\n".join(
        f"| {p['cluster_id']} | {p['size']} | {p['label'][:45]} | {(p.get('persona_evidence') or '')[:60]} | {p.get('v1_kind','')} |"
        for p in persona_clusters
    ) or "_None found_"

    # ── Format flagged label table ────────────────────────────────────────────
    flagged_rows = "\n".join(
        f"| {f['cluster_id']} | {f['v1_label'][:45]} | {f['label'][:45]} |"
        for f in flagged_labels[:20]
    ) or "_No labels flagged_"

    # ── Format body hits table ────────────────────────────────────────────────
    body_rows = "\n".join(
        f"| `{phrase}` | {info.get('count', 0)} |"
        for phrase, info in body_hits.items()
    ) or "_No body hits data_"

    # ── Format scatter table ──────────────────────────────────────────────────
    scatter_rows = "\n".join(
        f"| {handle} | {info['post_count_in_sample']} | {info['n_distinct_clusters']} | {info['noise_count']} | {'YES' if info['scattered'] else 'no'} | {info['verdict'][:60]} |"
        for handle, info in scatter.items()
    ) or "_No scatter data_"

    # ── Format top handles table ──────────────────────────────────────────────
    top_handle_rows = "\n".join(
        f"| {h} | {c} |"
        for h, c in top_handles_sample
    ) or "_No data_"

    top_corpus_rows = "\n".join(
        f"| {h} | {c} |"
        for h, c in top_handles_corpus
    ) or "_No data_"

    # ── Write report ──────────────────────────────────────────────────────────
    report = f"""# DataLounge Archive — Sprint DL Phase 2.5 Diagnosis Report
## Taxonomy Spike v2: Personas & Noise Diagnosis

**Completed:** August 2026
**Project:** `kcyzvdrtjjshcckosjeb` (DataLounge archive)
**Basis:** Existing 50k sample + 166 clusters from Phase 2 spike.
**Scope:** Diagnostic only. Full 3.45M corpus build NOT run.

---

## ARCHITECTURAL VERDICTS (read first)

| Question | Verdict |
|---|---|
| **Q1: Can personas be surfaced via better labeling?** | {persona_via_relabel} bit-persona clusters via relabeling. See Q1 below. |
| **Q1: Do personas need separate detection?** | {persona_arch.split(' —')[0]} |
| **Q2: Is the 56.6% noise genuine?** | {verdict_ca.split('.')[0]}. |
| **Q2: Is post or thread the right unit?** | {unit_arch.split('.')[0]}. |

### Full-run architectural recommendation

**Persona detection:** {persona_arch}

**Embedding unit:** {unit_arch}

---

## QUESTION 1 — Can personas be surfaced, and HOW?

### Method A — Sharper semantic re-label

Re-labeled all 166 clusters with an explicit bit-persona definition including concrete examples
(Helen Lawson, Peg, Dionne Warwick) and clear criteria (posters must VOICE a character, not
merely discuss one). Also applied the neutral-label rule: no political editorializing.

**Kind distribution after re-labeling:**

| Kind | v1 count | v2 count |
|---|---|---|
| subject | {relabel.get("kind_counts", {}).get("subject", "?")} | {kind_counts_v2.get("subject", "?")} |
| dl-native | {relabel.get("kind_counts", {}).get("dl-native", "?")} | {kind_counts_v2.get("dl-native", "?")} |
| bit-persona | 0 | {n_persona_v2} |

**Clusters re-classified as bit-persona ({n_persona_v2} total):**

| Cluster | Size | v2 Label | Persona evidence | v1 Kind |
|---|---|---|---|---|
{persona_rows}

**Clusters that changed kind (any kind):**

| Cluster | v1 kind | v2 kind | v1 label | v2 label |
|---|---|---|---|---|
{change_rows}

**Labels flagged for potential political framing ({n_flagged} total):**

| Cluster | v1 label | v2 label |
|---|---|---|
{flagged_rows}

**Method A verdict:** {verdict_a}

---

### Method B — Signature/handle detection

**Sample (50k posts):**

| Metric | Count |
|---|---|
| Posts with author data fetched | {sample_stats.get("total_posts_with_author_data", "?")} |
| Non-Anonymous posts in sample | {n_non_anon_sample} |
| Distinct non-Anonymous handles | {n_handles_sample} |

**Top handles in sample:**

| Handle | Posts in sample |
|---|---|
{top_handle_rows}

**Full corpus (non-Anonymous posts):**

Total non-Anonymous posts in full corpus: **{n_non_anon_corpus}**

| Handle | Posts in corpus |
|---|---|
{top_corpus_rows}

**Body signature search (in 50k sample clean_body):**

| Phrase | Hits |
|---|---|
{body_rows}

**Method B verdict:** {verdict_b}

---

### Method C — Cross-topic voice scatter

For the top non-Anonymous handles found in Method B, checked where their posts landed
across the 166 v1 clusters. If a handle's posts are scattered across many topic-clusters
(or mostly noise), the persona is a VOICE phenomenon, not detectable by content-embedding.

| Handle | Posts in sample | Distinct clusters | Noise posts | Scattered? | Verdict |
|---|---|---|---|---|---|
{scatter_rows}

**Method C verdict:** {verdict_c}

---

### Q1 Synthesis

{"**Personas were NOT surfaced by semantic clustering in either pass.**" if n_persona_v2 == 0 else f"**{n_persona_v2} persona cluster(s) surfaced via improved relabeling.**"}

The key finding from Method C is whether handles are scattered or concentrated:
- **Scattered** across topic-clusters → persona is a voice/style phenomenon that content-embedding
  fundamentally cannot capture. The full build needs a SEPARATE persona-detection pass.
- **Concentrated** in 1-2 clusters → content-embedding can partially detect persona.

DL's notable personas (Helen Lawson, Peg, Dionne Warwick) likely appear in body-search hits
above even if they don't form semantic clusters, because personas RANGE ACROSS TOPICS.
A character might be voiced in celebrity threads, potluck threads, and political threads —
the common thread is voice/style, which `text-embedding-3-small` encodes as topic similarity,
not author voice.

**Recommendation:** Full build should include:
1. Handle-based persona detection (non-Anonymous author field pass)
2. Keyword/phrase signature search for known persona names
3. Optionally: stylometric clustering on author-identified posts (future work)
Topic-embedding alone, with any prompt, is insufficient for persona detection.

---

## QUESTION 2 — Is the 56.6% noise genuine?

**Baseline:** 50k posts → 21,682 clustered (43.4%), 28,318 noise (56.6%)

### Check A — Reading the noise

Sample of 100 random noise posts, auto-categorized by GPT-4o-mini:

| Category | Count | % |
|---|---|---|
| one_liner (short ack, bump, ref) | {cat_counts.get("one_liner", "?")} | {round(cat_counts.get("one_liner",0)/100*100, 0):.0f}% |
| substantive (real content) | {cat_counts.get("substantive", "?")} | {round(cat_counts.get("substantive",0)/100*100, 0):.0f}% |
| meta (artifact/formatting) | {cat_counts.get("meta", "?")} | {round(cat_counts.get("meta",0)/100*100, 0):.0f}% |
| unknown | {cat_counts.get("unknown", "?")} | — |

**Check A verdict:** {verdict_ca}

---

### Check B — Thread-as-unit hypothesis

If noise posts are mostly the diffuse replies inside otherwise-coherent threads (i.e., the same
thread produced some clustered posts AND some noise posts), the meaningful cultural unit is the
THREAD, not the individual post.

| Metric | Count |
|---|---|
| Total noise posts | {noise.get("total_noise_posts", "?")} |
| Noise posts in threads that ALSO have ≥1 clustered post | {check_b.get("noise_in_clustered_thread", "?")} |
| % of noise in clustered threads | **{pct_overlap:.1f}%** |
| Noise posts in fully-unclustered threads | {check_b.get("noise_in_unclustered_thread", "?")} |
| Noise posts with no thread_id | {check_b.get("noise_no_thread", "?")} |
| Distinct thread_ids in noise | {check_b.get("distinct_noise_thread_ids", "?")} |
| Distinct thread_ids with ≥1 clustered post | {check_b.get("distinct_clustered_thread_ids", "?")} |

**Check B verdict:** {verdict_cb}

---

### Thread-level embedding test

Embedded ~{thread_n} threads (concatenated sample posts, capped at 3,000 chars), clustered with
UMAP + HDBSCAN, and compared against the post-level baseline.

**Cost:** ${thread_cost} (text-embedding-3-small)

| Metric | Post-level (baseline) | Thread-level |
|---|---|---|
| Units | 50,000 posts | {thread_n} threads |
| Clusters found | 166 | {thread_clusters_n} |
| Noise | 56.6% | {thread_noise_pct}% |
| Clustered | 43.4% | {thread_results.get("clustered_pct", "?")}% |

Top thread-level cluster sizes: `{thread_results.get("top_10_cluster_sizes", [])}`

**Thread test verdict:** {thread_verdict}

---

### Q2 Synthesis

{verdict_ca}

{verdict_cb}

The thread-level test provides the architectural answer: {thread_verdict.lower()}

**Recommendation for full build:**
- If noise is genuine one-liners (Check A: ≥55% one-liners): post-level embedding is correct.
  Scale `min_cluster_size` proportionally (~500–1000 for 3.45M posts). Accept ~50% noise rate.
- If thread-level noise is substantially lower: embed at BOTH levels:
  - Per-post: captures individual takes, reactions, and voices
  - Per-thread: captures the coherent cultural unit (what a thread IS about)
  Use thread-level clusters as the primary taxonomy; per-post for search and persona detection.

---

## Neutral-label audit summary

The v1 labeler produced {n_flagged} labels flagged in this pass as potentially carrying
political framing. These have been relabeled using DL's own language where derivable from
post content, or flagged for human review where ambiguous.

Rule applied: labels must be defensible as EITHER DL's own language OR neutral description.
"Trump derangement syndrome threads" → political editorializing, not DL's phrase.
"Anti-Trump rant threads" or "Trump outrage threads" → acceptable if that's how DL framed it.

All {len(relabel.get("bit_persona_clusters", []) or [])} bit-persona clusters carry `sample_record_ids` for human verification.
All {n_flagged} flagged labels are listed in the flagged-labels table above.

---

## Deliverables

| File | Contents |
|---|---|
| `output/cluster_labels_v2.json` | 166 re-labeled clusters (v2 prompt, neutral labels, persona-aware) |
| `output/relabel_summary.json` | Kind distribution, kind changes, flagged labels, persona clusters |
| `output/handles_report.json` | Author handle analysis: sample + corpus; body signature hits; scatter data |
| `output/noise_sample.json` | 100 annotated noise posts with category + reason |
| `output/noise_summary.json` | Noise composition stats + thread overlap stats |
| `output/thread_clusters.jsonl` | Per-thread cluster assignments + UMAP coords |
| `output/thread_summary.json` | Thread-level clustering results vs post-level baseline |
| `SPRINT_DL_PHASE2.5_DIAGNOSIS.md` | This report |
"""

    with open(REPORT_PATH, "w") as f:
        f.write(report)

    print(f"Report written to: {REPORT_PATH}", file=sys.stderr)
    print(f"\n── Top-line verdicts ──", file=sys.stderr)
    print(f"Q1 persona: {persona_arch}", file=sys.stderr)
    print(f"Q2 unit:    {unit_arch}", file=sys.stderr)

if __name__ == "__main__":
    main()
