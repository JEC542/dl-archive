# Spike Seeded Pass — Full Corpus Results
## Appended to DL_PERSONA_SPIKE

**Run date:** August 2026
**Corpus:** `kcyzvdrtjjshcckosjeb` DataLounge archive (3.45M posts, 41,417 threads)
**Method:** Full-corpus stream by record_id PK; client-side string matching.

---

## DENOMINATOR CONFIRMATION

| Source | Count |
|---|---|
| dl_scrape_manifest (authoritative) | 42,384 |
| thread_meta in scratch DB | 41,417 |
| Difference (manifest threads w/ no body posts) | 967 |

IDF denominator (where used): **41,417**

**Corpus threads-per-year (§5 coverage denominator for all trajectories):**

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

---

## BODY SEED RESULTS
| Label | Class | Spread | Count | First seen | Last seen |
|---|---|---|---|---|---|
| `eldergay` | folk-vocab | **1,914** | 2,861 | 2011-11-04 | 2025-04-01 |
| `mary_exclamation` | folk-vocab | **2,165** | 2,858 | 2007-11-09 | 2025-09-06 |
| `muriel` | folk-vocab+persona | **1,568** | 2,921 | 2007-03-02 | 2025-03-05 |
| `peg_term` | folk-vocab? | **1,744** | 2,923 | 2007-09-13 | 2025-03-08 |
| `helen_lawson` | persona | **440** | 621 | 2008-03-04 | 2025-02-09 |
| `neely` | persona | **139** | 323 | 2009-03-22 | 2025-02-09 |
| `judy_garland_constellation` | persona | **1,371** | 2,340 | 2007-05-28 | 2025-03-12 |
| `liza` | persona | **5,654** | 14,503 | 2001-09-11 | 2025-11-15 |
| `dr_lulu_fong` | persona | **0** | 0 |  |  |
| `simon_halls` | persona | **69** | 117 | 2011-02-06 | 2025-03-07 |
| `naughty_nicole` | persona | **0** | 0 |  |  |
| `voice_of_the_night` | persona | **23** | 28 | 2010-04-09 | 2024-02-28 |
| `ann_margret` | persona | **192** | 353 | 2008-04-03 | 2025-03-01 |
| `poo_shoes` | saga | **180** | 414 | 2015-01-13 | 2025-01-31 |
| `ruth_madoff_frame` | saga | **793** | 936 | 2007-05-14 | 2025-11-22 |
| `ruth_madoff_frame_ext` | saga | **3** | 3 | 2022-10-14 | 2022-10-14 |
| `valley_of_the_dolls` | saga | **210** | 289 | 2011-03-23 | 2025-02-28 |
| `freeper` | folk-vocab | **445** | 735 | 2001-09-11 | 2024-10-25 |
| `dionne_warwick` | persona | **251** | 396 | 2009-03-22 | 2025-02-09 |
| `posting_as` | folk-vocab | **99** | 122 | 2009-08-06 | 2024-11-14 |

### Per-Seed Detail + Trajectory
> **COVERAGE RULE (§5):** Trajectory counts are raw post occurrences per year. Read each against 'Corpus threads that year' to get a RATE, not a raw count. A peak in year Y means 'documented in Y', NOT 'flared/faded in Y' without normalization.

`create_timestamp` fill rate: see thread_meta denominator below. Trajectories cover the 29,813 threads with dated posts (of 41,417 total).

#### `eldergay` — folk-vocab

