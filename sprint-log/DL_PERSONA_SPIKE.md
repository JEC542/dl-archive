# DataLounge Archive — Persona / Phrase-Emergence Spike
## Sprint DL Persona Detection

**Completed:** August 2026
**Project:** `kcyzvdrtjjshcckosjeb` (DataLounge archive)
**Scope:** Spike only. No writes to persona/phrases/sagas/referents/invocations tables yet.

---

## GO / NO-GO VERDICTS

| Pass | Verdict |
|---|---|
| Pass 1 — author-literal | NO-GO |
| Pass 2 — author templates | GO |
| Pass 3 — seeded body | GO |
| Pass 4 — phrase emergence | CONDITIONAL |

**Architectural finding confirmed:** Personas are voice phenomena. Content embedding
(Pass 2.5 finding) cannot surface them. Signature detection (Passes 1–3) is the right
mechanism. Pass 4 is the unseeded discovery engine; its false-positive rate determines
whether it's production-ready or needs a tuning pass first.

---

## PASS 1 — Author-Literal Sweep

**Total non-Anonymous handles found:** 1,217
**Handles in >= 5 distinct threads:** 5
**Handles in >= 10 distinct threads:** 2

These are COSTUMES, not identities. A recurring handle is evidence that a DL poster
adopted a consistent performance persona — it says nothing about single authorship.

**Top 25 handles by distinct-thread spread:**

| Author handle | Posts | Threads | First seen | Last seen |
|---|---|---|---|---|
| OP | 1159 | 10 | 2013-12-16 | 2021-07-21 |
| Dr Lulu Fong | 289 | 10 | 2015-07-20 | 2015-08-29 |
| Simon Halls Squirrel | 588 | 7 | 2015-06-15 | 2021-06-09 |
| Tony Woodard | 159 | 7 | 2018-02-04 | 2021-06-11 |
| anonymous | 217 | 5 | 2014-05-20 | 2015-08-26 |
| Momma | 198 | 4 | 2015-06-25 | 2021-02-20 |
| 2015 Poll Troll | 158 | 4 | 2015-07-01 | 2015-08-27 |
| Ruth Madoff: Living on $1.9 M in Connecticut | 463 | 4 | 2019-08-29 | 2021-02-25 |
| Ayyyyyyden Fonzarelli-Dudegash | 45 | 4 | 2021-02-19 | 2021-04-07 |
| The Voice of the Night | 224 | 3 | 2009-10-28 | 2017-10-23 |
| Naughty Nicole | 980 | 3 | 2019-03-10 | 2020-05-26 |
| Mgwana Kikbuti (formerly known as Kirk Cameron) | 33 | 3 | 2021-04-04 | 2021-06-10 |
| TIA! | 164 | 2 | 2009-05-17 | 2015-07-26 |
| Miss Stomach Pump | 49 | 2 | 2011-12-19 | 2013-12-16 |
| 2012 Poll Troll | 61 | 2 | 2012-05-09 | 2012-08-10 |
| Mandy | 9 | 2 | 2015-06-28 | 2021-01-11 |
| Taris Tyler | 30 | 2 | 2015-07-07 | 2015-07-28 |
| Muffy Tarkington-Whipplebottom | 11 | 2 | 2015-07-28 | 2015-07-28 |
| Just Curious | 9 | 2 | 2015-08-06 | 2015-08-26 |
| Dr. Lulu Fong | 101 | 2 | 2015-08-10 | 2020-09-16 |
| H. | 31 | 2 | 2015-09-27 | 2019-03-14 |
| Tiger | 391 | 2 | 2017-08-13 | 2020-10-15 |
| Not even kidding | 87 | 2 | 2020-05-22 | 2020-05-24 |
| M | 661 | 2 | 2019-01-27 | 2021-01-11 |
| Gertie | 396 | 2 | 2020-06-08 | 2021-01-21 |

**Claim discipline:** "This string recurs N times across M threads" only.

---

## PASS 2 — Author-Template Sweep

**Templates found (scaffold with variable fill):** 26

These are FRAMES: invariant prefix/suffix scaffolds where the variable part (the fill)
differs across multiple author strings, indicating a collective convention.

| Scaffold | Kind | Fills | Total threads | Example fills |
|---|---|---|---|---|
| `The` | prefix | 42 | 44 | Voice of the Night, Ghost of Great Holly, Ghost of Walter Matt |
| `I` | prefix | 29 | 29 | have never joined Fa, don't wheeze anymore, can't even |
| `Not` | prefix | 15 | 16 | even kidding, sure if this is goss, gay Republican |
| `A` | prefix | 15 | 15 | Jolie, gay man, horrible friend |
| `Troll` | suffix | 10 | 14 | 2015 Poll, 2012 Poll, 2013 Poll |
| `me` | suffix | 10 | 10 | I have never joined , Would you fuck me I', Hold |
| `Mrs` | prefix | 9 | 9 | Johnstone, Patrick Campbell, Vale |
| `No` | prefix | 9 | 9 | not fat frau Just ba, pee pee no justice, I am not JanBot |
| `it` | suffix | 9 | 9 | If Keith Albow can d, think about, He deserves |
| `Just` | prefix | 7 | 8 | Curious, wondering, sounds nasty |
| `And` | prefix | 7 | 7 | he''s proud of admit, the Pinga, toilet water like a  |
| `Yes` | prefix | 7 | 7 | I'm in California, the Daily Fail, it finally became a  |
| `bitches` | suffix | 7 | 7 | start donating, they're all fucking, Carry on |
| `Dr` | prefix | 6 | 16 | Lulu Fong, Lulu Fong, Ruthless |
| `I'm` | prefix | 6 | 6 | Just Saying, here all week, home sick and bored |

