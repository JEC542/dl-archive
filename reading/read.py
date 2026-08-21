"""
DataLounge Archive — Reading Environment
Single-file Flask app. READ-ONLY against Supabase (kcyzvdrtjjshcckosjeb).
Verdicts go to local reading.sqlite.
"""

import sys
import os
import json
import re
import sqlite3
import argparse
from pathlib import Path
from datetime import datetime, timezone

# ---------------------------------------------------------------------------
# Config — load .env from parent directory
# ---------------------------------------------------------------------------
HERE = Path(__file__).parent
DOTENV = HERE.parent / ".env"

def _load_env(path):
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())

_load_env(DOTENV)

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
DB_PATH = HERE / "reading.sqlite"

# ---------------------------------------------------------------------------
# Supabase helper (READ ONLY)
# ---------------------------------------------------------------------------
import urllib.request
import urllib.parse

def _sb_get(path, params=None):
    """GET from Supabase REST API. Returns parsed JSON list."""
    url = SUPABASE_URL.rstrip("/") + "/rest/v1/" + path.lstrip("/")
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Accept": "application/json",
    })
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def fetch_posts_by_ids(record_ids):
    """Fetch dl_raw_posts rows for the given record_id list (batched by 100)."""
    results = []
    for i in range(0, len(record_ids), 100):
        batch = record_ids[i : i + 100]
        id_list = ",".join(str(x) for x in batch)
        rows = _sb_get("dl_raw_posts", {
            "record_id": f"in.({id_list})",
            "select": "record_id,thread_id,author,body,create_timestamp,reply_position,subject",
        })
        results.extend(rows)
    return results


def fetch_thread(thread_id):
    """Fetch all posts in a thread ordered by record_id ASC."""
    rows = []
    last_id = 0
    while True:
        batch = _sb_get("dl_raw_posts", {
            "thread_id": f"eq.{thread_id}",
            "record_id": f"gt.{last_id}",
            "order": "record_id.asc",
            "limit": 200,
            "select": "record_id,thread_id,author,body,create_timestamp,reply_position,subject",
        })
        if not batch:
            break
        rows.extend(batch)
        if len(batch) < 200:
            break
        last_id = batch[-1]["record_id"]
    return rows


def fetch_context_for_hit(thread_id, hit_record_id, n=2):
    """Return up to n posts before and after hit_record_id in the thread."""
    # Posts before
    before = _sb_get("dl_raw_posts", {
        "thread_id": f"eq.{thread_id}",
        "record_id": f"lt.{hit_record_id}",
        "order": "record_id.desc",
        "limit": n,
        "select": "record_id,thread_id,author,body,create_timestamp,reply_position,subject",
    })
    before = list(reversed(before))  # re-sort ASC

    # Posts after
    after = _sb_get("dl_raw_posts", {
        "thread_id": f"eq.{thread_id}",
        "record_id": f"gt.{hit_record_id}",
        "order": "record_id.asc",
        "limit": n,
        "select": "record_id,thread_id,author,body,create_timestamp,reply_position,subject",
    })
    return before, after

# ---------------------------------------------------------------------------
# SQLite helpers
# ---------------------------------------------------------------------------

