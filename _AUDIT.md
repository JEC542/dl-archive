# `_AUDIT.md` — datalounge-archive inventory (Phase 1, read-only)

Generated for the dl-archive reorg brief. **Nothing was moved, renamed, or deleted.**

- Root: `~/datalounge-archive/`
- Files: **175** across 3 directories (`output/`, `reading/`, root)
- Total size: **4.7 GB** — but see §4: one file is 4.6 GB and cannot go to GitHub

## 5. Git status (answering that item first — it shapes everything)

| | |
|---|---|
| Is a git repo | **yes**, branch `main` |
| Remote | **none set** — no origin, nothing has ever been pushed |
| Commits | **1** (`e7177a2 init`) |
| Tracked files | **2** — `.gitignore`, `README.md` |
| Untracked | **173 of 175 files** — essentially the entire body of work is uncommitted |
| `.gitignore` | covers `__pycache__/`, `*.pyc`, `.env`, `/tmp/` |

> The whole archive is one `git add` away from existing in history for the first time. Nothing is currently protected by version control.

## 4. SENSITIVE — must not reach a public repo

### 4a. Hard secrets (1 file)

| File | Contents | Status |
|---|---|---|
| `.env` | `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY` (JWT), `OPENAI_API_KEY` (`sk-proj-…`) | **already gitignored** ✅ |

I verified no JWT or `sk-` key literal appears anywhere outside `.env`. ✅

### 4b. Supabase project ref — the real exposure risk (46 files)

The literal project ref **`kcyzvdrtjjshcckosjeb`** is hardcoded in **46 files**: every pipeline script (as an `assert` guard), 3 canonical `.md` docs, 3 `.sql` files, and ~15 run logs which also embed full REST URLs like `https://<ref>.supabase.co/rest/v1/dl_raw_posts?select=…`.

This is not a credential — it cannot be used without the key — but publishing it names the project and its table structure to anyone who reads the repo. **Decision needed:** scrub to an env-var placeholder, or accept publishing it.

### 4c. Third-party content (judgment call, not a leak)

The 44 thread dumps reproduce roughly **150,000 DataLounge posts verbatim**, including 3 files carrying `datalounge.com/thread/...` permalinks. Public forum content, authored by others, ~97% pseudonymous. Flagging because a *public* repo republishes it at scale — your call, not mine.

### 4d. Too large for GitHub

- `output/spike_pass4b_scratch.db` — **4.6 GB**, far over GitHub's 100 MB file limit. Plus its `-shm`/`-wal` siblings. Must be gitignored or moved out.

## 3. Duplicates and version chains

| Chain | Files (oldest → newest by mtime) | Newest |
|---|---|---|
| author_pull stdout | `spike_author_pull_stdout.log` (2026-08-20) → `spike_author_pull_stdout2.log` (2026-08-20) → `spike_author_pull_stdout3.log` (2026-08-20) | **`spike_author_pull_stdout3.log`** |
| blue_pull stdout | `spike_blue_pull_stdout.log` (2026-08-20) → `spike_blue_pull_stdout2.log` (2026-08-20) | **`spike_blue_pull_stdout2.log`** |
| peg_venue stdout | `spike_peg_venue_stdout.log` (2026-08-20) → `spike_peg_venue_stdout2.log` (2026-08-20) | **`spike_peg_venue_stdout2.log`** |
| pass4b rescore scripts | `spike_pass4b_rescore.py` (2026-08-19) → `spike_pass4b_rescore2.py` (2026-08-19) → `spike_pass4b_rescore3.py` (2026-08-19) | **`spike_pass4b_rescore3.py`** |
| spike_pass3 scripts | `spike_pass3.py` (2026-08-19) → `spike_pass3b.py` (2026-08-19) | **`spike_pass3b.py`** |
| cluster labels | `cluster_labels.json` (2026-08-18) → `cluster_labels_v2.json` (2026-08-18) | **`cluster_labels_v2.json`** |
| tennis nickname candidates | `tennis_nickname_candidates.tsv` (2026-08-21) → `tennis_nickname_candidates_v2.tsv` (2026-08-21) | **`tennis_nickname_candidates_v2.tsv`** |
| thread 35234024 dump | `thread_35234024.txt` (2026-08-20) → `thread_35234024_clean.txt` (2026-08-20) | **`thread_35234024_clean.txt`** |
| thread 25212004 (SAME THREAD, 2 filenames) | `thread_25212004_full.txt` (2026-08-21) → `spine_christmas_25212004.txt` (2026-08-21) | **`spine_christmas_25212004.txt`** |
| schema DDL (keep all — deltas matter) | `setup.sql` (2026-08-15) → `setup_phase2.sql` (2026-08-18) → `setup_reparse.sql` (2026-08-18) | **`setup_reparse.sql`** |