---

## PASS 3 — Seeded Body Sweep

**Seeds searched:** 21
**Seeds with >= 5 thread spread:** 14

| Phrase | Posts | Threads | First seen | Source |
|---|---|---|---|---|
| `Peg` | 85 | 46 | 2007-09-13 | nyt |
| `Eldergay` | 49 | 41 | 2011-11-20 | nyt |
| `eldergay` | 49 | 41 | 2011-11-20 | nyt |
| `Mary!` | 36 | 32 | 2008-05-15 | nyt |
| `Muriel` | 25 | 21 | 2014-08-03 | nyt |
| `Freeper` | 37 | 19 | 2008-06-13 | nyt |
| `Helen Lawson` | 18 | 16 | 2008-03-04 | nyt |
| `Helen lawson` | 18 | 16 | 2008-03-04 | nyt |
| `Just Curious` | 13 | 11 | 2007-10-10 | pass1_handle |
| `Liza Minnelli` | 12 | 10 | 2008-02-07 | nyt |
| `Ann-Margret` | 10 | 8 | 2008-05-26 | nyt |
| `Poo Shoes` | 8 | 6 | 2016-08-15 | nyt |
| `Simon Halls` | 8 | 6 | 2011-02-06 | nyt |
| `Dionne Warwick` | 5 | 5 | 2010-02-02 | nyt |
| `Lisha` | 6 | 4 | 2010-10-02 | nyt |
| `Patsy Ramsey` | 5 | 3 | 2012-09-14 | nyt |
| `Valley of the Dolls` | 3 | 3 | 2015-11-15 | nyt |
| `posting as` | 3 | 2 | 2009-10-04 | nyt |
| `Liza Minelli` | 1 | 1 | 2008-12-30 | nyt |
| `Neely O'Hara` | 1 | 1 | 2017-02-05 | nyt |

---

## PASS 4 — Phrase Emergence Discovery (unseeded)

**Candidates with >= K=8 distinct threads:** 300
**Top 25 by crystallization score (thread-spread × (1 − explained-ratio)):**

| Shingle | Threads | Total occ. | Cryst. score | Explained% |
|---|---|---|---|---|
| `they won the` | 25 | 50 | 25.0 | 0% |
| `in our office` | 25 | 50 | 25.0 | 0% |
| `us during` | 25 | 66 | 25.0 | 0% |
| `signing of` | 25 | 28 | 25.0 | 0% |
| `for week` | 25 | 988 | 25.0 | 0% |
| `as result` | 25 | 1867 | 25.0 | 0% |
| `for few` | 25 | 4321 | 25.0 | 0% |
| `there was man` | 25 | 50 | 25.0 | 0% |
| `this happened but` | 25 | 29 | 25.0 | 0% |
| `happened again` | 25 | 103 | 25.0 | 0% |
| `once year` | 25 | 412 | 25.0 | 0% |
| `for couple` | 25 | 1697 | 25.0 | 0% |
| `on table` | 25 | 95 | 25.0 | 0% |
| `in corner` | 25 | 194 | 25.0 | 0% |
| `thought was the only` | 25 | 167 | 25.0 | 0% |
| `said think` | 25 | 374 | 25.0 | 0% |
| `of the windows` | 25 | 40 | 25.0 | 0% |
| `for few days` | 25 | 599 | 25.0 | 0% |
| `my friend that` | 25 | 62 | 25.0 | 0% |
| `so some of the` | 25 | 28 | 25.0 | 0% |
| `thing have ever` | 25 | 81 | 25.0 | 0% |
| `window just` | 25 | 26 | 25.0 | 0% |
| `what saw` | 25 | 282 | 25.0 | 0% |
| `but couple` | 25 | 99 | 25.0 | 0% |
| `but couple of` | 25 | 65 | 25.0 | 0% |

**Crystallization heuristic:** shingles near explanatory tokens ("called", "means", "known as")
in early occurrences score lower. High-scoring shingles are used as bare shared reference.
This is a heuristic filter — over-includes; the classifier prunes.

---

## CLASSIFICATION RESULTS

**Total candidates classified:** 150
**Model:** claude-sonnet-4-6

| Object type | Count |
|---|---|
| persona / shared_character | 4 |
| persona / recurring_handle | 4 |
| catchphrase | 35 |
| saga | 0 |
| none (false positive) | 107 |

| Confidence | Count |
|---|---|
| high | 131 |
| medium | 18 |
| low | 1 |

**Pass 4 estimated false-positive rate:** 75%
(based on 100 Pass 4 candidates that were classified)

