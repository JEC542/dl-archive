# DL vocabulary, two ways (Joshua, 5 Dec: "do both"). READ-ONLY; writes local files only (dl_terms is loaded later).
#   (a) output/terms-glossary-hits.json : every data/dl_glossary_seed.tsv term, counted across the cached text.
#   (b) output/terms-proposed.json      : candidate terms CC screened from two machine passes; status 'proposed'.
# Coverage: cache/thread_text.json holds each thread's OP (1,200 chars) and earliest replies (2,500 chars), so every
# count here is a LOWER BOUND on the archive, not a census.
# No general-English frequency baseline is installed (no wordfreq; nothing pip-installed), so (b) uses within-corpus
# signals instead: (1) short replies (1-7 words) posted verbatim in many different threads, the shape of a DL catchphrase;
# (2) lowercase words missing from the system word list (/usr/share/dict/words, web2) and not an inflection of one.
# Both passes are noisy (web2 predates 'podcast'); CC hand-screened the output into PROPOSED below. Nothing is confirmed
# without Joshua.
#   .venv/bin/python scripts/editor/terms.py
import csv, json, re, sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import editor_lib as E

def date(t): m = E.META.get(t) or {}; return (m.get("first") or m.get("last") or "")[:10]
ORDER = sorted(E.TITLES, key=lambda t: (date(t) or "9999", int(t)))
TEXT = {t: E.text(t) for t in ORDER}

def rx_for(term):
    parts = []
    for ch in term.strip():
        parts.append(r"\s+" if ch == " " else "['’]" if ch in "'’" else re.escape(ch))
    return re.compile(r"(?<![\w])" + "".join(parts) + r"(?![\w])", re.I)

LOW = {t: TEXT[t].lower().replace("’", "'") for t in ORDER}
def key(term):   # a plain substring every match must contain, to skip threads cheaply
    k = term.lower().replace("’", "'").split(" ")
    return max(k, key=len)

def scan(term, n_examples=3):
    rx = rx_for(term); inst, threads, ex = 0, [], []; kk = key(term)
    for t in ORDER:
        if kk not in LOW[t]: continue
        ms = list(rx.finditer(TEXT[t]))
        if not ms: continue
        inst += len(ms); threads.append(t)
        if len(ex) < n_examples:
            s = TEXT[t]; m = ms[0]
            ex.append({"thread_id": int(t), "date": date(t), "title": E.verbatim(E.TITLES[t])[:90],
                       "context": s[max(0, m.start() - 90):m.end() + 90].replace("\n", " ")})
    # examples: earliest, plus the two biggest other threads (spread rather than three from one year)
    if len(threads) > 3:
        rest = sorted(threads[1:], key=lambda t: -(E.META.get(t) or {}).get("posts", 0))[:2]
        ex = ex[:1]
        for t in rest:
            s = TEXT[t]; m = rx.search(s)
            ex.append({"thread_id": int(t), "date": date(t), "title": E.verbatim(E.TITLES[t])[:90],
                       "context": s[max(0, m.start() - 90):m.end() + 90].replace("\n", " ")})
    return {"instances": inst, "threads": len(threads),
            "first_seen": {"thread_id": int(threads[0]), "date": date(threads[0])} if threads else None, "examples": ex}

FRAG = re.compile(r"^(s|t|m|ve|re|ll|d) |\b(don|it|that|the|i)$|^(let|don|see|means|can mean|as in|who|white|never|special|larger|straight|woke|karen|karens|celebrity|in the ass|in the know|omg|no problem|80s|the|buck)$", re.I)
seed = list(csv.DictReader(open(E.R / "data/dl_glossary_seed.tsv"), delimiter="\t"))
hits = []
for r in seed:
    term = r["term"].strip()
    if not term: continue
    h = scan(term)
    hits.append({"term": term, "status": "confirmed", "source": "data/dl_glossary_seed.tsv",
                 "seed_mentions": int(r["mentions"] or 0), "origin_disputed": r["origin_disputed"],
                 **({"fragment_suspect": True} if FRAG.search(term) or len(term) < 4 else {}), **h})
json.dump({"method": "glossary-driven; counts over cached OP + earliest replies (lower bounds); fragment_suspect = a seed "
           "row that looks like a cut-off fragment or a plain English word, so its count is not the term's", "terms": hits},
          open(E.R / "output/terms-glossary-hits.json", "w"), ensure_ascii=False, indent=1)