**Match terms:** `eldergay`  
**Spread:** 1,914 distinct threads  
**Total occurrences:** 2,861  
**First seen:** 2011-11-04  
**Last seen:** 2025-04-01  
**Note:** folk-vocab; coined DL term for older gay men; expect wide spread, low concentration  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2011 | 6 | 167 | 35.9 |
| 2012 | 82 | 188 | 436.2 |
| 2013 | 11 | 244 | 45.1 |
| 2015 | 77 | 3,553 | 21.7 |
| 2016 | 33 | 474 | 69.6 |
| 2017 | 119 | 552 | 215.6 |
| 2018 | 77 | 671 | 114.8 |
| 2019 | 127 | 889 | 142.9 |
| 2020 | 247 | 2,857 | 86.5 |
| 2021 | 509 | 5,833 | 87.3 |
| 2022 | 394 | 3,045 | 129.4 |
| 2023 | 257 | 4,637 | 55.4 |
| 2024 | 235 | 5,290 | 44.4 |
| 2025 | 31 | 832 | 37.3 |

#### `mary_exclamation` — folk-vocab

**Match terms:** `mary!`  
**Spread:** 2,165 distinct threads  
**Total occurrences:** 2,858  
**First seen:** 2007-11-09  
**Last seen:** 2025-09-06  
**Note:** DL exclamation; lowercase match on 'mary!' — expect very high spread  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2007 | 1 | 17 | 58.8 |
| 2008 | 5 | 122 | 41.0 |
| 2009 | 8 | 111 | 72.1 |
| 2010 | 24 | 154 | 155.8 |
| 2011 | 39 | 167 | 233.5 |
| 2012 | 38 | 188 | 202.1 |
| 2013 | 21 | 244 | 86.1 |
| 2014 | 30 | 172 | 174.4 |
| 2015 | 167 | 3,553 | 47.0 |
| 2016 | 62 | 474 | 130.8 |
| 2017 | 105 | 552 | 190.2 |
| 2018 | 89 | 671 | 132.6 |
| 2019 | 132 | 889 | 148.5 |
| 2020 | 234 | 2,857 | 81.9 |
| 2021 | 415 | 5,833 | 71.1 |
| 2022 | 275 | 3,045 | 90.3 |
| 2023 | 274 | 4,637 | 59.1 |
| 2024 | 294 | 5,290 | 55.6 |
| 2025 | 36 | 832 | 43.3 |

#### `muriel` — folk-vocab+persona

**Match terms:** `muriel`  
**Spread:** 1,568 distinct threads  
**Total occurrences:** 2,921  
**First seen:** 2007-03-02  
**Last seen:** 2025-03-05  
**Note:** Appears in both folk-vocab and persona lists; DL's fictional moderator  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2007 | 1 | 17 | 58.8 |
| 2011 | 2 | 167 | 12.0 |
| 2012 | 5 | 188 | 26.6 |
| 2013 | 1 | 244 | 4.1 |
| 2014 | 4 | 172 | 23.3 |
| 2015 | 26 | 3,553 | 7.3 |
| 2016 | 20 | 474 | 42.2 |
| 2017 | 38 | 552 | 68.8 |
| 2018 | 42 | 671 | 62.6 |
| 2019 | 116 | 889 | 130.5 |
| 2020 | 306 | 2,857 | 107.1 |
| 2021 | 464 | 5,833 | 79.5 |
| 2022 | 247 | 3,045 | 81.1 |
| 2023 | 307 | 4,637 | 66.2 |
| 2024 | 270 | 5,290 | 51.0 |
| 2025 | 30 | 832 | 36.1 |

#### `peg_term` — folk-vocab?

**Match terms:** `peg`  
**Spread:** 1,744 distinct threads  
**Total occurrences:** 2,923  
**First seen:** 2007-09-13  
**Last seen:** 2025-03-08  
**Note:** Low-confidence; common word — spread and context will reveal whether it's the DL Republican-lesbian character or noise  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2007 | 4 | 17 | 235.3 |
| 2008 | 12 | 122 | 98.4 |
| 2009 | 10 | 111 | 90.1 |
| 2010 | 10 | 154 | 64.9 |
| 2011 | 18 | 167 | 107.8 |
| 2012 | 22 | 188 | 117.0 |
| 2013 | 27 | 244 | 110.7 |
| 2014 | 34 | 172 | 197.7 |
| 2015 | 145 | 3,553 | 40.8 |
| 2016 | 85 | 474 | 179.3 |
| 2017 | 96 | 552 | 173.9 |
| 2018 | 86 | 671 | 128.2 |
| 2019 | 111 | 889 | 124.9 |
| 2020 | 241 | 2,857 | 84.4 |
| 2021 | 369 | 5,833 | 63.3 |
| 2022 | 249 | 3,045 | 81.8 |
| 2023 | 345 | 4,637 | 74.4 |
| 2024 | 296 | 5,290 | 56.0 |
| 2025 | 22 | 832 | 26.4 |

