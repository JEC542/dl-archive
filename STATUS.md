# DataLounge Archive — STATUS
_Canonical project tracker. TARGET home: repo root of `JEC542/dl-archive` as `STATUS.md` (committed via landing script; verify on `origin/main` before trusting durability)._
_Last reconciled: 2026-08-23 (by Claude, from session state). Update this file in place; git is the version history._

> **How to use:** this file is the single source of truth for DL-archive progress. The PM chat's job is
> to keep it current — not to hold state itself. When something changes, edit here and commit.
> Tags: ✅ done · 🔄 in-flight · ⛔ blocked · ⏸ parked · ❓ open decision.

---

## 0. SNAPSHOT — corpus facts
| Fact | Value |
|---|---|
| Table | `dl_raw_posts` |
| Rows | 3,485,711 |
| Null `create_timestamp` | 786,972 (22.58%), clustered at record_id ≥36M |
| Dateable rows (`dl_dateable`) | 2,698,739 |
| Supabase ref | `kcyzvdrtjjshcckosjeb` (read-only by convention) |
| Repo | github.com/JEC542/dl-archive |
| Disk | 16GB gp3 (resized from 8GB during migration) |
| Forum status | shut 2026-07-31 (31 years) |

Standing rule: stored timestamps are **UTC** (the ET assumption was retracted). Render EST only on request.

---

## 1. WORKSTREAMS

### A. Infra / data-model
- ✅ **Timestamp provenance migration** — COMPLETE. Added `create_timestamp_utc` + `timestamp_precision`
  (clock/day_only/null); built `dl_dateable` view (2,698,739 rows) + `idx_dl_create_ts_utc`.
  Reconciliation + spot-checks passed. Raw `create_timestamp` never touched. Executed by CC over a
  direct Postgres connection after the dashboard gateway kept timing out. Log/script in `scratchpad/`
  (local only — `scratchpad/` is NOT on origin/main; see T-4).
- 🔄 **Schema/taxonomy consolidation** — schema-v3 → v4-delta → taxonomy-v5 exist as docs; state of
  what's actually applied vs. proposed needs a reconciliation line (see open decision D-6).
- ⏸ Disk IO budget: warning fired post-migration; transient burst exhaustion, self-correcting. Do NOT
  upgrade compute. Re-enable spend cap (see T-3).

### B. Decode / interpretation
- ✅ **Tennis nickname layer** — COMPLETE. ~18 coining-machines documented. Registry built.
  **STILL OPEN list is empty as of the 2026-08-21 session** (addendum v2).
- ✅ Resolved in addendum v2: Bi-Lo = Sonego · Mopsy = Shelton · Little Cat = Small Cat = Medvedev
  (variant, not separate name; reclassified to Machine 14 self-branded) · Fruity = Fruhvirtova ·
  She-Beast = Bencic (weakest anchor — inference-by-exclusion) · Lil Sebastian = Báez ·
  bonus: Mr. Hingis = Rune (Machine 12 resemblance-name).
- 🔄 **GG (Golden Girls) layer** — studied 2026-08-21/23. FINDING: not a decode layer at all — GG is
  *shared ammunition*, quoted AT posters; characters worn-not-assigned; generative episode-form;
  foundation-document recall. Insult culture, GG is the medium. Six transcripts + GG-INDEX pulled;
  `gg-reader.html` built. Descriptive layer, not a cipher to crack.
- 🔄 **Arsenals map** — brief written (`cc-map-the-arsenals.md`): find the room's OTHER shared-arsenal
  texts beyond GG, rank by reflexive-citation density. Key test: fired-at-posters vs. merely-topical.
  NOT yet run (held for I/O recovery). ⚠️ Brief text not recovered — may need rewriting (see T-6).

### C. Product — The Séance
- ⏸ **Séance oracle concept** — documented (`dl-seance-oracle-concept.md`). Camp-medium nickname oracle;
  channels the dead room; coining-grammar as generative engine; LKF/Sig visual kit. Parked as concept —
  front door, not the house. "Gay cryptography" = ship as shibboleth/handle generator, NOT real crypto.

### D. Strategy — licensing the interpretive layer
- ⏸ Thesis: structure corpus + expert interpretive layer, license THAT to LLM labs. The interpretive
  layer is the moat (the archive in its own voice). Lead with fidelity, not obligation. 501(c)(3)-vs-
  for-profit structure question parked. The séance is the experiential proof-of-thesis.

---

## 2. TIMELINE / MILESTONES
- ✅ 2026-07-31 — forum shuts (corpus frozen)
- ✅ 2026-08-21 — GG cultural-usage pull (GG-INDEX + transcripts); `canonical/` stub scaffold committed (a6523a8)
- ✅ 2026-08-22/23 — timestamp provenance migration executed & verified
- ✅ 2026-08-23 — governance layer landed on main; tennis addendum v2 landed; durability audit
- 🔄 next — populate remaining `canonical/` stubs; arsenals map (after I/O recovery); T-8 push reading/

---

