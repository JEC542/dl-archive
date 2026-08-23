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
  direct Postgres connection after the dashboard gateway kept timing out. ⚠️ `migrate.log` and
  `migrate_ts.py` are **GONE** — there is no `scratchpad/` on the Mac and it was never tracked, so they
  are not in git history either. Provenance survives via `reports/timestamp_provenance_audit.md` +
  `reports/timestamp-migration.sql` (see T-4).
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
- ⚖️ **Epistemic status — do not flatten these two together.**
  The GG finding ("shared ammunition, quoted AT posters, worn-not-assigned") is grounded in direct
  transcript reading. The tennis addendum decodes are summary-derived, and become independently
  verifiable now that `reading/open-decodes/` is on main — the cited [R…] quotes can be checked
  against source. Verify before promoting ~ to ✓.
- 🔄 **Arsenals map** — brief written (`cc-map-the-arsenals.md`): find the room's OTHER shared-arsenal
  texts beyond GG, rank by reflexive-citation density. Key test: fired-at-posters vs. merely-topical.
  NOT yet run (held for I/O recovery). ⚠️ Brief text not recovered — may need rewriting (see T-6).

### E. Folk-geography (new, not started)
- ⏸ DL's imagined map: NYC and LA as the only real places, everywhere else notional. Recorded at
  worksheet sheet rows 131 and 134 as its own corpus dimension — broader than flyover-joking, and a
  candidate structuring axis alongside the decode/describe split. Never previously in STATUS or
  OPERATING.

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
| ~~T-1b~~ | ~~`methodology-playbook.md` merge call~~ | ✅ | CLOSED. Resolved by rename, not merge: the 6.3KB scraper doc became `canonical/scrape-ingest.md` and the consolidation-pass methodology took the freed name. Nothing overwritten. |
| T-2 | Rotate DB password | 🔄 | Passed through CC conversation in plaintext during migration. CC shredded local copy; nothing hit repo. Rotate via Supabase → Settings → Database. |
| T-3 | Re-enable spend cap | 🔄 | Disabled to resize disk. Re-enabling also guards against reflexive "upgrade compute" clicks from IO-budget emails. |
| ~~T-4~~ | ~~Commit `migrate.log` + `migrate_ts.py`~~ | ✅ | CLOSED, NOT DONE — nothing to commit. No `scratchpad/` exists on the Mac and it was never tracked, so the files are unrecoverable. Provenance survives via `reports/timestamp_provenance_audit.md` + `reports/timestamp-migration.sql`. |
| T-5 | CC code-doc fixes (Job A/B/C) | 🔄 | Zero-I/O, grep-and-edit. Targets confirmed present on main: A: `scripts/phase3_reparse.py:51` stamp UTC going forward. B: `sprint-log/DL_TIMESTAMP_REPARSE.md` null count → 786,972/22.58% (not "~71"). C: rewrite regime docs onto capture-date basis. |
| T-6 | Arsenals map | ⏸ | UNBLOCKED — brief landed **verbatim** at `canonical/briefs/cc-map-the-arsenals.md`; it did not need rewriting. HOLD for Disk IO budget only. |
| ~~T-8~~ | ~~Push `reading/open-decodes/` to origin~~ | ✅ | DONE — 17 files pushed, including the 7 the tennis registry cites by name (`open-*.txt` ×6 + `wta-ao2023-poll-roster.txt`). |
| ~~T-7~~ | ~~She-Beast decode~~ | ✅ | CLOSED by addendum v2 — Bencic. Weakest anchor in that batch; revisit only if new thread material surfaces. |
| ~~T-9~~ | ~~Registry partial (addendum-only)~~ | ✅ | CLOSED — `canonical/tennis-registry.md` is now base roster + Addendum v2 in one file (24.9KB). No longer partial. |

---

