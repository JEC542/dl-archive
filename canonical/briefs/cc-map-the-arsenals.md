# CC Job — map the room's shared arsenals (the foundation documents)

Read-only against `kcyzvdrtjjshcckosjeb` via `~/.dl_pguri`. Same shape as the GG pull:
ONE bounded scan → ranked menu → pull a few richest as readable transcripts → a short note.
NOT a nickname-decode job.

## I/O NOTE — READ FIRST
The project hit a Disk IO Budget warning after the timestamp migration. If it's been a few quiet
hours and the budget has refilled, proceed. If not, HOLD. Do exactly ONE full-corpus scan (below),
then keyed lookups only on the ranked threads — no repeated full passes.

## The question
Tonight's GG pull established the mechanic: the room quotes a shared text reflexively, as AMMUNITION
aimed at other posters, and the text everyone has loaded is what makes the hit land. GG is one such
"arsenal." **Which other texts function the same way?** Rank the room's foundation documents by how
reflexively they get cited.

## Step 1 — ONE bounded scan, marker basket
Single case-insensitive scan of `dl_raw_posts` counting how many DISTINCT threads carry markers for
each candidate arsenal below. These are calibration seeds, NOT a closed list — see Step 1b.
Count threads (not raw posts) to avoid one obsessive thread inflating a title.

Seed baskets (strong, low-false-positive markers in [brackets]):
- Judy Garland  [Judy Garland, "over the rainbow", Liza Minnelli, "Somewhere Over"]
- All About Eve  ["fasten your seatbelts", "bumpy night", Margo Channing, Addison DeWitt]
- Whatever Happened to Baby Jane  ["but you ARE Blanche", Baby Jane, "we could have had a maid"]
- Mommie Dearest  ["no wire hangers", "wire hangers", "Tina! bring me the axe", Christina Crawford]
- Valley of the Dolls  ["Neely O'Hara", "sparkle Neely", Valley of the Dolls]
- Sunset Boulevard  ["ready for my close-up", Norma Desmond, "the pictures got small"]
- Designing Women  [Designing Women, Julia Sugarbaker, "the night the lights went out in Georgia"]
- Dynasty / Dallas  [Alexis Carrington, "Dynasty", Krystle, "Who shot JR"]
- Gone with the Wind  ["frankly my dear", "tomorrow is another day", "I'll never be hungry"]
- Absolutely Fabulous  [Patsy Stone, "sweetie darling", Edina Monsoon]
- (GG as baseline)  [Golden Girls, Zbornak, "St. Olaf", Blanche Devereaux]

### Step 1b — emergent, DON'T just confirm my list
The seeds are guesses and I keep imposing structure I shouldn't. So ALSO surface what clusters that
I didn't name: run the same thread-count for a short second basket of plausible camp-canon / DL-native
titles you'd expect on this board (your call — e.g. Steel Magnolias, Sex and the City, Mahogany,
Sunset/Dreamgirls, Priscilla, "Faye Dunaway", "Bette Davis", "Joan Crawford", specific DL running
memes), and report anything that scores surprisingly HIGH or LOW versus expectation. The point is to
let the room correct the list, exactly as the GG "St. Olaf escapes into college talk" caveat did.

Deliver Step 1 as a ranked table: arsenal, distinct-thread count, which markers hit, one-line note on
false-positive risk (e.g. "Garland" collides with actual Garland-death/biography threads; flag it).

## Step 2 — pull the 3–4 richest NON-GG arsenals as readable transcripts
For the top few arsenals that aren't GG, pull ONE representative dense thread each, FULL, reading order
(thread_id then reply_position / create_timestamp_utc), to plain `.txt` in `scratchpad/reading/` and
the durable `~/dl-archive/reading/open-decodes/`, each headed:
```
STUDYING: how the room uses <TEXT> as shared ammunition
Thread: <opening line>   (<date range>)
Read for: is this quoted AT other posters (like GG), or discussed as a subject? Reflexive or topical?
```
Flag marker-carrying posts `<<< HIT`. Readable timestamps (day_only rows show date + "(date only)").
Plain ordered transcript, no tables — optimized for reading.

## The one thing to report in prose
For each arsenal pulled: **is it used the GG way — fired at posters as reflexive ammunition — or is it
merely a topical subject the room discusses?** That distinction is the whole finding. GG is ammunition.
Some of these may turn out to be mere subjects (the room talks ABOUT Garland's death, but does it QUOTE
Garland AT each other?). Don't force them into the GG pattern; report which ones actually share it.

Do NOT finalize interpretation. Surface the ranked menu + the readable threads. Joshua reads and judges.