## 3. PRIORITIZED NEXT ACTIONS
| # | Task | Tag | Notes |
|---|---|---|---|
| T-1 | **Populate the `canonical/` stubs** | 🔄 | `canonical/` is NOT empty and NOT a mystery — it is a scaffold of six 63–76 byte TODO stubs committed 2026-08-21 (a6523a8), each reading "populated by consolidation pass (chat side)." Filing = filling existing stubs under existing names. NO new filenames, no `dl-` prefix, no dates. Mapping: registry+addendum → `tennis-registry.md` · taxonomy-v5 → `taxonomy.md` · GG finding → `camp-rhetoric-grammar.md` · schema-v3+v4-delta → `archive-architecture.md`. Unmapped: `character-ontology.md`, `findings-synthesis.md`. |
| T-1b | **`methodology-playbook.md` merge call** | ❓ | The one populated canonical doc (6.3KB) is an OLDER doc titled "DataLounge / Wayback Scraper — Learnings & Best Practices." The project file `scrape-ingest-best-practices.md` (15.8KB, "Archive Scrape & Ingest — Best-Practices Guide (v1)") is a DIFFERENT, larger document — 388 diff lines. Do not append blind. Decide: supersede, merge, or split scraper-learnings out to its own file. |
| T-2 | Rotate DB password | 🔄 | Passed through CC conversation in plaintext during migration. CC shredded local copy; nothing hit repo. Rotate via Supabase → Settings → Database. |
| T-3 | Re-enable spend cap | 🔄 | Disabled to resize disk. Re-enabling also guards against reflexive "upgrade compute" clicks from IO-budget emails. |
| T-4 | Commit `migrate.log` + `migrate_ts.py` | 🔄 | Confirmed absent from origin/main — `scratchpad/` is not tracked at all. Provenance record pairing with `reports/timestamp_provenance_audit.md`. |
| T-5 | CC code-doc fixes (Job A/B/C) | 🔄 | Zero-I/O, grep-and-edit. Targets confirmed present on main: A: `scripts/phase3_reparse.py:51` stamp UTC going forward. B: `sprint-log/DL_TIMESTAMP_REPARSE.md` null count → 786,972/22.58% (not "~71"). C: rewrite regime docs onto capture-date basis. |
| T-6 | Arsenals map | ⏸ | HOLD for Disk IO. Brief `cc-map-the-arsenals.md` NOT recovered — assume it needs rewriting from the description in §1.B before it can run. |
| T-8 | **Push `reading/open-decodes/` to origin** | 🔄 | Confirmed: `reading/` on main = `read.py` + `reading.sqlite` ONLY. GG-INDEX + six transcripts are local-disk, never pushed. Zero-DB-I/O. |
| ~~T-7~~ | ~~She-Beast decode~~ | ✅ | CLOSED by addendum v2 — Bencic. Weakest anchor in that batch; revisit only if new thread material surfaces. |

---

## 4. OPEN DECISIONS
- **D-1** Séance: build a prototype, or keep parked as concept? (leaning: parked until corpus structuring further along)
- **D-2** Dedicated nickname chat: UNBLOCKED — tennis STILL OPEN list is empty and the registry is landing on main.
- **D-3** Licensing structure: 501(c)(3) vs for-profit — affects whether this reads as stewardship or enclosure. Parked, needs counsel.
- **D-4** Arsenals: run now (if I/O recovered) or first-thing-next-session? Note brief may need rewriting first.
- **D-5** "Gay cryptography": confirmed direction = shibboleth/handle generator, not real password crypto. (Effectively decided; keep for the record.)
- **D-6** Schema state: reconcile what's APPLIED in the DB vs. what's only PROPOSED across schema-v3/v4-delta/taxonomy-v5. Needs one introspection pass.
- **D-7** `character-ontology.md` and `findings-synthesis.md` stubs have no identified source document. Decide what fills them, or delete the stubs.

---

## 5. CANONICAL DOCS & WHERE THEY LIVE
_Verified against `origin/main` via blobless clone, 2026-08-23. Legend: ✅ on main · 📎 project file (readable in chat, NOT in repo, NOT visible to CC) · 🔴 lost or unreachable · 🟡 local disk only, unpushed._
| Doc | Durable state | Action |
|---|---|---|
| `STATUS.md` / `OPERATING.md` | ✅ on main (this commit) | none |
| `canonical/tennis-registry.md` | ✅ on main (this commit) | none |
| `reports/timestamp_provenance_audit.md` | ✅ on main | none |
| `data/tennis_nickname_candidates_v2.tsv` | ✅ on main | none (TSV-first method safe) |
| `canonical/methodology-playbook.md` | ✅ on main | merge call — see T-1b |
| `canonical/` other five stubs | ✅ on main, EMPTY | populate — see T-1 |
| dl-nickname-deciphering-handoff.md | 📎 project file | inline into a brief → fold into `canonical/` |
| schema-v3 / schema-v4-delta / taxonomy-v5 | 📎 project files | → `archive-architecture.md`, `taxonomy.md` |
| scrape-ingest-best-practices.md | 📎 project file | blocked on T-1b |
| timestamp-migration.sql | 🔴 unreachable | rewrite from `migrate_ts.py` if needed |
| dl-seance-oracle-concept.md | 🔴 unreachable | rewrite from §1.C description |
| cc-map-the-arsenals.md | 🔴 unreachable | rewrite from §1.B description (blocks T-6) |
| cc-pull-open-decode-threads-v2.md | 🔴 unreachable | probably obsolete — decode list is closed |
| gg-reader.html | 🔴 unreachable | rebuild only if still wanted |
| GG-INDEX.txt + six gg transcripts | 🟡 local disk only | **push** (T-8) |

**Durability rule learned the hard way:** `/mnt/user-data/outputs/` is ephemeral and empty on every
cold start. `/mnt/transcripts/` and `journal.txt` were confirmed absent 2026-08-23. Anything not on
`origin/main` is not reliably recoverable.

---
## METHOD REMINDERS (don't relearn these)
Say the name aloud before reaching for meaning · date+match arbiter can DISCONFIRM, inference never verifies ·
team-poll = dated matchup = decode key · TSV context columns FIRST, raw dumps only if inconclusive ·
GG-type layers want DESCRIBING not decoding (nothing hidden) · the regularities are habits, not laws ·
one query at a time · introspect schema before referencing columns · browser errors ≠ query state.
