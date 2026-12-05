"""Load dl_threads and dl_series (schema/setup_surfacing.sql) from the local read-only copies. 5 Dec 2026.

    ~/dl-archive/.venv/bin/python scripts/surfacing/load_surfacing.py [--dry]

Writes ONLY the two surfacing tables, by upsert over PostgREST with the service key (they are new, additive tables;
no archive table is touched). Safe to rerun: rows are replaced by primary key.

Sources (cache/, built read-only from the DL archive):
  posts_dates.csv   record_id, thread_id, reply position, timestamp. The OP row (record_id == thread_id) carries the
                    thread's LAST activity; the thread starts at its earliest reply (scripts/surfacing/density.py).
  titles.json       OP subject as stored.
  output/series_v1_2026-12-03.json   continuation series (title rule), member ids ordered by first reply.

hours_to_N: first reply -> reply number N (by reply position), when the thread has N replies and both endpoints
carry a time of day. A timestamp of exactly 00:00:00 is taken as day-only (the capture's date-only rows), and then
days_to_N is filled instead.
cluster_id stays null and dl_thread_topics stays empty: thread-level topic clustering has not been run.
"""
import csv, html, json, os, re, sys, urllib.request
from datetime import datetime
from pathlib import Path

R = Path(__file__).resolve().parents[2]
for l in open(R / ".env"):
    if "=" in l and not l.startswith("#"):
        k, v = l.strip().split("=", 1); os.environ.setdefault(k.strip(), v.strip().strip('"'))
URL, KEY = os.environ["SUPABASE_URL"].rstrip("/"), os.environ["SUPABASE_SERVICE_ROLE_KEY"]
assert "kcyzvdrtjjshcckosjeb" in URL, "WRONG PROJECT"
DRY = "--dry" in sys.argv

def display(t):
    t = html.unescape(t or "").replace("''", "'").replace("\n", " ")
    return re.sub(r"\s+", " ", t).strip()

# ── per-thread replies, by position ───────────────────────────────────────────────────────────
posts, replies, op_date = {}, {}, {}
for rid, tid, rp, ts in csv.reader(open(R / "cache/posts_dates.csv")):
    posts[tid] = posts.get(tid, 0) + 1
    if rid == tid:
        op_date[tid] = ts or None
    elif ts:
        if rp.isdigit(): replies.setdefault(tid, []).append((int(rp), ts))

def parse(ts): return datetime.fromisoformat(ts.replace("Z", "+00:00"))
def day_only(ts): return ts[11:19] == "00:00:00"

titles = json.load(open(R / "cache/titles.json"))
series = json.load(open(R / "output/series_v1_2026-12-03.json"))["series"]
member = {}
for sid, s in enumerate(series, 1):
    for part, tid in enumerate(s["member_thread_ids"], 1):
        member.setdefault(str(tid), (sid, part))

threads = []
for tid, n in posts.items():
    rs = sorted(replies.get(tid, []))
    first = rs[0][1] if rs else op_date.get(tid)
    last = op_date.get(tid) or (rs[-1][1] if rs else None)
    row = {"thread_id": int(tid), "title_raw": titles.get(tid), "title_display": display(titles.get(tid)),
           "posts": n, "first_reply_at": first, "last_reply_at": last,
           "hours_to_100": None, "hours_to_300": None, "days_to_100": None, "days_to_300": None,
           "series_id": None, "series_part": None, "cluster_id": None}
    by_pos = dict(rs)
    for N in (100, 300):
        end = by_pos.get(N)
        if rs and end:
            a, b = rs[0][1], end
            if day_only(a) or day_only(b):
                row[f"days_to_{N}"] = (parse(b).date() - parse(a).date()).days
            else:
                row[f"hours_to_{N}"] = round((parse(b) - parse(a)).total_seconds() / 3600, 2)
    if tid in member:
        row["series_id"], row["series_part"] = member[tid]
    threads.append(row)

series_rows = [{"series_id": sid, "base_title": s["base_title"], "parts_captured": s["parts_captured"],
                "max_part_seen": s.get("max_part_seen"), "total_posts": s["total_posts"],
                "first_post_at": s.get("first_post_at"), "last_post_at": s.get("last_post_at"),
                "member_thread_ids": s["member_thread_ids"], "method": "title_rule"}
               for sid, s in enumerate(series, 1)]

print(f"threads {len(threads)}, with hours_to_100 {sum(r['hours_to_100'] is not None for r in threads)}, "
      f"hours_to_300 {sum(r['hours_to_300'] is not None for r in threads)}, in a series {sum(r['series_id'] is not None for r in threads)}; "
      f"series {len(series_rows)}")
if DRY:
    sys.exit(0)

def upsert(table, rows, batch=1000):
    for i in range(0, len(rows), batch):
        req = urllib.request.Request(f"{URL}/rest/v1/{table}", data=json.dumps(rows[i:i + batch]).encode(), method="POST",
            headers={"apikey": KEY, "Authorization": f"Bearer {KEY}", "Content-Type": "application/json",
                     "Prefer": "resolution=merge-duplicates,return=minimal"})
        urllib.request.urlopen(req, timeout=120).read()
    print(f"{table}: {len(rows)} rows upserted")

upsert("dl_series", series_rows)
upsert("dl_threads", threads)
