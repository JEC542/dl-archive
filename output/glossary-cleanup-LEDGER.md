# Glossary seed cleanup: ledger, 5 Dec 2026

Brief: `briefs/cc-brief-glossary-cleanup-2026-12-05.md`. Source `data/dl_glossary_seed.tsv` is **untouched**; the proposal is `output/glossary-cleanup-proposed-2026-12-05.tsv`. Nothing went to the database.

- Rows in: 192. Rows out: 132.
- Adjudicated: 113 rows: every row `terms.py`'s `fragment_suspect` flags, every row whose quote has an apostrophe its headword lacks (the brief's scan), the rows the brief names, and 4 rows outside both scans with the same defect.
- RECOVER 12 · MERGE 8 rows into 4 terms · DROP 55 · KEEP 38.
- Merged rows: sources are the union; mentions = the larger of the union's source count and the largest single row's mentions. Muriel keeps both origins and is marked disputed.
- Spelling/punctuation variants (mafuckin, dyatlov, right, fat whores, rejoice) are KEPT separate so the scan still counts both spellings; Joshua may merge. Not flagged and not touched: oh dear / oh, dear and i've had sufficient / i have sufficient, the same kind of pair.
- `(unsure)` marks a call Joshua should look at. Example quotes are stored cut at about 200 characters, so some rows can't be checked in full.

Format: `row · old_term → new_term | DECISION | why`. "row" is the 0-based data row in the source file (file line = row + 2).

## RECOVER

- 2 · `let` → `let's pretend to be` | RECOVER | headword cut at the apostrophe; quote: “Let’s Pretend to Be.....”
- 7 · `don` → `don't tell ryan` | RECOVER | headword cut at the apostrophe; quote: “Don't Tell Ryan”, the hidden-cam saga
- 16 · `i did not like heath ledger in his role as` → `i did not like heath ledger in his role as joker` | RECOVER | headword cut at the nested quote mark before “Joker”
- 36 · `'who gives a flying fuck` → `who gives a flying fuck` | RECOVER | leading apostrophe from the quoted title “'Who Gives a Flying Fuck?'”; outside the flag
- 41 · `dat` → `dat's da suck job` | RECOVER | verified: quote reads “Dat's da suck job!”, the DAAAT's DA SUCK JOB line under row 95; cut at the apostrophe
- 58 · `i like the shapes that aren` → `i like the shapes that aren't circles` | RECOVER | cut at the apostrophe; quote and origin give the full line (an “I like blue” offshoot)
- 97 · `t poo shoes connected to the bellagio? that` → `poo shoes` | RECOVER | fragment of “Isn't Poo Shoes connected to the Bellagio?”; Poo Shoes is a classic DL-ism (row 88's quote) with no row of its own
- 139 · `m teacake` → `i'm teacake` | RECOVER | cut at the apostrophe; quote: “I'm Teacake!” (the Spartacus joke)
- 143 · `means` → `=` | RECOVER | the gloss is the “R1 = Melania” convention; headword is the sign, not “means”. A text scan cannot count it  (unsure)
- 163 · `s the origin of` → `you in danger gurl` | RECOVER | fragment of “What's the origin of "XXX, you in danger gurl!"”; the term is in the quote and has no row
- 173 · `t find the reference to` → `has susan dey commented` | RECOVER | fragment of a question about “Has Susan Dey commented?”, a real DL gag with no row
- 182 · `ve never understood the origin of` → `squirrels. death.` | RECOVER | fragment of “I've never understood the origin of "Squirrels. Death."”; the term is in the quote and has no row

## MERGE

- 18 · `i’m telling you now so i don` → `i'm telling you now so i don't have to tell you then` | MERGE | cut at the apostrophe in don't; one term with rows 55 and 66 (MichFest)
- 55 · `i am telling you now so i don` → `i'm telling you now so i don't have to tell you then` | MERGE | cut at the apostrophe; same MichFest line as rows 18 and 66
- 66 · `m telling you now so i don` → `i'm telling you now so i don't have to tell you then` | MERGE | cut at both apostrophes (I'm, don't); same line as rows 18 and 55
- 122 · `from the movie muriel` → `muriel` | MERGE | fragment of the Muriel's Wedding origin; merged with row 171 into one muriel term, both origins kept, disputed
- 129 · `karens` → `karen` | MERGE | plural of row 20, same gloss; merged into karen
- 171 · `t come from the movie muriel` → `muriel` | MERGE | fragment of “Muriel doesn't come from the movie Muriel's Wedding” (the mascot origin); merged with row 122
- 189 · `who resides` → `whoresides` | MERGE | named in the brief: duplicate of row 190, same source
- 190 · `whoresides` → `whoresides` | MERGE | named in the brief: kept as the merged term

## DROP