# (b) CC's screen of the two machine passes (counts are distinct threads in the pass that surfaced it).
P, S, N = "phrase", "slang", "nickname"
PROPOSED = [
 ("quite big tits", P), ("0/10", P), ("i don't know her", P), ("amateur", P), ("so young", P), ("vivian vance", P),
 ("thread closed", P), ("sure, jan", P), ("can i have your stuff", P), ("can i have his stuff", P), ("this is why they hate us", P),
 ("you rang", P), ("sad last days", P), ("i think she's tremendous", P), ("i think he's tremendous", P),
 ("just smoke copious amounts of pot, silly", P), ("bitch stole my act", P), ("bitch stole my look", P), ("is he white", P),
 ("you may find this thread of interest", P), ("my pussy stinks", P), ("her pussy stinks", P), ("sum ting wong", P),
 ("ifhh", S), ("stealth scat thread", P), ("scat thread", P), ("drop the t", P), ("linky stinky", P), ("stinky linky", P),
 ("maulface thread", P), ("fuck off edwin", P), ("helen lawson", P), ("abe vigoda", P), ("told you i was hardcore", P),
 ("surprise anal", P), ("does he have an onlyfans", P), ("does he have “an” onlyfans", P), ("what about me", P),
 ("this never happened", P), ("casted", S), ("what a dump", P), ("this should've been a poll", P), ("now a warning", P),
 ("he sho is ugly", P), ("she sho is ugly", P), ("this thread is useless without pictures", P), ("meh, you tried", P),
 ("hi, from north troll", P), ("north troll", N), ("is he a gay", P), ("that's a man, baby", P), ("you in danger, gurl", P),
 ("well i never in all my life", P), ("the closet kills", P), ("i own this thread", P), ("ho lee fuk", P),
 ("pointless bitchery", P), ("oops wrong thread", P), ("i'm going to dubai", P), ("i will not be ignored", P),
 ("hot to death", P), ("who's had him", P), ("the epitome of bi", P), ("prostitution whore", P), ("pancakes barbara", P),
 ("op is worse than maria avedici santoya", P), ("op is worse than hitler", P), ("has stated her boundaries", P),
 ("gin and regret", P), ("big as a house", P), ("don't look at me", P), ("why is everyone looking at me", P),
 ("she looka like a man", P), ("poor viola", P), ("mia is bitch", P), ("is there something for colton", P),
 ("is he dead yet", P), ("i blew richard speck", P), ("he's a whore, darlin'", P), ("fat hips sink ships", P),
 ("a gal's gotta eat", P), ("darfur orphan", P), ("my fat daughter", P), ("thoughts and prayers", P),
 ("raci$t le$bian troll alert", P), ("what am i, chopped liver", P), ("this will not end well", P), ("the new thread", P),
 ("frau", S), ("fraus", S), ("frauen", S), ("sizemeat", S), ("hawt", S), ("bitchery", S), ("homosex", S), ("freeper", S),
 ("fundie", S), ("dreck", S), ("cunty", S), ("fuckery", S), ("cak", S), ("graxy", S), ("teacake", S), ("shitbra", S),
 ("butterface", S), ("nepo baby", S), ("gaydar", S), ("eldergays", S), ("fuckable", S), ("beefcake", S), ("bestie", S),
 ("mein fuhrer", N), ("mein orange fuhrer", N), ("condi", N), ("brendad ickson", N), ("tammy cruise", N),
 ("princess tinymeat", N), ("david tyler muir", N), ("ryan goaling", N), ("orland bloom", N), ("colto", N),
 ("slim pins", N), ("mason reese", N), ("little shitty ann", N), ("cane face", N), ("poo shoes", N), ("drunk sissy", N),
 ("mean sissy", N), ("muriel", N), ("voice of the night", N), ("herbert ross troll", N), ("the galloping gourmet", N),
 ("christmas mouse", N), ("datalounge office christmas party", P), ("western electric christmas party", P),
]
POLITICS = {"mein fuhrer", "mein orange fuhrer", "condi", "thoughts and prayers", "brendad ickson"}
known = {r["term"].strip().lower() for r in seed}
prop, seen = [], set()
for term, kind in PROPOSED:
    k = term.lower()
    if k in known or k in seen: continue
    seen.add(k); h = scan(term)
    if not h["threads"]: continue
    prop.append({"term": term, "kind": kind, "status": "proposed", "source": "cc-screen of repeated-reply + non-dictionary passes",
                 **({"politics": True} if k in POLITICS else {}), "count": h["instances"], **h})
prop.sort(key=lambda p: -p["threads"])
json.dump({"method": "see the header of scripts/editor/terms.py", "baseline": "none available; within-corpus",
           "terms": prop[:150]}, open(E.R / "output/terms-proposed.json", "w"), ensure_ascii=False, indent=1)
print("glossary terms:", len(hits), "with hits:", sum(1 for h in hits if h["threads"]), "fragment_suspect:",
      sum(1 for h in hits if h.get("fragment_suspect")), "| proposed:", len(prop[:150]))
