#!/usr/bin/env python3
"""Pack the 51 dl-native clusters as readable text for the reading Project.

One file per cluster under reading/clusters/, plus INDEX-native.txt.

Cost discipline: every dl_raw_posts read is a keyed lookup on the record_id
primary key (`record_id=in.(...)`, 20 ids per request, 51 requests). Nothing
here scans dl_raw_posts, and nothing asks for an exact row count on it —
count=exact on that table is itself a sequential scan.

The reading is the human's. INTERPRETATION is written blank and left blank.
"""

import html as _html
import json
import os
import re
import sys
import urllib.parse
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(REPO, 'reading', 'clusters')
THIN_THREAD_CUTOFF = 8          # <= this many threads == concentrated

env = {}
with open(os.path.join(REPO, '.env')) as fh:
    for line in fh:
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            k, v = line.split('=', 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
URL = env['SUPABASE_URL'].rstrip('/')
KEY = env['SUPABASE_SERVICE_ROLE_KEY']


def get(path):
    req = urllib.request.Request(
        f'{URL}/rest/v1/{path}',
        headers={'apikey': KEY, 'Authorization': f'Bearer {KEY}'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def slug(s, maxlen=52):
    s = re.sub(r"['’]", '', s.lower())
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s[:maxlen].rstrip('-') or 'unlabelled'


def to_text(body):
    """DL bodies are HTML fragments. Render them as readable plain text."""
    if not body:
        return ''
    t = body
    t = re.sub(r'(?is)<(script|style)\b.*?</\1>', '', t)
    t = re.sub(r'(?i)<br\s*/?>', '\n', t)
    t = re.sub(r'(?i)</p\s*>', '\n\n', t)
    t = re.sub(r'(?i)<li\b[^>]*>', '\n  - ', t)
    t = re.sub(r'(?i)</(div|tr|h[1-6]|blockquote|ul|ol)\s*>', '\n', t)
    t = re.sub(r'<[^>]+>', '', t)
    t = _html.unescape(t)
    t = t.replace(' ', ' ')
    t = re.sub(r'[ \t]+', ' ', t)
    t = re.sub(r' *\n *', '\n', t)
    t = re.sub(r'\n{3,}', '\n\n', t)
    return t.strip()


def stamp(ts, precision):
    if not ts:
        return 'no timestamp'
    d = ts[:10]
    if precision == 'day_only':
        return f'{d} (date only)'
    tm = ts[11:16]
    return f'{d} {tm}' if tm else d


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    clusters = get('dl_sample_clusters?kind=eq.dl-native'
                   '&select=cluster_id,label,description,size,sample_record_ids'
                   '&order=size.desc')
    print(f'dl-native clusters: {len(clusters)}')
    if len(clusters) != 51:
        print(f'  WARNING: expected 51, got {len(clusters)}', file=sys.stderr)

    rows = []
    bodies = {}
    total_missing = 0
    for c in clusters:
        ids = c['sample_record_ids'] or []
        cols = ('record_id,thread_id,reply_position,subject,author,'
                'body,create_timestamp_utc,timestamp_precision')
        # keyed lookup on the record_id PK — no scan
        q = (f'dl_raw_posts?select={cols}'
             f'&record_id=in.({",".join(str(i) for i in ids)})'
             f'&order=thread_id.asc,reply_position.asc')
        posts = get(q)
        found = {p['record_id'] for p in posts}
        missing = [i for i in ids if i not in found]
        total_missing += len(missing)

        threads = []
        for p in posts:
            if not threads or threads[-1][0] != p['thread_id']:
                threads.append((p['thread_id'], []))
            threads[-1][1].append(p)
        tspread = len(threads)

        cid, label, size = c['cluster_id'], c['label'], c['size']
        fn = f'native-{cid}-{slug(label)}.txt'
        out = [
            f'CLUSTER {cid} — kind=dl-native — size={size} — '
            f'sampled {len(posts)} posts across {tspread} threads',
            f'MACHINE LABEL: "{label}"    '
            f'(provenance — may be right or wrong; the interpretation is the work)',
            'INTERPRETATION:',
            '',
        ]
        if c.get('description'):
            out.insert(2, f'MACHINE DESCRIPTION: "{c["description"]}"')
        if missing:
            out.insert(-1, f'NOTE: {len(missing)} of {len(ids)} sampled '
                           f'record_ids had no dl_raw_posts row: '
                           f'{", ".join(str(m) for m in missing)}')
        out.append('--- posts ---')
        out.append('')

        for tid, ps in threads:
            subj = next((p['subject'] for p in ps if p.get('subject')), None)
            out.append(f'--- thread {tid} · {subj or "(no subject)"} ---')
            out.append('')
            for p in ps:
                out.append(
                    f'[R{p["reply_position"]}] {p.get("author") or "Anonymous"} · '
                    f'{stamp(p["create_timestamp_utc"], p["timestamp_precision"])}')
                out.append(to_text(p['body']) or '(empty body)')
                out.append('')
            out.append('')

        text = '\n'.join(out).rstrip() + '\n'
        bodies[cid] = text
        with open(os.path.join(OUTDIR, fn), 'w', encoding='utf-8') as fh:
            fh.write(text)

        rows.append(dict(cid=cid, label=label, size=size, n=len(posts),
                         threads=tspread, fn=fn, missing=len(missing)))
        flag = '  <-- concentrated' if tspread <= THIN_THREAD_CUTOFF else ''
        print(f'  {cid:>4}  size={size:<5} {len(posts):>2} posts / '
              f'{tspread:>2} threads  {fn}{flag}')

    thin = [r for r in rows if r['threads'] <= THIN_THREAD_CUTOFF]

    idx = [
        'INDEX — dl-native clusters (51)',
        '',
        'One file per cluster in this directory. Each holds 20 sampled posts,',
        'grouped by thread and ordered by reply position so co-thread posts read',
        'together. The MACHINE LABEL in each file is provenance, not a finding —',
        'it may be right or wrong, and judging it is the point.',
        '',
        'Tick a cluster when its INTERPRETATION field has been written.',
        '',
        f'CONCENTRATED (<= {THIN_THREAD_CUTOFF} threads) — marked [!]. The 20 posts come from',
        'few conversations, so the sample may show one room rather than a pattern.',
        'These are the candidates for a deeper pull.',
        '',
        f'{"":<7}{"id":>5}  {"size":>6}  {"posts":>5}  {"thr":>4}  label',
        '-' * 92,
    ]
    for r in sorted(rows, key=lambda r: -r['size']):
        mark = '[!]' if r['threads'] <= THIN_THREAD_CUTOFF else '   '
        idx.append(f'[ ] {mark}{r["cid"]:>5}  {r["size"]:>6}  '
                   f'{r["n"]:>5}  {r["threads"]:>4}  {r["label"]}')
    idx += [
        '',
        '-' * 92,
        f'{len(rows)} clusters · {sum(r["n"] for r in rows)} posts · '
        f'{sum(r["threads"] for r in rows)} thread-instances',
        f'concentrated (<= {THIN_THREAD_CUTOFF} threads): {len(thin)} — '
        + (', '.join(str(r['cid']) for r in sorted(thin, key=lambda r: r['threads']))
           or 'none'),
        '',
        'DEPTH IS NOT AVAILABLE BEYOND THESE 20 POSTS, as things stand.',
        'dl_sample_clusters holds only cluster_id, label, description, kind, size,',
        'sample_record_ids — no centroid. dl_sample_embeddings holds record_id,',
        'thread_id, create_timestamp, year, clean_body, embedding — no cluster_id.',
        'scripts/phase2_cluster.py persists sample_record_ids and nothing else, so',
        'the per-row cluster assignment was computed in memory and never written',
        'back. A deeper pull would have to RECONSTRUCT membership — recompute a',
        'centroid from the 20 samples and take nearest neighbours across the 50,000',
        'embedded rows — which approximates the original clustering rather than',
        'recovering it.',
    ]
    with open(os.path.join(OUTDIR, 'INDEX-native.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(idx) + '\n')

    # One combined file: the same content, for loading into a Project's
    # knowledge or reading straight through on a phone.
    ordered = sorted(rows, key=lambda r: -r['size'])
    comb = [
        'ALL DL-NATIVE CLUSTERS — one file',
        '',
        f'{len(ordered)} clusters, largest first · '
        f'{sum(r["n"] for r in ordered)} posts · '
        f'{sum(r["threads"] for r in ordered)} thread-instances',
        '',
        'Identical content to the individual native-<id>-<slug>.txt files in this',
        'directory; this is the whole set in one place. Every INTERPRETATION field',
        'is blank and is the reader\'s to fill.',
        '',
        'To jump to a cluster, search for the marker: ==== CLUSTER <id> ====',
        '',
        '=' * 78,
        'CONTENTS',
        '=' * 78,
        '',
        f'{"":<7}{"id":>5}  {"size":>6}  {"posts":>5}  {"thr":>4}  label',
        '-' * 92,
    ]
    for r in ordered:
        mark = '[!]' if r['threads'] <= THIN_THREAD_CUTOFF else '   '
        comb.append(f'[ ] {mark}{r["cid"]:>5}  {r["size"]:>6}  '
                    f'{r["n"]:>5}  {r["threads"]:>4}  {r["label"]}')
    comb += ['',
             f'[!] = concentrated: 20 posts drawn from <= {THIN_THREAD_CUTOFF} threads, so the',
             '      sample may show one conversation rather than a pattern.',
             '']
    for r in ordered:
        comb += ['', '=' * 78, f'==== CLUSTER {r["cid"]} ====', '=' * 78, '',
                 bodies[r['cid']].rstrip(), '']
    with open(os.path.join(OUTDIR, 'ALL-native-clusters.txt'), 'w',
              encoding='utf-8') as fh:
        fh.write('\n'.join(comb).rstrip() + '\n')

    allp = os.path.join(OUTDIR, 'ALL-native-clusters.txt')
    print(f'\nwrote {len(rows)} cluster files + INDEX-native.txt + '
          f'ALL-native-clusters.txt ({os.path.getsize(allp):,} bytes) to '
          f'{os.path.relpath(OUTDIR, REPO)}/')
    print(f'concentrated (<= {THIN_THREAD_CUTOFF} threads): {len(thin)}')
    for r in sorted(thin, key=lambda r: r['threads']):
        print(f'   [!] {r["cid"]:>4}  {r["threads"]:>2} threads  size={r["size"]:<5} {r["label"]}')
    if total_missing:
        print(f'record_ids with no dl_raw_posts row: {total_missing}')
    print(f'requests: 1 cluster list + {len(clusters)} keyed post lookups, '
          f'no sequential scan')
    return 0


if __name__ == '__main__':
    sys.exit(main())