#### `helen_lawson` — persona

**Match terms:** `helen lawson`  
**Spread:** 440 distinct threads  
**Total occurrences:** 621  
**First seen:** 2008-03-04  
**Last seen:** 2025-02-09  
**Note:** Valley of the Dolls character; confirmed shared_character in Pass 3  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2008 | 3 | 122 | 24.6 |
| 2010 | 6 | 154 | 39.0 |
| 2011 | 5 | 167 | 29.9 |
| 2012 | 12 | 188 | 63.8 |
| 2013 | 3 | 244 | 12.3 |
| 2014 | 9 | 172 | 52.3 |
| 2015 | 30 | 3,553 | 8.4 |
| 2016 | 12 | 474 | 25.3 |
| 2017 | 25 | 552 | 45.3 |
| 2018 | 8 | 671 | 11.9 |
| 2019 | 16 | 889 | 18.0 |
| 2020 | 63 | 2,857 | 22.1 |
| 2021 | 67 | 5,833 | 11.5 |
| 2022 | 39 | 3,045 | 12.8 |
| 2023 | 46 | 4,637 | 9.9 |
| 2024 | 75 | 5,290 | 14.2 |
| 2025 | 3 | 832 | 3.6 |

#### `neely` — persona

**Match terms:** `neely`, `neely o'hara`  
**Spread:** 139 distinct threads  
**Total occurrences:** 323  
**First seen:** 2009-03-22  
**Last seen:** 2025-02-09  
**Note:** Neely O'Hara — Valley of the Dolls character  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2009 | 1 | 111 | 9.0 |
| 2010 | 4 | 154 | 26.0 |
| 2011 | 5 | 167 | 29.9 |
| 2012 | 3 | 188 | 16.0 |
| 2014 | 2 | 172 | 11.6 |
| 2015 | 10 | 3,553 | 2.8 |
| 2016 | 7 | 474 | 14.8 |
| 2017 | 7 | 552 | 12.7 |
| 2018 | 6 | 671 | 8.9 |
| 2019 | 6 | 889 | 6.7 |
| 2020 | 12 | 2,857 | 4.2 |
| 2021 | 14 | 5,833 | 2.4 |
| 2022 | 12 | 3,045 | 3.9 |
| 2023 | 93 | 4,637 | 20.1 |
| 2024 | 20 | 5,290 | 3.8 |
| 2025 | 2 | 832 | 2.4 |

#### `judy_garland_constellation` — persona

**Match terms:** `judy garland`, `momma`  
**Spread:** 1,371 distinct threads  
**Total occurrences:** 2,340  
**First seen:** 2007-05-28  
**Last seen:** 2025-03-12  
**Note:** Judy Garland / Momma persona cluster  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2007 | 3 | 17 | 176.5 |
| 2008 | 8 | 122 | 65.6 |
| 2009 | 15 | 111 | 135.1 |
| 2010 | 28 | 154 | 181.8 |
| 2011 | 21 | 167 | 125.7 |
| 2012 | 49 | 188 | 260.6 |
| 2013 | 47 | 244 | 192.6 |
| 2014 | 29 | 172 | 168.6 |
| 2015 | 160 | 3,553 | 45.0 |
| 2016 | 46 | 474 | 97.0 |
| 2017 | 145 | 552 | 262.7 |
| 2018 | 45 | 671 | 67.1 |
| 2019 | 142 | 889 | 159.7 |
| 2020 | 131 | 2,857 | 45.9 |
| 2021 | 273 | 5,833 | 46.8 |
| 2022 | 159 | 3,045 | 52.2 |
| 2023 | 144 | 4,637 | 31.1 |
| 2024 | 261 | 5,290 | 49.3 |
| 2025 | 37 | 832 | 44.5 |

