# CC's picks per queue entry, read from cache/shortlists/<slug>.json (shortlist.py) and the threads' openings.
# (thread_id, why, flags). Titles, dates and sizes are attached by build.py from the archive, never typed here.
# Flags: label_review (§9: names a living person in a sensitive claim; rewrite before public) ·
#        content_review (non-consent, self-harm or grief material a human should read first) ·
#        image_thread (the thread is pictures; check the archive kept them) ·
#        override_exclusion (an exclusion term matched, but it is a false positive; the reason is in `why`) ·
#        politics_mixed (not a politics thread, but replies drift there) · adjacent (not the entry's subject; nearest the corpus has)
#        has_toxic_family_posts (cluster #52 posts sit in this broader Christmas thread; Joshua, 5 Dec: "mark those as
#        christmas threads we may circulate later")
LR, CR, IMG, OVR, POL, ADJ = "label_review", "content_review", "image_thread", "override_exclusion", "politics_mixed", "adjacent"
T52 = "has_toxic_family_posts"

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
    "Joshua, 5 Dec: keep this keyword + semantic set; where #52 posts sit inside broader Christmas threads, those threads go to "
    "editor-candidates-b-christmas-for-later.json (flag has_toxic_family_posts), not here. Five more toxic threads were added "
    "under 'all the Christmas material'. Cluster #52 is a post-level cluster: its sampled posts belong to threads that are "
    "mostly not about Christmas, so it didn't anchor anything at thread level. The set was built from title/keyword plus semantic search. Range: family wars, "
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
    (33674661, "Let's be a WASP family welcoming their gay son's ethnic lover for the holidays (2023, 106): 'adding a bay leaf to the soup'", []),
    (35125915, "King Charles slammed for his Christmas snub of Prince Harry (2024, 183): the royal family Christmas, year two", [LR]),
    (18111248, "I'm pissed off (2016): 50 good Christmas cards mailed to family, about 10 back", []),
    (35963125, "How to politely decline a gift card (2025): the ex-colleague's $50 Barnes & Noble card, ten years running", []),
    (33679391, "Has the Christmas shit always started this early? (2023): decorations up November 1st", []),
]),
"b-warm-christmas": dict(notes=(
    "Joshua, 5 Dec: pull all the Christmas material there is, every year, no quotas. The first twelve are the original picks; "
    "the rest are every other warm Christmas thread with 15+ posts that passes §9 (title-led search for Christmas, Xmas, Santa, "
    "trees, carols, holiday movies, plus OP-led ones read by hand). Most December material is 2016 onward because that's what "
    "the capture holds. Kwanzaa now has its own file (editor-candidates-b-kwanzaa.json)."), picks=[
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
    (29790977, "What is your favorite Christmas song? (2021, 257): starts with Bing and Bowie's 'Little Drummer Boy'", []),
    (29763625, "\"Annie\" LIVE! on NBC (2021, 195): live-watch thread, 'the musical event of the holiday season'", []),
    (20213195, "\"A Christmas Story\" LIVE (2017, 166): live-watch 'from snowy Burbank'", []),
    (29929440, "My caroling experience (2021, 148): one man goes caroling alone in a small Midwest town, on a whim", []),
    (32152583, "\"Smiley,\" Netflix's Christmas gay rom-com (2022, 150)", []),
    (36072480, "Favorite Christmas Movie (2025, 138): 'Ho! Ho! Hoes'; hibernate, carb load, booze up", []),
    (35018516, "The 80th anniversary of Meet Me in St. Louis (2024, 130)", []),
    (29501420, "Is 'Same Old Lang Syne' really a Christmas song? (2021, 134): his mother always changed the station", []),
    (36087717, "Datalounge Office Christmas Party 2025 (121): the yearly role-play, '100 Year Anniversary'", []),
    (36087497, "The 30th Annual Datalounge Christmas Party (2025): a mock invitation to the Monster Bar", []),
    (33729198, "Western Electric Christmas party of 1925, 2023 edition (86): a DL tradition thread over one old photo", [IMG]),
    (36672181, "1925 Western Electric Office Christmas Party, one last time (2026)", [IMG]),
    (36069978, "Folgers' Peter Is Grinding His Beans Again (2025, 86): the perennial coming-home coffee ad", []),
    (29721328, "Peter Comes Home For Christmas (2021): 'A DL holiday tradition!'", []),
    (33709088, "Do you enjoy watching Hallmark Christmas movies? (2023, 97)", []),
    (32049854, "When do you put up your Christmas tree? (2022, 89): 'this poll isn't going to answer itself' (a reader poll)", [OVR]),
    (27418731, "When are you putting up your Christmas tree? (2020)", []),
    (35019978, "Are you having a Christmas tree this year? (2024): live or fake", []),
    (35030521, "When are you putting up your Xmas tree? (2024): 'I need a bit of early Xmas cheer this year'", []),
    (32054567, "How to keep six-month-old kittens away from the Christmas tree? (2022): two rescued ferals vs the ornaments", [OVR]),
    (32330651, "Are all your Christmas decorations down? (2023): Epiphany, and dried-fruit ornaments", []),
    (20195637, "Christmas past (2017): post your favorite retro Christmas decorations", [IMG]),
    (35058661, "Christmas shopping in 1987 (2024): when malls were the center of everything", []),
    (35896211, "Gay and bear-ish Christmas ornaments: would you purchase? (2025): a Santa-merman ornament", []),
    (33724507, "Santa is OUT! (2023): 'gay as a 3-dollar bill, kids, and of course he's a bear'", []),
    (35026685, "Let's post the perfect holiday gift for our beloved Dataloungers (2024): a twinkly pinky ring", []),
    (27297453, "Let's be a lesbian gift-giving guide (2020): the 'Let's be' game, holiday edition", []),
    (29557836, "Please share 2021 Christmas ideas: what do you want, what are you giving? (2021)", []),
    (20214646, "Holiday Treats (2017): Chex mix, fudge, a bowl of nuts and a nutcracker", []),
    (29758671, "What's for Christmas dinner? (2021): prime rib with 'creamed horsie sauce'", []),
    (33687502, "Holiday menu ideas (2023): the perfect balanced Christmas menu", []),
    (35029241, "A roasted goose (2024): who cooks it, and is it better than turkey?", []),
    (32034782, "Who cares about Marks & Spencer Christmas junk food? (2022)", []),
    (32006230, "Have you ever been to a Christmas market? (2022): mulled wine among the craft stalls", []),
    (34750601, "Cambria Christmas Market (2024): missing Chicago's Christkindlmarkt", []),
    (29804291, "Your favorite version of \"A Christmas Carol\" (2021, 115): the Dickens novella counts", [T52]),
    (35059992, "Favorite Christmas Carol version (2024): the Muppets one 'is not very good'", []),
    (33636053, "Rankin/Bass stop-motion Christmas specials updated for today (2023): parody titles", []),
    (33728166, "Campy Christmas movies (2023): 'festive but funny'", []),
    (29779278, "New favorite holiday movie? (2021)", []),
    (35017750, "Holiday 'feel good' films (2024)", []),
    (29784517, "A Castle for Christmas (2021): Cary Elwes, and everyone's must-see holiday movies", []),
    (33677613, "Who's watching 'A Very Brady Christmas' again this year? (2023): 'this cozy piece of crap'", []),
    (33727164, "Home Alone (1990) (2023)", []),
    (27634698, "I'm watching Meet Me in St Louis for Christmas Eve (2020): his first time", []),
    (29760914, "'When Harry Met Santa', the Norwegian postal service ad (2021): 'I have been sobbing for a half hour'", []),
    (26962610, "Lifetime casts a real-life married gay couple in its first LGBTQ holiday movie (2020)", []),
    (29514323, "'A Very Darren Crissmas' (2021): shouldn't he have waited until November?", []),
    (29507632, "Modern Christmas songs you'd like to become classics (2021): beyond Mariah", []),
    (33653474, "Last Christmas (2023): the consensus on the Wham! song", []),
    (33687063, "When do you start to listen to Xmas music? (2023): 'I listen year round'", []),
    (35111786, "Recommend your favorite Christmas songs, covers, renditions (2024)", []),
    (20212109, "Any of you fuck ups know a good Christmas album? (2017): a diva persona whose dog 'chewed up my holiday beats'", []),
    (20181114, "Merry Christmas. (2017): 'From Miss Lana Turner', a persona greeting", []),
    (33694323, "Christmas wish list (2023): 'Sizemeat please'", []),
]),
"b-lonely-holidays": dict(notes=(
    "Joshua, 5 Dec: all the Christmas material; two more lonely threads were added (33806986, 34924428). "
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
    (34924428, "Movies to get through the holiday season (2024): 'not Hallmark... I may be spending it alone'", []),
    (33806986, "I'm bored and pathetic on this Xmas evening, so here are some old love songs (2023)", []),
]),
"b-hanukkah": dict(notes=(
    "No Hanukkah thread in the captured corpus (Joshua, 5 Dec: 'if there's no Hanukkah, there's no Hanukkah'). Checked two ways. "
    "(1) Every spelling and marker across titles, OPs and earliest replies: Hanukkah, Hanukah, Hannukah, Hanuka, Chanukah, "
    "Chanukkah, Channukah, Chrismukkah, Thanksgivukkah, menorah, dreidel, latke, sufganiyot, gelt, Maccabee, Kislev, Festival "
    "of Lights: about 30 hits, all passing jokes inside threads about something else ('gayer than a glitter dreidel'). "
    "(2) Every thread STARTED inside each year's Hanukkah, 1998 to 2026, dates computed from the Hebrew calendar "
    "(scripts/editor/hanukkah_dates.py; checked against 2013's Thanksgivukkah, 2016 and 2024's 25 Dec, 2026's 4 Dec): none "
    "is about Hanukkah. The one thread with Hanukkah in its subject is listed as adjacent: the 'Kwanzaa Cake' confession, "
    "whose OP also owns up to Sandra Lee's Chanukah cake. The Kwanzaa Cak thread moved to the Kwanzaa entry."), picks=[
    (9950485, "The Making of the Infamous Kwanzaa Cake (2010): the OP confesses to 'the Chanukah cake, too'; its replies post it", [ADJ, LR]),
]),
"b-kwanzaa": dict(notes=(
    "Its own entry (Joshua, 5 Dec: 'Kwanzaa is its own thing but we should include it'). The corpus's Kwanzaa is Sandra Lee's "
    "Kwanzaa Cake legend and the yearly threads it spawned; no thread is about celebrating Kwanzaa itself. The 2007 thread's "
    "replies argue about whether the cake is racist (content_review). Not offered: 'Sandra Lee NUDE!' (6 posts)."), picks=[
    (5702379, "Annual Kwanzaa Cak thread (2007): 'Break out the corn nuts!', a yearly DL ritual", [CR]),
    (9950485, "The Making of the Infamous Kwanzaa Cake (2010): a mock confession from the recipe's 'author'", [LR]),
    (32222751, "Sandra Lee's NOEL CAKE (2022, 143): spice cake and chocolate cake 'TOGETHER WITH ALL THAT STORE BOUGHT ICING'", []),
    (33681055, "Kwanzaa is only a month away! (2023, 12 posts, under the usual 15): 'I think I'll try to make Sandra Lee's Kwanzaa cake'", []),
]),
"b-christmas-for-later": dict(notes=(
    "Joshua, 5 Dec: Christmas threads to circulate later. Two kinds: (1) broader Christmas threads that hold toxic-family "
    "(#52) posts, flagged has_toxic_family_posts; (2) every other Christmas thread with 15+ posts that passes §9 but is not "
    "clearly warm, toxic or lonely (gossip, soaps, TV specials, royals, ads). The #52-bearing Christmas threads are few: "
    "'Crazy/bad holiday memories of your family' (already the toxic anchor), 'Your favorite version of A Christmas Carol' "
    "(kept in warm, flagged), and one excluded under §9 (George Michael's sister's death). Left out under §9 or as politics: "
    "Karen Pence's Christmas craft, Ben Shapiro on holiday movies, Lauren Boebert's Christmas card, the Charlie Kirk "
    "Christmas falling-out, the SNL White House Xmas sketch, celebrity deaths at Christmas, the Berlin market attack, and the "
    "Tori Spelling card thread (its venom is aimed at her children)."), picks=[
    (20183174, "Crazy/bad holiday memories of your family (2017, 147): also the toxic set's anchor; the most #52 posts of any thread", [T52]),
    (29804291, "Your favorite version of \"A Christmas Carol\" (2021, 115): also in warm", [T52]),
    (32178814, "Dateline Port Charles: O Charmin-baum (2022, 286): Esme's toilet-paper Christmas tree gets its own thread", []),
    (36112995, "Dateline Port Charles: Dear Santa, Bring Me A Man This Christmas (2025, 278)", []),
    (24996052, "Celebrating the holidays in Bay City, Oakdale and Springfield (2019, 256): also in warm", [OVR]),
    (35014614, "I Want to Be Underwhelmed: Holiday Season 2024 (198): the long-running underwhelm thread, holiday edition", []),
    (29899766, "I want to be underwhelmed, holiday edition, Part 2 (2021)", []),
    (19963935, "Hickory Farms Insider (2017, 186): an underemployed eldergay works the holiday kiosk", []),
    (27571520, "Tammy & the cake (2020, 150): the white chocolate coconut bundt cake Tom Cruise sends at the holidays", [LR]),
    (29948495, "Tom Daley to deliver the alternative Queen's Christmas message (2021, 134)", []),
    (29964562, "Christmas kisses from the Beckhams! (2021, 340): 'David is standing on tiptoes'", [LR]),
    (25175613, "Brad attends Jen's X-Mas party; last to leave (2019, 123)", [LR]),
    (35115244, "'My Christmas Gift to You: Prince Charming in the flesh!' (2024, 144): the dating-show star in NYC", [LR]),
    (35096693, "It's sad when families grow apart and Christmas traditions fall by the wayside (2024): the royals' pre-Christmas lunch", [LR]),
    (36049924, "Y'all ready for Meghan's holiday special? (2025)", [LR]),
    (20213917, "Do They Know It's Christmas? (1984) (2017): 'not the Christmas season until you hear it'; replies split", []),
    (33722666, "Lana Del Rey covers 'Unchained Melody' for NBC's Christmas at Graceland (2023)", []),
    (33746758, "Chrissy Metz singing on Christmas at the Opry (2023): 'Why, oh why God hast thou forsaken me?'", []),
    (33679108, "Odious holiday ads (2023): their own thread, so they aren't buried", []),
    (33680284, "What are you buying others for Xmas? (2023): $5 Old Navy sweaters, fake Taylor Swift tickets", []),
    (32159669, "MY SON BILL WILL COME HOME FOR CHRISTMAS (2022): an all-caps mother persona; 'NOW I HAVE TO COOK. A LOT.'", []),
    (29538738, "Welp. A month until Thanksgiving and two until Christmas (2021): 'Excited? Anxious? Depressed?'", []),
    (36080951, "Santa isn't so jolly and nice (2025): 'He was terrible to both Rudolph and Hermie'", []),
    (27367357, "Yet Another HGTV Thread: a holiday blast of charm and character (2020)", []),
    (26789141, "The Christmas Moose Now Has His Own Ride! (2020): a returning seasonal persona, like the Christmas Mouse", []),
    (27405365, "Tasteful Friends: a RHONJ has a fever dream about Santa's workshop (2020): the house-tour thread", [IMG]),
    (27694298, "Merry Christmas from Mark Kurian, Keebler Elf to the Cockgobblers (2021)", []),
    (33732059, "Babs hires Christmas help for the basement mall (2023): 'Welcome ashore amigos!'", []),
    (30054225, "Henry Cavill shares photos from a Florida Christmas (2022)", [LR]),
    (20216232, "Anderson Cooper and Don Lemon pose with their boyfriends in a Christmas picture", [LR]),
    (11128667, "Anonymous donors pay off Kmart layaway accounts (2011): the Christmas-layaway news story", []),
    (31266194, "Does anybody like panettone? (2022): last Christmas's, found in the freezer", []),
    (35029542, "Doormen tipping etiquette (2024): first year in a doorman building, the holiday tip", []),
    (35953314, "Gremlins (1984) (2025): the Christmas-set black comedy", []),
    (28978306, "Can we discuss the Hallmark Channel? (2021): 'Christmas movies all fucking year long'", []),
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
    "Joshua, 5 Dec: 'just pull cruises and cruise-related content'. Every cruise thread with 15+ posts that passes §9, ranked: "
    "the gay-cruise saga first (11, then 12, then 14 cruises without sex, 2024 to 2026), then gay cruises generally, the "
    "'Cruises: Classier or Trashier' series (five parts), cruise lines and ships, cruise mishaps, ocean liners, and The Love "
    "Boat. Left out under §9: the Atlantis 'Omicron of the Seas' threads (COVID), the mask-cruise thread (COVID), and the "
    "cruise news (an evacuation off Norway, deaths aboard, a toddler's death, a missing teen, 'murder at sea'). The two caps "
    "persona posts turn on non-consensual sex: content_review."), picks=[
    (34586571, "I've been on 11 gay cruises since 2009 (2024): 'I haven't gotten laid on ANY of them'", []),
    (36035493, "I'm going on another gay cruise! (2025, 179): 'break my streak of NO SEX on all 12'", []),
    (36600435, "My 14th gay cruise, and so far no sex (2026): live updates from Greece", []),
    (26952678, "What are gay cruises like? (2020): 'is your experience entirely dependent on your looks?'", []),
    (35702311, "Atlantis gay cruise (2025, 93): 'Did you take part in the constant public gang bangs on deck?'", []),
    (15600974, "Vacation Cruises (2015): 'are they non-stop sex like The Love Boat hinted at?'", []),
    (29214203, "Cruises: class, or trash? (2021, 413): the series' first part; 'balcony murders, crew labor abuses'", [OVR]),
    (30636091, "Cruises: Classier or Trashier (2022, 601): the series at full length", []),
    (34060025, "Cruises: Classier or Trashier? (2024): continuing Voice of the Night's discussion", []),
    (34817100, "Cruises: Classier or Trashier? Part III (2024, 126)", []),
    (36102863, "Cruises: Classier or Trashier, Part IV (2025, 212)", []),
    (35791348, "Why the FUCK does anyone cruise on any line besides Virgin Voyages? (2025)", []),
    (33953276, "Is Royal Caribbean's Icon of the Seas the ugliest tourist attraction ever? (2024, 125): 'Circus Circus times 1000'", []),
    (35933129, "I think I want to take an 'Icon of the Seas' cruise (2025): one underwhelming cruise so far", []),
    (35933913, "Anybody ever been on a luxurious cruise? (2025): versus Carnival or Disney", []),
    (35698690, "New rules on Carnival Cruises stir controversy (2025, 455): curfews and a marijuana ban, argued as aimed at Black passengers", [POL]),
    (33179939, "Carnival won't let me cancel my trip! (2023): after yet another cruise of brawling passengers", []),
    (36584700, "Forced cruise-ship drinks package (2026): sharing a cabin with a friend on Norwegian", []),
    (32641478, "Cruise to Alaska (2023): researching rates", []),
    (34193810, "Cruise ship passengers stranded in Gambia (2024): back past reboarding time, watching the ship sail", []),
    (15720231, "I'm going on a cruise right into Hurricane Danny next week! (2015): five years of collecting aluminum cans", []),
    (36590612, "Patti LuPone reports: gay cruise denied access to Turkish ports (2026, 166)", [LR]),
    (36658429, "Transatlantic travel by ship (2026): New York to Southampton on the Queen Mary", []),
    (34440996, "SS United States must vacate (2024): the record-holding liner loses its Philadelphia berth", []),
    (30252696, "The Gay Lusitania Thread (2022): the gays aboard, and Charles Frohman quoting Peter Pan as it sank", []),
    (34848329, "The Love Boat (2024, 146): 'such a stupid show. Why was it so successful?'", []),
    (29685209, "Clips of every single guest star intro from the Love Boat (2021, 420): 'What DLer did this?'", []),
    (31694301, "'The Love Boat' premiered 45 years ago today (2022)", []),
    (20212709, "The Love Boat cast REUNION! (2017): the full cast in uniform", []),
    (34186836, "Joyce DeWitt on The Love Boat on MeTV now! (2024)", []),
    (36600312, "Superyacht stories (2026): 'Anyone have any dirt?'", [ADJ]),
    (20059783, "THANKSGIVING CRUISE UPDATE (2017): an all-caps persona post", [CR]),
    (29787148, "ALMOST TIME TO SAIL AGAIN, FRIENDS, 2021: the same caps persona, back for another cruise", [CR]),
    (18117298, "My Christmas Cruise rant (2016): a Disney Christmas cruise, a bartender, a colostomy bag of vodka", [CR]),
]),
}
