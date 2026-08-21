# threads/

Verbatim DataLounge thread dumps. Reading-chats curl these directly.

## Naming

| pattern | meaning |
|---|---|
| `spine_<type>_<threadid>.txt` | pulled for narrative/rhetorical spine reading (`911`, `blinditem`, `death`, `christmas`, `tennis_<part>`) |
| `thread_<threadid>_full.txt` | complete thread |
| `thread_<threadid>_first<N>.txt` | first N posts only (large threads) |
| `thread_<threadid>_clean.txt` | author column dropped (uniform-Anonymous threads) |
| `glossary_thread_<threadid>.txt` | self-cataloguing "DL-isms" meta-threads |

## Format

    THREAD <id> — <title>
    <n> posts | span <first> → <last>
    ========
    [OP]  —  <date>  (record <record_id>)
    <body verbatim>

    [R1]  —  <date>  (record <record_id>)
    <body verbatim>

`[Rn]` is `reply_position`. Bodies are verbatim, HTML-stripped, entity-unescaped.

## Two data caveats

1. The `[OP]` timestamp is **thread last-activity**, not post time — a DataLounge rendering artifact. The real thread start is `[R1]`.
2. Some posts were empty in the `body` column and recovered from `raw_html`. One thread (`spine_*_23046964`) needed this for 574 of 604 posts.
