# CC Job — survey the corpus for nickname-rich threads

The timestamp migration is done (`create_timestamp_utc` populated, `dl_dateable` view live). Now that dates are correct, the date-arbiter method works corpus-wide. Goal: find the **nickname-dense threads** across domains so Joshua can pick the next decoding target (tennis is near-complete). Run against `kcyzvdrtjjshcckosjeb` via the direct connection you already have (`~/.dl_pguri`).

Work in the SQL editor's place — you have no HTTP timeout, so run these directly. **Read-only; do not write anything.** Confirm column names first, then run the surveys. Report results as compact tables.

## Step 0 — schema (confirm before filtering)
```sql
SELECT column_name, data_type FROM information_schema.columns
WHERE table_name = 'dl_raw_posts' ORDER BY ordinal_position;
```
Adjust the queries below if the real column names differ from the assumed `subject`, `body`, `thread_id`, `create_timestamp_utc`.

## Step 1 — biggest threads per fixation domain
Run this once per domain term and report the top ~20 each. Domains to sweep (each is a separate nickname ecosystem):
`tennis`, `figure skating`, `skating`, `swimming`, `olympics`, `gymnastics`, `eurovision`, `drag race`, `housewives`, `bravo`, `soap`, `pop`, `diving`, `track`, `soccer`, `football`.

```sql
SELECT thread_id, subject, count(*) AS posts,
       min(create_timestamp_utc) AS started, max(create_timestamp_utc) AS last_post
FROM dl_dateable
WHERE subject ILIKE '%DOMAIN%'
GROUP BY thread_id, subject
HAVING count(*) >= 50
ORDER BY posts DESC
LIMIT 20;
```
(Substitute each domain for DOMAIN. Skip any that return nothing.)

## Step 2 — the poll threads (date-arbiter raw material)
"Team X or Team Y" polls are dated matchups — the richest decode fuel.
```sql
SELECT thread_id, subject, count(*) AS posts, min(create_timestamp_utc) AS dated
FROM dl_dateable
WHERE subject ILIKE '%team%' AND subject ILIKE '%or%'
GROUP BY thread_id, subject
ORDER BY dated DESC
LIMIT 50;
```

## Step 3 — self-glossing posts (decodes the room hands you)
```sql
SELECT thread_id, create_timestamp_utc, left(body, 200) AS snippet
FROM dl_dateable
WHERE body ILIKE '%aka%' OR body ILIKE '% we call %' OR body ILIKE '%why is % called %'
ORDER BY create_timestamp_utc DESC
LIMIT 60;
```

## Step 4 — where the nickname density actually is (optional, if you want a ranking)
Count posts containing thirst/coinage tells per domain thread, as a rough "how much naming happens here" proxy. Report top threads by this measure.
```sql
SELECT thread_id, subject, count(*) AS posts
FROM dl_dateable
WHERE (body ILIKE '%aka%' OR body ILIKE '%team%' OR body ILIKE '%daddy%'
       OR body ILIKE '%she is %' OR body ILIKE '%queen%' OR body ILIKE '%miss %')
GROUP BY thread_id, subject
HAVING count(*) >= 30
ORDER BY posts DESC
LIMIT 40;
```

## Report back
- The schema (Step 0).
- For each domain that returned results: the top threads (id, subject, post count, date span).
- The poll-thread list and the self-gloss snippets.
- Your read on **which 2–3 domains look richest** for nickname-hunting (by thread size + poll density + self-gloss frequency), so Joshua can pick the next target.

Do NOT decode anything yourself — just surface where the material is. Decoding happens in the dedicated nickname chat with the handoff docs. This is reconnaissance only.
