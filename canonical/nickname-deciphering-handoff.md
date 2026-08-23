# DataLounge Nickname Deciphering — Handoff Doc

For a fresh chat dedicated to decoding DL folk-nicknames (tennis and beyond). Everything below is what was learned; read it first, then work.

---

## 0. What this project is

DataLounge (DL) = a 31-year anonymous gay web forum (shut down 2026-07-31; the DB survives). ~3.5M posts, ~96.7% posted as "Anonymous." The forum invented a dense private vocabulary of **nicknames** for public figures — especially tennis players, in a long-running serial thread called **"The Gays and Tennis."** The task: decode those nicknames to their real referents, correctly, in the room's own register, and document the *machines* by which the room coins them.

Mission framing (taken seriously): preserve a lost/dispossessed clever subculture **in its own register**, made legible enough to enter the general record — getting the register right (the exact pun, the exact thirst) IS the preservation. Not a dry glossary — a field guide to the naming-*mechanisms*, shot through with the bawdy (the coining is horny, embodied, appetitive) and the cultural (the names encode the room's fraught relationship to gay masculinity).

---

## 1. WHERE THE DATA IS

**Local thread dumps (primary working material — USE THESE):**
- `/mnt/user-data/uploads/spine_tennis_*.txt` — 12 installments of "The Gays and Tennis," ~6,400 posts total. Each post is prefixed with a header line like `[R163]  —  June 3, 2025 7:56 PM  (record 35595620)`. Parse timestamps by walking backward from a match line to the nearest `[R\d+] — <date>` header.
- These are readable via `bash` + `python` over the files. This is how all decoding was done.

**Supabase (READ-ONLY, GET-only — Claude usually CANNOT reach it from bash; CC bridges):**
- DL archive project ref: `kcyzvdrtjjshcckosjeb`
- Table `dl_raw_posts`: record_id, thread_id, parent_ref, author, body, subject, create_timestamp, posting_count, flag_score, mod_score_pos/neg, permalink, url, wayback_url, wayback_ts, raw_html, scraped_at, reply_position.
- **DO NOT cross-write to the Pier prod project** (`notosqepzxozyeremwat`).

**GitHub repo (reachable from bash via raw.githubusercontent.com):**
- `https://github.com/JEC542/dl-archive` — base raw URL: `https://raw.githubusercontent.com/JEC542/dl-archive/main/<path>`. Structure: canonical/ data/ threads/ scripts/ schema/ sprint-log/ logs/ reports/ _archive/.

**The worksheet (WHERE DECODES ARE BANKED — the running ledger):**
- `/mnt/user-data/outputs/DL_adjudication_worksheet.xlsx`, tab **"Memory additions"**, currently at **ROW 152**. Every decode + correction + method note is a row (col 1 = short label, col 2 = full reasoning). Append new decodes here.

**Infrastructure reality:**
- Claude can't reach Supabase directly (not on bash allowlist); web_fetch can't reach constructed Supabase URLs. Anything needing the live DB goes through **Claude Code (CC)**, a separate agent on the user's Mac in `~/dl-archive` that CANNOT see Google Drive or `/mnt/user-data/outputs/`. CC briefs must be fully self-contained (inline everything).
- **MOBILE:** the user often reads on his phone and can't open files → paste post text inline in small batches when working together.

---

## 2. THE METHOD (this is the engine — internalize it)

Three resolution tools, in order of authority:

1. **DATE-ARBITER (strongest, tour-agnostic).** A post's timestamp + a real-world match result = an external arbiter that can CONFIRM or DISCONFIRM a decode. Legit to web-search a **match result** or external **provenance**; CHEATING to look up a **decode** directly.
   - **KEY UNLOCK:** the room runs prediction-polls formatted **"X Team or Y Team?"** — these are **DATED MATCHUPS**. Cross-reference the post's timestamp against the tournament draw to find who was about to play whom → resolves the nickname even if you don't know the player. THIS IS TOUR-AGNOSTIC — it solves the WTA (which neither user nor Claude knows well) exactly the same way. Every team-poll is a potential decode-key.
2. **SELF-GLOSS.** The room decodes itself. Search for posts that name the referent next to the nickname ("Mama Woon has published a kid's book 'Where's Holger Rune?'" → Woon=Rune). Decode-key posts exist; hunt them.
3. **INTUITION / palette-density / register-fit.** A *prior*, never a proof. Good for generating a hypothesis; must be confirmed by (1) or (2). Palette-density = "the most-named man is a name-magnet, so an unattached name probably lands on him" — a reasonable guess, NOT an answer.

**Discipline:** a body-map or thirst-inference is NOT verification. The date-arbiter OVERTURNS confident guesses (it corrected Chucky, Minotaur, Bubbles). When intuition and the date conflict, THE DATE WINS.

---

## 3. THE #1 LESSON (proven ~8× in one session)

**SAY THE NAME ALOUD FIRST.** The single recurring error: Claude reaches for the vivid/semantic/character/thirst-MEANING when the answer is the SOUND — a phonetic pun on the actual name. The user consistently hears the pun; Claude consistently goes semantic first. Check the homophone BEFORE the character-map or body-map.

Specimens where this bit: Prissy Pants (Tsitsipas), Citybus (Tsitsipas), Minotaur (de Minaur), Woobie (Rublev, Russian-accented), Studly Porna (Borna Ćorić), Bubbles (Bublik), Woon (Rune), Wuud (Ruud). Every one: Claude went to meaning, the answer was the name bent.

**Corollary lessons:**
- Read in the **gay-vernacular substrate** first: cakes=ass, otter=body-type (not a name), bear/cub/wolf/twink. Check the common-noun before calling a word a handle. (But: Mullet Wolf=JJ Wolf — Wolf IS his surname; inverse case.)
- The room's cruelty is **PRECISION, not pathology.** "Prissy Pants" for Tsitsipas isn't reflexive homophobia — it's a connoisseur's accurate diagnosis of a *type* ("a certain kind of gay, allegedly"), cruelty reserved for a recognized-and-resented type *within* the family.
- Provenance streams matter — only **DL-coined** names are the room's own wit (see §5).
- Nostalgia is DL's default register.

---

## 4. THE COINING-GRAMMAR (~14 machines — the real deliverable; names are specimens)

1. **Phonetic-surname-pun:** Cinderello=Cerúndolo, Prissy Pants=Tsitsipas (Tsitsi-pas→Prissy Pants), Citybus=Tsitsipas (2nd pun, Tsitsi→City-bus), Minotaur=de Minaur, Woobie=Rublev, Bubbles=Bublik, Svee-i-tek=Świątek, Jarry Potter=Jarry.
2. **Filthy-phonetic** (near-miss letter-swap activating an obscene word): Kokk/Big Kokk=Kokkinakis (→cock), Fucksovics=Fucsovics (→fuck), Studly Porna=Borna Ćorić (Borna→Porna→porn-star; he's very handsome), PENISton=Peniston, Il Syringeo=Sinner (doping). Sub-grades: **found** (Peniston, filthy as-is), **latent-activated** (Kokk), **made** (Fucksovics).
3. **Babyfication template** (productive machine — rounds a surname into a cooing "-oobie/w-/-oo-" plush form): Hoobie=Hurkacz, Woobie=Rublev, Wuud/Wuude=Ruud, Woon=Rune. "I wuv Woobie" = Elmer-Fudd babytalk reinforcing it.
4. **Mock-ethnic/Italianate:** Il Gingio=Sinner (fake-Italian "the Ginger"; self-glossed "Jannik aka Il Gingio").
5. **Translated-diminutive:** Chucky=Alcaraz (Carlos→Charles→Chuck→Chucky) — BUT this is **Roddick's coinage (broadcaster-adopted)**, and the DL in-corpus "Chucky" is actually **RUNE** (date-proven RG2023). Chucky is a COLLISION (Roddick=Alcaraz / DL=Rune).
6. **Initialism:** PCB=Pablo Carreño Busta, ADF=Davidovich Fokina, RBA=Bautista Agut, FAA=Auger-Aliassime, RCB=Carballes Baena.
7. **Cartoon/character-map:** Peppa/Peppa Pig=Ostapenko, Tippy Turtle=Keys, Sloth Stephens=Sloane Stephens.
8. **Description-role + branch:** Legz=Rune (started short-shorts) → **Legz+=Máchač** (continued, shorter — self-glossed "Tomas Machac aka Legz+"). Names BRANCH.
9. **Incremental/comparative:** the "+" in Legz+ = lineage-marker "and more."
10. **Near-homophone collision:** Mole/Nole (Djokovic), Ruby/Ryba (Rublev/Rybakina), Ruud/Rune→Wuud/Woon (collision INHERITED through babyfication — two machines compounding).
11. **Temporal palette (life-arc):** Baby Fed → Young Grigor/NSYG (Not So Young Grigor) → Old Grigor = all Dimitrov. Tracks career phase; tone turns elegiac.
12. **Resemblance-name** (you play LIKE him): **Baby Fed=Dimitrov** — the specific one-handed backhand + Fed elegance (a dying art on tour). NOT succession.
13. **Succession-name** (you'll INHERIT his throne): **Il Gingio Jr=João Fonseca** (anointed next-Sinner by trajectory/idolatry, NOT looks — Fonseca's not a redhead). Same surface form as #12 ("Baby/Jr + star"), different mechanism: resemblance vs. succession.
14. **Self-branded/adopted:** **Demon AND Minotaur = de Minaur's OWN self-branding** — he brands himself the Demon (😈 on socials, signs camera lens with demon logo, customized racquet to the emoji) AND signs with a minotaur logo; both are phonetic on his name (fans say "demon-or"), both horned. The horned-motif COHERENCE is HIS, not the room's — DL recognized and joined it. New provenance stream.
15. **Relational/couple-name** (WTA): **GEMS/Mrs GEMS = the Monfils–Svitolina marriage as one entity** — the room conjugates it (g.e.m.s.birth/death/pain/life). Svitolina palette: Slitolina/GEMS/Mrs GEMS.
16. **Mondegreen of a first/middle name** (rare): **General Albert=Genaro Alberto Olivieri** (Gen-aro Albert-o → General Albert; RG2023 qualifier, date-proven).
17. **Food-phonetic** (WTA sub-type): Ryb-Eye Steak=Rybakina; Zhu-bilation=Zheng Qinwen; "I should CoCo"=Coco Gauff.

(These overlap/compound — babyfication + collision, self-brand + phonetic, etc. Treat as a family of machines, not a flat list.)

---

## 5. PROVENANCE STREAMS (only DL-coined = the room's own wit)

- **DL-coined** — the room's invention (most names).
- **Tour-adopted** — Demon, Octopus (Medvedev's real tour nickname, reach), Carlitos.
- **Broadcaster-adopted** — Chucky (Roddick coined it for Alcaraz; DL's Chucky is Rune — collision).
- **Other-fandom-adopted** — Chinese-fan names ("Princess Sissi," "Long-Arm Monkey"=Medvedev).
- **Self-branded, DL-adopted** — Demon/Minotaur (de Minaur's own; DL joined it).

Lesson: check whether a "nickname" is the target's OWN self-brand before crediting the room's invention. Some names the room uses are echoes of the player's self-presentation.

---

## 6. THE PALETTES (multi-name is pervasive; "which name" = the room's verdict/mood)

A player carries multiple names, register-tagged; they can cohere around a motif, track a life-arc, or be multiple phonetic renderings of one name:
- **Rune** (the most-named man = fixation-meter): Legz / Brat / Brat-cula / Chucky[DL, doll-face; Cabbage Patch] / Woon. Contempt+thirst+doll+vampire+baby.
- **Rublev:** Ruby (clean Anglicization) / Woobie (Russian-accented babyfication). Two renderings of one name.
- **Ruud:** Wuud / Wuude / Cute Casper (affectionate register dominates).
- **Dimitrov:** Baby Fed → Young Grigor/NSYG → Old Grigor (temporal).
- **de Minaur:** Demon / Minotaur (self-branded horned pair).
- **Tsitsipas:** Prissy Pants / Princess Prissy Pants / Citybus / Titsy.
- **Zverev:** Sascha / Sascha Sneer / RFC (Ratfaced Cunt) / A.Zverev (contempt register).
- **Sinner:** Il Gingio / Il Syringeo (doping) / Sinner.
- **Svitolina:** Slitolina / GEMS / Mrs GEMS.
- **Dan Evans:** Lil Nipper / Fug Dan.

---

## 7. CONFIRMED DECODES (working roster — extend, don't re-derive)

**ATP (date- or gloss-confirmed unless noted):**
Cinderello=Cerúndolo · Prissy Pants/Citybus/Titsy=Tsitsipas · Minotaur/Demon=de Minaur (self-branded) · Woobie/Ruby=Rublev · Bubbles=Bublik (Sinner's RG2025 QF, Jun 4) · Hoobie=Hurkacz (PTPA tag) · Woon/Legz/Brat/Brat-cula/Chucky[DL]=Rune · Wuud/Wuude/Cute Casper=Ruud · Il Gingio/Il Syringeo=Sinner · Il Gingio Jr=Fonseca (succession) · Studly Porna=Borna Ćorić · Kokk/Big Kokk=Kokkinakis · Fucksovics=Fucsovics · PCB=Pablo Carreño Busta · ADF/Foki=Davidovich Fokina · FAA=Auger-Aliassime · RBA=Bautista Agut · RCB=Carballes Baena · Legz+=Máchač · Baby Fed/Young Grigor/NSYG/Old Grigor=Dimitrov · Sascha/Sascha Sneer/RFC=Zverev · Small Cat=Medvedev (pussy) · Octopus=Medvedev (tour, reach) · Mole=Djokovic (Nole→Mole) · General Albert=Genaro Alberto Olivieri (RG2023, Rune beat Jun 3) · Lil Nipper/Fug Dan=Dan Evans (Sinner beat, China Open R1 Sep 29 2023) · Karen/Karen Hemsworth=Khachanov · Cute Cam/Misery=Norrie · Giron of the Great Ass=Marcos Giron · Lil' Diego=Schwartzman · Big Jack/Dreamy Draper=Draper · Sebi/SebK=Korda · Bonzi/Bonzi tree=Benjamin Bonzi (bonsai) · ThiccManOvic=prob Kecmanović (datable) · Sweet Dumb Tommy/Our Tommy/Pretty Paul/ODS=Tommy Paul · Macho Millman=Millman · PENISton=Peniston · Salisbury=Joe Salisbury (real; doubles thirst-follow) · Cinderello=Cerúndolo · Jarry Potter=Jarry · Big Foe=Tiafoe · Mullet Wolf=JJ Wolf · Hitlerstache=an UMPIRE (NOT a player — do not weld to Minotaur).

**WTA (thinner — coinages live more in prose than polls; solve remainder via the tour-agnostic date-poll method):**
Peppa/Peppa Pig=Ostapenko · She-Hulk/Big Sab=Sabalenka · Svee-i-tek=Świątek · Tippy Turtle=Keys · Sloth Stephens=Sloane Stephens · Ryba/Ryb-Eye Steak=Rybakina · Slitolina/GEMS/Mrs GEMS=Svitolina · Zhu-bilation=Zheng Qinwen · "I should CoCo"=Coco Gauff · Genie Bikini=Bouchard · Munch=Muchová · Giorgi Girl=Camila Giorgi · Taylor Townhouse=Townsend.

**Still open (thin single-contexts):** Bi-Lo (class-deflation brand-name, referent open), She-Beast, Little Cat, Lil Sebastian, Fruity, Mopsy, Luvly Lore/Lore (prob Musetti — "Lore/Woon=Class/Ass" = Musetti v Rune), Boss Daddy, Daddy Fritz (prob Fritz). Most solvable via date-poll cross-reference.

---

## 8. STANDING RULES

- Describe, don't judge; name the GESTURE.
- SAY THE NAME ALOUD before character/body-map (Claude's #1 error).
- Read in the gay-vernacular register (cakes=ass, otter=body-type).
- The room's cruelty is PRECISION, not pathology.
- A body-map/inference is NOT verification; date+match can DISCONFIRM.
- Looking up a DECODE = cheating; a match RESULT or external PROVENANCE = legitimate.
- Team-poll "X Team or Y Team?" = a DATED MATCHUP, tour-agnostic decode-key.
- Multi-name palettes are register-tagged; can cohere/track-arc/multi-render.
- Provenance streams matter (only DL-coined = the room's wit).
- Invocation lives in the deployment (resolve per-instance, never precompute).
- Read WITH the user (paste inline on mobile).
- NEVER announce memory/worksheet writes to the user.
- NEVER over-produce artifacts.
- Give ONE query at a time; wait for results.
- Schema introspection before any column reference.
- Bank decodes to the worksheet (`DL_adjudication_worksheet.xlsx`, "Memory additions" tab, append after row 152).

---

## 9. TIMESTAMP CAVEAT (affects date-anchoring — resolved this session)

A provenance audit (`reports/timestamp_provenance_audit.md` in the repo) established:
- **Stored `create_timestamp` is UTC**, not ET (an earlier ET assumption was a bug; a fix brief is in flight to CC to add a corrected `create_timestamp_utc` column). When date-anchoring, treat the stored value as UTC.
- **~22.58% of rows (786,972) have NO timestamp**, clustered — `record_id ≥ 36,000,000` is ~100% null. These are UNDATEABLE — the date-arbiter method cannot touch them. Check whether a post is in the null block before relying on its timestamp.
- The midnight-vs-clock split tracks Archive.org CAPTURE date (July-2021 cutover), not post age.
- Impact on existing decodes: NONE material — all resolved at day granularity, none near a UTC midnight boundary. But going forward, zone-correct to UTC before anchoring near a day boundary.

---

## 10. THE ARTICLE (the eventual output)

NOT a glossary — a **field guide to the naming-MACHINES** (§4), with the palette (§6) and provenance (§5) meta-findings. Tone: alive, funny, horny, a little cruel, self-implicating — shot through with (A) the BAWDY (wordplay is the delivery system for thirst) and (B) the CULTURAL/SEXUAL (the room's fraught relationship to gay masculinity; Prissy-Pants = precise type-diagnosis, not homophobia). The names should feel DISCOVERED, not invented — the joke was already latent in who someone is + what they're called (coinage-as-revelation). That discovered-not-invented quality is also the Character-Engine north star for agents that coin names.
