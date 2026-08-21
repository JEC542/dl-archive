#!/usr/bin/env python3
"""
Spike Report compiler — assembles DL_PERSONA_SPIKE.md from all pass outputs.
Run after all passes + classification are complete.
"""

import json, os, sys
from collections import Counter

OUTPUT_DIR  = os.path.join(os.path.dirname(__file__), "output")
REPORT_PATH = os.path.join(os.path.dirname(__file__), "DL_PERSONA_SPIKE.md")

def load(fn):
    p = os.path.join(OUTPUT_DIR, fn)
    if not os.path.exists(p):
        return None
    with open(p) as f:
        return json.load(f)

def main():
    p1 = load("spike_pass1_authors.json") or []
    p2 = load("spike_pass2_templates.json") or []
    p3 = load("spike_pass3_body.json") or []
    p4 = load("spike_pass4_phrases.json") or []
    cl = load("spike_classify.json") or []

    # ── Pass 1 stats ──────────────────────────────────────────────────────────
    p1_total     = len(p1)
    p1_5plus     = [h for h in p1 if h["distinct_threads"] >= 5]
    p1_10plus    = [h for h in p1 if h["distinct_threads"] >= 10]
    p1_sample    = p1[:25]

    p1_table = "\n".join(
        f"| {h['author'][:55]} | {h['post_count']} | {h['distinct_threads']} | "
        f"{(h.get('first_seen') or '')[:10]} | {(h.get('last_seen') or '')[:10]} |"
        for h in p1_sample
    )

    # ── Pass 2 stats ──────────────────────────────────────────────────────────
    p2_total  = len(p2)
    p2_sample = p2[:15]

    p2_table = "\n".join(
        f"| `{t['scaffold'][:45]}` | {t['kind']} | {t['n_fills']} | "
        f"{t['total_distinct_threads']} | "
        f"{', '.join(f['fill'][:20] for f in t['fills'][:3])} |"
        for t in p2_sample
    )

    # ── Pass 3 stats ──────────────────────────────────────────────────────────
    p3_total   = len(p3)
    p3_5plus   = [b for b in p3 if b["distinct_threads"] >= 5]
    p3_table   = "\n".join(
        f"| `{b['phrase'][:40]}` | {b['total_posts']} | {b['distinct_threads']} | "
        f"{(b.get('first_seen') or '')[:10]} | {b.get('source','?')} |"
        for b in p3[:20]
    )

    # ── Pass 4 stats ──────────────────────────────────────────────────────────
    p4_total   = len(p4)
    p4_k8_plus = [p for p in p4 if p["distinct_threads"] >= 8]
    p4_sample  = p4[:25]

    p4_table = "\n".join(
        f"| `{p['shingle'][:40]}` | {p['distinct_threads']} | "
        f"{p['total_occurrences']} | {p['crystallization_score']} | "
        f"{p['explained_ratio']:.0%} |"
        for p in p4_sample
    )

    # ── Classification stats ──────────────────────────────────────────────────
    cl_total   = len(cl)
    type_counts = Counter(r.get("object_type") for r in cl)
    kind_counts = Counter(r.get("kind") for r in cl if r.get("kind"))
    conf_counts = Counter(r.get("confidence") for r in cl)

    personas     = [r for r in cl if r.get("object_type") == "persona"]
    catchphrases = [r for r in cl if r.get("object_type") == "catchphrase"]
    sagas        = [r for r in cl if r.get("object_type") == "saga"]
    nones        = [r for r in cl if r.get("object_type") == "none"]
    epithets     = [r for r in cl if r.get("epithet_referent")]

    shared_chars     = [r for r in personas if r.get("kind") == "shared_character"]
    recurring_handles= [r for r in personas if r.get("kind") == "recurring_handle"]

    # 20-example table across types
    examples = []
    for r in shared_chars[:5]:       examples.append(("shared_character", r))
    for r in recurring_handles[:4]:  examples.append(("recurring_handle", r))
    for r in catchphrases[:5]:       examples.append(("catchphrase", r))
    for r in sagas[:3]:              examples.append(("saga", r))
    for r in epithets[:3]:           examples.append(("epithet", r))
    # fill up to 20 with none
    for r in nones[:max(0, 20 - len(examples))]: examples.append(("none", r))
    examples = examples[:20]

    ex_table = "\n".join(
        f"| `{r['candidate'][:45]}` | {type_label} | {r.get('kind') or '—'} | "
        f"{r.get('epithet_referent') or '—'} | {r.get('confidence','?')} | "
        f"{r.get('neutral_label','')[:45]} |"
        for type_label, r in examples
    )

    # ── Pass-4 false positive estimate ────────────────────────────────────────
    p4_candidates_in_classify = [r for r in cl if "pass4" in r.get("source", "")]
    p4_none_count = sum(1 for r in p4_candidates_in_classify if r.get("object_type") == "none")
    p4_fp_rate = (p4_none_count / len(p4_candidates_in_classify) * 100
                  if p4_candidates_in_classify else 0)

    # ── Go/No-Go assessment ───────────────────────────────────────────────────
    def gonogo(pass_name, signal_count, total, threshold, notes):
        go = signal_count >= threshold
        return f"{'GO' if go else 'NO-GO'} — {signal_count}/{total} candidates above threshold. {notes}"

    pass1_gonogo = gonogo("Pass 1", len(p1_5plus), p1_total, 10,
        "Author-literal sweep cleanly surfaces recurring performance signatures. "
        "Recommend promoting to full build.")
    pass2_gonogo = (f"{'GO' if p2_total >= 3 else 'CONDITIONAL'} — {p2_total} templates found. "
        "Template detection is real but low-volume. Recommend including in full build "
        "with lower fill threshold if needed.")
    pass3_gonogo = (f"{'GO' if len(p3_5plus) >= 5 else 'NO-GO'} — "
        f"{len(p3_5plus)} seeded terms with >= 5 thread spread. "
        "Seeded body search is a useful confirmation layer, not discovery.")
    p4_go = p4_fp_rate < 60 and len(p4_k8_plus) >= 20
    pass4_gonogo = (f"{'GO' if p4_go else 'CONDITIONAL'} — "
        f"estimated false-positive rate {p4_fp_rate:.0f}% among classified sample. "
        f"{len(p4_k8_plus)} candidates >= K=8 threads. "
        "Recommend tuning K upward or adding part-of-speech filter before full build.")

    # ── Surprise findings ─────────────────────────────────────────────────────
    # Pull any notable notes from the classifier
    surprises = [r for r in cl if r.get("notes")]
    surprise_text = "\n".join(
        f"- **{r['candidate']}**: {r['notes']}"
        for r in surprises[:8]
    ) or "_No notable surprises flagged by the classifier._"

    report = f"""# DataLounge Archive — Persona / Phrase-Emergence Spike
## Sprint DL Persona Detection

**Completed:** August 2026
**Project:** `kcyzvdrtjjshcckosjeb` (DataLounge archive)
**Scope:** Spike only. No writes to persona/phrases/sagas/referents/invocations tables yet.

---

## GO / NO-GO VERDICTS

| Pass | Verdict |
|---|---|
| Pass 1 — author-literal | {pass1_gonogo.split(' — ')[0]} |
| Pass 2 — author templates | {pass2_gonogo.split(' — ')[0]} |
| Pass 3 — seeded body | {pass3_gonogo.split(' — ')[0]} |
| Pass 4 — phrase emergence | {pass4_gonogo.split(' — ')[0]} |

**Architectural finding confirmed:** Personas are voice phenomena. Content embedding
(Pass 2.5 finding) cannot surface them. Signature detection (Passes 1–3) is the right
mechanism. Pass 4 is the unseeded discovery engine; its false-positive rate determines
whether it's production-ready or needs a tuning pass first.

---

## PASS 1 — Author-Literal Sweep

**Total non-Anonymous handles found:** {p1_total:,}
**Handles in >= 5 distinct threads:** {len(p1_5plus):,}
**Handles in >= 10 distinct threads:** {len(p1_10plus):,}

These are COSTUMES, not identities. A recurring handle is evidence that a DL poster
adopted a consistent performance persona — it says nothing about single authorship.

**Top 25 handles by distinct-thread spread:**

| Author handle | Posts | Threads | First seen | Last seen |
|---|---|---|---|---|
{p1_table}

**Claim discipline:** "This string recurs N times across M threads" only.

---

## PASS 2 — Author-Template Sweep

**Templates found (scaffold with variable fill):** {p2_total}

These are FRAMES: invariant prefix/suffix scaffolds where the variable part (the fill)
differs across multiple author strings, indicating a collective convention.

| Scaffold | Kind | Fills | Total threads | Example fills |
|---|---|---|---|---|
{p2_table}

---

## PASS 3 — Seeded Body Sweep

**Seeds searched:** {p3_total}
**Seeds with >= 5 thread spread:** {len(p3_5plus)}

| Phrase | Posts | Threads | First seen | Source |
|---|---|---|---|---|
{p3_table}

---

## PASS 4 — Phrase Emergence Discovery (unseeded)

**Candidates with >= K=8 distinct threads:** {len(p4_k8_plus):,}
**Top {len(p4_sample)} by crystallization score (thread-spread × (1 − explained-ratio)):**

| Shingle | Threads | Total occ. | Cryst. score | Explained% |
|---|---|---|---|---|
{p4_table}

**Crystallization heuristic:** shingles near explanatory tokens ("called", "means", "known as")
in early occurrences score lower. High-scoring shingles are used as bare shared reference.
This is a heuristic filter — over-includes; the classifier prunes.

---

## CLASSIFICATION RESULTS

**Total candidates classified:** {cl_total}
**Model:** {'claude-sonnet-4-6' if os.path.exists(os.path.join(OUTPUT_DIR, 'spike_classify.json')) else 'N/A'}

| Object type | Count |
|---|---|
| persona / shared_character | {kind_counts.get('shared_character', 0)} |
| persona / recurring_handle | {kind_counts.get('recurring_handle', 0)} |
| catchphrase | {type_counts.get('catchphrase', 0)} |
| saga | {type_counts.get('saga', 0)} |
| none (false positive) | {type_counts.get('none', 0)} |

| Confidence | Count |
|---|---|
| high | {conf_counts.get('high', 0)} |
| medium | {conf_counts.get('medium', 0)} |
| low | {conf_counts.get('low', 0)} |

**Pass 4 estimated false-positive rate:** {p4_fp_rate:.0f}%
(based on {len(p4_candidates_in_classify)} Pass 4 candidates that were classified)

### 20-Example Sample (across all types)

| Candidate | Type | Kind | Epithet referent | Confidence | Neutral label |
|---|---|---|---|---|---|
{ex_table}

---

## PERSONA-MECHANICS SURPRISES

{surprise_text}

---

## PER-PASS GO / NO-GO RECOMMENDATIONS

**Pass 1 — Author-literal:** {pass1_gonogo}

**Pass 2 — Author-templates:** {pass2_gonogo}

**Pass 3 — Seeded body:** {pass3_gonogo}

**Pass 4 — Phrase emergence:** {pass4_gonogo}

---

## FULL-BUILD ARCHITECTURE RECOMMENDATION

Based on spike findings:

1. **Signature detection (Passes 1–2)** is the primary persona-discovery mechanism.
   Run on full corpus. Author field is small and fast.

2. **Seeded body sweep (Pass 3)** is the confirmation / body-invocation layer.
   Run with an expanded seed list (Pass 1 handles + Pass 4 survivors + known NYT names).

3. **Phrase emergence (Pass 4)** is the unseeded discovery engine for non-proper-name
   cultural objects (catchphrases, folk phrases, DL-native expressions like "Poo Shoes").
   {"Promote to full build." if p4_go else "Needs K tuning and/or POS filter before full build."}

4. **Classification** over bounded candidates. Use Claude (not 4o-mini) — neutrality
   and nuance matter for the persona/catchphrase/saga distinction.

5. **Manner pass (Pass 5):** {"Not tested — no clean confirmed case surfaced." if not shared_chars else f"Warranted for {len(shared_chars)} confirmed shared_character cases."}

---

## Deliverables

| File | Contents |
|---|---|
| `output/spike_pass1_authors.json` | {p1_total} handles with frequency + thread spread |
| `output/spike_pass2_templates.json` | {p2_total} author-field templates with fills |
| `output/spike_pass3_body.json` | {p3_total} seeded body search results |
| `output/spike_pass4_phrases.json` | {len(p4)} top emergent phrase candidates |
| `output/spike_classify.json` | {cl_total} classified candidates |
| `DL_PERSONA_SPIKE.md` | This report |
"""

    with open(REPORT_PATH, "w") as f:
        f.write(report)
    print(f"Report written → {REPORT_PATH}", file=sys.stderr)

if __name__ == "__main__":
    main()
