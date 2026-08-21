# verificatia <-> sizemeat — targeted pair co-occurrence

**Run date:** 2026-08-21
**Question:** do these two travel together, or are they independent?
**Why targeted:** concentration-ranking scores tokens individually, so a pair that
co-fires is invisible to it — each term just reads as ordinary mid-spread vocab.
**Method:** windowed Supabase `ilike` sweep over all 950 posts matching either
surface form, then word-boundary regex measured on the cleaned body. Surface forms
swept: `verificatia`; `sizemeat`, `size meat`.
**Scope:** retrieval and counting only. No decoding, no classification.

---

## POST-LEVEL

| Metric | Posts | % of that term's posts |
|---|---|---|
| Contains `verificatia` | 380 | — |
| Contains `sizemeat` | 836 | — |
| **Both in the same post** | **266** | v: 70.0% · s: 31.8% |
| `verificatia` with no `sizemeat` | 114 | 30.0% of verificatia |
| `sizemeat` with no `verificatia` | 570 | 68.2% of sizemeat |

**Directional asymmetry:** 70.0% of `verificatia` posts also carry
`sizemeat`, against 31.8% the other way.

## THREAD-LEVEL

| Metric | Threads |
|---|---|
| Threads with `verificatia` | 334 |
| Threads with `sizemeat` | 687 |
| **Threads with both** | **247** |
| `verificatia` threads that also have `sizemeat` | 247 / 334 (74.0%) |
| `sizemeat` threads that also have `verificatia` | 247 / 687 (36.0%) |

## ADJACENCY (within co-occurring posts)

| Metric | Value |
|---|---|
| Co-occurring posts measured | 266 |
| Median char distance between the two terms | 15 |
| Within 40 chars of each other | 262 (98.5%) |
| `verificatia` appears first | 136 (51.1%) |

## CO-OCCURRENCE BY YEAR

_Date caveat: `create_timestamp` is null for a large clustered slice of the corpus (every `—` in the TSV), and where it is set for post-July-2021 captures it is stamped 4–5h too late. See `reports/timestamp_provenance_audit.md`. Neither affects the post/thread co-occurrence counts above; both affect this year histogram only at the margin (year boundaries) and by omitting undated posts._

2009:1 | 2010:2 | 2013:2 | 2014:2 | 2015:4 | 2016:3 | 2017:7 | 2018:14 | 2019:10 | 2020:27 | 2021:34 | 2022:26 | 2023:27 | 2024:33 | 2025:4

---

## VERBATIM — co-occurring posts (earliest 25)

| Date | Thread | Snippet |
|---|---|---|
| 2009-12-01 | 8595471 | `We require verificatia of ten inches minimum to determine sizemeat status.` |
| 2010-01-30 | 8814133 | `Any verificatia of size meat on Mister Curtis?` |
| 2010-04-27 | 9153076 | `Verificatia of size meat?` |
| 2013-01-01 | 12296941 | `na Turner getting here? We have heard that Tyrone Power has sizemeat and must ask her for verificatia.` |
| 2013-01-01 | 12296941 | `[quote]We have heard that Tyrone Power has sizemeat and must ask her for verificatia. Lana wouldn't know. Check with Errol Flynn - he can confirm it for you.` |
| 2014-02-06 | 10123237 | `Verificatia of size meat?` |
| 2014-04-17 | 10301970 | `Verificatia of Sirhan Squared Sizemeat?` |
| 2015-07-01 | 15436358 | `Verificatia of size meat?` |
| 2015-07-06 | 15485084 | `Verificatia of size meat?` |
| 2015-08-08 | 15671355 | `Verificatia of size meat?` |
| 2015-11-01 | 15988694 | `R183, we're going to need a sizemeat verificatia on Olyphant, please.` |
| 2016-04-16 | 16770016 | `I've been unable to ascertain an angle to perform verificatia of sizemeat.` |
| 2016-05-27 | 16977558 | `R6 Verificatia of sizemeat?` |
| 2016-12-30 | 16739338 | `Verificatia of Arthur's massive sizemeat (rumored)?` |
| 2017-04-19 | 18737960 | `perhaps he was 'suicided' as is so common these days Sizemeat verificatia?` |
| 2017-04-21 | 18737960 | `Verificatia of size meat?` |
| 2017-08-19 | 19472047 | `Verificatia of sizemeat?` |
| 2017-10-13 | 19814049 | `Verificatia of sizemeat?` |
| 2017-10-26 | 19886298 | `Erna asked me for verificatia of sizemeat! The nerve!` |
| 2017-12-02 | 19499615 | `Verificatia of sizemeat remains tragically elusive.` |
| 2017-12-13 | 20190830 | `Verificatia of sizemeat?` |
| 2018-02-27 | 20717543 | `Ah--I was just about to ask about sizemeat verificatia.` |
| 2018-03-10 | 20778823 | `Sizemeat verificatia?` |
| 2018-03-30 | 20352413 | `Sizemeat verificatia?` |
| 2018-04-10 | 20976635 | `Verificatia of sizemeat?` |

