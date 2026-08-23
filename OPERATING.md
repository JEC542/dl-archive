# DataLounge Archive — OPERATING MANUAL
_Companion to `STATUS.md`. This file changes rarely: it's HOW the project works._
_`STATUS.md` changes every session: it's WHERE we are. On cold start, read both._
_Home: repo root of `JEC542/dl-archive` as `OPERATING.md`. Verify with `git cat-file -e origin/main:OPERATING.md`._

---

## 0. ORIENT FIRST (read order on any new chat)
1. This file — how the project works.
2. `STATUS.md` — current state, tasks, open decisions, doc locations.
3. Only then act. Don't treat anything as an open question until you've checked whether STATUS traced it to a decision.

**This is a shared Project.** Half of `/mnt/project/` is **The Pier** (a separate product — Honey,
Sutherland, PWA, Supabase ref `notosqepzxozyeremwat`). For DataLounge work, IGNORE the Pier files.
DL files: schema-v*.md, dl-taxonomy-*, scrape-ingest-*, research_runner.py, supabase_writer.py,
dl-nickname-*, dl-tennis-*. Never cross-write to the Pier DB.

---

## 1. THE TWO-CLAUDE MODEL (most important section)
- **This chat** (design/decisions): reasoning, briefs, SQL, reading, docs. Does NOT touch the Mac.
- **Claude Code (CC)**: executes on Joshua's Mac in `~/dl-archive`. Runs SQL, scans, git, file edits.
- **CC's hard blindspots** — it CANNOT see Google Drive, `/mnt/user-data/outputs/`, or `/mnt/project/`.
  → Every brief to CC must be **fully self-contained**. Inline everything. Never reference a file CC
    can't reach, or you've created a broken handoff. This is the #1 recurring failure to avoid.
- Deliverables for CC → write as a self-contained `.md`. Deliverables for Joshua to read → inline in
  chat or a rendered file; he prefers to READ, not run SQL.

## 2. KEY PATHS (repo `github.com/JEC542/dl-archive`, local `~/dl-archive`)
- `canonical/` — the consolidated interpretive layer. Naming convention: short topic names, no `dl-`
  prefix, no dates, no version suffixes. **Check for an existing stub before creating a new file.**
- `data/tennis_nickname_candidates_v2.tsv` — nickname candidates w/ dated team-poll context columns.
  **Mine the `best_identifying_context` / `second_context` columns FIRST** before pulling raw threads.
- `reading/open-decodes/` — durable readable transcripts (GG pull lives here). ⚠️ local-only as of
  2026-08-23; not on origin.
- `reports/` — finished analysis (e.g. `timestamp_provenance_audit.md`).
- `threads/` — pulled thread text. `sprint-log/` — sprint reports. `schema/` — setup SQL.
- `scratchpad/` — working files, migration log/script. **NOT tracked by git.** Anything here is one
  `rm` from gone.
- `STATUS.md`, `OPERATING.md` — this tracker + this manual.

## 3. DATABASE CONVENTIONS
- Supabase ref `kcyzvdrtjjshcckosjeb`. **Read-only by convention** (writes are sanctioned exceptions).
- CC connects via `~/.dl_pguri` (direct Postgres URI).
- **Dashboard SQL editor times out on big writes** (gateway ~60s) and its Row-limit setting wraps DML
  read-only. For anything heavy, use CC over the direct connection, not the dashboard.
- **Browser "failed to fetch" ≠ query failed.** Check `pg_stat_activity` / running queries before re-running.
- Timestamps are **UTC** (`create_timestamp_utc`); `timestamp_precision` = clock/day_only/null.
  `dl_dateable` view = the dateable rows. Raw `create_timestamp` is never modified.
- Watch the **Disk IO budget** after heavy scans; it self-corrects. Don't reflexively upgrade compute.

## 4. THE WHY (so tasks get prioritized toward the goal, not just closed)
- The archive = a 31-year anonymous gay forum (shut 2026-07-31, ~3.5M posts).
- **Thesis:** structure the corpus + an expert INTERPRETIVE LAYER and license *that* to LLM labs.
  The raw corpus is commodity; the interpretive layer (the archive in its own voice) is the moat.
- **The Séance** = the experiential proof of the thesis — a camp-medium nickname oracle that channels
  the dead room. Front door, not the house. Don't polish the toy instead of structuring the corpus.
- Interpretation work has two modes: **decode** (tennis — coined names hiding referents, crackable)
  and **describe** (GG — nothing hidden, a shared culture to characterize, not solve). Know which you're in.

## 5. WORKING NORMS (how Joshua works)
- Verify, don't invent. Never guess schema — introspect first. Never fabricate design/decode details.
- He corrects overconfidence immediately and firmly; give honest diagnosis, not sympathy or flattery.
- **The regularities are habits, not laws.** Don't harden "what the room tends to do" into "rules."
- Don't over-systematize or over-frame; don't import a skeptical/persuasive frame he didn't ask for.
- Describe the gesture; don't grade its morality.
- One query at a time; wait for results. Never ask a diagnostic question without the SQL/bash to answer it.
- Say the name aloud before reaching for meaning. Date+match arbiter can DISCONFIRM; inference never verifies.
- He works by reading and by screenshot/instinct — build and show, don't over-describe.
- Live data over memory — check the primary source / current file before acting.

## 6. DEEP HISTORY (if you need to reconstruct a past decision)
- `STATUS.md` is source of truth for *state*. This manual for *how*.
- `/mnt/transcripts/` + `journal.txt` MAY hold past-session history — but they are session-dependent
  and were confirmed ABSENT in a fresh container on 2026-08-23. Do NOT rely on them. If present,
  read incrementally (large). If not, the durable record is `origin/main` plus this file and `STATUS.md`.
- **Before creating any canonical doc, run `git ls-tree -r --name-only origin/main`.** On 2026-08-23 a
  session nearly re-created files that already existed as stubs, because it trusted a doc's description
  of the repo instead of the repo.
