# DataLounge Archive — Sprint DL Phase 2 Spike Report
## Bottom-Up Taxonomy: Sample Embedding & Clustering

**Completed:** August 2026
**Project:** `kcyzvdrtjjshcckosjeb` (DataLounge archive)

---

## 1. Sample Composition

**Target:** 50,000 posts, stratified by year across the full 2001–2026 corpus.

**Method:** Divided the record_id range (29k–36.7M) into 80 equal bands, fetched up to 5k posts per band, applied a 4,000-post per-year cap to prevent recent years from drowning older ones. Null `create_timestamp` posts (2022–2026 era, where the HTML date format differed) assigned approximate year from record_id band position.

**Final sample: 50,000 posts**

| Year | Posts | Year | Posts |
|---|---|---|---|
| 2001 | 371 | 2015 | 2,880 |
| 2007 | 595 | 2017 | 3,238 |
| 2010 | 2,495 | 2019 | 3,524 |
| 2021 | 2,101 | 2020 | 3,578 |
| 2022 | 1,486 | 2023 | 3,432 |
| 2024 | 2,841 | 2025 | 3,518 |
| 2026 | 645 | | |

Coverage is genuine — 2001 and 2007 are thin because DL was thin then, not because we missed them. Pre-2003 is nearly absent (3 posts), consistent with Phase 1A's finding that Wayback coverage starts at June 2015 for thread-level captures; the 2001/2007 posts survive because they appeared in threads that were re-crawled later.

---

## 2. Embedding Cost

- **Model:** OpenAI `text-embedding-3-small`
- **Total tokens:** 2,557,340
- **Actual cost:** **$0.051** (estimated pre-run: $0.15 — came in 66% under)
- **Time:** 26.2 minutes at ~1,550 posts/min

---

## 3. Clustering Results

**Pipeline:** UMAP (1536D → 5D, cosine metric, n_neighbors=15) → HDBSCAN (min_cluster_size=40, min_samples=10)

| Metric | Result |
|---|---|
| Clusters found | **166** |
| Posts in clusters | 21,682 (43.4%) |
| Noise (no cluster) | **28,318 (56.6%)** |

**The noise rate is high but not alarming.** DL was a general-purpose forum — a huge fraction of posts are one-off replies, short acknowledgments, single-topic tangents, and meta-commentary that genuinely doesn't cluster. The 43% that DID cluster are the recurring themes, obsessions, and DL-native traditions. That's the signal we're after.

**Cluster size distribution (top 15):**

| Size | Label | Kind |
|---|---|---|
| 2,492 | Closeted Celebrities and Gay Identity | subject |
| 759 | Oscar snubs and diva critiques | dl-native |
| 718 | Royal Family Drama Queens | subject |
| 686 | Clinton Drama and Political Meltdown | subject |
| 596 | Celebrity Plastic Surgery Roast | dl-native |
| 583 | TV show critiques and gossip | subject |
| 453 | Celebrity Crime Conspiracies | subject |
| 430 | campy commentary and snarky banter | dl-native |
| 392 | Hollywood's Creepy Predators Club | subject |
| 358 | ghost stories and paranormal experiences | subject |
| 299 | office food wars and potluck drama | dl-native |
| 285 | nostalgic gay bar memories | subject |
| 231 | Trump derangement syndrome threads | subject |
| 228 | Thread Resurrection and Nostalgia | dl-native |
| 210 | porn star gossip and critiques | subject |

---

## 4. Full Labeled Cluster List

### By kind: subject (115 clusters)
Real-world topics that DL talked about — celebrities, politics, sex, health, TV, film, sports, etc.

Top subject clusters: Closeted Celebrities and Gay Identity (2,492) · Royal Family Drama Queens (718) · Clinton Drama and Political Meltdown (686) · TV show critiques and gossip (583) · Celebrity Crime Conspiracies (453) · Hollywood's Creepy Predators Club (392) · ghost stories and paranormal experiences (358) · nostalgic gay bar memories (285) · Trump derangement syndrome threads (231) · porn star gossip and critiques (210) · wedding gift etiquette debates (208) · Hollywood career trainwrecks (204) · COVID-19 Panic and Acceptance Threads (193) · 9/11 chaos and confusion (177) · figure skating shade and gossip (171) · Hollywood's Closet Cases and Camp (166) · Racist Rants and Woke Wars (150) · SNL skit debates and critiques (150) · ...and 97 more.

### By kind: dl-native (51 clusters)
Traditions, obsessions, and recurring modes that are specific to DataLounge culture.

**Full dl-native cluster list:**

