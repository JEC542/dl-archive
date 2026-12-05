# DataLounge Archive — Editor Search Queue (v01)

_Started 2026-12-05 by Joshua + Claude. The running list of search terms / content ideas for the feed.
**Workflow:** Joshua queues terms here → **CC runs each against the corpus** (see `briefs/cc-brief-editor-queue-2026-12-05.md`)
→ candidates land in `output/editor-candidates-*.json` → Joshua reviews/approves/buckets/pushes in the editor console (§28).
Search is CC's job (heavy, DB-side); the console is review + push only. Add terms freely; CC checks boxes as it works them._

---

## How CC treats each entry
- Run as a corpus search (title + body + the relevant clusters/series in `data/` and `output/`).
- Return **candidate threads** (id, verbatim title, date, size, one-line "why") — NOT a final collection. Joshua decides in/out.
- **Range over volume** (§26): ~5–15 strong, varied examples beats 200 near-dupes.
- Honor exclusions (§F / decisions §9): no news/politics/true-crime for the launch rotation.
- Flag anything needing the §9 label-review (names a living person in a sensitive claim).

---

## A. The "reverse-engineer the texture" spread (Joshua, 2026-12-05)
_Show what the place IS by running one strong example of each mode. Most map to clusters (§27)._
- [x] **A tennis one** — "The Gays and Tennis" series (57 parts) + cluster "tennis fandom" (#2). Nickname registry is the hook.
- [x] **A sexy-guy / thirst thread** — clusters: hot guy appreciation (#142), hot guys in commercials (#7), jockstrap/body (#146), top and bottom (#60), cock size (#145), porn actors (#123).
- [x] **A Hollywood thread** — clusters: celebrity sexuality speculation (#120, biggest), performance critique (#159), career decline (#129), Tom Cruise (#113), "movies that fucked you up" (#165).
- [x] **"I like blue"** — NOT a thread/series. It's a **lexicon glossary entry** (rose card) — handle from `data/dl_glossary_seed.tsv` ("where did it come from? disputed — Joey Luft"). Do not search as a thread.
- [x] **An absurdist / DL-native thread** — clusters: potluck drama (#122), "oops wrong thread" (#124), autocorrect (#125), wedding gift etiquette (#1), subway complaints (#85), pronunciation (#82).

## B. Winter-holidays occasion set (LAUNCH SPINE, §25) — do most carefully; span the register
_Joshua: toxic family Christmas YES, "but maybe there are nice stories too." Not only the dark stuff — warm / lonely / chosen-family too._
- [x] **Toxic family Christmas** — cluster #52 "toxic family Christmas stories" (exists, 51 threads) is the anchor. _Joshua 5 Dec: keep the keyword set; Christmas threads holding #52 posts go to `editor-candidates-b-christmas-for-later.json`. All Christmas material pulled, no quotas._
- [x] **Warm / nostalgic Christmas** — chosen-family holidays, traditions, "what are you cooking," decorating, good memories. (KEYWORD search — may not be its own cluster.)
- [x] **Lonely-at-the-holidays** — single/estranged/grieving register. (KEYWORD; handle with care.)
- [x] **Hanukkah** — _CC 5 Dec: no Hanukkah thread in the capture, checked by every spelling and against each year's Hanukkah dates; the Chanukah-cake confession listed as adjacent. Kwanzaa is now its own entry (Joshua)._ (KEYWORD; Jewish-identity cluster #23 may have adjacent material.)
- [x] **Thanksgiving** — "disastrous Thanksgivings" (Joshua's example) + the warm counterpart. (KEYWORD.)
- [x] **New Year's** — resolutions, parties, "Predictions for <year>" series (2018/2019/2020 exist).

## C. Cued-but-not-built occasions (§25 — stub only; CC does NOT search these for launch)
- [ ] Awards season (Oscars/Tonys/SAG) — spring
- [ ] Pride — June
- [ ] Summer (beach/travel/Fire Island)
- [ ] Halloween — fall
- [ ] A tennis major in progress

## D. Editor's-hand one-off keyword examples (Joshua's own, §25)
- [x] **Patti LuPone** — Broadway/divas; the "Patti vs Bernadette" thread is a known one.
- [x] **"Disastrous Thanksgivings"** — (see §B)
- [x] **"The cruise-ship thread"** — Joshua referenced a specific one; CC to locate. _Joshua 5 Dec: pull all cruise-related content; 34 threads in `editor-candidates-d-cruise-ship.json`._

## E. Subject-rotation buckets (§26) — candidates get sorted into these (NOT searches)
- **Thirst / body** · **Celebrity & Hollywood** · **Divas & camp** · **Ships & speculation** ·
  **DL-native absurdist** · **Nostalgia** · **Spooky / camp-true-crime** (ghost stories, NOT real crime) ·
  **TV & fandom** · **Seasonal** (the §B sets rotate in by calendar).
_(News/politics bucket deliberately absent — §F.)_

## F. EXCLUDED from the launch rotation (§9) — do NOT surface
- All news/politics/elections: Clinton/Obama, Trump, Trump/Epstein, Lindsey Graham, Russian trolling, Middle East, COVID, 9/11, Reagan, Rachel Maddow, MSNBC, Treason, Jan 6, Kamala/Walz, Iran War, election polls.
- Real true-crime: celebrity predators, Michael Jackson abuse, pedophilia/abuse, Murdaugh, Idaho murders, "Snow Removal Dispute," Jussie Smollett, Julian Sands.
- Health-heavy (judgment): AIDS, substance/addiction, BPD/narcissism, kidney stones, menopause.
- Cluster **-1** (28k noise) — never a topic.

---
_Option (b) workflow: this file IS the queue; the console needs no queue feature, just review. Append terms to §A/B/D anytime._
