# Working step: a ranked pool per queue entry, with snippets, for CC to read and pick from. READ-ONLY.
#   .venv/bin/python scripts/editor/shortlist.py [slug ...]  ->  cache/shortlists/<slug>.json
import json, math, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).parent))
import editor_lib as E
from queue_entries import ENTRIES
out = E.R / "cache/shortlists"; out.mkdir(parents=True, exist_ok=True)
MIN_POSTS = int(__import__("os").environ.get("MIN_POSTS", 15))
for slug in (sys.argv[1:] or ENTRIES):
    e = ENTRIES[slug]; score, src = {}, {}
    def add(t, s, why): score[t] = score.get(t, 0) + s; src.setdefault(t, []).append(why)
    if e.get("kw"):
        for t, f in E.keyword(e["kw"]).items():
            add(t, 0.25 if "title" in f else 0.08 if "op" in f else 0.03, "kw:" + "+".join(f))
    for q in e.get("sem", []):
        for t, s in E.semantic(q, 250).items():
            if s > 0.30: add(t, s - 0.30, f"sem {s:.2f}")
    for c in e.get("clusters", []):
        for t in E.cluster_threads(c): add(t, 0.05, f"cluster {c}")
    if e.get("series"):
        for name, mem in E.series_members(e["series"]):
            for t in mem: add(t, 0.15, f"series {name}")
    rows, dropped = [], []
    for t, s in score.items():
        m = E.META.get(t, {})
        if m.get("posts", 0) < MIN_POSTS: continue
        s2 = s + 0.04 * math.log10(m["posts"])
        r = E.row(t, score=round(s2, 3), src=src[t][:4], op=E.OP.get(t, "")[:300])
        x = E.excl_reasons(t)
        (dropped if x else rows).append({**r, **({"excluded": x} if x else {})})
    rows.sort(key=lambda r: -r["score"]); dropped.sort(key=lambda r: -r["score"])
    json.dump({"slug": slug, **{k: e[k] for k in ("queue_entry", "bucket")}, "pool": len(score),
               "top": rows[:int(__import__("os").environ.get("TOP", 45))], "excluded_top": dropped[:15]}, open(out / f"{slug}.json", "w"), indent=1)
    print(f"{slug}: pool {len(score)}, eligible {len(rows)}, excluded {len(dropped)}")