**Note the one true content duplicate:** `output/thread_25212004_full.txt` and `output/spine_christmas_25212004.txt` are the *same thread pulled twice* under two naming schemes. Everything else in that table is a genuine version chain (later run supersedes earlier), not redundant content.

Also worth knowing: `output/candidate_field_profile.tsv` and `output/coinage_cooccurrence.tsv` were each **overwritten in place** by later re-runs. The superseded versions no longer exist on disk — there is no v1 to archive.

## 1–2. Full inventory

### Canonical docs (root) (7)

| path | size | modified | what it is |
|---|---|---|---|
| `DL_PERSONA_SPIKE.md` | 12.3 KB | 2026-08-19 17:00 | canonical doc — persona/character spike writeup |
| `DL_TIMESTAMP_REPARSE.md` | 5.9 KB | 2026-08-19 08:03 | canonical doc — Phase 3 timestamp/reply_position reparse report |
| `README.md` | 21 B | 2026-08-15 14:31 | repo readme — 21 bytes, effectively a stub |
| `SCRAPER_LEARNINGS.md` | 6.2 KB | 2026-08-16 15:37 | canonical doc — scraper methodology lessons |
| `SPRINT_DL_PHASE1_REPORT.md` | 6.5 KB | 2026-08-18 08:54 | canonical doc — Phase 1 sprint report |
| `SPRINT_DL_PHASE2.5_DIAGNOSIS.md` | 14.0 KB | 2026-08-18 15:49 | canonical doc — Phase 2.5 diagnosis |
| `SPRINT_DL_PHASE2_SPIKE.md` | 10.5 KB | 2026-08-18 15:12 | canonical doc — Phase 2 spike |

### Schema / DDL (3)

| path | size | modified | what it is |
|---|---|---|---|
| `setup.sql` | 1.0 KB | 2026-08-15 15:05 | schema/DDL — initial dl_raw_posts + manifest |
| `setup_phase2.sql` | 1.1 KB | 2026-08-18 13:04 | schema/DDL — phase 2 sample/cluster/embedding tables |
| `setup_reparse.sql` | 315 B | 2026-08-18 18:16 | schema/DDL — adds reply_position column |

### Scripts (root) (30)