## 4. OPEN DECISIONS
- **D-1** Séance: build a prototype, or keep parked as concept? (leaning: parked until corpus structuring further along)
- **D-2** Dedicated nickname chat: UNBLOCKED — tennis STILL OPEN list is empty and the registry is landing on main.
- **D-3** Licensing structure: 501(c)(3) vs for-profit — affects whether this reads as stewardship or enclosure. Parked, needs counsel.
- **D-4** Arsenals: run now (if I/O recovered) or first-thing-next-session? Note brief may need rewriting first.
- **D-5** "Gay cryptography": confirmed direction = shibboleth/handle generator, not real password crypto. (Effectively decided; keep for the record.)
- **D-6** Schema state: reconcile what's APPLIED in the DB vs. what's only PROPOSED across schema-v3/v4-delta/taxonomy-v5. Needs one introspection pass.
- **D-7** HALF-RESOLVED. `character-ontology.md` now has an identified source — `data/adjudication.tsv`
  (49 rows, 21 with verdicts: `VERDICT` / `OBJECT TYPE` / `TEMPORAL READ` / `REFERENT`). Population is
  interpretive work and stays a chat-side consolidation pass; the stub is deliberately still empty.
  `findings-synthesis.md` remains unsourced — best guess is the FINDING / RESULT / SYNTHESIS /
  FALSIFICATION rows clustered at sheet rows 100–115, unverified.

---

## 5. CANONICAL DOCS & WHERE THEY LIVE
_Verified against `origin/main` via blobless clone, 2026-08-23. Legend: ✅ on main · 📎 project file (readable in chat, NOT in repo, NOT visible to CC) · 🔴 lost or unreachable · 🟡 local disk only, unpushed._
| Doc | Durable state | Action |
|---|---|---|
| `STATUS.md` / `OPERATING.md` | ✅ on main (this commit) | none |
| `canonical/tennis-registry.md` | ✅ on main | base roster + Addendum v2, merged |
| `reports/timestamp_provenance_audit.md` | ✅ on main | none |
| `data/tennis_nickname_candidates_v2.tsv` | ✅ on main | none (TSV-first method safe) |
| `canonical/methodology-playbook.md` | ✅ on main | the consolidation pass |
| `canonical/` remaining four stubs | ✅ on main, EMPTY | populate — see T-1 |
| `canonical/nickname-deciphering-handoff.md` | ✅ on main | none |
| schema-v3 / schema-v4-delta / taxonomy-v5 | 📎 project files | → `archive-architecture.md`, `taxonomy.md` |
| scrape-ingest-best-practices.md | 📎 project file | blocked on T-1b |
| `reports/timestamp-migration.sql` | ✅ on main | none — pairs with the provenance audit |
| `canonical/seance-oracle-concept.md` | ✅ on main | none |
| `canonical/briefs/cc-map-the-arsenals.md` | ✅ on main | none — landed verbatim, NOT rewritten |
| `canonical/briefs/cc-pull-open-decode-threads-v2.md` | superseded | **deliberately not landed** (decode list closed) |
| `reading/gg-reader.html` | ✅ on main | none — views `reading/open-decodes/` |
| `reading/open-decodes/` (17 files) | ✅ on main | none — T-8 done |
| `data/DL_adjudication_worksheet.xlsx` | ✅ on main | source of record, now tracked |
| `data/memory-additions.tsv` (114 records) | ✅ on main | re-exported in full |
| `data/adjudication.tsv` (49 rows) | ✅ on main | source for `character-ontology.md` |
| `canonical/scrape-ingest.md` | ✅ on main | renamed from `methodology-playbook.md`; closes T-1b |
| `canonical/briefs/cc-survey-nickname-threads.md` | ✅ on main | none |

**Durability rule learned the hard way:** `/mnt/user-data/outputs/` is ephemeral and empty on every
cold start. `/mnt/transcripts/` and `journal.txt` were confirmed absent 2026-08-23. Anything not on
`origin/main` is not reliably recoverable.

---
## METHOD REMINDERS (don't relearn these)
Say the name aloud before reaching for meaning · date+match arbiter can DISCONFIRM, inference never verifies ·
team-poll = dated matchup = decode key · TSV context columns FIRST, raw dumps only if inconclusive ·
GG-type layers want DESCRIBING not decoding (nothing hidden) · the regularities are habits, not laws ·
one query at a time · introspect schema before referencing columns · browser errors ≠ query state.

**An export is a snapshot, not a mirror.** `data/memory-additions.tsv` sat 22 rows behind its source
for an unknown period while reading as current. Re-export from the workbook rather than trusting a
TSV's freshness.