### 20-Example Sample (across all types)

| Candidate | Type | Kind | Epithet referent | Confidence | Neutral label |
|---|---|---|---|---|---|
| `Muriel` | shared_character | shared_character | — | high | Muriel as DL's forum moderator persona |
| `Helen Lawson` | shared_character | shared_character | — | high | Helen Lawson shared character |
| `Poo Shoes` | shared_character | shared_character | — | high | Poo Shoes character |
| `Momma` | shared_character | shared_character | — | high | Momma character |
| `2015 Poll Troll` | recurring_handle | recurring_handle | — | high | poll analysis persona |
| `Ayyyyyyden Fonzarelli-Dudegash` | recurring_handle | recurring_handle | — | high | Ayyyyyyden Fonzarelli-Dudegash recurring hand |
| `The Voice of the Night` | recurring_handle | recurring_handle | — | high | The Voice of the Night recurring handle |
| `Naughty Nicole` | recurring_handle | recurring_handle | — | medium | Naughty Nicole recurring handle |
| `Eldergay` | catchphrase | — | — | high | term for older gay men |
| `Mary!` | catchphrase | — | — | high | Mary! exclamation |
| `Just Curious` | catchphrase | — | — | medium | curiosity catchphrase |
| `Not` | catchphrase | — | — | high | sarcastic negation catchphrase |
| `Troll` | catchphrase | — | — | medium | poll discussion catchphrase |
| `Dionne Warwick` | epithet | — | Dionne Warwick | high | discussion of Dionne Warwick |
| `Peg` | none | — | — | high | discussion of characters named Peggy |
| `Freeper` | none | — | — | high | political discussion term |
| `OP` | none | — | — | high | OP as original poster |
| `Dr Lulu Fong` | none | — | — | high | discussion of Dr Lulu Fong |
| `Liza Minnelli` | none | — | — | high | Liza Minnelli discussion |
| `Ann-Margret` | none | — | — | high | Ann-Margret discussion |

---

## PERSONA-MECHANICS SURPRISES

- **Peg**: The occurrences refer to discussions about characters named Peggy in media, not a DL-specific character or phenomenon.
- **Muriel**: Muriel is consistently referenced as an authoritative figure, suggesting a shared character rather than a real person.
- **Freeper**: The term 'freeper' is used to discuss or reference members of a specific political community rather than as a character or catchphrase.
- **Helen Lawson**: Helen Lawson is a fictional character from 'Valley of the Dolls' often referenced or performed by DL users.
- **Just Curious**: The phrase 'Just curious' appears to be used frequently in a straightforward manner, but its repeated use suggests it may have become a catchphrase.
- **OP**: The term 'OP' is a standard internet forum abbreviation for 'original poster' and is not unique to DataLounge.
- **Dr Lulu Fong**: The posts do not indicate any performance or persona elements related to Dr Lulu Fong.
- **Liza Minnelli**: Liza Minnelli is a real person and the posts are straightforward discussions about her.

---

## PER-PASS GO / NO-GO RECOMMENDATIONS

**Pass 1 — Author-literal:** NO-GO — 5/1217 candidates above threshold. Author-literal sweep cleanly surfaces recurring performance signatures. Recommend promoting to full build.

**Pass 2 — Author-templates:** GO — 26 templates found. Template detection is real but low-volume. Recommend including in full build with lower fill threshold if needed.

**Pass 3 — Seeded body:** GO — 14 seeded terms with >= 5 thread spread. Seeded body search is a useful confirmation layer, not discovery.

**Pass 4 — Phrase emergence:** CONDITIONAL — estimated false-positive rate 75% among classified sample. 300 candidates >= K=8 threads. Recommend tuning K upward or adding part-of-speech filter before full build.

---

## FULL-BUILD ARCHITECTURE RECOMMENDATION

Based on spike findings:

1. **Signature detection (Passes 1–2)** is the primary persona-discovery mechanism.
   Run on full corpus. Author field is small and fast.

2. **Seeded body sweep (Pass 3)** is the confirmation / body-invocation layer.
   Run with an expanded seed list (Pass 1 handles + Pass 4 survivors + known NYT names).

3. **Phrase emergence (Pass 4)** is the unseeded discovery engine for non-proper-name
   cultural objects (catchphrases, folk phrases, DL-native expressions like "Poo Shoes").
   Needs K tuning and/or POS filter before full build.

4. **Classification** over bounded candidates. Use Claude (not 4o-mini) — neutrality
   and nuance matter for the persona/catchphrase/saga distinction.

5. **Manner pass (Pass 5):** Warranted for 4 confirmed shared_character cases.

---

## Deliverables

| File | Contents |
|---|---|
| `output/spike_pass1_authors.json` | 1217 handles with frequency + thread spread |
| `output/spike_pass2_templates.json` | 26 author-field templates with fills |
| `output/spike_pass3_body.json` | 21 seeded body search results |
| `output/spike_pass4_phrases.json` | 300 top emergent phrase candidates |
| `output/spike_classify.json` | 150 classified candidates |
| `DL_PERSONA_SPIKE.md` | This report |
