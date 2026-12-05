# Editor candidates: index (5 Dec 2026)

## Note for Joshua

**What ran.** The queue in `QUEUE-editor-search.md`, per `briefs/cc-brief-editor-queue-2026-12-05.md`: §A, §B and §D,
105 candidate threads across 12 entries (5 Dec rulings: now 230 across 14, a few listed in two files), plus the "I like blue" lexicon entry. §C was not searched (stubs only), and §E
holds buckets, not searches. Read-only: nothing was written to any database. The project guard
(`kcyzvdrtjjshcckosjeb`) is asserted in `scripts/editor/editor_lib.py`.

**How.** The archive was searched from read-only local copies of every thread's title, opening post and earliest replies,
plus the thread-level embeddings: keyword over title, OP and early replies, and semantic search with the same embedding
model (only the query phrases went to OpenAI). The clusters, series and §9 exclusions came from `data/` and `output/`. The
copies are in `cache/`, which is gitignored (about 600 MB). The steps are `scripts/editor/build_meta.py`, `shortlist.py`
(the ranked pool per entry, about 45 kept for reading), `picks.py` (CC's choices and the "why" lines, written after reading
each thread's opening) and `build.py` (verbatim titles, dates and sizes from the archive, plus the exclusion check).

**§9.** Clusters on the §F list and threads whose title or opening hits an exclusion term are dropped. Where the term
was a false positive (the soap-opera "Murder?" joke, "PASS THE POTATOES… die!!!!", a passing mention of Prince Philip's
death, "balcony murders" in a cruise thread), the candidate is kept with `override_exclusion`, and `why` says what
matched. Flags used: `label_review` (a living person in a sensitive claim; rewrite before public), `content_review`
(non-consent, self-harm or grief material, so read it first), `image_thread` (the thread is mainly pictures; check the
archive kept them), `politics_mixed`, `adjacent` and `date_estimated` (the thread has no captured timestamps, so its
month is estimated from neighbouring thread ids).

## 5 Dec rulings (Joshua), and what changed

1. **Hanukkah: "if there's no Hanukkah, there's no Hanukkah", but check alternate spellings and the real dates.** Done
   both ways; still none. Every spelling and marker (Chanukah, Hannukah, Hanuka, Chanukkah, Chrismukkah, menorah, dreidel,
   latke, gelt, Festival of Lights and more) turns up only passing jokes. No thread started inside any year's Hanukkah
   (1998 to 2026, computed from the Hebrew calendar in `scripts/editor/hanukkah_dates.py`) is about it. The file keeps one
   adjacent item: the Kwanzaa Cake confession, whose OP also owns up to Sandra Lee's Chanukah cake.
2. **Kwanzaa is its own entry.** New file `editor-candidates-b-kwanzaa.json`: the 2007 Kwanzaa Cak thread, the 2010
   confession, Sandra Lee's NOEL CAKE (2022) and "Kwanzaa is only a month away!" (2023, 12 posts). No thread is about
   celebrating Kwanzaa itself; the corpus's Kwanzaa is the cake legend.
3. **Cruise: "just pull cruises and cruise-related content".** 34 threads, ranked: the gay-cruise saga, gay cruises,
   the Classier-or-Trashier series (five parts), lines and ships, mishaps, ocean liners, The Love Boat. COVID cruise
   threads and cruise news (deaths, an evacuation, a missing teen) stay out under §9.
4. **"I like blue": keep both origins; find where it's used and discussed.** The seed's `origin_disputed` is now `y`.
   The lexicon file lists both origins, 15 threads that discuss the joke and 62 that use it (11 of those fail §9 and are
   marked, for the record only).
5. **Toxic family Christmas: keep the set; #52 posts inside broader Christmas threads go to "for later".** New file
   `editor-candidates-b-christmas-for-later.json` (flag `has_toxic_family_posts`). Only two non-excluded Christmas threads
   hold #52 posts: the toxic anchor and "Your favorite version of A Christmas Carol".
6. **"Just pull whatever Christmas material there is."** No quotas, every year. Threshold: 15+ posts (the queue's usual
   minimum) and §9. Warm grew from 12 to 67, toxic from 10 to 15, lonely from 7 to 9; everything Christmas that isn't
   clearly one of those (soaps, specials, royals, ads, celebrity Christmas gossip) is in for-later (35). Politics-led
   Christmas threads (Karen Pence, Ben Shapiro, Boebert, Charlie Kirk) are left out.
7. **Slang: "do both".** Local files only; nothing loaded. `output/terms-glossary-hits.json`: all 192 seed terms counted
   over the cached text (146 have hits; 63 rows look like cut-off fragments and are marked `fragment_suspect`).
   `output/terms-proposed.json`: 130 proposed terms (phrases, slang, nicknames), each with counts, first-seen and three
   examples, all `status: proposed`. There's no general-English frequency list installed, so the proposals come from
   within-corpus signals (short replies repeated across many threads; words not in the system dictionary), screened by CC.
   Nothing is confirmed without you. Method: `scripts/editor/terms.py`.

**Still open from the first pass.** "Oops, wrong thread" (#124) and autocorrect (#125) are reply habits, not thread
subjects. "Disastrous Thanksgivings" is the top of `editor-candidates-b-thanksgiving.json`.

## Files

| File | Queue entry | Suggested bucket | Candidates | Flagged |
|---|---|---|---|---|
| `editor-candidates-a-tennis.json` | A tennis one | TV & fandom | 9 | 0 |
| `editor-candidates-a-thirst.json` | A sexy-guy / thirst thread | Thirst / body | 10 | 4 |
| `editor-candidates-a-hollywood.json` | A Hollywood thread | Celebrity & Hollywood | 11 | 4 |
| `editor-candidates-a-absurdist.json` | An absurdist / DL-native thread | DL-native absurdist | 10 | 1 |
| `editor-candidates-b-toxic-christmas.json` | Toxic family Christmas | Seasonal (occasion:winter) | 15 | 5 |
| `editor-candidates-b-warm-christmas.json` | Warm / nostalgic Christmas | Seasonal (occasion:winter) | 67 | 8 |
| `editor-candidates-b-lonely-holidays.json` | Lonely-at-the-holidays | Seasonal (occasion:winter) | 9 | 2 |
| `editor-candidates-b-hanukkah.json` | Hanukkah | Seasonal (occasion:winter) | 1 | 1 |
| `editor-candidates-b-kwanzaa.json` | Kwanzaa (its own entry; Joshua, 5 Dec) | Seasonal (occasion:winter) | 4 | 2 |
| `editor-candidates-b-christmas-for-later.json` | Christmas, for later (Joshua, 5 Dec) | Seasonal (occasion:winter) | 35 | 12 |
| `editor-candidates-b-thanksgiving.json` | Thanksgiving | Seasonal (occasion:winter) | 9 | 0 |
| `editor-candidates-b-new-years.json` | New Year's | Seasonal (occasion:winter) | 7 | 1 |
| `editor-candidates-d-patti-lupone.json` | Patti LuPone | Divas & camp | 9 | 3 |
| `editor-candidates-d-cruise-ship.json` | Cruises (all cruise-related; Joshua, 5 Dec) | DL-native absurdist | 34 | 7 |
| `editor-candidates-a-i-like-blue.json` | "I like blue" | lexicon | 0 | 0 |
| `terms-glossary-hits.json` / `terms-proposed.json` | slang, both ways | lexicon | 192 / 130 terms | — |

## Slang pass: with PM (Joshua, 5 Dec)

"Give that slang pass to PM and I'll do it with him." Joshua and PM will go yes or no through the 130 proposed terms in
`output/terms-proposed.json` together. They will also trace where `data/dl_glossary_seed.tsv` came from, because 63
of its rows look cut off at apostrophes ("don", "let"). Nothing goes into `dl_terms` without Joshua's yes. The note for
PM is in the Pier repo: `docs/briefs/BUILD-REPORT-2026-12-05-1.md`, Part 1, item 9.
