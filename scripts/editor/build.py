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
rows = list(csv.DictReader(open(E.R / "data/dl_glossary_seed.tsv"), delimiter="\t"))
main = next(r for r in rows if r["term"] == "i like blue")
variants = [r for r in rows if r["term"] != "i like blue" and "blue" in (r["example_quote"] + r["claimed_origin"]).lower()]
json.dump({"queue_entry": "\"I like blue\"", "kind": "lexicon", "bucket": "lexicon (rose card)",
           "term": "I like blue", "mentions": int(main["mentions"]), "example_quote": main["example_quote"],
           "claimed_origin": main["claimed_origin"], "origin_disputed_in_seed": main["origin_disputed"],
           "sources": main["sources"].split(";"),
           "related_glossary_rows": [{k: r[k] for k in ("term", "mentions", "example_quote", "claimed_origin", "sources")} for r in variants],
           "notes": ("Glossary entry, not a thread. The seed marks origin_disputed 'n', but its own rows give two origins: Joey Luft "
                     "as a little boy on Judy's show (R46 in 36594766), and a reply in one of the first 9/11 threads (R63 in "
                     "29469752). The queue's 'disputed' is right; the seed's flag should be 'y'. Variants: 'me yike blue', "
                     "'I like the shapes that aren't circles'. Its source threads (28830852, 29469752, 36594766) are DL "
                     "history threads and could back the card.")},
          open(out / "editor-candidates-a-i-like-blue.json", "w"), ensure_ascii=False, indent=1)
summary.append(("a-i-like-blue", "\"I like blue\"", "lexicon", 0, 0))
json.dump(summary, open(E.R / "cache/editor_summary.json", "w"))
for s in summary: print(s)
print("PROBLEMS:", problems or "none")
