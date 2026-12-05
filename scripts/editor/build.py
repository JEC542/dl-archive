# Writes output/editor-candidates-<slug>.json for each queue entry in picks.py, plus the "I like blue" lexicon entry.
# READ-ONLY on the archive. Titles are verbatim (§8: entity-decoded only); dates and sizes come from the archive.
#   .venv/bin/python scripts/editor/build.py
import bisect, csv, json, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).parent))
import editor_lib as E
from queue_entries import ENTRIES
from picks import PICKS, OVR

dated = sorted((int(t), m["first"] or m["last"]) for t, m in E.META.items() if (m.get("first") or m.get("last")))
ids = [d[0] for d in dated]
def est_date(t):   # thread ids rise with time; the nearest dated neighbour's month
    i = bisect.bisect_left(ids, t); near = [dated[j] for j in (i - 1, i) if 0 <= j < len(dated)]
    return min(near, key=lambda d: abs(d[0] - t))[1][:7]

out = E.R / "output"; summary, problems = [], []
for slug, p in PICKS.items():
    e = ENTRIES[slug]; cands = []
    for t, why, flags in p["picks"]:
        r = E.row(t); flags = list(flags)
        if not r["title"]: problems.append(f"{slug}: {t} has no title in the archive")
        if not r["date"]: r["date"] = est_date(t); flags.append("date_estimated")
        x = E.excl_reasons(t)
        if x and OVR not in flags: problems.append(f"{slug}: {t} matches exclusion {x} without override_exclusion")
        if x: why = f"{why} [exclusion filter matched {x[0]}; judged a false positive]"
        cands.append({**r, "why": why, "flags": flags})
    json.dump({"queue_entry": e["queue_entry"], "bucket": e["bucket"], "candidates": cands, "notes": p["notes"],
               "method": {"keyword": e.get("kw"), "semantic": e.get("sem", []), "clusters": e.get("clusters", []),
                          "series": e.get("series"), "shortlist": f"cache/shortlists/{slug}.json"}},
              open(out / f"editor-candidates-{slug}.json", "w"), ensure_ascii=False, indent=1)
    summary.append((slug, e["queue_entry"], e["bucket"], len(cands), sum(1 for c in cands if c["flags"])))

# "I like blue": a lexicon (glossary) entry, not threads (brief). From data/dl_glossary_seed.tsv as it stands.
# Joshua, 5 Dec: keep both origins; list the threads where the term is USED and where it is DISCUSSED.
import re
rows = list(csv.DictReader(open(E.R / "data/dl_glossary_seed.tsv"), delimiter="\t"))
main = next(r for r in rows if r["term"] == "i like blue")
variants = [r for r in rows if r["term"] != "i like blue" and "blue" in (r["example_quote"] + r["claimed_origin"]).lower()]
USE = re.compile(r"\b(i (still )?(like|yike)|me yike) blue\b(?!\s*(states|hair|waffles|eye|toilet|face|berr|grapes|velvet|bayou))|"
                 r"i like the shapes that aren.t circles|\bjoey luft\b", re.I)
# Threads whose subject is the joke itself (what it means, where it came from, who posts it), read by CC.
DISCUSSED = {"29469752": "DL inside jokes you don't get: 'I don't understand how the Joey Luft \"I like blue\" posts started'",
             "36594766": "Long-running DL jokes you never understood: names both, I like blue and I was molested",
             "28830852": "a glossary source thread (R190)", "27178119": "'Lorna Luft: I Was Molested': 'What is this joke all about?'",
             "29762441": "'I Like Blue: Joey's Story', a mock musical about the joke",
             "32046274": "'Lorna Luft turns 70': 'It's just one person who posts it' / 'And where did that start?'",
             "33542363": "'Who molested Lorna Luft?': 'I don't get the joke either, OP'",
             "33941502": "'Tired of Vivian Vance': asks to retire 'the I like blue troll/s'",
             "34499416": "'DL phrases that always make you laugh'", "35812571": "'What things are extremely funny to Datalounge?'",
             "36090238": "'The Datalounge Awards 2026': a category for 'Best Ubiquitous Insertion of I Like Blue'",
             "36251504": "'I need clarification on some Datalounge running gags'", "36555256": "'DL phrases you use in real life'",
             "29915205": "'What's wrong with Joey Luft?'", "15639302": "'If Datalounge had its own fortune cookies': 'I like blue - Joey Luft'"}
used, discussed = [], []
for t in E.TITLES:
    s = E.text(t); m = USE.search(s)
    if not m and t not in DISCUSSED: continue
    r = {"thread_id": int(t), "title": E.verbatim(E.TITLES[t]), "date": E.row(t)["date"] or est_date(int(t)),
         "posts": E.META.get(t, {}).get("posts", 0)}
    x = E.excl_reasons(t)
    if x: r["excluded_for_feed"] = x[0]
    if t in DISCUSSED: discussed.append({**r, "why": DISCUSSED[t]})
    else: used.append({**r, "context": s[max(0, m.start() - 80):m.end() + 60].replace("\n", " ")})
used.sort(key=lambda r: r["date"]); discussed.sort(key=lambda r: r["date"])
json.dump({"queue_entry": "\"I like blue\"", "kind": "lexicon", "bucket": "lexicon (rose card)",
           "term": "I like blue", "mentions": int(main["mentions"]), "example_quote": main["example_quote"],
           "claimed_origin": main["claimed_origin"], "origin_disputed_in_seed": main["origin_disputed"],
           "origins": [{"claim": "Joey Luft as a little boy on Judy Garland's TV show", "source": "R46 in 36594766"},
                       {"claim": "a reply in one of the first 9/11 threads", "source": "R63 in 29469752"}],
           "sources": main["sources"].split(";"),
           "related_glossary_rows": [{k: r[k] for k in ("term", "mentions", "example_quote", "claimed_origin", "sources")} for r in variants],
           "threads_discussed": discussed, "threads_used": used,
           "notes": ("Glossary entry, not a thread. Origin disputed (Joshua, 5 Dec: keep both origins; the seed's origin_disputed is "
                     "now 'y'). Variants: 'me yike blue', 'I like the shapes that aren't circles', and 'R1 = Joey Luft'. "
                     "threads_discussed: threads about the joke itself (what it means, where it began, who posts it), read by CC. "
                     "threads_used: every other thread where it is posted, found over cached OPs and earliest replies (so a lower "
                     "bound); literal uses ('I like blue states', 'blueberries', 'blue hair') are filtered out. Threads marked "
                     "excluded_for_feed fail §9 and are listed for the record only. The joke travels with 'I was molested' "
                     "(Lorna Luft), which several of these threads pair it with: label_review before any public card.")},
          open(out / "editor-candidates-a-i-like-blue.json", "w"), ensure_ascii=False, indent=1)
summary.append(("a-i-like-blue", "\"I like blue\"", "lexicon", 0, 0))
json.dump(summary, open(E.R / "cache/editor_summary.json", "w"))
for s in summary: print(s)
print("PROBLEMS:", problems or "none")