def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS reading_queue (
            object_id  TEXT PRIMARY KEY,
            label      TEXT,
            note_in    TEXT,
            record_ids TEXT,
            status     TEXT DEFAULT 'open'
        );

        CREATE TABLE IF NOT EXISTS reading_verdict (
            object_id TEXT,
            verdict   TEXT,
            note      TEXT,
            banked    INTEGER DEFAULT 0,
            ts        TEXT
        );
    """)
    conn.commit()
    conn.close()


def load_queue_row(object_id, label, record_ids_json, note_in):
    """Upsert a row into reading_queue (CLI loader)."""
    conn = get_db()
    conn.execute("""
        INSERT INTO reading_queue (object_id, label, note_in, record_ids, status)
        VALUES (?, ?, ?, ?, 'open')
        ON CONFLICT(object_id) DO UPDATE SET
            label=excluded.label,
            note_in=excluded.note_in,
            record_ids=excluded.record_ids
    """, (object_id, label, note_in, record_ids_json))
    conn.commit()
    conn.close()
    print(f"Loaded: {object_id} — {label}")

# ---------------------------------------------------------------------------
# HTML helpers
# ---------------------------------------------------------------------------

def strip_html(html):
    if not html:
        return ""
    text = re.sub(r"<br\s*/?>", "\n", html, flags=re.IGNORECASE)
    text = re.sub(r"<p[^>]*>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</p>", "", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"&amp;", "&", text)
    text = re.sub(r"&lt;", "<", text)
    text = re.sub(r"&gt;", ">", text)
    text = re.sub(r"&quot;", '"', text)
    text = re.sub(r"&#39;", "'", text)
    text = re.sub(r"&nbsp;", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def fmt_ts(ts):
    if not ts:
        return "unknown date"
    try:
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d %H:%M UTC")
    except Exception:
        return ts


STYLE = """
<style>
body {
    max-width: 800px;
    margin: 2em auto;
    font-family: Georgia, serif;
    font-size: 17px;
    line-height: 1.6;
    color: #111;
    padding: 0 1em;
}
h1, h2, h3 { font-family: sans-serif; }
a { color: #1a0dab; }
.post {
    border-left: 3px solid #999;
    padding: 0.5em 1em;
    margin: 1em 0;
}
.post-hit {
    border-left: 3px solid #c00;
    background: #fff9f9;
}
.post-context {
    border-left: 3px solid #ccc;
    background: #f5f5f5;
    font-size: 0.92em;
    color: #444;
}
.context-label {
    font-size: 0.8em;
    color: #888;
    font-family: sans-serif;
    margin-bottom: 0.3em;
}
.meta {
    font-size: 0.82em;
    color: #666;
    font-family: sans-serif;
}
.body-text { white-space: pre-wrap; margin: 0.5em 0; }
.verdict-form { margin-top: 2em; padding: 1em; border: 1px solid #ccc; }
.verdict-form label { display: block; margin: 0.3em 0; }
.verdict-form textarea { width: 100%; height: 120px; font-size: 15px; }
.verdict-form input[type=submit] { margin-top: 0.7em; font-size: 15px; }
.status-open  { color: #c60; }
.status-closed { color: #080; }
table { border-collapse: collapse; width: 100%; }
th, td { text-align: left; padding: 0.3em 0.6em; border-bottom: 1px solid #ddd; }
th { background: #f0f0f0; font-family: sans-serif; font-size: 0.9em; }
.highlight { background: #fffacd; border-left: 3px solid #f90 !important; }
nav { font-family: sans-serif; margin-bottom: 1.5em; font-size: 0.9em; }
.call-input { width: 100%; font-size: 15px; padding: 0.3em; }
.mic-btn { margin-left: 0.5em; font-size: 14px; cursor: pointer; padding: 0.2em 0.6em; }
.mic-active { background: #c00; color: #fff; }
.export-text { font-family: monospace; font-size: 13px; white-space: pre-wrap;
    background: #f5f5f5; border: 1px solid #ccc; padding: 1em;
    max-height: 80vh; overflow-y: auto; }
</style>
"""

def page(title, body_html):
    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>{title} — DataLounge Reader</title>{STYLE}</head>
<body>
<nav><a href="/">Queue</a> | <a href="/export">Export verdicts</a></nav>
{body_html}
</body>
</html>"""

# ---------------------------------------------------------------------------
# Flask app
# ---------------------------------------------------------------------------
from flask import Flask, request, redirect, url_for, Response

app = Flask(__name__)


@app.route("/")
def queue_list():
    conn = get_db()
    rows = conn.execute("SELECT * FROM reading_queue ORDER BY status, object_id").fetchall()
    conn.close()

    items = []
    for r in rows:
        try:
            ids = json.loads(r["record_ids"] or "[]")
            hit_count = len(ids)
        except Exception:
            hit_count = "?"
        status_cls = "status-open" if r["status"] == "open" else "status-closed"
        items.append(
            f'<tr>'
            f'<td><a href="/object/{r["object_id"]}">{r["object_id"]}</a></td>'
            f'<td>{r["label"] or ""}</td>'
            f'<td>{hit_count}</td>'
            f'<td class="{status_cls}">{r["status"]}</td>'
            f'</tr>'
        )

    table = (
        "<table><tr><th>ID</th><th>Label</th><th>Hits</th><th>Status</th></tr>"
        + ("".join(items) if items else
           "<tr><td colspan=4 style='color:#888;font-style:italic;padding:1.5em'>No objects loaded yet — waiting on search results.</td></tr>")
        + "</table>"
    )
    html = f"<h1>Reading Queue</h1>{table}"
    return page("Queue", html)


PAGE_SIZE = 50

@app.route("/object/<object_id>")
def object_view(object_id):
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM reading_queue WHERE object_id=?", (object_id,)
    ).fetchone()
    conn.close()

    if row is None:
        return page("Not found", f"<p>Object <code>{object_id}</code> not found in queue.</p>"), 404

    try:
        record_ids = json.loads(row["record_ids"] or "[]")
    except Exception:
        record_ids = []

    # Pagination
    try:
        pg = max(1, int(request.args.get("page", 1)))
    except ValueError:
        pg = 1
    total_pages = max(1, (len(record_ids) + PAGE_SIZE - 1) // PAGE_SIZE)
    pg = min(pg, total_pages)
    page_ids = record_ids[(pg - 1) * PAGE_SIZE : pg * PAGE_SIZE]

    # Fetch this page's hit posts
    hit_posts = fetch_posts_by_ids(page_ids) if page_ids else []
    hit_ids_set = {p["record_id"] for p in hit_posts}
    hit_posts_sorted = sorted(hit_posts, key=lambda p: p.get("create_timestamp") or "")

    # Fetch full threads for context — O(threads) not O(hits)
    thread_ids_on_page = {p["thread_id"] for p in hit_posts}
    thread_data = {}   # thread_id -> sorted list of all posts in thread
    for tid in thread_ids_on_page:
        thread_data[tid] = fetch_thread(tid)

    # Build thread title map from fetched thread data
    thread_titles = {}
    for tid, posts in thread_data.items():
        for p in posts:
            if p.get("subject"):
                thread_titles[tid] = p["subject"]
                break

    # Extract ±2 context from thread data (no extra HTTP requests)
    def local_context(hit, n=2):
        posts = thread_data.get(hit["thread_id"], [])
        pos = next((i for i, p in enumerate(posts) if p["record_id"] == hit["record_id"]), None)
        if pos is None:
            return [], []
        return posts[max(0, pos - n):pos], posts[pos + 1:pos + 1 + n]

    # Stats for this page
    page_ts = [p["create_timestamp"] for p in hit_posts if p.get("create_timestamp")]
    null_ts_count = len(hit_posts) - len(page_ts)
    year_min = min(ts[:4] for ts in page_ts) if page_ts else "?"
    year_max = max(ts[:4] for ts in page_ts) if page_ts else "?"
    year_range = f"{year_min}–{year_max}" if year_min != "?" else "dates unknown"

    # Render hits + context
    blocks = []
    seen_context_ids = set()

    for post in hit_posts_sorted:
        before, after = local_context(post)

        for cp in before:
            if cp["record_id"] not in hit_ids_set and cp["record_id"] not in seen_context_ids:
                seen_context_ids.add(cp["record_id"])
                blocks.append(_render_post(cp, style="context", label="context", thread_titles=thread_titles))

        blocks.append(_render_post(post, style="hit", thread_titles=thread_titles))

        for cp in after:
            if cp["record_id"] not in hit_ids_set and cp["record_id"] not in seen_context_ids:
                seen_context_ids.add(cp["record_id"])
                blocks.append(_render_post(cp, style="context", label="context", thread_titles=thread_titles))

        blocks.append("<hr>")

    posts_html = "\n".join(blocks)

    # Pagination nav
    def purl(p):
        return f"/object/{object_id}?page={p}"

    nav_parts = []
    if pg > 1:
        nav_parts.append(f'<a href="{purl(1)}">« first</a> <a href="{purl(pg-1)}">‹ prev</a>')
    nav_parts.append(f'page {pg} of {total_pages}')
    if pg < total_pages:
        nav_parts.append(f'<a href="{purl(pg+1)}">next ›</a> <a href="{purl(total_pages)}">last »</a>')
    page_nav = f'<p style="font-family:sans-serif;margin:1em 0">{" &nbsp; ".join(nav_parts)}</p>'

    # Framing header
    null_note = (f' <span style="color:#999;font-size:0.85em">({null_ts_count} on this page have no date)</span>'
                 if null_ts_count else "")
    framing = (
        f'<div style="background:#f0f4ff;border-left:4px solid #46a;padding:0.7em 1em;margin:1em 0;font-family:sans-serif">'
        f'<strong>You\'re reading ALL hits for this object, earliest first.</strong> '
        f'Based on the pattern across them, make your call: what is this thing, and how does it behave over time?'
        f'</div>'
        f'<p style="font-family:sans-serif"><strong>{len(record_ids)} hits total — {year_range} (this page)</strong>{null_note}</p>'
    )

    label_html = f"<h1>{row['label'] or object_id}</h1>"
    if row["note_in"]:
        label_html += f'<p><em>Lens: {row["note_in"]}</em></p>'

    # Verdict form only on last page
    verdict_html = _render_verdict_form(object_id) if pg == total_pages else (
        f'<p style="font-family:sans-serif;color:#888"><em>Read all {total_pages} pages before submitting your read.</em></p>'
    )

    html = label_html + framing + page_nav + posts_html + page_nav + verdict_html
    return page(row["label"] or object_id, html)


def _render_post(post, style="hit", label=None, thread_titles=None):
    rid = post["record_id"]
    tid = post["thread_id"]
    author = post.get("author") or "Anonymous"
    ts = fmt_ts(post.get("create_timestamp"))
    body = strip_html(post.get("body") or "")
    rp = post.get("reply_position")

    # Thread title: from map if available, else from post's own subject, else just ID
    title_map = thread_titles or {}
    thread_title = title_map.get(tid) or post.get("subject") or ""
    thread_label = f'"{thread_title}"' if thread_title else f"thread {tid}"

    meta = (
        f'<div class="meta">'
        f'<strong>{author}</strong> &nbsp; {ts} &nbsp; '
        f'reply #{rp} &nbsp; '
        f'<a href="/thread/{tid}">{thread_label}</a>'
        + f'</div>'
    )

    if style == "context":
        lbl = f'<div class="context-label">{"↑ context" if label == "context" else label}</div>'
        return (
            f'<div class="post post-context">'
            f'{lbl}{meta}'
            f'<div class="body-text">{body}</div>'
            f'</div>'
        )
    else:
        return (
            f'<div class="post post-hit">'
            f'{meta}'
            f'<div class="body-text">{body}</div>'
            f'</div>'
        )


def _render_verdict_form(object_id):
    return f"""
<div class="verdict-form">
<h3>Your read</h3>
<form method="post" action="/object/{object_id}/verdict">
<p><label><strong>What IS this object, and how does it behave?</strong>
<button type="button" class="mic-btn" id="mic-btn" title="Dictate">&#127908;</button>
<br>
<textarea id="read-area" name="read" required
    placeholder="Describe what you see across all the hits — what is this thing, how does it perform, is it stable or drifted, when did it emerge..."></textarea>
</label></p>
<p><label><input type="checkbox" name="banked" value="1"> Banked (saved to corpus)</label></p>
<input type="submit" value="Submit">
</form>
</div>
<script>
(function() {{
  var btn = document.getElementById('mic-btn');
  var area = document.getElementById('read-area');
  if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {{
    btn.title = 'Speech recognition not supported in this browser';
    btn.style.opacity = '0.4';
    btn.disabled = true;
    return;
  }}
  var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  var rec = null;
  var active = false;
  btn.addEventListener('click', function() {{
    if (active) {{
      rec && rec.stop();
      return;
    }}
    rec = new SR();
    rec.continuous = true;
    rec.interimResults = false;
    rec.lang = 'en-US';
    rec.onstart = function() {{
      active = true;
      btn.classList.add('mic-active');
      btn.title = 'Recording... click to stop';
    }};
    rec.onresult = function(e) {{
      var text = '';
      for (var i = e.resultIndex; i < e.results.length; i++) {{
        if (e.results[i].isFinal) text += e.results[i][0].transcript;
      }}
      if (text) area.value += (area.value ? ' ' : '') + text.trim();
    }};
    rec.onerror = function(e) {{
      console.error('Speech error', e.error);
      active = false;
      btn.classList.remove('mic-active');
      btn.title = 'Dictate into Notes';
    }};
    rec.onend = function() {{
      active = false;
      btn.classList.remove('mic-active');
      btn.title = 'Dictate into Notes';
    }};
    rec.start();
  }});
}})();
</script>
"""


@app.route("/object/<object_id>/verdict", methods=["POST"])
def submit_verdict(object_id):
    verdict = request.form.get("read", "").strip()
    banked = 1 if request.form.get("banked") == "1" else 0
    ts = datetime.now(timezone.utc).isoformat()

    conn = get_db()
    conn.execute(
        "INSERT INTO reading_verdict (object_id, verdict, note, banked, ts) VALUES (?,?,?,?,?)",
        (object_id, verdict, "", banked, ts),
    )
    conn.execute(
        "UPDATE reading_queue SET status='closed' WHERE object_id=?",
        (object_id,),
    )
    conn.commit()
    conn.close()

    return redirect(url_for("queue_list"))


@app.route("/thread/<int:thread_id>")
def thread_view(thread_id):
    highlight = request.args.get("highlight")
    try:
        highlight_id = int(highlight) if highlight else None
    except ValueError:
        highlight_id = None

    posts = fetch_thread(thread_id)

    if not posts:
        return page("Thread not found", f"<p>No posts found for thread {thread_id}.</p>"), 404

    # Grab title: prefer OP (reply_position==0), fall back to any post with a subject.
    # OP rows are absent for ~5% of threads due to a Phase 3 reparse gap.
    title = ""
    for p in posts:
        if p.get("reply_position") == 0 and p.get("subject"):
            title = p["subject"]
            break
    if not title:
        for p in posts:
            if p.get("subject"):
                title = p["subject"]
                break

    blocks = []
    for post in posts:
        rid = post["record_id"]
        author = post.get("author") or "Anonymous"
        ts = fmt_ts(post.get("create_timestamp"))
        body = strip_html(post.get("body") or "")
        rp = post.get("reply_position")
        highlight_cls = " highlight" if rid == highlight_id else ""
        blocks.append(
            f'<div id="post-{rid}" class="post{highlight_cls}">'
            f'<div class="meta"><strong>{author}</strong> &nbsp; {ts} &nbsp; reply #{rp} &nbsp; '
            f'<a href="#post-{rid}">#{rid}</a></div>'
            f'<div class="body-text">{body}</div>'
            f'</div>'
        )

    heading = f"<h1>Thread {thread_id}</h1>"
    if title:
        heading += f"<h2>{title}</h2>"
    else:
        heading += '<p><em style="color:#999">Title unavailable (OP row absent — ~5% Phase 3 gap)</em></p>'
    heading += f"<p>{len(posts)} posts</p>"

    html = heading + "\n".join(blocks)
    return page(f"Thread {thread_id}", html)


@app.route("/export")
def export_verdicts():
    conn = get_db()
    rows = conn.execute("SELECT * FROM reading_verdict ORDER BY ts").fetchall()
    conn.close()
    data = [dict(r) for r in rows]

    # Write JSON file alongside the DB
    json_path = HERE / "verdicts.json"
    json_path.write_text(json.dumps(data, indent=2))

    # Build human-readable plain text
    lines = [f"DataLounge Reading Verdicts — exported {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
             f"Total: {len(data)}",
             "=" * 60]
    for v in data:
        banked = " [BANKED]" if v.get("banked") else ""
        lines.append(f"\nOBJECT: {v['object_id']}{banked}")
        lines.append(f"READ:   {v.get('verdict') or '—'}")
        lines.append(f"TIME:   {v.get('ts') or '—'}")
        note = (v.get('note') or '').strip()
        if note:
            lines.append(f"NOTE:   {note}")
        lines.append("-" * 40)
    plain = "\n".join(lines)

    html = (
        f"<h1>Verdicts ({len(data)})</h1>"
        f'<p>JSON written to <code>{json_path}</code></p>'
        f'<p>Select all text below and copy:</p>'
        f'<div class="export-text" id="export-text">{plain}</div>'
        f'<p><button onclick="selectExport()">Select all</button></p>'
        f'<script>function selectExport(){{var el=document.getElementById("export-text");'
        f'var r=document.createRange();r.selectNodeContents(el);'
        f'var s=window.getSelection();s.removeAllRanges();s.addRange(r);}}</script>'
    )
    return page("Export", html)


# ---------------------------------------------------------------------------
# CLI loader
# ---------------------------------------------------------------------------
def cli_load(args):
    parser = argparse.ArgumentParser(description="Load a reading queue item")
    parser.add_argument("object_id")
    parser.add_argument("label")
    parser.add_argument("record_ids", help='JSON array, e.g. \'[1,2,3]\'')
    parser.add_argument("note_in", nargs="?", default="")
    parsed = parser.parse_args(args)

    try:
        ids = json.loads(parsed.record_ids)
        if not isinstance(ids, list):
            raise ValueError("record_ids must be a JSON array")
    except (json.JSONDecodeError, ValueError) as e:
        print(f"Error parsing record_ids: {e}")
        sys.exit(1)

    init_db()
    load_queue_row(parsed.object_id, parsed.label, json.dumps(ids), parsed.note_in)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    if "--load" in sys.argv:
        idx = sys.argv.index("--load")
        cli_load(sys.argv[idx + 1:])
    else:
        init_db()
        app.run(host="127.0.0.1", port=8000, debug=True)