#### `liza` — persona

**Match terms:** `liza`, `liza minnelli`  
**Spread:** 5,654 distinct threads  
**Total occurrences:** 14,503  
**First seen:** 2001-09-11  
**Last seen:** 2025-11-15  
**Note:** Liza Minnelli — DL obsession and voiced persona  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2001 | 1 | 0 | — |
| 2006 | 1 | 0 | — |
| 2007 | 15 | 17 | 882.4 |
| 2008 | 39 | 122 | 319.7 |
| 2009 | 61 | 111 | 549.5 |
| 2010 | 132 | 154 | 857.1 |
| 2011 | 122 | 167 | 730.5 |
| 2012 | 250 | 188 | 1329.8 |
| 2013 | 236 | 244 | 967.2 |
| 2014 | 215 | 172 | 1250.0 |
| 2015 | 684 | 3,553 | 192.5 |
| 2016 | 289 | 474 | 609.7 |
| 2017 | 678 | 552 | 1228.3 |
| 2018 | 579 | 671 | 862.9 |
| 2019 | 538 | 889 | 605.2 |
| 2020 | 1,200 | 2,857 | 420.0 |
| 2021 | 1,919 | 5,833 | 329.0 |
| 2022 | 1,304 | 3,045 | 428.2 |
| 2023 | 1,057 | 4,637 | 227.9 |
| 2024 | 1,314 | 5,290 | 248.4 |
| 2025 | 189 | 832 | 227.2 |

#### `dr_lulu_fong` — persona

**Match terms:** `dr lulu fong`, `lulu fong`  
**Spread:** 0 distinct threads  
**Total occurrences:** 0  
**First seen:**   
**Last seen:**   
**Note:** Dr Lulu Fong — recurring handle, 10 threads  

_No dated occurrences._

#### `simon_halls` — persona

**Match terms:** `simon halls squirrel`, `simon halls`  
**Spread:** 69 distinct threads  
**Total occurrences:** 117  
**First seen:** 2011-02-06  
**Last seen:** 2025-03-07  
**Note:** Simon Halls Squirrel — recurring handle  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2011 | 3 | 167 | 18.0 |
| 2012 | 1 | 188 | 5.3 |
| 2013 | 3 | 244 | 12.3 |
| 2014 | 6 | 172 | 34.9 |
| 2015 | 21 | 3,553 | 5.9 |
| 2016 | 3 | 474 | 6.3 |
| 2017 | 31 | 552 | 56.2 |
| 2018 | 3 | 671 | 4.5 |
| 2019 | 3 | 889 | 3.4 |
| 2021 | 6 | 5,833 | 1.0 |
| 2022 | 4 | 3,045 | 1.3 |
| 2023 | 7 | 4,637 | 1.5 |
| 2024 | 8 | 5,290 | 1.5 |
| 2025 | 1 | 832 | 1.2 |

#### `naughty_nicole` — persona

**Match terms:** `naughty nicole`  
**Spread:** 0 distinct threads  
**Total occurrences:** 0  
**First seen:**   
**Last seen:**   
**Note:** Naughty Nicole — recurring handle  

_No dated occurrences._

#### `voice_of_the_night` — persona

**Match terms:** `the voice of the night`, `voice of the night`  
**Spread:** 23 distinct threads  
**Total occurrences:** 28  
**First seen:** 2010-04-09  
**Last seen:** 2024-02-28  
**Note:** The Voice of the Night — recurring handle  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2010 | 2 | 154 | 13.0 |
| 2015 | 1 | 3,553 | 0.3 |
| 2016 | 1 | 474 | 2.1 |
| 2019 | 1 | 889 | 1.1 |
| 2020 | 4 | 2,857 | 1.4 |
| 2021 | 3 | 5,833 | 0.5 |
| 2023 | 1 | 4,637 | 0.2 |
| 2024 | 1 | 5,290 | 0.2 |

