# READ-ONLY, local. Per-thread size, dates and dominant post-cluster, for the editor queue.
#   in:  cache/posts_dates.csv (record_id,thread_id,reply_position,create_timestamp_utc; scratchpad dump_dates.py over
#        the service key, read-only), data/sample_50k.jsonl + data/clusters.jsonl (post-level clusters)
#   out: cache/thread_meta.json {thread_id: {posts, first, last, cluster, cluster_votes}}
# The OP row's own date is the thread's last activity; the thread's start is its earliest reply.
import csv, json, collections, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
src = Path(sys.argv[1]) if len(sys.argv) > 1 else R / "cache/posts_dates.csv"
meta = {}
for rid, tid, pos, ts in csv.reader(open(src)):
    m = meta.setdefault(tid, {"posts": 0, "first": None, "last": None})
    m["posts"] += 1
    if not ts: continue
    d = ts[:10]
    if rid != tid:
        if m["first"] is None or d < m["first"]: m["first"] = d
    if m["last"] is None or d > m["last"]: m["last"] = d
thread_of = {}
for l in open(R / "data/sample_50k.jsonl"):
    r = json.loads(l); thread_of[r["record_id"]] = str(r["thread_id"])
votes = collections.defaultdict(collections.Counter)
for l in open(R / "data/clusters.jsonl"):
    r = json.loads(l)
    t = thread_of.get(r["record_id"])
    if t and r["cluster_id"] != -1: votes[t][r["cluster_id"]] += 1
for t, m in meta.items():
    v = votes.get(t)
    m["cluster"] = v.most_common(1)[0][0] if v else None
    m["cluster_votes"] = dict(v) if v else {}
json.dump(meta, open(R / "cache/thread_meta.json", "w"))
print(len(meta), "threads;", sum(1 for m in meta.values() if m["cluster"] is not None), "with a cluster")
