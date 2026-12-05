# CC's picks per queue entry, read from cache/shortlists/<slug>.json (shortlist.py) and the threads' openings.
# (thread_id, why, flags). Titles, dates and sizes are attached by build.py from the archive, never typed here.
# Flags: label_review (§9: names a living person in a sensitive claim; rewrite before public) ·
#        content_review (non-consent, self-harm or grief material a human should read first) ·
#        image_thread (the thread is pictures; check the archive kept them) ·
#        override_exclusion (an exclusion term matched, but it is a false positive; the reason is in `why`) ·
#        politics_mixed (not a politics thread, but replies drift there) · adjacent (not the entry's subject; nearest the corpus has)
LR, CR, IMG, OVR, POL, ADJ = "label_review", "content_review", "image_thread", "override_exclusion", "politics_mixed", "adjacent"

PICKS = {
"a-tennis": dict(notes=(
    "All strong tennis material is the one series, \"The Gays and Tennis\" (57 parts captured, parts 11 to 203, 2015 to 2026); "
    "cluster #2's threads resolve to the same series. Picked one part per era and per Slam so the card can rotate with the "
    "calendar. The hook is the nickname registry (data/tennis_nickname_candidates_v2.tsv): Il Syringo, Daddy Fritz, Domicakes, "
    "Il Gingio, Small Catt, Fat Sock, Skunky. Several parts open by saying the previous part was paywalled."), picks=[
    (15710471, "Earliest part captured (Part 11, 2015): the series' voice before the nicknames set in", []),
    (22534091, "Part 32 (2018): the A. Zverev thirst-and-forehand register, shirtless pictures in the OP", []),
    (26910117, "Part 59 (2020): the 'slam with no Big 3' US Open, the room processing a changing tour", []),
    (28660645, "Part 77, Roland Garros 2021: mid-tournament live commentary at full speed", []),
    (29448105, "Part 100 (2021): the milestone part, three finals in one day", []),
    (32325761, "Part 138, Australian Open 2023: opens 'Nadal: closer to Court; farther from heaven'", []),
    (34513117, "Part 170 (2024): Wimbledon finals, 544 replies", []),
    (34764973, "Part 175 (2024): 'Il Syringo triumphs over Daddy Fritz', the nickname registry in one line", []),
    (35835050, "Part 191, US Open 2025: the poster-boy-by-acronym joke the series runs on", []),
]),
"a-thirst": dict(notes=(
    "Thirst splits into text threads (arguments, rankings, rumours) and picture threads. Text-led ones are listed first; "
    "picture threads are flagged image_thread because the cached text has no images and the feed card needs them. "
    "Celebrity size rumours name living men in sexual claims: label_review."), picks=[
    (10538234, "'What is the top:bottom ratio?' (2011): 'It's been proven there's 1 top for every 10 bottoms'", []),
    (23607785, "'Total tops' candidly reveal why they don't bottom (2019): a dating-book taxonomy, roasted for 234 replies", []),
    (7560704, "Dick bulges in old movies (2009): film-buff thirst, Burt Reynolds to David Cassidy", []),
    (11957558, "Who are the hottest commercial guys? (2012, 362): the Chase guy, the Snickers guy (cluster #7 at its best)", []),
    (26908251, "'80s Hunks (2020, 323): William Zabka to Billy Hufsey, plus 'he has aged into a very hot daddy'", []),
    (15603744, "Attitude crowns a 'completely random person' world's hottest man (2015): 'Who the fuck is Simon Dunn?'", []),
    (28186546, "Who has the biggest dick in Hollywood? (2021): 'It's Jon Hamm, DL. Everyone knows this. Thread closed.'", [LR]),
    (21208559, "Pardon Me, Sir, But Your Slip Is Showing! (2018): super-gay-looking photos of famous men, whatever they identify as", [LR, IMG]),
    (15292094, "HOT! HOT! HOT!!! Men In Exercise Wear (2015, 271): the gym-wear picture thread that got a sequel by popular demand", [IMG]),
    (26540941, "Post Pictures of HOT Gay Guys (2020): 'unconventionally handsome, HOT AF'; replies police the no-sass rule", [IMG]),
]),
"a-hollywood": dict(notes=(
    "Spread across the modes the queue names: difficult-on-set, performance critique, career decline, 'movies that fucked you "
    "up', and the closet speculation that is the cluster's biggest (#120). Every closet-speculation pick names living actors "
    "as closeted: label_review on all of them. Golden-age picks are about the dead and need no rewrite."), picks=[
    (9348087, "The \"difficult\" list (2010, 306): who is pompous, erratic or 'just plain evil' to work with", []),
    (13599710, "Actors who hated each other so much it disrupted filming (2014, 340): Laverne & Shirley onward", []),
    (24061880, "Laurence Olivier, 'cunt of legendary proportion' (2019): the dead-legend takedown, title verbatim", []),
    (15925089, "Hammiest performances ever (2015, 260): Patinkin, Shatner, Streep in The Iron Lady", []),
    (26058335, "What very famous actor is hideously overrated? (2020, 368): John Wayne 'literally didn't act'", []),
    (28601267, "Biggest falls from grace in Hollywood (2021, 369): Sean Young to Brendan Fraser; replies also name abusers", [LR]),
    (25239324, "Name a movie that fucked you up so badly you never want to see it again (2019, 244): 'Bambi', 'Mame'", []),
    (31945641, "The biggest whores of old Hollywood (2022, 589): golden-age gossip at full length", []),
    (4909858, "The Closeted Hollywood Celebs (2007, 332): the founding-era version, Rock Hudson at brunch", [LR]),
    (9907066, "Most embarrassingly obvious yet closeted gay celebrity (2010, 598): 'Ah, the Liberace Memorial thread'", [LR]),
    (20926303, "What's the deal with Tom Cruise?? (2018, 262): the Cruise cluster (#113) in one thread", [LR]),
]),
"a-absurdist": dict(notes=(
    "Potluck, office food, wedding-gift etiquette and pronunciation give strong standalone threads. 'Oops, wrong thread' (#124) "
    "and autocorrect (#125) are reply-level habits, not threads: no thread is about them, so none is offered. The Herbert Ross "
    "Troll (13 parts, 2015 to 2016) is the purest DL-native saga in the corpus; one part is offered, and the series is in "
    "output/series_v1_2026-12-03.json."), picks=[
    (3831484, "Sows at the trough (2006, 847 replies): office bagels and the 'heifer clerks', DL venom at its oldest", []),
    (12885269, "Tacky lesbian couple bitches about a wedding gift (2013, 412): the bride who demanded the receipt", [LR]),
    (20135201, "Stingy with food (2017, 271): fried chicken for four, fifteen guests", []),
    (29772372, "Invited to a potluck Thanksgiving run by queens I loathe (2021, 214): 'just ask greg what he'd bring'", []),
    (32033313, "Let's be Fraus in the workplace (2022, 233): the 'Let's be' game; 'I'm the poly-blend dress'", []),
    (18832822, "I invited my ungrateful niece over for lunch (2017): Chicken a la King, refused", []),
    (25874697, "I'm Cool, Calm, and Collective for All Intensive Purposes (2020): 'It's a doggy-dog world!'", []),
    (15603273, "Words that are in no way pronounced the way they're spelled (2015): Cholmondeley, boatswain", []),
    (17056463, "Which Poseidon Adventure character would you sit next to at your next lavish party? (2016, 171)", []),
    (16739921, "It's the THIRTEENTH Herbert Ross Troll Thread! (2016, 601): the troll saga's last captured part", []),
]),
"b-toxic-christmas": dict(notes=(
    "Cluster #52 is a post-level cluster: its sampled posts belong to threads that are mostly not about Christmas, so it "
    "didn't anchor anything at thread level. The set was built from title/keyword plus semantic search. Range: family wars, "
    "gift wars, the grouch, the royal version, and a camp one (Annie Lennox). Dropped under §9: 'My cousin is coming into town "
    "for the holidays' (abuse), 'Christmas is a tragic time of year for me' (abuse), 'My husband and his family voted for Trump, "
    "so I'm cancelling Thanksgiving' (politics). Also skipped: the Tori Spelling Christmas card thread (389 replies), whose "
    "venom is aimed at her children's looks."), picks=[
    (20183174, "Crazy/bad holiday memories of your family (2017, 147): the anchor; a drinking mother, kicked out at 15", []),
    (20217313, "'Please include gift receipts on all gifts! 🎁' (125 replies): a sister's family email and its $50 rule", []),
    (29785377, "I hate my brother's new wife, and now I have to send her a gift and a stocking stuffer (2021): title verbatim", [LR]),
    (35033517, "Annual unwanted gifts (2024): the cousin who sends the same thing every year", []),
    (29559842, "What are the absolute worst holiday foods? (2021): the dish a pesky relative pushes on you", []),
    (29779451, "Dealing with difficult relatives (2021): 'PASS THE POTATOES. Translation: die!!!!'", [OVR]),
    (25212004, "I just popped over to my neighbour to give his children Christmas cookies (2019, 352): a door left ajar", []),
    (32086342, "I'm becoming a Christmas Grouch (2022): 'This, Again? Already?'", []),
    (29730469, "Harry & Meghan rejected the Queen's Christmas 'invitation' (2021, 272): the royal family-Christmas feud (OP mentions Prince Philip's death in passing)", [OVR]),
    (9901121, "Annie Lennox ruined Christmas (2010, 159): her Christmas album 'is dire'", []),
]),
"b-warm-christmas": dict(notes=(
    "Plenty of warm material, almost all 2016 onward, because that's what the capture holds for December. No thread is "
    "explicitly about 'chosen family' Christmas; the nearest are the single-gay-man thread (in the lonely set) and the camp "
    "role-play threads here. Kwanzaa Cake (Sandra Lee) is in the Hanukkah file as the winter-adjacent legend."), picks=[
    (32170601, "Things you miss about Christmases gone by (2022, 123): the 30 Rock tree, Manhattan shopping, mothers", []),
    (29877568, "Christmas Memories (2021): a 'weird fun memory' thread, the gentlest in the set", []),
    (18097742, "Cheesy Christmas décor (2016, 162): grandmother's choir candles from Woolworths", []),
    (19959271, "'Admit it, bitches. Some of you love Christmas music' (2017, 155): the warm one, in DL's voice", []),
    (20095100, "Let's discuss classic Christmas movies (2017, 211): Miracle on 34th Street onward", []),
    (11149568, "Annual DL Holiday We Hate the Film \"Love, Actually\" Thread (2011, 201): a yearly DL tradition", []),
    (20174378, "I am the Christmas Mouse, and I wish you love and happiness! (2017): a returning seasonal poster-persona", []),
    (24996052, "Celebrating the holidays in Bay City, Oakdale and Springfield (2019, 256): soap-opera towns' holidays", [OVR]),
    (29785716, "Let's be a Frau Christmas (2021): 'I'm the pressboard sign that proclaims \"Gather!\"'", []),
    (9967287, "EXCLUSIVE! Peter Billingsley breaks his silence on 'A Christmas Story' (2010, 139)", []),
    (8721462, "Scrooge goes gay in a New Hampshire \"Christmas Carol\" (2010): the frau's letter to the paper", []),
    (32153784, "Vintage pics of ladies posing by their Christmas trees (2022): 'DLers may recognize their moms'", [IMG]),
]),
"b-lonely-holidays": dict(notes=(
    "Handled with care, as asked. Each pick is a thread where the room was mostly kind; two carry content_review because the "
    "replies include a 'just end it all' joke or open grief. Not offered: generic loneliness threads with no holiday in them, "
    "and 'Christmas is a tragic time of year for me' (§9: abuse)."), picks=[
    (29705596, "As a single gay man, do you find it hard to be included in holiday events? (2021, 291)", []),
    (33629156, "Datalounge Thanksgiving Lonely Hearts (2023, 282): 'Thanksgiving for One' plans, a recurring thread", []),
    (29773187, "Home alone, Thanksgiving 2021 (106): 'all of those having Thanksgiving alone gather to talk to each other'", []),
    (35960520, "Are you lonely and alone? This thread is for you (2025): written as the holiday ads begin", []),
    (32214451, "Favorite Melancholy Christmas Songs (2022): 'Merry Christmas Darling' for 'a lonely gay fifteen year old'", []),
    (35109491, "Spending Christmas alone: what should I watch? (2024): pajamas, and a Jerry Orbach marathon", [CR]),
    (27708718, "I miss my mom and can't bear to take down my Christmas tree (2021): the room answers gently", [CR]),
]),
"b-hanukkah": dict(notes=(
    "The captured corpus has no Hanukkah thread. A search for Hanukkah, Chanukah, latkes, menorah, dreidel and 'Jewish "
    "Christmas' finds one mention inside an Azealia Banks thread and nothing else. The Jewish-identity cluster (#23) is about "
    "identity and stereotypes, not the holiday, and is not offered. What the winter has instead is the Kwanzaa Cake legend "
    "(Sandra Lee's 'semi-homemade Kwanzaa cake'), offered below as adjacent. Joshua decides if it belongs in the set at all: "
    "the 2007 thread's replies argue about whether the cake is racist."), picks=[
    (5702379, "Annual Kwanzaa Cak thread (2007): 'Break out the corn nuts!', a yearly DL ritual", [ADJ, CR]),
    (9950485, "The Making of the Infamous Kwanzaa Cake (2010): a mock confession from the recipe's 'author'", [ADJ, LR]),
]),
"b-thanksgiving": dict(notes=(
    "Joshua's 'disastrous Thanksgivings' are the first three picks. The warm counterpart (recipes, the 'Let's be' games, "
    "the Galloping Gourmet) follows. The Galloping Gourmet is a returning DL persona with a 2021 arc: 'I'm back in time for "
    "Turkey Day!!' (29747278, which the filter dropped for one COVID mention) and then 'my meal was a colossal flop'. Excluded: "
    "\"Let's be a terrible Thanksgiving\" (opens with an election joke) and the Trump-family Thanksgiving."), picks=[
    (33689324, "Your worst Thanksgiving ever! (2023, 137): 'Dry bird, no yolk noodles, instant potatoes'", []),
    (34840310, "Thanksgiving Stories (2024): 'fond memories, bad memories, pet peeves, mishaps'", []),
    (16093338, "Would you dare serve pizza at Thanksgiving? (2015, 194): the host who wants an easy year", []),
    (29784864, "The Galloping Gourmet: 'my meal was a colossal flop. Very upset' (2021): burnt pie, gamey foie gras stuffing", []),
    (22542097, "Let's be a Lesbian Thanksgiving (2018, 602): 'I'm the kitschy Mason jars used instead of glasses'", []),
    (32037635, "Let's be a gay Thanksgiving (2022): Fiesta ware versus the partner's vintage china", []),
    (31986661, "Let's be Thanksgiving (2022, 264): 'I'm sitting at the kids table at 38'", []),
    (29745428, "Thanksgiving sides you hate? (2021, 239)", []),
    (29673510, "Care to share a Thanksgiving recipe? (2021, 190): cranberry wine Jell-O salad, for grandmother", []),
]),
"b-new-years": dict(notes=(
    "The 'Predictions for <year>' series (2018 to 2023, 17 parts) is the New Year's anchor the queue names. Its replies swing "
    "between gossip and politics, so only one part is offered, flagged politics_mixed; the 2018 parts sit in excluded clusters "
    "(COVID, Russian politics) and are left out. The camp pick is Bea Benaderet's New Year's party."), picks=[
    (12296941, "Happy New Year from me, Bea Benaderet (2012, 446): Kaye Ballard, Mary Wickes, Schlitz and deviled eggs", []),
    (17056463, "Which Poseidon Adventure character would you sit next to? (2016): the New Year's Eve party that capsizes", []),
    (35116986, "How will DLers be celebrating New Year's Eve? (2024): Bach's B minor Mass, dogs, a sister's lunch", []),
    (35136917, "Let's be awful New Year's resolutions (2025): 'smoke more and care less'", []),
    (35132044, "Dick Clark's New Year's Rockin' Eve! (2024): 'Like, ohmigod! Are you watching?' Live-watch thread", []),
    (19802081, "Andy Cohen replaces Griffin as NYE co-host (2017, 135): 'Mrs. Anderson Cooper, at least for one night'", []),
    (29912481, "Predictions for 2022 (2021, 576): 'A new era is coming'; the yearly soothsaying", [POL]),
]),
"d-patti-lupone": dict(notes=(
    "The Patti/Bernadette thread is found (30067821, 2022). Patti is a DL verb too: 'Tom Cruise goes Patti LuPone on the crew' "
    "(2020). Her 2025 controversy threads name living people in a racism dispute: label_review. Several Theatre Gossip parts "
    "are Patti-led (e.g. #415, 'LuPone's Triumphant Return') if a series card is wanted."), picks=[
    (30067821, "Patti LuPone or Bernadette Peters? (2022, 317): the known one; 'Patti is more bitchy'", []),
    (15554140, "Patti LuPone snatches a texting audience member's phone (2015): 'I wonder if it was Bernadette's phone'", []),
    (31836456, "Patti LuPone Has Had Sufficient !!! (2022, 503): she gives up her Equity card; 'no longer part of the circus'", []),
    (27577878, "Tom Cruise goes Patti LuPone on the crew of Mission Impossible 7 (2020, 254): Patti as a verb", [LR]),
    (36427084, "Let's be Broadway Legend Patti LuPone (2026): 'I'm the Andrew Lloyd Webber Memorial Swimming Pool'", []),
    (24859253, "Patti LuPone on getting bullied by Broadway (2019): the peppermint-latte parody in the replies", []),
    (34771279, "Patti LuPone says Madonna and Kim K can't act (2024)", []),
    (30468238, "Bill Smitrovich calls Patti LuPone 'insidiously cunning' (2022, 433): the Life Goes On feud", [LR]),
    (35582892, "Patti LuPone drags EVERYTHING, Part 2 (2025, 306): the open-letter fight", [LR]),
]),
"d-cruise-ship": dict(notes=(
    "Joshua named 'the cruise-ship thread' but not which one, so these are the candidates, most likely first. (1) The man who "
    "has been on 11, then 12, then 14 gay cruises without sex: three threads, 2024 to 2026, a recurring DL saga. (2) 'Patti "
    "LuPone reports: Gay cruise denied access to Turkish ports' (2026). (3) The 'Cruises: Classier or Trashier' series "
    "(2021 to 2025, four parts). (4) Two older persona threads, a THANKSGIVING CRUISE UPDATE in caps and a Christmas cruise "
    "rant; both are comic but turn on non-consensual sex, so content_review. Not offered: the Atlantis 'Omicron of the Seas' "
    "thread (600 replies, COVID, §9) and the cruise news (a Norway evacuation, deaths, a missing teen)."), picks=[
    (34586571, "I've been on 11 gay cruises since 2009 (2024): 'I haven't gotten laid on ANY of them'", []),
    (36035493, "I'm going on another gay cruise! (2025, 179): 'break my streak of NO SEX on all 12'", []),
    (36600435, "My 14th gay cruise, and so far no sex (2026): live updates from Greece", []),
    (36590612, "Patti LuPone reports: gay cruise denied access to Turkish ports (2026, 166)", [LR]),
    (29214203, "Cruises: class, or trash? (2021, 413): the series' first part; 'balcony murders, crew labor abuses'", [OVR]),
    (30636091, "Cruises: Classier or Trashier (2022, 601): the series at full length", []),
    (15720231, "I'm going on a cruise right into Hurricane Danny next week! (2015): five years of collecting aluminum cans", []),
    (20059783, "THANKSGIVING CRUISE UPDATE (2017): an all-caps persona post", [CR]),
    (18117298, "My Christmas Cruise rant (2016): a Disney Christmas cruise, a bartender, a colostomy bag of vodka", [CR]),
]),
}
