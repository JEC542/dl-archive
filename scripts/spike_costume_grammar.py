#!/usr/bin/env python3
"""
Jobs 2 + 3 — costume grammar pull and the two detector nets.

ONE STREAM, THREE NETS. Jobs 2 and 3 both need corpus-wide pattern detection that
targeted queries cannot reach (a roll-call is a SHAPE, not a term), and they share
the roll-call extraction outright — so they run off a single pass instead of two.

Nets:
  A. SELF-GLOSS   — the room asking after its own names: "who is X", "who the hell
                    is X", "what is X", "X is who?". These are the meta-threads.
  B. ROLL-CALL    — a post listing 3+ comma-delimited capitalised names. The
                    handle-list form.
  C. POSITIONAL   — "there's X at R123" / "we have X at r45". A persona named by
     CALLBACK      thread position.

SURFACE ONLY. No decoding, no classification, no deciding what is a costume and
what is a nickname. Every row carries its verbatim source statement so Joshua can
adjudicate. CC does not sort by stance.

Outputs
  Job 2  data/costume_repertoire_seed.tsv      names + counts + source statements
         reports/costume_grammar_pull.md       verbatim self-gloss and roll-call pull
  Job 3  data/rollcall_membership.tsv          names in 3+-name roll-calls, ranked
         data/positional_callback_personas.tsv "X at R\\d+" personas
"""

import json
import os
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

import requests

from run_health_watchdog import RunHealth

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load_env():
    for line in open(os.path.join(REPO_ROOT, ".env")):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


_load_env()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
assert "kcyzvdrtjjshcckosjeb" in SUPABASE_URL, f"WRONG PROJECT: {SUPABASE_URL}"

ROOT       = Path(REPO_ROOT)
DATA_DIR   = ROOT / "data"
REPORT_DIR = ROOT / "reports"
CP_DIR     = DATA_DIR / "checkpoints"
CHECKPOINT = CP_DIR / "spike_costume_grammar_checkpoint.json"

OUT_REPERTOIRE = DATA_DIR / "costume_repertoire_seed.tsv"
OUT_ROLLCALL   = DATA_DIR / "rollcall_membership.tsv"
OUT_POSITIONAL = DATA_DIR / "positional_callback_personas.tsv"
REPORT         = REPORT_DIR / "costume_grammar_pull.md"

HEADERS = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}
BATCH   = 500
EXPECTED_ROWS = 3_500_000
SAVE_EVERY    = 50_000

HTML_TAG = re.compile(r"<[^>]+>")
QUOTE_RE = re.compile(r"\[quote\].*?\[/quote\]", re.IGNORECASE | re.DOTALL)
WS       = re.compile(r"\s+")

# A name-ish token: capitalised word, optionally 1-3 more capitalised words.
NAME     = r"[A-Z][A-Za-z'’.\-]+(?:\s+[A-Z][A-Za-z'’.\-]+){0,3}"

# ── NET A — self-gloss ────────────────────────────────────────────────────────
SELF_GLOSS = [
    ("who_is",       re.compile(rf"\bwho(?:'s|’s| is| was)\s+({NAME})\s*(?=[?.!,;]|$)")),
    ("who_hell_is",  re.compile(rf"\bwho\s+(?:the\s+(?:hell|fuck|christ)|tf)\s+(?:is|was)\s+({NAME})")),
    ("what_is",      re.compile(rf"\bwhat(?:'s|’s| is)\s+(?:a\s+)?({NAME})\s*\?")),
    ("x_is_who",     re.compile(rf"\b({NAME})\s+is\s+who\s*\?")),
    ("who_are_they", re.compile(rf"\bwho\s+(?:are|is)\s+(?:these|this|that)\s+({NAME})")),
    ("deal_with",    re.compile(rf"\b(?:what'?s? the deal with|what is the deal with|explain)\s+({NAME})\b")),
]

