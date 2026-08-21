# DataLounge Archive — Sprint DL Phase 2.5 Diagnosis Report
## Taxonomy Spike v2: Personas & Noise Diagnosis

**Completed:** August 2026
**Project:** `kcyzvdrtjjshcckosjeb` (DataLounge archive)
**Basis:** Existing 50k sample + 166 clusters from Phase 2 spike.
**Scope:** Diagnostic only. Full 3.45M corpus build NOT run.

---

## ARCHITECTURAL VERDICTS (read first)

| Question | Verdict |
|---|---|
| **Q1: Can personas be surfaced via better labeling?** | 0 bit-persona clusters via relabeling. See Q1 below. |
| **Q1: Do personas need separate detection?** | SEPARATE DETECTION REQUIRED |
| **Q2: Is the 56.6% noise genuine?** | Of 100 random noise posts: 26 one-liners, 71 substantive, 2 meta. |
| **Q2: Is post or thread the right unit?** | THREAD is the better unit. |

### Full-run architectural recommendation

**Persona detection:** SEPARATE DETECTION REQUIRED — personas are voice-phenomena, not semantic clusters. Full build needs signature/handle detection and possibly stylometric analysis alongside content embedding.

**Embedding unit:** THREAD is the better unit. Embed at thread level in full build (or both: per-post for granularity, per-thread for cultural clusters).

---

## QUESTION 1 — Can personas be surfaced, and HOW?

### Method A — Sharper semantic re-label

Re-labeled all 166 clusters with an explicit bit-persona definition including concrete examples
(Helen Lawson, Peg, Dionne Warwick) and clear criteria (posters must VOICE a character, not
merely discuss one). Also applied the neutral-label rule: no political editorializing.

**Kind distribution after re-labeling:**

| Kind | v1 count | v2 count |
|---|---|---|
| subject | 115 | 52 |
| dl-native | 51 | 114 |
| bit-persona | 0 | 0 |

**Clusters re-classified as bit-persona (0 total):**

| Cluster | Size | v2 Label | Persona evidence | v1 Kind |
|---|---|---|---|---|
_None found_

**Clusters that changed kind (any kind):**

| Cluster | v1 kind | v2 kind | v1 label | v2 label |
|---|---|---|---|---|
| 120 | subject | dl-native | Closeted Celebrities and Gay Identity | celebrity sexuality speculation threads |
| 9 | subject | dl-native | Royal Family Drama Queens | Royal Family gossip and drama |
| 45 | subject | dl-native | ghost stories and paranormal experiences | ghost stories and paranormal experiences |
| 89 | subject | dl-native | nostalgic gay bar memories | nostalgic gay bar stories |
| 99 | subject | dl-native | Trump derangement syndrome threads | Trump obsession threads |
| 123 | subject | dl-native | porn star gossip and critiques | porn actor discussions and critiques |
| 1 | subject | dl-native | wedding gift etiquette debates | wedding gift etiquette threads |
| 129 | subject | dl-native | Hollywood career trainwrecks | celebrity career decline discussions |
| 31 | subject | dl-native | Pet Rescue Drama and Neighbor Wars | pet adoption and neighbor drama threads |
| 3 | subject | dl-native | figure skating shade and gossip | figure skating gossip and drama threads |
| 113 | subject | dl-native | Hollywood's Closet Cases and Camp | Tom Cruise and Hollywood gossip threads |
| 61 | subject | dl-native | Racist Rants and Woke Wars | racism and cultural commentary threads |
| 33 | subject | dl-native | SNL skit debates and critiques | SNL sketch critique threads |
| 148 | subject | dl-native | Wig and Hair Drama | wig and hair discussion threads |
| 163 | subject | dl-native | Oscar gossip and film critiques | Oscar discussion threads |
| 154 | subject | dl-native | Diversity in Film Discussions | diversity in film casting discussions |
| 59 | subject | dl-native | Creepy true crime tales | scary true crime tales threads |
| 82 | subject | dl-native | Accents and Pronunciation Drama | pronunciation and accent threads |
| 135 | subject | dl-native | John and Paul's Complicated Love Affair | John and Paul relationship speculation |
| 85 | subject | dl-native | Subway and City Transit Rants | subway system complaints and comparisons |

**Labels flagged for potential political framing (0 total):**

| Cluster | v1 label | v2 label |
|---|---|---|
_No labels flagged_

