# dl-archive

Working archive for the DataLounge corpus project: a scraped and reparsed corpus of
**3,485,711 posts** (2001-09-11 → 2026-07-31), plus the registries, thread dumps, and
analysis built on top of it.

Read-me-first pointer. Docs are sized by analysis, not by workflow.

## Read order

1. `canonical/` — source of truth, theme-organized. Most are placeholders pending a
   consolidation pass from the chat side; `methodology-playbook.md` is seeded.
2. `sprint-log/` — chronological narrative record of the sprints. Not theory, not a
   version chain; read for how the work actually unfolded.
3. `data/` — registries as TSV. Start with `folk-vocab-registry`, `names_census`,
   `token_concentration`.
4. `threads/` — verbatim thread dumps. See `threads/README.md` for naming + caveats.
5. `reports/` — generated analysis reports, maps, and indexes.

## Layout

| dir | what |
|---|---|
| `canonical/` | theory docs (source of truth) |
| `data/` | registries + analysis TSV/JSON; `data/checkpoints/` holds resumable run state |
| `threads/` | verbatim thread dumps (reading-chats curl these) |
| `reports/` | generated reports, maps, indexes |
| `schema/` | all SQL DDL — **all versions kept, deltas matter** |
| `scripts/` | pipeline + spike scripts |
| `logs/` | run logs |
| `sprint-log/` | chronological sprint/spike record |
| `briefs/` | transient CC handoffs |
| `sub-chat-briefs/` | read-me-first docs for specialized chats |
| `_archive/` | superseded versions — **kept, never deleted** |

## Reading a thread from a chat

    curl -s https://raw.githubusercontent.com/JEC542/dl-archive/main/threads/<file>.txt

Same base for `canonical/`, `data/`, `reports/`.

## Corpus facts worth knowing before you read

- **~97% of posts are `Anonymous`.** The author field is structurally almost empty; characters
  and catchphrases live in **body text**, not handles.
- **The `[OP]` timestamp is thread last-activity**, not post time. The real start is `[R1]`.
- **`create_timestamp` is NULL for a meaningful slice**, concentrated in high `record_id`
  ranges the Phase-3 reparse never reached. Timestamps in dumps may be parsed from `raw_html`.
- **Some `body` values are empty but recoverable from `raw_html`** — a scraper extraction bug.
  Worst observed case: 574 of 604 posts in one thread.

## PRE-LAUNCH CHECKLIST

This repo is **public by deliberate pre-launch choice**: the project has no public profile
yet, so convenience and durability win over concealment. Revisit all of this before any launch:

- [ ] Scrub the Supabase project-ref (`kcyzvdrtjjshcckosjeb`) to `${SUPABASE_REF}` across all
      46 files that contain it (scripts, 3 sprint-log docs, all SQL, ~15 run logs — the logs
      also embed full REST URLs).
- [ ] Re-audit for anything else that shouldn't be public.
- [ ] Decide the thread-dump republishing question (~150k pseudonymous third-party posts)
      with real traffic in view.

## Permanent hygiene (already in force)

`.env` is gitignored. `output/spike_pass4b_scratch.db` (4.6 GB rebuildable scratch) and its
`-shm`/`-wal` siblings are gitignored and must never be committed.
