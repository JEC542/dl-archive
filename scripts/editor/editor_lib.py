"""Editor queue search (briefs/cc-brief-editor-queue-2026-12-05.md). READ-ONLY.

Works from local copies of the archive (cache/, built read-only over the DL service key) plus data/ and output/:
  cache/titles.json        thread_id -> OP subject as stored
  cache/thread_text.json   {"op": thread_id -> OP body (1,200 chars), "replies": thread_id -> earliest replies (2,500)}
  cache/emb_threads.npz    thread-level text-embedding-3-small vectors (title + OP + earliest replies)
  cache/thread_meta.json   posts, first reply date, last date, dominant post-cluster (build_meta.py)
Search = keyword over title + OP + earliest replies, semantic (query embedded with the same model; only the query text
is sent to OpenAI), cluster membership (data/clusters.jsonl via the 50k sample) and series membership.
Nothing here writes to any database.
"""
import html, json, os, re, urllib.request
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[2]
for l in open(R / ".env"):
    if "=" in l and not l.startswith("#"):
        k, v = l.strip().split("=", 1); os.environ.setdefault(k.strip(), v.strip())
assert "kcyzvdrtjjshcckosjeb" in os.environ["SUPABASE_URL"], "WRONG PROJECT"

TITLES = json.load(open(R / "cache/titles.json"))
_tt = json.load(open(R / "cache/thread_text.json")); OP, REP = _tt["op"], _tt["replies"]
META = json.load(open(R / "cache/thread_meta.json"))
LABELS = json.load(open(R / "data/cluster_labels_v2.json"))
SERIES = json.load(open(R / "output/series_v1_2026-12-03.json"))["series"]
_z = np.load(R / "cache/emb_threads.npz"); EIDS = [str(i) for i in _z["ids"].tolist()]
EV = _z["vecs"] / np.linalg.norm(_z["vecs"], axis=1, keepdims=True)

def verbatim(t): return html.unescape(t or "").replace("''", "'")   # §8: entity-decode (+ the approved '' fix) only

# §9 / queue §F. Clusters whose threads never go in the launch rotation.
EXCLUDED_CLUSTERS = {12, 14, 18, 27, 28, 30, 40, 44, 47, 53, 59, 63, 64, 69, 71, 72, 73, 76, 77, 79, 80, 83, 84, 87,
                     90, 94, 99, 100, 132, 138, 156}
EXCL_RE = re.compile(r"\b(trump|clinton|obama|biden|kamala|harris|walz|epstein|lindsey graham|putin|russia[n]?|"
    r"israel|gaza|palestin\w*|iran|iraq|covid|coronavirus|pandemic|9/11|twin towers|world trade center|reagan|maddow|"
    r"msnbc|treason|jan(uary)? 6|insurrection|election|electoral|poll(s|ing)?|republican|democrat\w*|gop|maga|"
    r"senat\w+|congress\w*|president\w*|murder\w*|murdaugh|idaho|smollett|julian sands|pedo\w*|molest\w*|"
    r"rape\w*|abuse\w*|aids|hiv|overdose|addict\w*|rehab|narcissis\w*|bpd|kidney stone|menopaus\w*|"
    r"snow removal|killed|shooting|terroris\w*|war|dies|died|death|dead|burned alive|chok\w+|slash\w*|punch\w*|beaten|stabb\w*|"
    r"attack\w*|lorry|evacuat\w*|missing|charged|pleads guilty|psych ward|suicide|cancer)\b", re.I)

def excl_reasons(t):
    t = str(t); why = []
    c = META.get(t, {}).get("cluster")
    if c in EXCLUDED_CLUSTERS: why.append(f"cluster {c} ({LABELS[str(c)]['label']})")
    m = EXCL_RE.search(verbatim(TITLES.get(t)) + " " + OP.get(t, "")[:600])
    if m: why.append(f"term '{m.group(0)}'")
    return why

def text(t): return verbatim(TITLES.get(t)) + "\n" + OP.get(t, "") + "\n" + REP.get(t, "")

def keyword(pattern, where=("title", "op", "replies")):
    rx = re.compile(pattern, re.I); hits = {}
    for t in TITLES:
        f = []
        if "title" in where and rx.search(verbatim(TITLES[t])): f.append("title")
        if "op" in where and rx.search(OP.get(t, "")): f.append("op")
        if "replies" in where and rx.search(REP.get(t, "")): f.append("replies")
        if f: hits[t] = f
    return hits

_qcache = R / "cache/query_emb.json"
_QC = json.load(open(_qcache)) if _qcache.exists() else {}
def embed(q):
    if q not in _QC:
        body = json.dumps({"model": "text-embedding-3-small", "input": [q]}).encode()
        req = urllib.request.Request("https://api.openai.com/v1/embeddings", body,
              {"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}", "Content-Type": "application/json"})
        _QC[q] = json.loads(urllib.request.urlopen(req, timeout=60).read())["data"][0]["embedding"]
        json.dump(_QC, open(_qcache, "w"))
    v = np.array(_QC[q], dtype=np.float32); return v / np.linalg.norm(v)

def semantic(q, k=200):
    s = EV @ embed(q); idx = np.argsort(-s)[:k]
    return {EIDS[i]: float(s[i]) for i in idx}

def cluster_threads(cid):
    return [t for t, m in META.items() if m.get("cluster") == cid or cid in {int(k) for k in m.get("cluster_votes", {})}]

def series_members(pattern):
    rx = re.compile(pattern, re.I)
    return [(s["base_title"], [str(x) for x in s["member_thread_ids"]]) for s in SERIES if rx.search(s["base_title"])]

def row(t, **extra):
    m = META.get(str(t), {})
    return {"thread_id": int(t), "title": verbatim(TITLES.get(str(t))), "date": (m.get("first") or m.get("last") or "")[:7],
            "posts": m.get("posts", 0), **extra}