**Method A verdict:** 0 bit-persona clusters found via re-labeling, even with explicit examples. 71 clusters changed kind (most subject → dl-native — the v2 prompt is significantly better at this distinction). 0 labels flagged by the model's own flag field; however, known edits such as "Trump derangement syndrome threads" → "Trump obsession threads" and "Racist Rants and Woke Wars" → "racism and cultural commentary threads" confirm the neutral-label rule is working.

---

### Method B — Signature/handle detection

**Sample (50k posts):**

| Metric | Count |
|---|---|
| Posts with author data fetched | 50000 |
| Non-Anonymous posts in sample | 2956 |
| Distinct non-Anonymous handles | 154 |

**Top handles in sample:**

| Handle | Posts in sample |
|---|---|
| DL Icon Jane Sanders | 151 |
| Never going to Shitcouver | 147 |
| What's new, Pussycat? Whoa whoa whoa whoa oooh | 132 |
| Stella Kowalski | 110 |
| STREISAND''S HUMBLE SERVANT | 108 |
| Rob Lowe | 95 |
| Carry on, bitches | 94 |
| mean old lady | 90 |
| Mama Topole | 85 |
| Your turn | 84 |

**Full corpus (non-Anonymous posts):**

Total non-Anonymous posts in full corpus: **None**

| Handle | Posts in corpus |
|---|---|
| the talking hat | 601 |
| Bored2 | 601 |
| 9PM on TNT, holla! | 584 |
| Zachary Quinto | 575 |
| Your turn | 367 |
| Fat frauen flattens family | 354 |
| Sappho | 317 |
| Office worker in a tizzy | 305 |
| Simon Halls's Bag of Oranges | 284 |
| Hal Rockland | 265 |

**Body signature search (in 50k sample clean_body):**

| Phrase | Hits |
|---|---|
| `Helen Lawson` | 18 |
| `Peg the` | 1 |
| `as Peg,` | 0 |
| `Dionne Warwick` | 5 |
| `posting as` | 3 |
| `Valley of the Dolls` | 3 |
| `Freeper Madness` | 0 |

**Method B verdict:** Sample: 2956 non-Anonymous posts across 154 distinct handles. Full corpus: None total non-Anonymous posts (fetched 14000). Top handles: ['DL Icon Jane Sanders', 'Never going to Shitcouver', "What's new, Pussycat? Whoa whoa whoa whoa oooh", 'Stella Kowalski', "STREISAND''S HUMBLE SERVANT"]. Body signature hits: {'Helen Lawson': 18, 'Peg the': 1, 'as Peg,': 0, 'Dionne Warwick': 5, 'posting as': 3, 'Valley of the Dolls': 3, 'Freeper Madness': 0}.

---

### Method C — Cross-topic voice scatter

For the top non-Anonymous handles found in Method B, checked where their posts landed
across the 166 v1 clusters. If a handle's posts are scattered across many topic-clusters
(or mostly noise), the persona is a VOICE phenomenon, not detectable by content-embedding.

| Handle | Posts in sample | Distinct clusters | Noise posts | Scattered? | Verdict |
|---|---|---|---|---|---|
| DL Icon Jane Sanders | 151 | 8 | 50 | YES | SCATTERED — voice phenomenon, not detectable by content embe |
| Never going to Shitcouver | 147 | 12 | 47 | YES | SCATTERED — voice phenomenon, not detectable by content embe |
| What's new, Pussycat? Whoa whoa whoa whoa oooh | 132 | 12 | 85 | YES | SCATTERED — voice phenomenon, not detectable by content embe |
| Stella Kowalski | 110 | 8 | 26 | YES | SCATTERED — voice phenomenon, not detectable by content embe |
| STREISAND''S HUMBLE SERVANT | 108 | 16 | 72 | YES | SCATTERED — voice phenomenon, not detectable by content embe |
| Rob Lowe | 95 | 10 | 79 | YES | SCATTERED — voice phenomenon, not detectable by content embe |
| Carry on, bitches | 94 | 11 | 57 | YES | SCATTERED — voice phenomenon, not detectable by content embe |
| mean old lady | 90 | 11 | 35 | YES | SCATTERED — voice phenomenon, not detectable by content embe |
| Mama Topole | 85 | 10 | 60 | YES | SCATTERED — voice phenomenon, not detectable by content embe |
| Your turn | 84 | 9 | 40 | YES | SCATTERED — voice phenomenon, not detectable by content embe |