| path | size | modified | what it is |
|---|---|---|---|
| `phase1a_cdx.py` | 6.7 KB | 2026-08-15 14:32 | script — pipeline/spike |
| `phase1b_scrape.py` | 17.7 KB | 2026-08-16 15:37 | script — pipeline/spike |
| `phase25_handles.py` | 14.9 KB | 2026-08-18 15:31 | script — pipeline/spike |
| `phase25_noise.py` | 12.8 KB | 2026-08-18 15:32 | script — pipeline/spike |
| `phase25_relabel.py` | 11.0 KB | 2026-08-18 15:30 | script — pipeline/spike |
| `phase25_report.py` | 16.4 KB | 2026-08-18 15:34 | script — pipeline/spike |
| `phase25_thread_embed.py` | 13.3 KB | 2026-08-18 15:33 | script — pipeline/spike |
| `phase2_cluster.py` | 7.3 KB | 2026-08-18 13:05 | script — pipeline/spike |
| `phase2_embed.py` | 6.8 KB | 2026-08-18 13:05 | script — pipeline/spike |
| `phase2_label.py` | 7.6 KB | 2026-08-18 13:59 | script — pipeline/spike |
| `phase2_sample.py` | 6.8 KB | 2026-08-18 13:12 | script — pipeline/spike |
| `phase3_reparse.py` | 14.2 KB | 2026-08-18 18:17 | script — pipeline/spike |
| `phase3_report.py` | 11.5 KB | 2026-08-18 18:18 | script — pipeline/spike |
| `recheck_cdx.py` | 7.7 KB | 2026-08-15 15:06 | script — pipeline/spike |
| `run_health_watchdog.py` | 6.3 KB | 2026-08-20 08:36 | script — pipeline/spike |
| `spike_author_pull.py` | 19.8 KB | 2026-08-20 11:33 | script — pipeline/spike |
| `spike_blue_pull.py` | 14.1 KB | 2026-08-20 12:31 | script — pipeline/spike |
| `spike_classify.py` | 14.9 KB | 2026-08-19 11:01 | script — pipeline/spike |
| `spike_pass1.py` | 5.9 KB | 2026-08-19 11:08 | script — pipeline/spike |
| `spike_pass2.py` | 5.0 KB | 2026-08-19 10:59 | script — pipeline/spike |
| `spike_pass3.py` | 7.6 KB | 2026-08-19 12:58 | script — pipeline/spike |
| `spike_pass3b.py` | 4.4 KB | 2026-08-19 12:58 | script — pipeline/spike |
| `spike_pass4.py` | 11.7 KB | 2026-08-19 11:00 | script — pipeline/spike |
| `spike_pass4b.py` | 26.6 KB | 2026-08-19 18:51 | script — pipeline/spike |
| `spike_pass4b_rescore.py` | 4.4 KB | 2026-08-19 21:22 | script — pipeline/spike |
| `spike_pass4b_rescore2.py` | 15.3 KB | 2026-08-19 21:27 | script — pipeline/spike |
| `spike_pass4b_rescore3.py` | 13.5 KB | 2026-08-19 21:31 | script — pipeline/spike |
| `spike_peg_venue.py` | 21.5 KB | 2026-08-20 13:39 | script — pipeline/spike |
| `spike_report.py` | 12.6 KB | 2026-08-19 11:03 | script — pipeline/spike |
| `spike_seeded.py` | 27.6 KB | 2026-08-20 08:37 | script — pipeline/spike |

### reading/ (2)

| path | size | modified | what it is |
|---|---|---|---|
| `reading/read.py` | 23.1 KB | 2026-08-20 12:34 | script — reading-queue CLI over reading.sqlite |
| `reading/reading.sqlite` | 36.9 KB | 2026-08-20 16:37 | local DB — reading_queue + reading_verdict tables (36 KB) |

### Registries & analysis TSVs (12)

| path | size | modified | what it is |
|---|---|---|---|
| `output/candidate_field_profile.tsv` | 33.7 KB | 2026-08-21 09:14 | DATA — registry/analysis TSV |
| `output/candidate_glossary_fingerprint.tsv` | 591.6 KB | 2026-08-20 23:30 | DATA — registry/analysis TSV |
| `output/character_candidates_addendum.tsv` | 3.0 KB | 2026-08-21 09:14 | DATA — registry/analysis TSV |
| `output/character_candidates_bodytext.tsv` | 2.6 MB | 2026-08-21 06:24 | DATA — registry/analysis TSV |
| `output/coinage_cooccurrence.tsv` | 107.9 KB | 2026-08-21 10:44 | DATA — registry/analysis TSV |
| `output/dl_glossary_seed.tsv` | 52.0 KB | 2026-08-20 18:54 | DATA — registry/analysis TSV |
| `output/folk_vocab_registry_seed.tsv` | 24.1 KB | 2026-08-21 12:29 | DATA — registry/analysis TSV |
| `output/names_census.tsv` | 473.5 KB | 2026-08-21 07:33 | DATA — registry/analysis TSV |
| `output/template_slot_fillers.tsv` | 1.1 KB | 2026-08-21 07:33 | DATA — registry/analysis TSV |
| `output/tennis_nickname_candidates.tsv` | 13.2 KB | 2026-08-21 06:56 | DATA — registry/analysis TSV |
| `output/tennis_nickname_candidates_v2.tsv` | 112.2 KB | 2026-08-21 09:13 | DATA — registry/analysis TSV |
| `output/token_concentration.tsv` | 682.2 KB | 2026-08-21 09:14 | DATA — registry/analysis TSV |