#### `ann_margret` — persona

**Match terms:** `ann-margret`, `ann margret`  
**Spread:** 192 distinct threads  
**Total occurrences:** 353  
**First seen:** 2008-04-03  
**Last seen:** 2025-03-01  
**Note:** Recurring DL obsession; confirmed 8 threads in 50k sample  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2008 | 4 | 122 | 32.8 |
| 2009 | 2 | 111 | 18.0 |
| 2010 | 3 | 154 | 19.5 |
| 2011 | 5 | 167 | 29.9 |
| 2012 | 3 | 188 | 16.0 |
| 2013 | 4 | 244 | 16.4 |
| 2014 | 3 | 172 | 17.4 |
| 2015 | 10 | 3,553 | 2.8 |
| 2016 | 24 | 474 | 50.6 |
| 2017 | 3 | 552 | 5.4 |
| 2018 | 5 | 671 | 7.5 |
| 2019 | 1 | 889 | 1.1 |
| 2020 | 24 | 2,857 | 8.4 |
| 2021 | 44 | 5,833 | 7.5 |
| 2022 | 38 | 3,045 | 12.5 |
| 2023 | 50 | 4,637 | 10.8 |
| 2024 | 22 | 5,290 | 4.2 |
| 2025 | 2 | 832 | 2.4 |

#### `poo_shoes` — saga

**Match terms:** `poo shoes`  
**Spread:** 180 distinct threads  
**Total occurrences:** 414  
**First seen:** 2015-01-13  
**Last seen:** 2025-01-31  
**Note:** Poo Shoes — confirmed shared_character; tight 2016 cluster in 50k sample  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2015 | 7 | 3,553 | 2.0 |
| 2016 | 174 | 474 | 367.1 |
| 2017 | 34 | 552 | 61.6 |
| 2018 | 12 | 671 | 17.9 |
| 2019 | 15 | 889 | 16.9 |
| 2020 | 20 | 2,857 | 7.0 |
| 2021 | 15 | 5,833 | 2.6 |
| 2022 | 16 | 3,045 | 5.3 |
| 2023 | 29 | 4,637 | 6.3 |
| 2024 | 10 | 5,290 | 1.9 |
| 2025 | 2 | 832 | 2.4 |

#### `ruth_madoff_frame` — saga

**Match terms:** `ruth madoff`, `living on`, `$1.9`  
**Spread:** 793 distinct threads  
**Total occurrences:** 936  
**First seen:** 2007-05-14  
**Last seen:** 2025-11-22  
**Note:** Ruth Madoff snowclone frame; 'living on $X in Y' — match frame tokens; also tested separately for frame extension (see ruth_madoff_frame_ext)  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2007 | 2 | 17 | 117.6 |
| 2008 | 5 | 122 | 41.0 |
| 2009 | 2 | 111 | 18.0 |
| 2010 | 2 | 154 | 13.0 |
| 2011 | 7 | 167 | 41.9 |
| 2012 | 11 | 188 | 58.5 |
| 2013 | 13 | 244 | 53.3 |
| 2014 | 3 | 172 | 17.4 |
| 2015 | 46 | 3,553 | 12.9 |
| 2016 | 15 | 474 | 31.6 |
| 2017 | 18 | 552 | 32.6 |
| 2018 | 33 | 671 | 49.2 |
| 2019 | 30 | 889 | 33.7 |
| 2020 | 87 | 2,857 | 30.5 |
| 2021 | 136 | 5,833 | 23.3 |
| 2022 | 89 | 3,045 | 29.2 |
| 2023 | 93 | 4,637 | 20.1 |
| 2024 | 77 | 5,290 | 14.6 |
| 2025 | 18 | 832 | 21.6 |

#### `ruth_madoff_frame_ext` — saga