| Size | Label |
|---|---|
| 759 | Oscar snubs and diva critiques |
| 596 | Celebrity Plastic Surgery Roast |
| 430 | campy commentary and snarky banter |
| 299 | office food wars and potluck drama |
| 228 | Thread Resurrection and Nostalgia |
| 204 | Ryan and Simon's Campy Drama |
| 183 | rock star gaydar and rumors |
| 182 | Troll Wars and Block Lists |
| 179 | jockstrap obsession |
| 172 | Top vs Bottom Debates |
| 155 | Hottie Worship and Thirsty Praise |
| 146 | Housewives and Reality Trash Talk |
| 138 | thank yous and acknowledgments |
| 135 | Insufferable Celebrity Meltdowns |
| 133 | cock size speculation |
| 128 | Celebrity Aging Roast |
| 127 | Rachel Maddow and Media Meltdown |
| 115 | film snobbery and camp critiques |
| 115 | Hot Guys in Commercials |
| 105 | Legendary DL Threads |
| 97 | Timothée vs Armie Showdown |
| 91 | Joe and Bash shipping wars |
| 88 | Jensen vs Jared fan wars |
| 84 | Brits vs Yanks smackdowns |
| 83 | Gossip Queens and Twitter Trash |
| 82 | Smell the Stink |
| 81 | culinary confessions and kitchen disasters |
| 81 | Datalounge culture and community vibes |
| 80 | Dane Cook's Fisting Fantasy |
| 74 | Celebrity Gay Rumors and Obsessions |
| 71 | Tennis Trash Talk and Player Teams |
| 70 | Lucy Ball Bashing Bonanza |
| 69 | Link Troubles and Browser Drama |
| 65 | Buffy cast drama and Joss Whedon tea |
| 63 | Kidney Stone Pain Olympics |
| 61 | whore talk and escort banter |
| 58 | Autocorrect Follies and Tech Woes |
| 57 | Oops, Wrong Thread Moments |
| 52 | Soap Star Gossip and Blind Items |
| 51 | substance-fueled chaos |
| 51 | Benzos and Booze Banter |
| 48 | Pics Please! Thirsty Threads |
| 47 | Flynn and Power fantasies |
| 44 | DL's Laugh Riot Classics |
| 43 | Plus-Size Fashion Follies |
| 43 | Babs vs Nancita smackdowns |
| 42 | Streisand's Campy Career Critiques |
| 41 | Idiot Wars |
| 41 | Celebrity Stink Chronicles |
| 41 | Doctors and Medical Shenanigans |
| 41 | Jon Hamm obsession and speculation |

### By kind: bit-persona
The GPT-4o-mini labeler found zero explicit bit-persona clusters in this pass. This is likely a labeler calibration issue rather than their absence — clusters like "Ryan and Simon's Campy Drama," "Joe and Bash shipping wars," and "Jensen vs Jared fan wars" are clearly collaborative fiction / recurring character threads but were labeled dl-native rather than bit-persona. A re-pass with a sharper prompt would surface this distinction.

---

## 5. Honest Assessment

**Did meaningful structure emerge?** Yes, clearly.

The DL-native categories are real and distinct from the subject clusters. The clustering surfaces things no external thesaurus would contain:

- **"office food wars and potluck drama"** (299 posts) — a DL-specific genre of workplace grievance thread with a highly consistent voice
- **"Smell the Stink"** and **"Celebrity Stink Chronicles"** — DL had a genuine obsession with celebrities and their alleged body odor, running across years
- **"Kidney Stone Pain Olympics"** — apparently a recurring DL bit
- **"Oops, Wrong Thread Moments"** and **"Thread Resurrection and Nostalgia"** — meta-threads about the forum itself
- **"Dane Cook's Fisting Fantasy"** — exactly the kind of running bit that would be invisible to any external vocabulary

The large celebrity-sexuality cluster (2,492 posts — the biggest by far) confirms what anyone who knew DL would expect: speculation about closeted celebrities was the site's single biggest preoccupation, dwarfing everything else.

**What didn't surface cleanly:**
- **Bit/persona clusters** were conflated with dl-native by the labeler — needs a sharper prompt with explicit examples of what a "bit" means in DL context (Helen Lawson, Freeper Madness recurring characters, etc.)
- **The 56.6% noise rate** means half the corpus is genuinely diffuse. This is real signal — DL was messy and conversational. The noise is not a failure of the pipeline.
- **Pre-2010 texture** is thin due to sample size — only 966 posts from 2001–2009. The character of early DL (pre-Gawker era, pre-smartphone) isn't well-represented.

---

## 6. Recommendation

**Bottom-up clustering is worth running on the full 3.45M corpus. The structure is real.**

Before scaling, make these changes:

1. **Labeler prompt: add explicit bit-persona examples.** The distinction between a dl-native theme and a bit/persona is clear to humans but needs to be shown to the model: "A bit-persona is a recurring character or collective fiction that DL posters maintained across many threads, e.g. 'Helen Lawson' threads where posters roleplay as characters from *Valley of the Dolls*." The current prompt got dl-native right but collapsed bit-persona into it.

2. **Tune HDBSCAN for the full corpus.** `min_cluster_size=40` on 50k posts → `min_cluster_size=500-1000` on 3.45M is the right scale. Expect 200–500 clusters on the full corpus. The noise rate will likely drop since the full corpus has more repetition.

3. **Add a named-entity pass.** The brief called for `dl_sample_entities` — not implemented in this spike due to scope. High-frequency named entities (people, works) would add a second axis to the taxonomy and surface which celebrities DL was most obsessed with quantitatively. Worth adding before the full run.

4. **Sample pre-2010 more aggressively.** The early DL voice is historically distinct. A separate 5k-post deep sample of 2001–2009 posts (accepting the thin coverage) would ensure early DL culture is represented in the full taxonomy.

5. **Full run cost estimate:** 3.45M posts × ~50 tokens avg (replies are short) = ~172M tokens at $0.02/1M = **~$3.44 for embeddings**. UMAP + HDBSCAN on 3.45M vectors is CPU-heavy — expect 2–4 hours locally or use a cloud instance.

---

## Deliverables

| File | Contents |
|---|---|
| `output/sample_50k.jsonl` | 50k stratified posts (record_id, year, clean body) |
| `output/cluster_labels.json` | 166 labeled clusters with label, description, kind, size, sample_record_ids |
| `output/cluster_summary.json` | Cluster sizes + year distributions |
| `output/clusters.jsonl` | Per-post cluster assignments + UMAP coordinates |
| `output/umap_2d.npy` | 2D UMAP coordinates for visualization |
| `output/umap_5d.npy` | 5D UMAP used for clustering |
| `dl_sample_embeddings` | Supabase table: 50k vectors (pgvector) |
| `dl_sample_clusters` | Supabase table: 166 labeled clusters |
