# Editor candidates: index (5 Dec 2026)

## Note for Joshua

**What ran.** The queue in `QUEUE-editor-search.md`, per `briefs/cc-brief-editor-queue-2026-12-05.md`: §A, §B and §D,
105 candidate threads across 12 entries, plus the "I like blue" lexicon entry. §C was not searched (stubs only), and §E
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

**Needs your judgment.**
1. **Hanukkah: there is no Hanukkah thread in the capture.** The file offers the Kwanzaa Cake legend (Sandra Lee) as the
   winter-adjacent option, flagged. Keep it, or leave Hanukkah empty?
2. **"The cruise-ship thread":** which one did you mean? The candidates are ranked by likelihood in
   `editor-candidates-d-cruise-ship.json`. Most likely: the man on his 11th, 12th and 14th gay cruise without sex
   (three threads, 2024 to 2026).
3. **Cluster #52 (toxic family Christmas) doesn't work at thread level.** It's a post-level cluster from the 50k sample,
   and its posts sit in threads mostly not about Christmas. The toxic set is built from keyword and semantic search
   instead.
4. **"Oops, wrong thread" (#124) and autocorrect (#125)** are reply habits, not thread subjects, so the absurdist set has
   none of them.
5. **The December material skews to 2016 onward** (what the capture holds for those months). Older holiday threads in the
   set: Annie Lennox (2010), the "Love, Actually" hate thread (2011), Bea Benaderet's New Year (2012) and "Sows at the
   trough" (2006, absurdist).
6. **Glossary seed:** "I like blue" is marked `origin_disputed = n`, but its own rows give two origins (Joey Luft on Judy's
   show, and an early 9/11 thread). It should be `y`. CC did not edit the seed.
7. "Disastrous Thanksgivings" (§D) is the top of `editor-candidates-b-thanksgiving.json`; there's no separate file.

## Files

| File | Queue entry | Suggested bucket | Candidates | Flagged |
|---|---|---|---|---|
| `editor-candidates-a-tennis.json` | A tennis one | TV & fandom | 9 | 0 |
| `editor-candidates-a-thirst.json` | A sexy-guy / thirst thread | Thirst / body | 10 | 4 |
| `editor-candidates-a-hollywood.json` | A Hollywood thread | Celebrity & Hollywood | 11 | 4 |
| `editor-candidates-a-absurdist.json` | An absurdist / DL-native thread | DL-native absurdist | 10 | 1 |
| `editor-candidates-b-toxic-christmas.json` | Toxic family Christmas | Seasonal (occasion:winter) | 10 | 4 |
| `editor-candidates-b-warm-christmas.json` | Warm / nostalgic Christmas | Seasonal (occasion:winter) | 12 | 2 |
| `editor-candidates-b-lonely-holidays.json` | Lonely-at-the-holidays | Seasonal (occasion:winter) | 7 | 2 |
| `editor-candidates-b-hanukkah.json` | Hanukkah | Seasonal (occasion:winter) | 2 | 2 |
| `editor-candidates-b-thanksgiving.json` | Thanksgiving | Seasonal (occasion:winter) | 9 | 0 |
| `editor-candidates-b-new-years.json` | New Year's | Seasonal (occasion:winter) | 7 | 1 |
| `editor-candidates-d-patti-lupone.json` | Patti LuPone | Divas & camp | 9 | 3 |
| `editor-candidates-d-cruise-ship.json` | The cruise-ship thread | DL-native absurdist | 9 | 4 |
| `editor-candidates-a-i-like-blue.json` | "I like blue" | lexicon | 0 | 0 |