# ── NET B — roll-call: 3+ comma-delimited capitalised names ───────────────────
ROLLCALL_RUN = re.compile(rf"(?:{NAME})(?:\s*,\s*(?:{NAME})){{2,}}")

# ── NET C — positional callback ───────────────────────────────────────────────
# The room names a poster by thread position. Sampling the corpus shows the label
# is usually a lowercase EPITHET, not a capitalised name ("idiot at R86", "stupid
# religious frau at R117", "the angry MJ apologist at R52") with capitalised
# variants alongside ("Mr Papini at r353"). Capture the noun phrase either way and
# let the ranking sort it — deciding which of these is a persona is not CC's call.
POSITIONAL = re.compile(
    r"([A-Za-z][\w'’\-]*(?:\s+[\w'’\-]+){0,4})\s+(?:at|in)\s+[Rr]\.?\s?(\d{1,4})\b"
)
# Leading filler to shave off the front of a captured phrase.
LEAD = re.compile(r"^(?:and|but|or|so|then|that|this|to|the|a|an|you|i|it|he|she|they|we|"
                  r"is|was|are|were|of|for|with|at|in|on|by|from|as|if|when|"
                  r"fucking|goddamn|damn)\s+", re.IGNORECASE)
# A phrase that is only these is not a persona label.
PRONOUNS = {"i","you","he","she","it","we","they","me","him","her","them","us","one",
            "this","that","these","those","who","what","which","there","here","everything",
            "something","nothing","anyone","someone","everyone","people","post","thread",
            "link","reply","comment","question","point","answer","picture","photo","video"}


def phrase_label(raw):
    """Trim a captured phrase to its persona label, or None if it is not one."""
    t = raw.strip(" .,:;!?'’\"-")
    prev = None
    while t and t != prev:
        prev = t
        t = LEAD.sub("", t).strip(" .,:;!?'’\"-")
    if not t or len(t) < 3 or len(t) > 60:
        return None
    words = t.split()
    if len(words) > 5:
        words = words[-5:]
        t = " ".join(words)
    if t.lower() in PRONOUNS:
        return None
    if all(w.lower() in PRONOUNS for w in words):
        return None
    if not re.search(r"[A-Za-z]{3}", t):
        return None
    return t

# Capitalised words that are not names. Roll-calls are lists of PEOPLE; these are
# the words that most often fake one (sentence starts, days, months, places).
STOP = {
    "The","This","That","These","Those","There","Then","Than","They","Them","Their",
    "And","But","Or","So","If","When","While","With","Without","What","Who","Whom",
    "Why","How","Where","Which","Was","Were","Is","Are","Am","Be","Been","Being",
    "Have","Has","Had","Do","Does","Did","Not","No","Yes","Yeah","Yep","Nope",
    "I","You","He","She","It","We","Me","My","Your","His","Her","Its","Our",
    "A","An","As","At","By","For","From","In","Into","Of","On","To","Up","Out",
    "Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday",
    "January","February","March","April","May","June","July","August","September",
    "October","November","December",
    "OP","DL","Datalounge","R1","Anonymous","Reply","Thread","Post","Link","Quote",
    "Also","Just","Only","Even","Still","Really","Very","Too","Now","New","Old",
    "One","Two","Three","Four","Five","First","Last","Next","Best","Worst",
    "God","Jesus","Christ","Lord","Mary","Oh","Ah","Well","Please","Thanks","Thank",
    "Etc","Eg","Ie","Ok","Okay","Sorry","Hi","Hello","Bye","Love","Hate",
    "American","America","England","Britain","British","New York","Los Angeles",
    "Hollywood","Broadway","Netflix","Twitter","Facebook","Instagram","YouTube",
    "TV","Tv","Film","Movie","Show","Season","Episode","Part","Vol",
}


def clean(text):
    """Strip quoted text and markup — a roll-call quoted back is not a new roll-call."""
    t = QUOTE_RE.sub(" ", text or "")
    t = HTML_TAG.sub(" ", t)
    return WS.sub(" ", t).strip()