### Pulled thread dumps (46)

| path | size | modified | what it is |
|---|---|---|---|
| `output/glossary_thread_23349435.txt` | 49.3 KB | 2026-08-20 18:47 | DATA — pulled thread dump (verbatim posts) |
| `output/glossary_thread_27389815.txt` | 31.5 KB | 2026-08-20 18:47 | DATA — pulled thread dump (verbatim posts) |
| `output/glossary_thread_28420589.txt` | 14.0 KB | 2026-08-20 18:56 | DATA — pulled thread dump (verbatim posts) |
| `output/glossary_thread_28830852.txt` | 83.2 KB | 2026-08-20 18:47 | DATA — pulled thread dump (verbatim posts) |
| `output/glossary_thread_29469752.txt` | 17.1 KB | 2026-08-20 18:47 | DATA — pulled thread dump (verbatim posts) |
| `output/glossary_thread_32533798.txt` | 24.4 KB | 2026-08-20 18:47 | DATA — pulled thread dump (verbatim posts) |
| `output/glossary_thread_34499416.txt` | 26.0 KB | 2026-08-20 18:47 | DATA — pulled thread dump (verbatim posts) |
| `output/glossary_thread_35116392.txt` | 18.5 KB | 2026-08-20 18:47 | DATA — pulled thread dump (verbatim posts) |
| `output/glossary_thread_35812571.txt` | 21.8 KB | 2026-08-20 18:47 | DATA — pulled thread dump (verbatim posts) |
| `output/glossary_thread_36251504.txt` | 100.1 KB | 2026-08-20 18:47 | DATA — pulled thread dump (verbatim posts) |
| `output/glossary_thread_36272680.txt` | 11.6 KB | 2026-08-20 18:54 | DATA — pulled thread dump (verbatim posts) |
| `output/glossary_thread_36555256.txt` | 4.8 KB | 2026-08-20 18:47 | DATA — pulled thread dump (verbatim posts) |
| `output/glossary_thread_36585717.txt` | 4.4 KB | 2026-08-20 18:54 | DATA — pulled thread dump (verbatim posts) |
| `output/glossary_thread_36594766.txt` | 29.9 KB | 2026-08-20 18:47 | DATA — pulled thread dump (verbatim posts) |
| `output/spine_911_29058.txt` | 107.0 KB | 2026-08-21 08:32 | DATA — pulled thread dump (verbatim posts) |
| `output/spine_blinditem_25976605.txt` | 56.5 KB | 2026-08-21 08:38 | DATA — pulled thread dump (verbatim posts) |
| `output/spine_christmas_25212004.txt` | 96.9 KB | 2026-08-21 08:38 | DATA — pulled thread dump (verbatim posts) |
| `output/spine_death_16793887.txt` | 170.4 KB | 2026-08-21 08:38 | DATA — pulled thread dump (verbatim posts) |
| `output/spine_tennis_032_22534091.txt` | 165.2 KB | 2026-08-21 09:11 | DATA — pulled thread dump (verbatim posts) |
| `output/spine_tennis_077_28660645.txt` | 83.8 KB | 2026-08-21 09:11 | DATA — pulled thread dump (verbatim posts) |
| `output/spine_tennis_099_29329540.txt` | 80.2 KB | 2026-08-21 09:11 | DATA — pulled thread dump (verbatim posts) |
| `output/spine_tennis_105_30047580.txt` | 107.2 KB | 2026-08-21 09:11 | DATA — pulled thread dump (verbatim posts) |
| `output/spine_tennis_120_30996597.txt` | 127.9 KB | 2026-08-21 09:11 | DATA — pulled thread dump (verbatim posts) |
| `output/spine_tennis_138_32325761.txt` | 103.7 KB | 2026-08-21 09:11 | DATA — pulled thread dump (verbatim posts) |
| `output/spine_tennis_148_32968566.txt` | 97.2 KB | 2026-08-21 09:11 | DATA — pulled thread dump (verbatim posts) |
| `output/spine_tennis_156_33437377.txt` | 103.4 KB | 2026-08-21 09:11 | DATA — pulled thread dump (verbatim posts) |
| `output/spine_tennis_162_33929540.txt` | 97.2 KB | 2026-08-21 09:11 | DATA — pulled thread dump (verbatim posts) |
| `output/spine_tennis_170_34513117.txt` | 79.5 KB | 2026-08-21 09:11 | DATA — pulled thread dump (verbatim posts) |
| `output/spine_tennis_178_35205031.txt` | 88.0 KB | 2026-08-21 09:11 | DATA — pulled thread dump (verbatim posts) |
| `output/spine_tennis_184_35589912.txt` | 79.5 KB | 2026-08-21 09:11 | DATA — pulled thread dump (verbatim posts) |
| `output/thread_23046964_full.txt` | 199.9 KB | 2026-08-21 06:55 | DATA — pulled thread dump (verbatim posts) |
| `output/thread_23343558_first250.txt` | 48.3 KB | 2026-08-20 16:38 | DATA — pulled thread dump (verbatim posts) |
| `output/thread_25212004_full.txt` | 96.9 KB | 2026-08-21 06:55 | DATA — pulled thread dump (verbatim posts) |
| `output/thread_30080322_full.txt` | 134.3 KB | 2026-08-21 06:55 | DATA — pulled thread dump (verbatim posts) |
| `output/thread_31929408_first250.txt` | 59.9 KB | 2026-08-20 16:57 | DATA — pulled thread dump (verbatim posts) |
| `output/thread_31951356_full.txt` | 172.7 KB | 2026-08-21 06:55 | DATA — pulled thread dump (verbatim posts) |
| `output/thread_33763010_full.txt` | 109.6 KB | 2026-08-21 06:55 | DATA — pulled thread dump (verbatim posts) |
| `output/thread_34276760_full.txt` | 87.1 KB | 2026-08-21 06:55 | DATA — pulled thread dump (verbatim posts) |
| `output/thread_34549144_full.txt` | 94.7 KB | 2026-08-21 06:55 | DATA — pulled thread dump (verbatim posts) |
| `output/thread_35234024.txt` | 110.2 KB | 2026-08-20 15:29 | DATA — pulled thread dump (verbatim posts) |
| `output/thread_35234024_clean.txt` | 68.7 KB | 2026-08-20 15:51 | DATA — pulled thread dump (verbatim posts) |
| `output/thread_35835050_full.txt` | 96.0 KB | 2026-08-21 06:55 | DATA — pulled thread dump (verbatim posts) |
| `output/thread_35851678_full.txt` | 86.5 KB | 2026-08-21 06:55 | DATA — pulled thread dump (verbatim posts) |
| `output/thread_clusters.jsonl` | 229.2 KB | 2026-08-18 15:47 | intermediate/result data |
| `output/thread_embed.log` | 1.9 KB | 2026-08-18 15:47 | run log — regenerable (many contain project ref/URLs) |
| `output/thread_summary.json` | 4.5 KB | 2026-08-18 15:47 | intermediate/result data |

