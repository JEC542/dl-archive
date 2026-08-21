# Author-Field Pull — Naughty Nicole / Peg / Dionne Warwick
## Appended to DL_PERSONA_SPIKE

**Run date:** August 2026
**Corpus:** `kcyzvdrtjjshcckosjeb` DataLounge archive (41,417 threads, 3.49M posts)
**Purpose:** locate NYT-named fictional habitués in AUTHOR field (where performances live),
not body (where zero hits misled the seeded pass).

---

## DENOMINATOR CONFIRMATION

| Source | Count |
|---|---|
| dl_scrape_manifest (authoritative) | 42,384 |
| thread_meta (threads with body posts) | 41,417 |
| Difference | 967 |

**Corpus threads-per-year (§5 coverage denominator):**

| Year | Corpus threads |
|---|---|
| 2003 | 1 |
| 2007 | 17 |
| 2008 | 122 |
| 2009 | 111 |
| 2010 | 154 |
| 2011 | 167 |
| 2012 | 188 |
| 2013 | 244 |
| 2014 | 172 |
| 2015 | 3,553 |
| 2016 | 474 |
| 2017 | 552 |
| 2018 | 671 |
| 2019 | 889 |
| 2020 | 2,857 |
| 2021 | 5,833 |
| 2022 | 3,045 |
| 2023 | 4,637 |
| 2024 | 5,290 |
| 2025 | 832 |
| 2026 | 4 |

> **COVERAGE RULE:** All trajectories below are raw occurrences per year. Divide by
> "Corpus threads" column to get a rate. A peak in year Y = *documented in Y*, NOT
> "flared/faded in Y" without that normalization.

---

## PULL 1 — Naughty Nicole (author field)

**Exact match** (`author == "naughty nicole"`):
spread=3  count=980
first=2019-03-10
last=2020-05-26

**Contains match** (`author contains "naughty nicole"`):
spread=3  count=980  first=2019-03-10  last=2020-05-26

### Trajectory (contains match)

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2019 | 601 | 889 | 676.0 |
| 2020 | 302 | 2,857 | 105.7 |

### Thread IDs — reading queue (Naughty Nicole author, contains match)

- 23345201
- 26028944
- 26623082

---

## PULL 2 — Peg (author field + body context disambiguation)

### 2a. Author field

**Exact** (`author == "peg"`):
spread=0  count=0

**Prefix** (`author starts with "peg "`):
spread=0  count=0

**Token** (`author contains standalone "peg"` — union of above):
spread=0  count=0  first=  last=

Author Peg union (exact + prefix + token): **0 distinct threads**

### Trajectory (author token match)

_No dated occurrences._

### 2b. Body context (peg token + republican/lesbian disambiguation)

Context words: republican, GOP, conservative, lesbian, log cabin, right-wing

spread=20  count=24  first=2015-07-28  last=2024-08-24

### Trajectory (body context match)

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2015 | 1 | 3,553 | 0.3 |
| 2016 | 1 | 474 | 2.1 |
| 2018 | 1 | 671 | 1.5 |
| 2019 | 3 | 889 | 3.4 |
| 2020 | 1 | 2,857 | 0.4 |
| 2021 | 5 | 5,833 | 0.9 |
| 2022 | 1 | 3,045 | 0.3 |
| 2023 | 2 | 4,637 | 0.4 |
| 2024 | 3 | 5,290 | 0.6 |

### Overlap: author-Peg ∩ body-context-Peg

**0 threads appear in BOTH sets** — these are the highest-confidence
"Peg the character" evidence (threads where someone posted AS Peg AND the thread discusses
Republican/lesbian context).

Overlap thread IDs:
_None._

### Thread IDs — Author Peg (reading queue)

_None found._

### Thread IDs — Body-context Peg (reading queue)

- 15574084
- 16591734
- 18970044
- 22542097
- 23887590
- 24120696
- 27201876
- 27663014
- 28010440
- 28499495
- 30058992
- 31350776
- 32647452
- 34188096
- 34322401
- 34442267
- 34707253
- 35520037
- 36251504
- 36554961

---

## PULL 3 — Dionne Warwick (author field confirmation)

Body-mention spread already confirmed in seeded pass: **251 threads**.
This pull confirms whether people POSTED AS Dionne (author field = performance).

**Author contains "dionne warwick":**
spread=0  count=0  first=  last=

### Trajectory (author match)

_No dated occurrences._

### Thread IDs — Dionne Warwick author (reading queue)

_None found._

---

## SUMMARY TABLE

| Pull | Author spread | Body spread | Notes |
|---|---|---|---|
| Naughty Nicole | 3 | 0 (seeded pass) | Handle-only persona; author field is the signal |
| Peg (character) | 0 | 20 (context-filtered) | Overlap: 0 threads |
| Dionne Warwick | 0 | 251 (seeded pass) | Author confirms performance vs. discussion |

---

## NEXT STEP

Human reads the thread_id lists above. These are the reading queues.
No classification — locate and quantify only, per brief.