def is_name(tok):
    tok = tok.strip(" .,'’-")
    if not tok or tok in STOP:
        return False
    if len(tok) < 3 or len(tok) > 40:
        return False
    if tok.isupper() and len(tok) > 4:      # SHOUTING, not a name
        return False
    return bool(re.match(rf"^{NAME}$", tok))


def fetch_page(after_id, health):
    for attempt in range(6):
        try:
            r = requests.get(
                f"{SUPABASE_URL}/rest/v1/dl_raw_posts",
                headers=HEADERS,
                params={
                    "select":    "record_id,thread_id,author,create_timestamp,subject,body",
                    "record_id": f"gt.{after_id}",
                    "order":     "record_id.asc",
                    "limit":     BATCH,
                },
                timeout=90,
            )
            if r.status_code == 200:
                return r.json()
            wait = min(15 * 2 ** attempt, 240)
            print(f"  HTTP {r.status_code}, retrying in {wait}s…", flush=True)
            health.note_retry()
            time.sleep(wait)
        except Exception as e:
            wait = min(15 * 2 ** attempt, 240)
            print(f"  Fetch error: {e}, retrying in {wait}s…", flush=True)
            health.note_retry()
            time.sleep(wait)
    health._die(f"fetch failed 6x at record_id>{after_id}")


def load_checkpoint():
    if CHECKPOINT.exists():
        return json.loads(CHECKPOINT.read_text())
    return {"max_id": 0, "rows_processed": 0, "stream_complete": False,
            "self_gloss": [], "rollcalls": [], "positional": []}


def save_checkpoint(cp, after_id, rows, complete=False):
    cp["max_id"]          = after_id
    cp["rows_processed"]  = rows
    cp["stream_complete"] = complete
    CP_DIR.mkdir(parents=True, exist_ok=True)
    CHECKPOINT.write_text(json.dumps(cp))


def process_row(row, cp):
    body = clean(row.get("body"))
    if not body or len(body) < 6:
        return
    rid = row["record_id"]
    tid = row.get("thread_id") or rid
    ts  = (row.get("create_timestamp") or "")[:10] or None

    # NET A — self-gloss
    for kind, rx in SELF_GLOSS:
        for m in rx.finditer(body):
            nm = m.group(1).strip(" .,'’-")
            if not is_name(nm):
                continue
            start = max(0, m.start() - 60)
            cp["self_gloss"].append({
                "name": nm, "kind": kind, "record_id": rid, "thread_id": tid,
                "ts": ts, "stmt": body[start:m.end() + 160],
            })

    # NET B — roll-call
    for m in ROLLCALL_RUN.finditer(body):
        run = m.group(0)
        names = [p.strip(" .,'’-") for p in run.split(",")]
        names = [n for n in names if is_name(n)]
        uniq  = list(dict.fromkeys(names))
        if len(uniq) < 3:
            continue
        start = max(0, m.start() - 60)
        cp["rollcalls"].append({
            "record_id": rid, "thread_id": tid, "ts": ts,
            "author": (row.get("author") or "").strip(),
            "names": uniq[:40],
            "stmt": body[start:m.end() + 120],
        })

    # NET C — positional callback
    for m in POSITIONAL.finditer(body):
        who = phrase_label(m.group(1))
        if not who:
            continue
        start = max(0, m.start() - 50)
        cp["positional"].append({
            "persona": who, "position": f"R{m.group(2)}", "record_id": rid,
            "thread_id": tid, "ts": ts, "stmt": body[start:m.end() + 120],
        })