### Generated reports & indexes (10)

| path | size | modified | what it is |
|---|---|---|---|
| `output/blue_all_deployments.txt` | 87.6 KB | 2026-08-20 18:22 | output — other |
| `output/briefA_thread_index.txt` | 62.0 KB | 2026-08-21 06:54 | output — other |
| `output/heartstopper_map.txt` | 10.0 KB | 2026-08-20 16:24 | output — other |
| `output/i_like_blue_origin_drift.txt` | 12.9 KB | 2026-08-20 18:02 | output — other |
| `output/jessup_map.txt` | 15.6 KB | 2026-08-20 16:38 | output — other |
| `output/ods_expansion_hunt.txt` | 8.4 KB | 2026-08-21 10:56 | output — other |
| `output/spike_author_pull_report.md` | 4.2 KB | 2026-08-20 15:33 | generated report (contains project ref) |
| `output/spike_blue_pull_report.md` | 1.3 KB | 2026-08-20 16:37 | generated report (contains project ref) |
| `output/spike_pass4b_report.md` | 22.5 KB | 2026-08-19 21:31 | generated report (contains project ref) |
| `output/spike_seeded_report.md` | 19.3 KB | 2026-08-20 10:19 | generated report (contains project ref) |

### Run logs (25)

| path | size | modified | what it is |
|---|---|---|---|
| `output/cluster.log` | 2.4 KB | 2026-08-18 13:44 | run log — regenerable (many contain project ref/URLs) |
| `output/embed.log` | 3.7 KB | 2026-08-18 13:40 | run log — regenerable (many contain project ref/URLs) |
| `output/handles.log` | 4.2 KB | 2026-08-18 15:40 | run log — regenerable (many contain project ref/URLs) |
| `output/label.log` | 21.8 KB | 2026-08-18 14:07 | run log — regenerable (many contain project ref/URLs) |
| `output/noise.log` | 1.5 KB | 2026-08-18 15:44 | run log — regenerable (many contain project ref/URLs) |
| `output/phase2_pipeline.log` | 124 B | 2026-08-18 13:44 | run log — regenerable (many contain project ref/URLs) |
| `output/recheck.log` | 1.8 KB | 2026-08-18 12:14 | run log — regenerable (many contain project ref/URLs) |
| `output/relabel.log` | 21.4 KB | 2026-08-18 15:44 | run log — regenerable (many contain project ref/URLs) |
| `output/reparse.log` | 22.5 KB | 2026-08-19 07:58 | run log — regenerable (many contain project ref/URLs) |
| `output/scrape.log` | 280.6 KB | 2026-08-19 12:12 | run log — regenerable (many contain project ref/URLs) |
| `output/spike_author_pull_stdout.log` | 10.2 KB | 2026-08-20 13:58 | run log — regenerable (many contain project ref/URLs) |
| `output/spike_author_pull_stdout2.log` | 2.9 KB | 2026-08-20 13:58 | run log — regenerable (many contain project ref/URLs) |
| `output/spike_author_pull_stdout3.log` | 2.1 KB | 2026-08-20 15:33 | run log — regenerable (many contain project ref/URLs) |
| `output/spike_blue_pull_stdout.log` | 5.3 KB | 2026-08-20 13:58 | run log — regenerable (many contain project ref/URLs) |
| `output/spike_blue_pull_stdout2.log` | 5.7 KB | 2026-08-20 16:37 | run log — regenerable (many contain project ref/URLs) |
| `output/spike_classify.log` | 15.5 KB | 2026-08-19 16:57 | run log — regenerable (many contain project ref/URLs) |
| `output/spike_pass1.log` | 3.9 KB | 2026-08-19 11:38 | run log — regenerable (many contain project ref/URLs) |
| `output/spike_pass2.log` | 1.0 KB | 2026-08-19 12:54 | run log — regenerable (many contain project ref/URLs) |
| `output/spike_pass3.log` | 1.4 KB | 2026-08-19 12:59 | run log — regenerable (many contain project ref/URLs) |
| `output/spike_pass4.log` | 7.4 KB | 2026-08-19 15:09 | run log — regenerable (many contain project ref/URLs) |
| `output/spike_pass4b_rescore.log` | 5.2 KB | 2026-08-19 21:24 | run log — regenerable (many contain project ref/URLs) |
| `output/spike_pass4b_stdout.log` | 5.5 KB | 2026-08-19 21:05 | run log — regenerable (many contain project ref/URLs) |
| `output/spike_peg_venue_stdout.log` | 1.4 KB | 2026-08-20 13:59 | run log — regenerable (many contain project ref/URLs) |
| `output/spike_peg_venue_stdout2.log` | 7.5 KB | 2026-08-20 17:13 | run log — regenerable (many contain project ref/URLs) |
| `output/spike_seeded_stdout.log` | 14.7 KB | 2026-08-20 10:19 | run log — regenerable (many contain project ref/URLs) |