**Match terms:** regex: `living on \$[\d,\.]+\s+(million\s+)?in\s+[a-z]`  
**Spread:** 3 distinct threads  
**Total occurrences:** 3  
**First seen:** 2022-10-14  
**Last seen:** 2022-10-14  
**Note:** Snowclone frame extension: 'living on $X in [place]' applied to OTHER targets  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2022 | 1 | 3,045 | 0.3 |

#### `valley_of_the_dolls` — saga

**Match terms:** `valley of the dolls`  
**Spread:** 210 distinct threads  
**Total occurrences:** 289  
**First seen:** 2011-03-23  
**Last seen:** 2025-02-28  
**Note:** Source text for the Dolls constellation  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2011 | 4 | 167 | 24.0 |
| 2012 | 2 | 188 | 10.6 |
| 2013 | 2 | 244 | 8.2 |
| 2014 | 2 | 172 | 11.6 |
| 2015 | 21 | 3,553 | 5.9 |
| 2016 | 11 | 474 | 23.2 |
| 2017 | 16 | 552 | 29.0 |
| 2018 | 8 | 671 | 11.9 |
| 2019 | 4 | 889 | 4.5 |
| 2020 | 15 | 2,857 | 5.3 |
| 2021 | 43 | 5,833 | 7.4 |
| 2022 | 18 | 3,045 | 5.9 |
| 2023 | 20 | 4,637 | 4.3 |
| 2024 | 16 | 5,290 | 3.0 |
| 2025 | 6 | 832 | 7.2 |

#### `freeper` — folk-vocab

**Match terms:** `freeper`  
**Spread:** 445 distinct threads  
**Total occurrences:** 735  
**First seen:** 2001-09-11  
**Last seen:** 2024-10-25  
**Note:** Confirmed catchphrase; community label  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2001 | 1 | 0 | — |
| 2008 | 7 | 122 | 57.4 |
| 2009 | 21 | 111 | 189.2 |
| 2010 | 18 | 154 | 116.9 |
| 2011 | 21 | 167 | 125.7 |
| 2012 | 42 | 188 | 223.4 |
| 2013 | 28 | 244 | 114.8 |
| 2014 | 35 | 172 | 203.5 |
| 2015 | 252 | 3,553 | 70.9 |
| 2016 | 36 | 474 | 75.9 |
| 2017 | 11 | 552 | 19.9 |
| 2018 | 11 | 671 | 16.4 |
| 2019 | 15 | 889 | 16.9 |
| 2020 | 42 | 2,857 | 14.7 |
| 2021 | 62 | 5,833 | 10.6 |
| 2022 | 14 | 3,045 | 4.6 |
| 2023 | 13 | 4,637 | 2.8 |
| 2024 | 20 | 5,290 | 3.8 |

#### `dionne_warwick` — persona

**Match terms:** `dionne warwick`  
**Spread:** 251 distinct threads  
**Total occurrences:** 396  
**First seen:** 2009-03-22  
**Last seen:** 2025-02-09  
**Note:** Recurring DL voiced-persona obsession  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2009 | 4 | 111 | 36.0 |
| 2010 | 2 | 154 | 13.0 |
| 2012 | 8 | 188 | 42.6 |
| 2013 | 2 | 244 | 8.2 |
| 2014 | 8 | 172 | 46.5 |
| 2015 | 32 | 3,553 | 9.0 |
| 2016 | 7 | 474 | 14.8 |
| 2017 | 11 | 552 | 19.9 |
| 2018 | 3 | 671 | 4.5 |
| 2019 | 9 | 889 | 10.1 |
| 2020 | 42 | 2,857 | 14.7 |
| 2021 | 57 | 5,833 | 9.8 |
| 2022 | 34 | 3,045 | 11.2 |
| 2023 | 49 | 4,637 | 10.6 |
| 2024 | 26 | 5,290 | 4.9 |
| 2025 | 2 | 832 | 2.4 |