def stream(cp):
    health = RunHealth(total_target=EXPECTED_ROWS)
    after  = cp["max_id"]
    rows   = cp["rows_processed"]
    print(f"Streaming from record_id {after:,} ({rows:,} rows done)", flush=True)
    while True:
        page = fetch_page(after, health)
        if not page:
            break
        for row in page:
            process_row(row, cp)
            rows += 1
        after = page[-1]["record_id"]
        health.note_progress(rows)
        if rows % SAVE_EVERY < BATCH:
            save_checkpoint(cp, after, rows)
            print(f"  {rows:,} rows | gloss={len(cp['self_gloss'])} "
                  f"rollcalls={len(cp['rollcalls'])} positional={len(cp['positional'])}",
                  flush=True)
        if len(page) < BATCH:
            break
    save_checkpoint(cp, after, rows, complete=True)
    print(f"Stream complete: {rows:,} rows", flush=True)


# ── Emit ──────────────────────────────────────────────────────────────────────

def tsv_safe(s):
    return WS.sub(" ", (s or "").replace("\t", " ")).strip()


def emit(cp):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    gloss   = cp["self_gloss"]
    rolls   = cp["rollcalls"]
    posits  = cp["positional"]

    # ── Job 3a — roll-call membership ────────────────────────────────────────
    mem = defaultdict(lambda: {"rollcalls": set(), "threads": set(), "appearances": 0,
                               "co": defaultdict(int), "rids": [], "first": None, "last": None})
    for rc in rolls:
        for nm in rc["names"]:
            d = mem[nm]
            d["rollcalls"].add(rc["record_id"])
            d["threads"].add(rc["thread_id"])
            d["appearances"] += 1
            if len(d["rids"]) < 10:
                d["rids"].append(rc["record_id"])
            if rc["ts"]:
                if d["first"] is None or rc["ts"] < d["first"]:
                    d["first"] = rc["ts"]
                if d["last"] is None or rc["ts"] > d["last"]:
                    d["last"] = rc["ts"]
            for other in rc["names"]:
                if other != nm:
                    d["co"][other] += 1

    ranked = sorted(mem.items(), key=lambda kv: (-len(kv[1]["rollcalls"]), -kv[1]["appearances"]))
    with open(OUT_ROLLCALL, "w") as f:
        f.write("name\tdistinct_rollcalls\ttotal_appearances\tdistinct_threads\t"
                "first_seen\tlast_seen\ttop_co_members\tsample_record_ids\n")
        for nm, d in ranked:
            co = ";".join(f"{k}:{v}" for k, v in
                          sorted(d["co"].items(), key=lambda kv: -kv[1])[:10])
            f.write(f"{tsv_safe(nm)}\t{len(d['rollcalls'])}\t{d['appearances']}\t"
                    f"{len(d['threads'])}\t{d['first'] or '—'}\t{d['last'] or '—'}\t"
                    f"{tsv_safe(co)}\t{','.join(str(r) for r in d['rids'])}\n")
    print(f"Job 3a → {OUT_ROLLCALL} ({len(ranked):,} names)", flush=True)

    # ── Job 3b — positional callback personas ────────────────────────────────
    pers = defaultdict(lambda: {"count": 0, "threads": set(), "positions": defaultdict(int),
                                "rids": [], "stmt": "", "first": None, "last": None})
    for p in posits:
        d = pers[p["persona"]]
        d["count"] += 1
        d["threads"].add(p["thread_id"])
        d["positions"][p["position"]] += 1
        if len(d["rids"]) < 10:
            d["rids"].append(p["record_id"])
        if not d["stmt"]:
            d["stmt"] = p["stmt"]
        if p["ts"]:
            if d["first"] is None or p["ts"] < d["first"]:
                d["first"] = p["ts"]
            if d["last"] is None or p["ts"] > d["last"]:
                d["last"] = p["ts"]
    pranked = sorted(pers.items(), key=lambda kv: (-len(kv[1]["threads"]), -kv[1]["count"]))
    with open(OUT_POSITIONAL, "w") as f:
        f.write("persona\ttotal_callbacks\tdistinct_threads\tfirst_seen\tlast_seen\t"
                "top_positions\tsample_record_ids\tsource_statement\n")
        for nm, d in pranked:
            pos = ";".join(f"{k}:{v}" for k, v in
                           sorted(d["positions"].items(), key=lambda kv: -kv[1])[:8])
            f.write(f"{tsv_safe(nm)}\t{d['count']}\t{len(d['threads'])}\t"
                    f"{d['first'] or '—'}\t{d['last'] or '—'}\t{tsv_safe(pos)}\t"
                    f"{','.join(str(r) for r in d['rids'])}\t{tsv_safe(d['stmt'])[:400]}\n")
    print(f"Job 3b → {OUT_POSITIONAL} ({len(pranked):,} personas)", flush=True)

    # ── Job 2 — costume repertoire seed ──────────────────────────────────────
    rep = defaultdict(lambda: {"gloss": 0, "rollcall": 0, "positional": 0,
                               "threads": set(), "first": None, "last": None,
                               "stmt": "", "gloss_kinds": defaultdict(int), "rids": []})

    def touch(name, field, rec, stmt=None, kind=None):
        d = rep[name]
        d[field] += 1
        d["threads"].add(rec["thread_id"])
        if len(d["rids"]) < 10:
            d["rids"].append(rec["record_id"])
        if kind:
            d["gloss_kinds"][kind] += 1
        # A self-gloss statement is the best source; never overwrite one.
        if stmt and (not d["stmt"] or field == "gloss"):
            d["stmt"] = stmt
        ts = rec.get("ts")
        if ts:
            if d["first"] is None or ts < d["first"]:
                d["first"] = ts
            if d["last"] is None or ts > d["last"]:
                d["last"] = ts

    for g in gloss:
        touch(g["name"], "gloss", g, g["stmt"], g["kind"])
    for rc in rolls:
        for nm in rc["names"]:
            touch(nm, "rollcall", rc, rc["stmt"])
    for p in posits:
        touch(p["persona"], "positional", p, p["stmt"])

    # Surfacing rule: a name earns a row by appearing in the room's own
    # name-handling grammar more than once. No judgement about WHAT it is.
    seeds = [(n, d) for n, d in rep.items()
             if d["gloss"] or d["rollcall"] >= 2 or d["positional"] >= 2]
    seeds.sort(key=lambda kv: (-(kv[1]["gloss"] * 3 + kv[1]["rollcall"] + kv[1]["positional"]),
                               -len(kv[1]["threads"])))
    with open(OUT_REPERTOIRE, "w") as f:
        f.write("name\tself_gloss_count\trollcall_count\tpositional_count\tdistinct_threads\t"
                "first_seen\tlast_seen\tgloss_forms\tsample_record_ids\tsource_statement\n")
        for nm, d in seeds:
            kinds = ";".join(f"{k}:{v}" for k, v in
                             sorted(d["gloss_kinds"].items(), key=lambda kv: -kv[1]))
            f.write(f"{tsv_safe(nm)}\t{d['gloss']}\t{d['rollcall']}\t{d['positional']}\t"
                    f"{len(d['threads'])}\t{d['first'] or '—'}\t{d['last'] or '—'}\t"
                    f"{tsv_safe(kinds) or '—'}\t{','.join(str(r) for r in d['rids'])}\t"
                    f"{tsv_safe(d['stmt'])[:500]}\n")
    print(f"Job 2 → {OUT_REPERTOIRE} ({len(seeds):,} names)", flush=True)

    # ── Job 2 report ─────────────────────────────────────────────────────────
    def gloss_rows(n=60):
        out = []
        for g in sorted(gloss, key=lambda g: (g["ts"] or "9999"))[:n]:
            out.append(f"| {g['ts'] or '—'} | {g['thread_id']} | `{tsv_safe(g['name'])}` | "
                       f"{g['kind']} | `{tsv_safe(g['stmt'])[:200]}` |")
        return "\n".join(out)

    def roll_rows(n=50):
        out = []
        for rc in sorted(rolls, key=lambda r: -len(r["names"]))[:n]:
            out.append(f"| {rc['ts'] or '—'} | {rc['thread_id']} | {len(rc['names'])} | "
                       f"`{tsv_safe(', '.join(rc['names'][:12]))}` |")
        return "\n".join(out)

    def pos_rows(n=40):
        out = []
        for nm, d in pranked[:n]:
            out.append(f"| {tsv_safe(nm)} | {d['count']} | {len(d['threads'])} | "
                       f"`{tsv_safe(d['stmt'])[:170]}` |")
        return "\n".join(out)

    top_members = "\n".join(
        f"| {tsv_safe(nm)} | {len(d['rollcalls'])} | {d['appearances']} | {len(d['threads'])} | "
        f"`{tsv_safe(';'.join(k for k, _ in sorted(d['co'].items(), key=lambda kv: -kv[1])[:6]))}` |"
        for nm, d in ranked[:60])

    report = f"""# Costume grammar pull + detector nets

**Run date:** {time.strftime('%Y-%m-%d')}
**Rows streamed:** {cp['rows_processed']:,}
**Scope:** SURFACE ONLY. Retrieval and counting. No decoding, no classification, no
sorting into costume-vs-nickname — every row carries its verbatim source statement
so the adjudication stays with Joshua.

Three nets over one pass:

| Net | What it catches | Raw hits |
|---|---|---|
| A — self-gloss | the room asking after its own names ("who is X") | {len(gloss):,} |
| B — roll-call | posts listing 3+ comma-delimited names | {len(rolls):,} |
| C — positional callback | "there's X at R123" | {len(posits):,} |

Distinct names surfaced: **{len(seeds):,}** in the repertoire seed,
**{len(ranked):,}** in roll-call membership, **{len(pranked):,}** positional personas.

_Date caveat: `create_timestamp` is null for 22.6% of the corpus and, where set for
post-July-2021 captures, is 4–5h late. See `reports/timestamp_provenance_audit.md`.
Dates here are day-level and shown only as `—` when absent._

---

## NET A — SELF-GLOSS: the room asking after its own names

The meta-threads. Earliest {min(60, len(gloss))} of {len(gloss):,}.

| Date | Thread | Name asked after | Form | Verbatim |
|---|---|---|---|---|
{gloss_rows() or '_none_'}

---

## NET B — ROLL-CALL: handle-lists

Widest {min(50, len(rolls))} of {len(rolls):,}, by how many names the list carries.

| Date | Thread | Names | The list |
|---|---|---|---|
{roll_rows() or '_none_'}

---

## NET C — POSITIONAL CALLBACK personas

Top {min(40, len(pranked))} of {len(pranked):,} by thread spread.

| Persona | Callbacks | Threads | Verbatim |
|---|---|---|---|
{pos_rows() or '_none_'}

---

## ROLL-CALL MEMBERSHIP — top 60 by distinct roll-calls

Full ranking in `data/rollcall_membership.tsv`.

| Name | Distinct roll-calls | Appearances | Threads | Travels with |
|---|---|---|---|---|
{top_members or '_none_'}

---

## NEXT STEP

Joshua reads. The three TSVs are the working surfaces:

- `data/costume_repertoire_seed.tsv` — names the room itself handles as names,
  with a source statement where one exists
- `data/rollcall_membership.tsv` — who appears in roll-calls, and with whom
- `data/positional_callback_personas.tsv` — the "X at R\\d+" form

No stance sorting applied — nickname-vs-costume (about-it vs as-it) is the read,
and CC did not make it.
"""
    REPORT.write_text(report)
    print(f"Report → {REPORT}", flush=True)


def main():
    print("Costume grammar + detector nets (Jobs 2 & 3)", flush=True)
    print(f"Project: {SUPABASE_URL}", flush=True)
    CP_DIR.mkdir(parents=True, exist_ok=True)

    cp = load_checkpoint()
    if cp.get("stream_complete"):
        print("Stream already complete — rebuilding from checkpoint.", flush=True)
    else:
        stream(cp)
    emit(cp)
    print("\nDone. Awaiting human review.", flush=True)


if __name__ == "__main__":
    main()