### Checkpoints (10)

| path | size | modified | what it is |
|---|---|---|---|
| `output/reparse_checkpoint.json` | 240 B | 2026-08-18 21:03 | run checkpoint — resumable state, regenerable |
| `output/spike_author_pull_checkpoint.json` | 1.8 KB | 2026-08-20 15:33 | run checkpoint — resumable state, regenerable |
| `output/spike_blue_pull_checkpoint.json` | 128.7 KB | 2026-08-20 16:37 | run checkpoint — resumable state, regenerable |
| `output/spike_classify_checkpoint.json` | 90.9 KB | 2026-08-19 16:57 | run checkpoint — resumable state, regenerable |
| `output/spike_pass1_checkpoint.json` | 240.0 KB | 2026-08-19 11:38 | run checkpoint — resumable state, regenerable |
| `output/spike_pass3_checkpoint.json` | 345 B | 2026-08-19 12:57 | run checkpoint — resumable state, regenerable |
| `output/spike_pass4_checkpoint.json` | 65 B | 2026-08-19 15:08 | run checkpoint — resumable state, regenerable |
| `output/spike_pass4b_checkpoint.json` | 72 B | 2026-08-19 20:59 | run checkpoint — resumable state, regenerable |
| `output/spike_peg_venue_checkpoint.json` | 215.9 KB | 2026-08-20 17:13 | run checkpoint — resumable state, regenerable |
| `output/spike_seeded_checkpoint.json` | 182.8 KB | 2026-08-20 10:19 | run checkpoint — resumable state, regenerable |