## VERBATIM — `verificatia` WITHOUT `sizemeat` (earliest 25)

| Date | Thread | Snippet |
|---|---|---|
| 2011-06-26 | 9999645 | `i see we have verificatia of tiny meat.` |
| 2012-12-22 | 9767563 | `Do we have verificatia?` |
| 2015-06-07 | 15445045 | `ing boyfriends! Love Christian Borle. He's got that fun goofy, have-a-good-time vibe. Any verificatia?` |
| 2015-06-22 | 15484467 | `No need to ask for Verificatia....` |
| 2015-06-30 | 14964916 | `[quote] 10" Verificatia?` |
| 2015-07-03 | 15531085 | `If you can't be bothered to post verificatia of the asses in question, then FUCK OFF AND DIE!` |
| 2015-07-09 | 15464526 | `Verificatia of him swallowing, please. Which scene?` |
| 2015-07-18 | 15587957 | `Your problem, OP, was your demand for video verificatia of their cock size.` |
| 2015-12-17 | 16166107 | `Verificatia of Max Baer Jr/Jethro Bodine size-meat?` |
| 2016-04-16 | 16770016 | `He appears to be a mixed Brazilian dude, that is enough verificatia for me!` |
| 2016-08-24 | 17480639 | `Verificatia of Hibernian size-meat?` |
| 2016-10-14 | 17712990 | `Must agree. Please write all you know of Bomer. Was he totally nude on set? Verificatia?` |
| 2017-01-06 | 18167845 | `"People in Prague live on about $2 a month." verificatia or STFU!` |
| 2017-03-06 | 18459543 | `ish! We are new here. And we have two jokes we will repeatica for the next hundred or so. Verificatia to follow.` |
| 2017-06-10 | 15719302 | `i'm pretty sure that happened, r61 (or at least two out of three?). check gayforit.eu for verificatia.` |
| 2017-08-23 | 18331709 | `R210? how/why do you know that? Verificatia? I'm gobsmacked, She's a fucking legend in our time if she really has gone there.` |
| 2017-09-27 | 19534891 | `[italic]Verificatia[/italic]` |
| 2017-09-29 | 19723464 | `Has anyone inquired about his verificatia yet?` |
| 2018-01-14 | 19635109 | `Is there verificatia that either Tammy or Brad Pitt ever porked a fish?` |
| 2018-03-27 | 20845971 | `I've heard that Walt Willey has a massive endowment. Any verificatia?` |
| 2018-04-16 | 20232384 | `Verificatia?` |
| 2018-08-23 | 21910597 | `So the Feds now have Pecker Verificatia.` |
| 2019-01-29 | 23024656 | ` staff to man the Informatia Desk and a few to hand out guest pass lanyards and check the verificatia of pre-registered attendees.` |
| 2019-03-17 | 23396890 | `"As a hot guy,"' Verificatia of said hotness, please, or it's just so much delusional bullshit on your part.` |
| 2019-04-14 | 23620969 | `Verificatia. After St Verificatia of Ibiza, patron saint of gaping holes.` |

---

## NEXT STEP

Joshua reads. Per-thread counts are in `data/verificatia_sizemeat_cooccurrence.tsv`.
No interpretation applied here — the solo-rate and adjacency numbers are the evidence,
the frozen-template call is yours.