#### `posting_as` — folk-vocab

**Match terms:** `posting as`  
**Spread:** 99 distinct threads  
**Total occurrences:** 122  
**First seen:** 2009-08-06  
**Last seen:** 2024-11-14  
**Note:** Meta-acknowledgment of persona performance  

| Year | Occurrences | Corpus threads | Occ/1k threads |
|---|---|---|---|
| 2009 | 3 | 111 | 27.0 |
| 2010 | 1 | 154 | 6.5 |
| 2012 | 3 | 188 | 16.0 |
| 2013 | 3 | 244 | 12.3 |
| 2014 | 2 | 172 | 11.6 |
| 2015 | 8 | 3,553 | 2.3 |
| 2016 | 5 | 474 | 10.5 |
| 2017 | 5 | 552 | 9.1 |
| 2018 | 3 | 671 | 4.5 |
| 2019 | 7 | 889 | 7.9 |
| 2020 | 6 | 2,857 | 2.1 |
| 2021 | 11 | 5,833 | 1.9 |
| 2022 | 16 | 3,045 | 5.3 |
| 2023 | 14 | 4,637 | 3.0 |
| 2024 | 8 | 5,290 | 1.5 |

---

## AUTHOR TEMPLATE RESULTS

_Author-field only — body is the wrong field for handle signatures._

#### `troll_suffix` — pattern: `troll` (suffix)

**Note:** Handles ending in 'troll' — e.g. '2015 Poll Troll', 'Drama Troll'  
**Distinct fills:** 13  

| Fill | Spread | Count |
|---|---|---|
| `2015 Poll` | 4 | 158 |
| `2012 Poll` | 2 | 61 |
| `2013 Poll` | 1 | 50 |
| `Brenton Thwaites` | 1 | 187 |
| `Disaster` | 1 | 3 |
| `Analyze His Ass` | 1 | 2 |
| `The Nick Baga` | 1 | 16 |
| `Back to school teacher` | 1 | 6 |
| `2018 Poll` | 1 | 39 |
| `Justin Trudeau Concern` | 1 | 271 |
| `Inside Sources` | 1 | 216 |
| `Pennsylsconsin Yard Sign` | 1 | 85 |
| `TIB` | 1 | 433 |

#### `mrs_prefix` — pattern: `mrs ` (prefix)

**Note:** Handles beginning 'Mrs ' — honorific pose  
**Distinct fills:** 2  

| Fill | Spread | Count |
|---|---|---|
| `Patrick Campbell` | 1 | 2 |
| `Stephen Fry` | 1 | 105 |

#### `dr_prefix` — pattern: `dr ` (prefix)

**Note:** Handles beginning 'Dr ' — honorific, Dr Lulu Fong dominant  
**Distinct fills:** 1  

| Fill | Spread | Count |
|---|---|---|
| `Lulu Fong` | 10 | 289 |

#### `miss_prefix` — pattern: `miss ` (prefix)

**Note:** Handles beginning 'Miss '  
**Distinct fills:** 5  

| Fill | Spread | Count |
|---|---|---|
| `Stomach Pump` | 2 | 49 |
| `Manners` | 1 | 1 |
| `Warwick` | 1 | 19 |
| `Julia Meade` | 1 | 383 |
| `Gale` | 1 | 17 |

#### `brought_to_you_by` — pattern: `brought to you by` (substring)

**Note:** Handles containing 'brought to you by' — DL sponsor parody  
**Distinct fills:** 4  

| Fill | Spread | Count |
|---|---|---|
| `a gay man who shakes his head everyday at your foolishness` | 1 | 43 |
| `: Maricio and Farrah's nooners` | 1 | 601 |
| `: the pissed off paps` | 1 | 603 |
| `Juvederm` | 1 | 352 |


---

## KNOWN-POSITIVE ANSWER KEY

These seeds are hand-adjudicated real objects. Flag any with spread < 10 as a data gap.
`peg` is the one genuine uncertain — report its spread and let a human judge.