### Intermediate data (26)

| path | size | modified | what it is |
|---|---|---|---|
| `output/cdx_raw.json` | 9.3 MB | 2026-08-18 12:14 | intermediate/result data |
| `output/cluster_labels.json` | 144.3 KB | 2026-08-18 14:07 | intermediate/result data |
| `output/cluster_labels_v2.json` | 159.3 KB | 2026-08-18 15:44 | intermediate/result data |
| `output/cluster_summary.json` | 138.1 KB | 2026-08-18 13:44 | intermediate/result data |
| `output/clusters.jsonl` | 5.0 MB | 2026-08-18 13:44 | intermediate/result data |
| `output/coverage_report.json` | 451 B | 2026-08-15 14:32 | intermediate/result data |
| `output/handles_report.json` | 10.7 KB | 2026-08-18 15:40 | intermediate/result data |
| `output/noise_sample.json` | 29.5 KB | 2026-08-18 15:44 | intermediate/result data |
| `output/noise_summary.json` | 934 B | 2026-08-18 15:44 | intermediate/result data |
| `output/relabel_summary.json` | 14.7 KB | 2026-08-18 15:44 | intermediate/result data |
| `output/sample_50k.jsonl` | 17.4 MB | 2026-08-18 13:13 | intermediate/result data |
| `output/spike_author_pull.json` | 2.5 KB | 2026-08-20 15:33 | intermediate/result data |
| `output/spike_blue_pull.json` | 152.2 KB | 2026-08-20 16:37 | intermediate/result data |
| `output/spike_classify.json` | 109.7 KB | 2026-08-19 16:57 | intermediate/result data |
| `output/spike_pass1_authors.json` | 343.7 KB | 2026-08-19 11:38 | intermediate/result data |
| `output/spike_pass2_templates.json` | 79.3 KB | 2026-08-19 12:54 | intermediate/result data |
| `output/spike_pass3_body.json` | 8.4 KB | 2026-08-19 12:59 | intermediate/result data |
| `output/spike_pass4_phrases.json` | 147.4 KB | 2026-08-19 15:09 | intermediate/result data |
| `output/spike_pass4b_phrases.json` | 74.0 KB | 2026-08-19 21:27 | intermediate/result data |
| `output/spike_pass4b_scratch.db` | 4.6 GB | 2026-08-19 21:24 | intermediate — sqlite scratch DB |
| `output/spike_pass4b_scratch.db-shm` | 32.8 KB | 2026-08-20 15:20 | intermediate — sqlite scratch DB |
| `output/spike_pass4b_scratch.db-wal` | 0 B | 2026-08-19 21:24 | intermediate — sqlite scratch DB |
| `output/spike_peg_venue.json` | 220.4 KB | 2026-08-20 17:13 | intermediate/result data |
| `output/spike_seeded.json` | 22.8 KB | 2026-08-20 10:19 | intermediate/result data |
| `output/umap_2d.npy` | 400.1 KB | 2026-08-18 13:44 | intermediate — UMAP embedding array |
| `output/umap_5d.npy` | 1.0 MB | 2026-08-18 13:44 | intermediate — UMAP embedding array |