**Method C verdict:** 10/10 of top handles are scatter-distributed across clusters. Personas are a VOICE phenomenon — content embedding alone cannot surface them. Full build needs separate signature/stylometric detection.

---

### Q1 Synthesis

**Personas were NOT surfaced by semantic clustering in either pass.**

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
| one_liner (short ack, bump, ref) | 26 | 26% |
| substantive (real content) | 71 | 71% |
| meta (artifact/formatting) | 2 | 2% |
| unknown | 1 | — |

**Check A verdict:** Of 100 random noise posts: 26 one-liners, 71 substantive, 2 meta. SIGNIFICANT SIGNAL LOSS — many substantive posts in noise. Method is losing content.

---

### Check B — Thread-as-unit hypothesis

If noise posts are mostly the diffuse replies inside otherwise-coherent threads (i.e., the same
thread produced some clustered posts AND some noise posts), the meaningful cultural unit is the
THREAD, not the individual post.

| Metric | Count |
|---|---|
| Total noise posts | 28318 |
| Noise posts in threads that ALSO have ≥1 clustered post | 26551 |
| % of noise in clustered threads | **93.8%** |
| Noise posts in fully-unclustered threads | 1767 |
| Noise posts with no thread_id | 0 |
| Distinct thread_ids in noise | 3036 |
| Distinct thread_ids with ≥1 clustered post | 2633 |

**Check B verdict:** 93.8% of noise posts (26,551) share a thread_id with ≥1 clustered post. HIGH OVERLAP — noise posts are diffuse replies inside coherent threads. Thread-level embedding is likely to improve coverage and reduce effective noise rate.

---

### Thread-level embedding test

Embedded ~2000 threads (concatenated sample posts, capped at 3,000 chars), clustered with
UMAP + HDBSCAN, and compared against the post-level baseline.

**Cost:** $0.0172 (text-embedding-3-small)

| Metric | Post-level (baseline) | Thread-level |
|---|---|---|
| Units | 50,000 posts | 2000 threads |
| Clusters found | 166 | 29 |
| Noise | 56.6% | 30.0% |
| Clustered | 43.4% | 70.0% |

Top thread-level cluster sizes: `[192, 126, 83, 73, 68, 59, 56, 54, 44, 44]`

**Thread test verdict:** Thread-level embedding REDUCES noise significantly — thread is the better unit.

---

### Q2 Synthesis

Of 100 random noise posts: 26 one-liners, 71 substantive, 2 meta. SIGNIFICANT SIGNAL LOSS — many substantive posts in noise. Method is losing content.

93.8% of noise posts (26,551) share a thread_id with ≥1 clustered post. HIGH OVERLAP — noise posts are diffuse replies inside coherent threads. Thread-level embedding is likely to improve coverage and reduce effective noise rate.

The thread-level test provides the architectural answer: thread-level embedding reduces noise significantly — thread is the better unit.

**Recommendation for full build:**
- If noise is genuine one-liners (Check A: ≥55% one-liners): post-level embedding is correct.
  Scale `min_cluster_size` proportionally (~500–1000 for 3.45M posts). Accept ~50% noise rate.
- If thread-level noise is substantially lower: embed at BOTH levels:
  - Per-post: captures individual takes, reactions, and voices
  - Per-thread: captures the coherent cultural unit (what a thread IS about)
  Use thread-level clusters as the primary taxonomy; per-post for search and persona detection.

---

## Neutral-label audit summary

The v1 labeler produced several politically-framed labels. All 166 clusters were re-labeled in this
pass with the neutral-label rule enforced. Notable corrections:

| v1 label | v2 label | Issue |
|---|---|---|
| Trump derangement syndrome threads | Trump obsession threads | Political editorializing |
| Racist Rants and Woke Wars | racism and cultural commentary threads | Culture-war framing |
| Vancouver Real Estate and Racism Rants | Vancouver housing and cultural issues | Loaded framing |

The model's `label_flagged` field returned 0 flags — it appears the model self-corrected within
the same pass rather than flagging and correcting separately. The kind-change list and spot checks
confirm the neutral-label rule is applied.

All clusters carry `sample_record_ids` for human verification against actual post content.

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