- 27 · `see` → `(removed)` | DROP | plain word; the quote shows only a cut-off “The "se…”, no term recoverable
- 29 · `straight` → `(removed)` | DROP | plain English word; quote names no DL coinage
- 34 · `woke` → `(removed)` | DROP | plain/political word quoted from a fight, not a DL coinage
- 35 · `it was popular at the time but it` → `(removed)` | DROP | mid-sentence fragment (leading space); Helenesque story slice
- 37 · `80s` → `(removed)` | DROP | apostrophe-placement argument ('80s), not a term
- 38 · `as in` → `(removed)` | DROP | connective words from the Cheryl legend
- 54 · `homophobia` → `(removed)` | DROP | plain English word; the quote is MichFest boundary-stating, no coinage  (unsure)
- 61 · `in the know` → `(removed)` | DROP | plain phrase; quote is about typos becoming standard responses
- 62 · `it wasn` → `(removed)` | DROP | fragment (“it wasn”) of the People Who Poop in Stores story, which is row 25; outside the flag
- 74 · `never` → `(removed)` | DROP | plain word from a pet-peeve list
- 75 · `no problem` → `(removed)` | DROP | plain phrase from a pet-peeve list
- 76 · `omg` → `(removed)` | DROP | plain abbreviation; the quote is the Dyatlov story
- 77 · `once around the garden, ma` → `(removed)` | DROP | fragment (“…, ma”) duplicating once around the garden (row 3); outside the flag
- 78 · `one visit and that` → `(removed)` | DROP | fragment of the once-around-the-garden recap; that term is row 3
- 80 · `option, which was called` → `(removed)` | DROP | fragment of the once-around-the-garden recap; outside the flag
- 88 · `running gag` → `(removed)` | DROP | the thread's own meta phrase; the quote says it is “too pedantic for DL”, not a DL-ism  (unsure)
- 89 · `s a joke i don` → `(removed)` | DROP | mid-sentence fragment (“'s a joke I don't”)
- 90 · `s lopsided tits and irene cara` → `(removed)` | DROP | named in the brief; quote fragment
- 91 · `s new year` → `(removed)` | DROP | fragment of “Bea Benaderet's New Year's party”
- 92 · `s off buying hellman` → `(removed)` | DROP | named in the brief; quote fragment
- 96 · `t get fucked because they` → `(removed)` | DROP | named in the brief; quote fragment
- 98 · `t think i` → `(removed)` | DROP | mid-sentence fragment
- 109 · `best friend, aka` → `(removed)` | DROP | fragment of the Vera Charles guess
- 112 · `can mean` → `(removed)` | DROP | fragment of the Mary! gloss
- 113 · `celebrity` → `(removed)` | DROP | plain word; quote is about a celebrity-thread starter
- 123 · `get ahold of yourself` → `(removed)` | DROP | part of the Mary! gloss, not a term
- 127 · `including after her divorce from ari o` → `(removed)` | DROP | a one-off correction (“She didn't divorce him. He died.”), cut at Ari O.; no coinage  (unsure)
- 133 · `larger` → `(removed)` | DROP | plain word in a one-off joke
- 136 · `ll hazard a guess that it` → `(removed)` | DROP | named in the brief; quote fragment
- 138 · `m asking what the origin is of the term` → `(removed)` | DROP | fragment of a question about “Dollface thread”, which has its own row
- 144 · `means or why it` → `(removed)` | DROP | named in the brief; quote fragment
- 152 · `re being a drama queen` → `(removed)` | DROP | part of the Mary! gloss
- 153 · `re shortening it from, say, 1980s to simply` → `(removed)` | DROP | fragment of the '80s apostrophe argument
- 156 · `s (aka erna` → `(removed)` | DROP | named in the brief; quote fragment
- 157 · `s a character named yvonne from a` → `(removed)` | DROP | fragment explaining the Golden Girls Yvonne character; the term itself isn't in the quote
- 158 · `s atrocities, including the enslavement of russia` → `(removed)` | DROP | fragment of a Boris fight
- 159 · `s everyone on datalounge standing up and saying` → `(removed)` | DROP | fragment of the same quote as row 139, which carries the term
- 160 · `s from an episode of` → `(removed)` | DROP | fragment explaining hold me, david, which has its own row
- 161 · `s greatest lush` → `(removed)` | DROP | fragment of the Vera Charles guess
- 162 · `s not that i don` → `(removed)` | DROP | named in the brief; quote fragment
- 164 · `s the origin of the` → `(removed)` | DROP | fragment of a question about the '50s-style race joke
- 165 · `s through the 70` → `(removed)` | DROP | named in the brief; quote fragment
- 166 · `s used frequently in` → `(removed)` | DROP | fragment of the Mary origin (Boys in the Band)
- 167 · `s where it` → `(removed)` | DROP | named in the brief; quote fragment
- 168 · `s, music from the 1960` → `(removed)` | DROP | named in the brief; quote fragment
- 169 · `s-50` → `(removed)` | DROP | named in the brief; quote fragment
- 172 · `t even think for a minute you` → `(removed)` | DROP | part of the Mary gloss
- 174 · `t know the north troll jokes` → `(removed)` | DROP | fragment of a question about the north troll jokes; see from north (row 121)
- 175 · `t know where it came from or why it` → `(removed)` | DROP | named in the brief; quote fragment
- 176 · `t the` → `(removed)` | DROP | fragment of a question about I like blue (row 0)
- 177 · `t understand how the joey luft` → `(removed)` | DROP | fragment of a question about I like blue (row 0)
- 178 · `t understand what` → `(removed)` | DROP | fragment of a question about Dollface thread
- 183 · `ve seen it` → `(removed)` | DROP | named in the brief; quote fragment
- 187 · `white` → `(removed)` | DROP | plain word; the white-ethnics question is row 106
- 188 · `who` → `(removed)` | DROP | plain word from a that/who pedantry complaint

## KEEP

- 0 · `i like blue` → `i like blue` | KEEP | named in the brief; the Joey Luft line, origin disputed
- 1 · `i was molested` → `i was molested` | KEEP | Lorna Luft-attributed line asked about by name; a recurring quote
- 5 · `boris & natasha` → `boris & natasha` | KEEP | a named DL obsession (Russian-troll label)
- 6 · `dear lord in heaven` → `dear lord in heaven` | KEEP | a Concerned Team Mom signature line
- 9 · `stinkfish` → `stinkfish` | KEEP | named in the brief; asked about by name
- 10 · `ask me anything` → `ask me anything` | KEEP | the AMA thread convention, explained in the quote
- 20 · `karen` → `karen` | KEEP | flagged as a plain word, but the row carries a DL gloss (entitled white women) and an origin; real usage
- 21 · `mafucken` → `mafucken` | KEEP | Teacake's outburst word; real
- 26 · `said no one ever` → `said no one ever` | KEEP | a signature tagline, explained in the quote
- 32 · `verificata` → `verificata` | KEEP | the typo form of verificatia, discussed as such; origin already disputed
- 39 · `cheryl` → `cheryl` | KEEP | the Cheryl legend; a real DL figure
- 40 · `cockgobbler` → `cockgobbler` | KEEP | Cockgobbler = Aaron Schock; a real coinage
- 44 · `dyatlov right` → `dyatlov right` | KEEP | a real gag; its starter explains it
- 45 · `dyatlov, right` → `dyatlov, right` | KEEP | comma variant of dyatlov right; left separate so both spellings count; Joshua may merge
- 50 · `foreign trolls` → `foreign trolls` | KEEP | a named DL obsession
- 51 · `frau` → `frau` | KEEP | a real DL term with gloss and origin
- 60 · `in the ass` → `in the ass` | KEEP | the “in the ass” thread, remembered as a running gag
- 65 · `literal violence` → `literal violence` | KEEP | a named troll type (“the literal violence trolls”)  (unsure)
- 67 · `man on the land` → `man on the land` | KEEP | a real DL exclamation
- 69 · `maroon` → `maroon` | KEEP | maroon = moron; a real usage
- 81 · `partridge family` → `partridge family` | KEEP | the Susan Dey/Partridge referent; kept like golden girls  (unsure)
- 82 · `pills` → `pills` | KEEP | named in the brief; Judy 'Pills' Garland
- 86 · `question troll` → `question troll` | KEEP | a named troll type
- 94 · `so young` → `so young` | KEEP | the Olivia de Havilland death line; real
- 95 · `special` → `special` | KEEP | named in the brief: the DAAAT's DA SUCK JOB register; note the plain word will overcount
- 99 · `the miracle worker` → `the miracle worker` | KEEP | a film referent in the Helen Lawson/Helenesque story; quote is cut before it  (unsure)
- 101 · `too young` → `too young` | KEEP | named in the brief; the de Havilland sigh
- 111 · `buck` → `buck` | KEEP | flagged as short, but “the whole 'Buck' thing” is asked about as a DL gag
- 119 · `fat whores, rejoice` → `fat whores, rejoice` | KEEP | comma variant of fat whores rejoice; left separate so both spellings count; Joshua may merge
- 124 · `golden girls` → `golden girls` | KEEP | named in the brief
- 130 · `kinder, kirche, und küche` → `kinder, kirche, und küche` | KEEP | the phrase behind frau's origin; legible on its own  (unsure)
- 140 · `mafuckin` → `mafuckin` | KEEP | spelling variant of mafucken; left separate so both spellings count; Joshua may merge
- 146 · `my cousin` → `my cousin` | KEEP | named in the brief
- 147 · `my pussy stinks` → `my pussy stinks` | KEEP | named in the brief (Cheryl)
- 148 · `nobody cares what dlers think` → `nobody cares what dlers think` | KEEP | a recurring retort in the Boris fights
- 150 · `off the leash` → `off the leash` | KEEP | one poster's phrase about 1970s NYC, glossed; one mention  (unsure)
- 155 · `rosemary` → `rosemary` | KEEP | named in the brief
- 185 · `well smell you princess grace` → `well smell you princess grace` | KEEP | a real line with its origin (Selma Diamond)