### Other / root (4)

| path | size | modified | what it is |
|---|---|---|---|
| `.DS_Store` | 6.1 KB | 2026-08-21 12:27 | macOS finder metadata — junk, exclude |
| `.env` | 480 B | 2026-08-18 13:01 | SECRET — Supabase URL + service-role key + OpenAI key |
| `.gitignore` | 30 B | 2026-08-15 14:31 | git ignore rules (already covers .env) |
| `weekly_recheck.sh` | 3.5 KB | 2026-08-18 12:14 | shell — weekly CDX recheck cron wrapper |

## 6. Ambiguous — needs your classification

1. **Which root `.md` files are canonical vs superseded.** There are 6 sprint/spike docs (`SPRINT_DL_PHASE1_REPORT`, `SPRINT_DL_PHASE2_SPIKE`, `SPRINT_DL_PHASE2.5_DIAGNOSIS`, `DL_PERSONA_SPIKE`, `DL_TIMESTAMP_REPARSE`, `SCRAPER_LEARNINGS`). They read as a chronological sprint record, not a version chain — none obviously supersedes another. The brief's target has no `sprints/` folder. Do they become `canonical/`, `_archive/`, or a new `sprints/` dir?
2. **No file matches `methodology-playbook.md` or `taxonomy.md`.** Closest to a playbook is `SCRAPER_LEARNINGS.md`. **There is no taxonomy-consolidation doc anywhere in this tree** — the brief assumed one exists to rename. It may live only chat-side.
3. **`memory-additions.tsv` (129-row log): NOT PRESENT LOCALLY.** No `.xlsx` exists anywhere in the tree — `DL_adjudication_worksheet.xlsx` is chat-sandbox-only. Per the brief this is the create-header-plus-TODO case; you must export it once from the chat side.
4. **No `cc-brief-*` files exist locally** — the brief's `briefs/` move has no source files. All CC briefs have lived in chat, not on disk.
5. **Do run logs and checkpoints belong in a public repo at all?** 26 logs + 10 checkpoints are regenerable byproducts, and the logs are the main carrier of the project-ref/URL exposure in §4b. My inclination is `_archive/` or gitignore, but that's a call for you.
6. **`output/spike_peg_venue.json` exists but there is no `spike_peg_venue_report.md`** — that run crashed writing its report (the null-timestamp bug) and was never re-run. The data is intact; the report was never generated.
7. **`README.md` is 21 bytes** — a stub. The brief wants it to become the read-me-first pointer, so it'll be rewritten wholesale rather than moved.

