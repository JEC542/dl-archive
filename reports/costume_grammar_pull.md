# Costume grammar pull + detector nets

**Run date:** 2026-08-21
**Rows streamed:** 3,485,711
**Scope:** SURFACE ONLY. Retrieval and counting. No decoding, no classification, no
sorting into costume-vs-nickname — every row carries its verbatim source statement
so the adjudication stays with Joshua.

Three nets over one pass:

| Net | What it catches | Raw hits |
|---|---|---|
| A — self-gloss | the room asking after its own names ("who is X") | 846 |
| B — roll-call | posts listing 3+ comma-delimited names | 29,851 |
| C — positional callback | "there's X at R123" | 18,643 |

Distinct names surfaced: **16,665** in the repertoire seed,
**45,677** in roll-call membership, **15,204** positional personas.

_Date caveat: `create_timestamp` is null for 22.6% of the corpus and, where set for
post-July-2021 captures, is 4–5h late. See `reports/timestamp_provenance_audit.md`.
Dates here are day-level and shown only as `—` when absent._

---

## NET A — SELF-GLOSS: the room asking after its own names

The meta-threads. Earliest 60 of 846.

| Date | Thread | Name asked after | Form | Verbatim |
|---|---|---|---|---|
| 2007-12-07 | 5750753 | `Michael Morre` | who_is | `r14, who is Michael Morre? Never heard of him.` |
| 2007-12-07 | 5750753 | `Bruce` | deal_with | `OP - explain Bruce and Rosemary West in terms of UK vs USA. For a small country you've got your share of sadists, rippers (Royal rippers at that!) and child killers, eh?` |
| 2008-05-05 | 6409862 | `ANT` | who_is | `umm, who is ANT?` |
| 2008-05-05 | 6409862 | `ANT` | what_is | `yea - i'm with r30. what's ANT?` |
| 2008-05-30 | 6515493 | `Alice Palmer` | who_hell_is | `Seriously, who the fuck is Alice Palmer, and why should I care? Why is the OP dropping that name as if I should have heard of it?` |
| 2008-07-22 | 6699418 | `LES` | what_is | `what is LES?` |
| 2008-10-13 | 7074826 | `Christian` | who_is | `lease, spun a complex tale about the ancestry of Mr. Obama, who is Christian. The press release was picked up by a conservative Web site, FreeRepublic.com, and spread steadily as others elaborated on ` |
| 2009-08-03 | 6890401 | `Carter` | who_is | `gue. The only way to handle them is to ignore them. Second, who is Carter? Got any info on this guy?` |
| 2010-04-26 | 9164072 | `MHB` | who_is | `Brody Jenner and who is MHB?` |
| 2010-05-02 | 9184997 | `Lucas` | deal_with | `here, feverishly doing damage control. You might be able to explain Lucas away, but people haven't forgotten about the photos of Leo &amp; Zac Efron at the Lakers game. Their body language spoke volum` |
| 2010-05-04 | 9195692 | `Lebron James` | who_hell_is | `Lebron James is not ...... excuse me, but who the fuck is Lebron James` |
| 2010-06-05 | 5808046 | `George's BF` | who_is | `hungry bottom who just cannot get enough cock. So I wonder who is George's BF? Surely he's not wasting that tight little ass of his on his wife (or any other woman for that matter).` |
| 2010-06-05 | 9264547 | `DEN` | who_is | `Forgive my ignorance, but who is DEN?` |
| 2010-08-10 | 9507342 | `Coffee Milk` | what_is | `Question for you Providence guys, what's Coffee Milk? And where can I get the syrup?` |
| 2010-08-11 | 9506076 | `Davey Wavey` | who_is | `who is Davey Wavey?` |
| 2010-08-21 | 9535339 | `Miss West Virginia` | who_is | `to perform/hostess. I'm watching the 1977 pageant and guess who was Miss West Virginia? It was Patsy Ann Paugh (the future Mrs. Ramsey). I was thinking to myself, "Why does she look so familiar?" None` |
| 2010-10-20 | 9745727 | `Sauron's` | deal_with | `/he cracks me up with insisting on trying to understand and explain Sauron's behaviour and motivations.` |
| 2010-11-21 | 9859485 | `Greek` | who_is | `Hey guys! Guys! You know who's Greek? You know who would be great for this! ME! ME ME ME!` |
| 2011-02-11 | 9903215 | `Britney` | deal_with | `"So what is the deal with Britney?" Who?` |
| 2011-02-25 | 10193659 | `Hispanic` | who_is | `apartment in 2005, a board member joked that Mr. Banderas, who is Hispanic, wanted to be at street level so he could buy drugs easily. He said that board members joked about repeatedly denying Ms. Fla` |
| 2011-03-22 | 9244193 | `VTR` | what_is | `ow (expressly to grok over hunky John Calvin.)"%0D %0D r96, what's a VTR? An earlier version of a VCR? Your use of the verb "time-shifting" intrigues me.` |
| 2011-03-26 | 10131795 | `Mark` | who_is | `R244 - who's Mark? He didn't get much action, did he?` |
| 2011-04-11 | 10340456 | `Jason Ellis` | who_hell_is | `cock on a radio show? Takei is married to his partner. Btw, who the fuck is Jason Ellis?!` |
| 2011-05-04 | 10400396 | `Andy Miller` | who_is | `R102, who's Andy Miller?` |
| 2011-05-16 | 10447988 | `Tiger's` | deal_with | `I'm certainly not an expert but I just don't think you can explain Tiger's past form with steroids. He was obviously a prodigy as a kid on Mike Douglas, and there's so much more to golf than raw power` |
| 2011-09-08 | 10793507 | `MFF's Sonny` | who_is | `And just who is MFF's Sonny?%0D %0D Or Tucker, another fave?` |
| 2011-09-26 | 10882389 | `Keanu Reeves` | deal_with | `A deal with the Devil is the only way to explain Keanu Reeves' career.` |
| 2012-01-03 | 9474483 | `Slovak` | who_is | `one ever said anything. One night, I got drunk with the guy who was Slovak. To make a long story short, he whipped it out. 9 hard. I felt like I had won a lottery sponsored by Johnny Wadd.` |
| 2012-03-02 | 11125281 | `HOT` | who_is | `say masculine--male agent (or is he CEO) named Shawn Oster, who is HOT. And yet there seems to be a lovefest for the Kleier trio so that we rarely see Oster in action. What gives?` |
| 2012-04-03 | 11400300 | `CDAN` | who_is | `So w/all this distraction -is Hmmm Talley, RDJ, a fake, and who is CDAN...no one is focusing on the Diana Jenkins book, which is creepy as hell....` |
| 2012-05-14 | 11568150 | `Pablo` | who_is | `Again who is Pablo?` |
| 2012-06-13 | 11671922 | `Pam` | deal_with | `So how are they going to explain Pam not being at her son's wedding?` |
| 2012-06-15 | 11671922 | `Kristin's` | deal_with | `s biological son, rest assured they will do so. So how they explain Kristin's miscarriage and Christopher's BIOLOGICAL connection to Lisa Farraday?` |
| 2012-06-16 | 11671922 | `Bobby's` | deal_with | `rwise. They would have had to write out Mark Grayson again, explain Bobby's return, put Bobby and Pam back together AGAIN, and that little deaf boy Ray and Donna adopted don't even get me started. The` |
| 2012-07-12 | 11671922 | `Ann's` | deal_with | `So what is the deal with Ann's necklace? Maybe she and Harris had a daughter who got killed and the necklace was hers?` |
| 2012-08-10 | 11671922 | `Rebecca's` | deal_with | `I really hope they explain Rebecca's scar. She's very pretty, but that scar distracts me. It's all I see when I look at her. I wonder why the actress hasn't had cosmetic surgery. That's rather unu` |
| 2012-08-14 | 11840180 | `Charlie` | who_are_they | `ligious Right in the '80's did they become intolerable. Now who is this Charlie? I've been here for years and am not familiar. Why doesn't he have his own thread? Seems interesting.` |
| 2012-10-20 | 10002215 | `Blanche Baker` | who_is | `Blanche Baker.” So that of course was a prompt to find out 'who is Blanche Baker?" Then on Oct 17th when an unknown (to the non-Theater crowd)named Celia Keenan-Bolger is named "Laura" in Cherry's new` |
| 2012-11-27 | 10055949 | `Spa Castle` | deal_with | `Can someone explain Spa Castle?` |
| 2012-12-21 | 10144711 | `Suanne` | who_is | `announcer if you will and was surrounded by 3 women -- 1 of who was Suanne. Hamel was very married with children and Suzanne wore tight short dresses with stilettos and thought she was pretty but a lo` |
| 2013-01-24 | 12380844 | `Vice President` | who_is | `o knows more about Kim Kardashian and her whorish ways than who is Vice President? Those regular guys? If you're watching Chris Matthews during the daytime, more likely than not, you're not a regular ` |
| 2013-02-02 | 12056997 | `Nas` | who_is | `who is Nas? where is his show on?` |
| 2013-03-15 | 12582109 | `Phaedra` | who_is | `In Greek Mythology who was Phaedra? I somehow remeber her in the context of younger man + older woman = lust.` |
| 2013-06-13 | 12868087 | `WHAT` | deal_with | `continue to call me "dishonest" you should at least TRY and explain WHAT you think I'm being dishonest about, and why. Because I'm not being dishonest at all. I'm being brutally honest. Just because y` |
| 2013-06-21 | 12885269 | `Tacky Tessies` | who_are_they | `I say, who are these Tacky Tessies defending money over gifts as though marrying couples had a right to shake down their wedding guests for cash donations? If you give money or get it, fine, but` |
| 2013-07-19 | 12973184 | `Tom Cruise` | deal_with | `I don't know how to explain Tom Cruise and his fanatical beliefs? It seems like insanity.` |
| 2013-08-23 | 12532838 | `Joey Stefano's` | deal_with | `Can someone explain Joey Stefano's appeal? He wasn't even particularly goodlooking` |
| 2013-09-01 | 12797180 | `WTF` | deal_with | `[R488] could someone please explain WTF is up with him wearing the same clothes all the time this past year? It's the same damned white shirt everywhere. I guess he has given up on bagging a GQ cover` |
| 2013-09-06 | 13130425 | `Rand Paul` | deal_with | `R9 explain Rand Paul` |
| 2013-11-16 | 13370826 | `Leo. According` | deal_with | `d but has plenty of faghags...I know that is a gay man Then explain Leo. According to DL, he's gay.` |
| 2013-12-15 | 13464284 | `Hiddlestoner` | what_is | `riend-like? Also, ended up on CB and wtf is a Dragonfly and what is a Hiddlestoner?` |
| 2014-01-28 | 13587945 | `TBFO` | what_is | `Sorry, what is TBFO?` |
| 2014-01-30 | 13633711 | `Baldwin's` | deal_with | `coffee, you NEED it first thing in the morning. That could explain Baldwin's haggard look, he was running out for coffee in the morning. I hardly think most people truly want to socialize with people ` |
| 2014-02-19 | 13701603 | `Anne Baxter's` | deal_with | `How did the show explain Anne Baxter's death? I think she died during the 4th season. I remember that Mr. Brady (Robert Reed) played a 'mo on the show. Was "The Love Boat" cast ever on "Hotel" and/o` |
| 2014-05-10 | 13890955 | `Rogan Richards` | deal_with | `Really, R109? Then how do you explain Rogan Richards and Austin Wolf frequently mentioning that they have female customers? Incidentally, those two are also "gay" men. Women might not hire escorts as ` |
| 2014-06-13 | 14020275 | `Max Von Essen` | who_is | `Pedro pings. BTW,who's Max Von Essen?` |
| 2014-07-06 | 14147121 | `Kathie Lee Griffin` | who_is | `be joining singer Lily Allen and actress Nancy Allen. btw, who is Kathie Lee Griffin?!` |
| 2014-08-05 | 12937939 | `Bunchie` | deal_with | `So, what's the deal with Bunchie and the kid and the bicycle? Was he being nice, was he after mom, or is a pedophile?` |
| 2014-08-07 | 12937939 | `Bunchie` | deal_with | `[quote]So, what's the deal with Bunchie and the kid and the bicycle? Was he being nice, was he after mom, or is a pedophile? My guess is that he felt empathetic towards the kid, having had his own tr` |
| 2014-10-23 | 12692348 | `Bo Dereks's` | deal_with | `If John Derek was gay as everyone's saying, it would explain Bo Dereks's bisexuality.` |

---

## NET B — ROLL-CALL: handle-lists

Widest 50 of 29,851, by how many names the list carries.

| Date | Thread | Names | The list |
|---|---|---|---|
| 2012-05-06 | 10660269 | 40 | `Nannie, Constance, Peg, Phyllis, Paige, Una, Ima, Juet, Davida, Frances, Gladys, Marla` |
| 2014-06-10 | 14060123 | 40 | `Scorpions, Iron Maiden, Krokus, Def Leppard, Pretenders, Devo, David Bowie, Aldo Nova, Quiet Riot, Queen, The Who, The Fixx` |
| 2014-07-06 | 14147121 | 40 | `Sting, Adele, Bono, Lulu, Babyface, Pharrell, MIA, Falco, Bjork, Peaches, Banksy, Robyn` |
| 2015-03-07 | 10660269 | 40 | `Gertrude, Mildred, Agnes, Ethel, Myrtle, Griselda, Bertha, Beulah, Gretchen, Myrna, Blanche, Phyllis` |
| 2016-07-17 | 14347294 | 40 | `Logan Lerman, Natalie Portman, Joseph Gordon-Levitt, Mila Kunis, Bar Refaeli, James Wolk, Jennifer Jason Leigh, Julian Morris, Adam Brody, Esti Ginzburg, Kat Dennings, Gabriel Macht` |
| 2020-04-28 | 26014852 | 40 | `Isabelle Adjani, Kirstie Alley, Rosanna Arquette, Christine Baranski, Ellen Barkin, Kim Basinger, Jennifer Beals, Candice Bergen, Jacqueline Bisset, Kate Capshaw, Stockard Channing, Cher` |
| 2021-09-25 | 29400771 | 40 | `Dennis, Nell, Edna, Leon, Nedra, Anita, Rolf, Nora, Alice, Carol, Leo, Jane` |
| 2021-10-26 | 29405644 | 40 | `Hinds, David Cross, Vincent Schiavelli, DJ Squalls, Michael Cera, Forest Whitaker, Sid Haig, Paul Giamatti, Adam Sandler, Ben Stiller, Jerry Seinfeld, Jason Alexander` |
| 2022-11-13 | 31899325 | 40 | `Jerry Orbach, Jennifer Jones, Megan Mullally, John Cameron Mitchell, Dermot Mulroney, Charlton Heston, Richard Kind, Ana Gasteyer, Brad Hall, Shelley Long, William Daniels, Cloris Leachman` |
| — | 35596307 | 40 | `St. Charles, O'Fallon, St. Peters, St. Paul, Wentzville, Warrenton, Augusta, West Alton, Lake St. Louis, New Melle, Cottleville, Flint Hill` |
| — | 36083581 | 40 | `Argentina, Belize, Bolivia, Brazil, Canada, Chile, Costa Rica, Mexico, Peru, Algeria, Angola, Benin` |
| 2016-12-27 | 18124254 | 39 | `Madonna, Paul McCartney, Boy George, Alison Moyet, Spandau Ballet, Duran Duran, Ellen DeGeneres, Annie Lennox, Andy Bell, Paul Young, Kylie Minogue, Elton John` |
| — | 26625672 | 39 | `Attila Balazs, Alex Bolt, Jay Clarke, Kimmer Coppejans, Enzo Couacaud, Steven Diez, Joao Domingues, Damir Dzumhur, Marton Fucsovics, Daniel Elahi Galan, Peter Gojowczyk, Ernests Gulbis` |
| 2019-04-20 | 23620969 | 36 | `Mabel, Madge, Mae, Maeve, Magda, Magdalene, Magnolia, Maisie, Mame, Mamie, Marge, Marigold` |
| 2021-01-04 | 27606825 | 36 | `United Kingdom, Australia, Belgium, Brazil, Canada, Chile, China, Denmark, Finland, France, Germany, Iceland` |
| 2012-04-18 | 11510476 | 35 | `Agnelli, Balliol, Beale, Bell, Bouvier, Bush, Cameron, Campbell, Carnegie, Carrington, Coolidge, Delano` |
| 2018-06-06 | 21275895 | 35 | `Michael Stipe, Howie Long, Oliver Platt, Kevin Anderson, Michael Hutchence, Greg Louganis, Marty Jannetty, Kerry Von Erich, James Spader, Dorothy Stratten, Richard Ramirez, Adam Clayton` |
| 2022-12-24 | 32228496 | 35 | `Anne Bancroft, Patty Duke, Shirley Maclaine, Shirley Booth, Frank Sinatra, Eva Mare Saint, Ernest Borgnine, Lee Marvin, Rod Steiger, Robert Redford, Clint Eastwood, Kevin Costner` |
| — | 33351702 | 35 | `Rosenbaum, Rosenberg, Rosenberger, Roseberger, Rosenbush, Rosenblum, Rosenbloom, Rosenblatt, Rosenmann, Rosenbach, Rosenbusch, Rosenlith` |
| 2013-12-10 | 13462182 | 34 | `Hugh Jackman, Clint Eastwood, John Wayne, Kirk Douglas, Michael Douglas, Jack Nicholson, Paul Newman, Robert Redford, George Clooney, Tom Selleck, Steve McQueen, Warren Beatty` |
| 2015-03-20 | 15120335 | 34 | `Booth, John Barrymore, Spencer Tracy, Laurence Olivier, Ralph Richardson, John Gielgud, Marlon Brando, Montgomery Clift, Peter O'Toole, Richard Burton, Paul Scofield Dustin Hoffman, Al Pacino` |
| 2013-06-11 | 12860299 | 32 | `I.A.L. Diamond, Robert Altman, Joan Didion, Clifford Odets, Bret Easton Ellis, John Gregory Dunne, Aldous Huxley, Evelyn Waugh, Douglas Sirk, Norman Mailer, Gore Vidal, Joyce Carol Oates` |
| — | 35436168 | 32 | `Alabama, Alaska, Arkansas, Connecticut, Georgia, Hawaii, Indiana, Iowa, Kansas, Kentucky, Maine, Maryland` |
| 2021-11-27 | 29784255 | 31 | `Signed, Nicholas Colasanto, John Ritter, Pete Duel, Joseph Kearns, Alice Pearce, Bea Benaderet, Marion Lorne, George Reeves, Dan Blocker, Barbara Colby, Freddie Prinze` |
| — | 35792165 | 31 | `David Niven, Charlton Heston, Shirley Booth, George Kennedy, Patty Duke, Anna Paquin, Jennifer Hudson, Brie Larson, Rita Moreno, George Chakiris, John Houseman, George Burns` |
| — | 35792165 | 31 | `David Niven, Charlton Heston, Shirley Booth, George Kennedy, Patty Duke, Anna Paquin, Jennifer Hudson, Brie Larson, Rita Moreno, George Chakiris, John Houseman, George Burns` |
| 2021-10-26 | 29405644 | 30 | `Tommy Lee Jones, Danny DeVito, Steve Buscemi, Mike Myers, John Malkovich, Philip Seymour Hoffman, Humphrey Bogart, Jimmy Durante, George C. Scott, John C. Reilly, Willem DaFoe, Danny Trejo` |
| 2022-12-24 | 32228496 | 30 | `Don Cheadle, Johnny Depp, Annette Benning, Laura Linney, Kevin Spacey, Ed Harris, Nicole Kidman, Diane Lane, Christopher Walken, Kathy Bates, Robin Williams, Robert Duvall` |
| 2022-03-27 | 30437356 | 29 | `Lana Turner, Joan Fontaine, Marilyn Monroe, Jean Arthur, Ida Lupino, Paul Henreid, Robert Ryan, Angela Lansbury, Spencer Tracy, Jack Lemmon, Janet Leigh, Burgess Meredith` |
| — | 32746159 | 29 | `Meryl Streep, Jack Nicholson, Jane Fonda, Gene Hackman, Sally Field, Robert DeNiro, Jessica Lange, Dustin Hoffman, Michelle Pfeiffer, Morgan Freeman, Rita Moreno, Denzel Washington` |
| 2025-02-17 | 35278674 | 29 | `Kookie’ Byrnes, Rory Calhoun, Barry Coe, Mike Connors, James Darren, John Derek, Troy Donahue, Junior Durkin, Chad Everett, Robert Fuller, John Gavin, Jon Hall` |
| 2009-03-22 | 7669698 | 28 | `Isabelle Adjani, Brigitte Bardot, Candice Bergen, Halle Berry, Sonia Braga, Judy Carne, Cher, Julie Christie, Joan Collins, Janice Dickinson, Britt Ekland, Jane Fonda` |
| 2018-06-15 | 21275895 | 28 | `James Franco, Josh Dallas, Jensen Ackles, Jason Biggs, Josh Harnett, Justin Long, James Corden, Joshua Jackson, John Legend, Kenan Thompson, Kobe Bryant, Kyle Howard` |
| 2023-09-15 | 33452622 | 28 | `Alabama, Alaska, Arizona, Arkansas, Florida, Georgia, Idaho, Indiana, Iowa, Kansas, Kentucky, Louisiana` |
| — | 35792165 | 28 | `Ernest Borgnine, Ginger Rogers, Red Buttons, Dorthy Malone, Jack Albertson, Harold Russell. Tatum O'Neal, Kim Hunter, Josephine Hull, Jane Darwell, Miyoshi Umeki, Lila Kedrova, Lee Marvin` |
| 2009-03-22 | 7669698 | 27 | `Fayeed, Beck, Bono, Ed Burns, George Clooney, Matt Damon, Evan Dando, Daniel Day-Lewis, Johnny Depp, Robert Downey Jr, David Duchovny, Adam Duritz` |
| — | 9503176 | 27 | `Fayeed, Beck, Bono, Ed Burns, George Clooney, Matt Damon, Evan Dando, Daniel Day-Lewis, Johnny Depp, Robert Downey Jr, David Duchovny, Adam Duritz` |
| 2012-08-05 | 11824653 | 27 | `Seattle, Portland, San Francisco, Oakland, San Jose, San Diego, San Luis Obispo, Phoenix, Las Vegas, Houston, Galveston, San Antonio` |
| 2017-07-01 | 19145837 | 27 | `Fayeed, Beck, Bono, Ed Burns, George Clooney, Matt Damon, Evan Dando, Daniel Day-Lewis, Johnny Depp, Robert Downey Jr, David Duchovny, Adam Duritz` |
| 2025-01-02 | 35140297 | 27 | `Elton John, Gal Gadot, Glenn Close, Jeff Goldblum, Jennifer Coolidge, Kaley Cuoco, Kate Hudson, Kathy Bates, Ke Huy Quan, Kerry Washington, Margaret Qualley, Melissa McCarthy` |
| — | 35168118 | 27 | `JFK, Bill Clinton, George HW Bush, Jeb Bush, Ted Kennedy, Chris Lawford, Cheyenne Jackson, Lennox Lewis, Michael Spinks, Jimmy Durante, Casey Donovan, Anthony Eden` |
| — | 36364010 | 27 | `Close, The Help, War Horse, Argo, Les Miserables, Silver Linings Playbook, Zero Dark Thirty, American Hustle, The Grand Budapest Hotel, The Imitation Game, Selma, The Theory Kf Everything` |
| — | 36592522 | 27 | `Fayeed, Beck, Bono, Ed Burns, George Clooney, Matt Damon, Evan Dando, Daniel Day-Lewis, Johnny Depp, Robert Downey Jr, David Duchovny, Adam Duritz` |
| 2009-03-22 | 7669698 | 26 | `Milton Berle, Marlon Brando, Yul Brynner, Oleg Cassini, Paddy Chayefsky, Tony Curtis, Sammy Davis Jr, Joe Dimaggio, Blake Edwards, Albert Einstein, Lena Horne, Howard Hughes` |
| 2010-08-09 | 9503176 | 26 | `Isabelle Adjani, Brigitte Bardot, Candice Bergen, Sonia Braga, Judy Carne, Cher, Julie Christie, Joan Collins, Janice Dickinson, Britt Ekland, Jane Fonda, Melanie Griffith` |
| 2014-03-01 | 12685787 | 26 | `Logan Lerman, Joseph Gordon-Levitt, Mila Kunis, Natalie Portman, Bar Refaeli, James Wolk, Julian Morris, Esti Ginzburg, Kat Dennings, Erin Heatherton, Odeya Rush, Anton Yelchin` |
| — | 15550875 | 26 | `Dan Futterman, Sara Gilbert, Natasha Lyonne, Candice Bergen, Madonna, Bobby Cannavale, Woody Harrelson, Gregory Hines, Leigh-Allyn Baker, Veronica Cartwright, Beau Bridges, Michael Angarano` |
| — | 16534220 | 26 | `Lautner, Cindy Crawford, Zac Efron, T. Fimmel, J. Groban, Dean Sheremet, Kit Harington, Nick Jonas, Manganiello, Jaden Smith, Chase Crawford, Natasha Lyonne` |
| 2016-07-17 | 14347294 | 26 | `Jake Gyllenhaal, Dave Franco, James Franco, Scarlett Johansson, Daniel Day-Lewis, Daniel Radcliffe, Alison Brie, Eva Green, Joaquin Phoenix, River Phoenix, Emmy Rossum, Ryan Potter` |
| 2022-06-20 | 31066539 | 26 | `Tyrone Power, Shirley Temple, Alice Faye, Don Ameche, Betty Grable, John Payne, Loretta Young, Dana Andrews, Anne Baxter, Joseph Cotten, Jeanne Crain, Clifton Webb` |

---

## NET C — POSITIONAL CALLBACK personas

Top 40 of 15,204 by thread spread.

| Persona | Callbacks | Threads | Verbatim |
|---|---|---|---|
| pic | 196 | 187 | `That pic at R10's link screams "fake hair"` |
| guy | 226 | 185 | `The guy at R107 claims he's a well-known guy and that he wants a "Muscular Mormon".` |
| article | 191 | 180 | `From the article in r89's link. [quote]She bequeathed everything to Tiger Lily, who was due to inherit half her father's estate, estimated at t` |
| clip | 88 | 83 | `That clip at r50 is hilarious. This is what it sounds like: "SAWWWMMM PEEEH-pl NYGAAAWNN-nit namm MAYYKed PAYYYY... SAWWWMMM PEEEH-pl CA` |
| Look | 74 | 73 | `be crushed by these videos going mainstream; why? Look at R.130, 131, 133 and LOL as I did. Sheer fully-merited RIDICULE. An organisation at whom the whole world LAUGHS A` |
| LOL | 51 | 50 | `LOL at R542.. Good for you!! Sows unite!!` |
| said | 42 | 41 | `on the Labour vote for the next general election. As I said in R81, the Labour party failed to appeal to this demographic in 2015 and the chatter coming from its MPs abou` |
| Lol | 41 | 41 | `Lol at R26, getting his racial stereotypes wrong. Try again sucker.` |
| story | 41 | 40 | `That story at R41 sounds suspiciously like fan fiction.` |
| posted | 39 | 39 | `ify is that troll-dar says you made the post!!!!! You posted at R293 and then asked me TWICE if that was me. I tried to be nice and debate stuff with you, but I'm pissed ` |
| mentioned | 40 | 37 | `For the non-Broadway DLers, David Carroll, mentioned in R24, died in the bathroom of the BMG/RCA recording studio while attempting to record the cast album for "Grand Hot` |
| idiot | 33 | 33 | `They can suck dick just fine, idiot at R86. When you are uncut you don't need to shove the whole cock down the throat - all you need to is be stimulated around th` |
| look | 32 | 32 | `by now that DLers can't make those distinctions...look at R44.` |
| woman | 32 | 31 | `enable a man to pass down his genes or last name. The woman at r318 will never get a woman pregnant. She'll never pass down her own genes with the help of a woman. She ca` |
| Who is that | 30 | 30 | `Who is that at R153?` |
| tweet | 31 | 29 | `under. And clearly his marriage isn't exclusive. The tweet at R95 is disgusting. He also openly uses steroids.` |
| cunt | 29 | 29 | `f&f; the cunt at R203 posting the exact same thing on every thread. Pay the $18 you cheapskate.` |
| troll | 27 | 27 | `The troll at R115, R123, R128, R133 (there are many more) who is so fond of "dear" and "dearheart" is one of the most unbearable twats I'` |
| asshole | 25 | 25 | `Hey, asshole at r28: He said: "I'd prefer if it was a huge hit, but there are mitigating circumstances. We happened to open on the worst da` |
| quote | 26 | 24 | `Well, the quote at R2 is just a gussied-up Golden Rule. I hope she didn't write that. What I do like are her witty quips during her photo ops` |
| my post | 24 | 24 | `ing FROM*. I never mentioned the verb "to differ" in my post at R57, just the adjective "different."` |
| interview | 23 | 23 | `In that interview at r252 it's so clear that despite what he says that he clearly USED to think he was powerful and beautiful and touched by God.` |
| should say | 44 | 21 | `of changing things if it isn't in Carly's favor, I should say at R480` |
| Idiot | 20 | 20 | `[quote]"because I've read the rumors" Idiot at r45, the poster wasn't saying that she/he knew for a fact the rumors were true. You said that the extent of the rumors was` |
| person | 20 | 20 | `I'm confused. The person in R1's link is obviously the same person in OP's link, presumably Tom Cruise's son, not Cruise himself in blackface. Am I mi` |
| My post | 20 | 20 | `My post at R92 includes clues, but one of them is misused. It applies more to someone who convinced Congressman Bottom to run for his` |
| moron | 20 | 20 | `bold]What Paul Ryan learned from Jack Kemp[/bold] The moron at R84 would rather that you don't know about it. The story begins: [italic]When Paul Ryan began ascending as ` |
| man | 20 | 20 | `The man in R47 is Logan Franklin (talk about HOT! HOT! HOT!!!)` |
| Looking | 20 | 20 | `Looking at R97 s clip, it is easy to see him having anger issues. It seems like he was losing some of his charm by that point. Evening` |
| like | 20 | 20 | `I have a tendency to be quite critical of Pratt, like in R38, but I just rewatched Jurassic World and he was great in it. I loved the movie even more on a second viewing.` |
| Rolls eyes | 20 | 18 | `Rolls eyes at r528.` |
| your post | 18 | 18 | `to ruin a thread, maybe everyone else should "ff" your post at r55.` |
| bitch | 17 | 17 | `Fine, I'll do that, bitch at R97` |
| seen | 17 | 17 | `seen Anne cry in public. So did The Queen, R165. As seen in R166 link. Which is what I vividly remember. She never cried in public before. As for The Royal Yacht Dannebro` |
| LMAO | 17 | 16 | `LMAO at R24. You're such a n00b. That is from the A List, a bullshit gossip list from almost 10 years ago.` |
| lol | 16 | 16 | `lol at r40. I guess that's as good as anything!` |
| article linked | 16 | 16 | `The article linked in R109 is hilarious and true. None of which means the movie wasn't entertaining. But it was much less "good" than it could hav` |
| image | 16 | 16 | `That image at r221 has me (silently) convulsed with laughter at work.` |
| guys | 17 | 15 | `Re: the guys at R43: I don't think anyone told the guy second from the right that he was only supposed to PRETEND to grab the other guy's c` |
| dude | 16 | 15 | `Man, you and your bros are made for each other, dude at R121.` |

---

## ROLL-CALL MEMBERSHIP — top 60 by distinct roll-calls

Full ranking in `data/rollcall_membership.tsv`.

| Name | Distinct roll-calls | Appearances | Threads | Travels with |
|---|---|---|---|---|
| Madonna | 276 | 280 | 203 | `Janet;Mariah;Whitney;Prince;Cher;Beyonce` |
| Trump | 220 | 221 | 195 | `Biden;Putin;Vance;Cruz;Giuliani;Bush` |
| France | 165 | 166 | 140 | `Germany;Italy;Spain;Belgium;Canada;Australia` |
| Cher | 140 | 142 | 116 | `Madonna;Barbra;Liza;Bette;Diana Ross;Jane Fonda` |
| William | 139 | 141 | 91 | `Charles;Camilla;Kate;Harry;Andrew;Anne` |
| Charles | 134 | 135 | 93 | `William;Camilla;Kate;Anne;Andrew;Edward` |
| Beyonce | 133 | 133 | 96 | `Rihanna;Madonna;Gaga;Britney;Taylor;Taylor Swift` |
| Whitney | 130 | 132 | 93 | `Mariah;Madonna;Janet;Celine;Aretha;Prince` |
| Italy | 127 | 128 | 101 | `France;Spain;Germany;Belgium;Greece;Japan` |
| China | 126 | 127 | 104 | `Russia;India;Japan;Iran;France;Korea` |
| Germany | 114 | 114 | 104 | `France;Italy;Sweden;Denmark;Canada;Belgium` |
| Australia | 112 | 114 | 98 | `Canada;New Zealand;France;Germany;Japan;Ireland` |
| Prince | 111 | 111 | 90 | `Madonna;Whitney;George Michael;Michael Jackson;David Bowie;Bowie` |
| Canada | 109 | 111 | 95 | `Australia;France;Germany;New Zealand;Ireland;Japan` |
| Spain | 109 | 109 | 86 | `France;Italy;Portugal;Belgium;Germany;Sweden` |
| Tom Cruise | 108 | 109 | 93 | `Brad Pitt;Will Smith;John Travolta;Hugh Jackman;Keanu Reeves;Bradley Cooper` |
| Russia | 107 | 108 | 95 | `China;Iran;Germany;France;India;Japan` |
| Janet | 103 | 104 | 72 | `Madonna;Whitney;Mariah;Britney;Celine;Paula` |
| Georgia | 102 | 108 | 90 | `Arizona;Texas;Alabama;Florida;North Carolina;Nevada` |
| Florida | 101 | 101 | 85 | `Texas;North Carolina;Ohio;Georgia;Arizona;California` |
| Texas | 99 | 101 | 85 | `Florida;Georgia;Arizona;Alabama;California;Kentucky` |
| Britney | 99 | 100 | 73 | `Christina;Madonna;Rihanna;Beyonce;Janet;Gaga` |
| Kate | 99 | 100 | 77 | `William;Camilla;Charles;Harry;Sophie;Anne` |
| Michigan | 99 | 99 | 76 | `Pennsylvania;Wisconsin;North Carolina;Ohio;Georgia;Minnesota` |
| Brad Pitt | 98 | 98 | 86 | `George Clooney;Tom Cruise;Johnny Depp;Will Smith;Tom Hanks;Bradley Cooper` |
| India | 98 | 98 | 87 | `China;Pakistan;Japan;Brazil;Russia;Mexico` |
| Chicago | 96 | 98 | 88 | `Boston;NYC;Philadelphia;San Francisco;Seattle;Detroit` |
| French | 96 | 98 | 87 | `Spanish;German;English;Italian;Dutch;Irish` |
| Joan Crawford | 94 | 101 | 64 | `Bette Davis;Judy Garland;Marlene Dietrich;Katharine Hepburn;Rita Hayworth;Marilyn Monroe` |
| German | 93 | 97 | 82 | `Irish;English;French;Italian;Spanish;Polish` |
| Irish | 92 | 94 | 77 | `German;English;Italian;Polish;Scottish;French` |
| Paris | 92 | 93 | 79 | `London;Rome;Berlin;Amsterdam;Hong Kong;Tokyo` |
| Italian | 91 | 91 | 85 | `Spanish;French;Irish;German;Polish;Portuguese` |
| Camilla | 89 | 90 | 62 | `Charles;William;Kate;Anne;Edward;Diana` |
| Japan | 87 | 88 | 76 | `China;France;Australia;Italy;Canada;Korea` |
| Obama | 87 | 88 | 71 | `Clinton;Bush;Biden;Hillary;Kerry;Trump` |
| Judy Garland | 86 | 89 | 65 | `Joan Crawford;Rita Hayworth;Marilyn Monroe;Bette Davis;Debbie Reynolds;Elizabeth Taylor` |
| Boston | 86 | 88 | 75 | `Chicago;Philadelphia;NYC;Seattle;Atlanta;Miami` |
| Rock Hudson | 86 | 88 | 69 | `Tab Hunter;James Dean;Guy Madison;Cary Grant;Elizabeth Taylor;Troy Donahue` |
| London | 85 | 85 | 73 | `Paris;Berlin;Rome;Amsterdam;NYC;Madrid` |
| Oprah | 84 | 84 | 72 | `Gayle;Tyler Perry;Ellen;Steve Harvey;Rosie O'donnell;Beyonce` |
| Harry | 84 | 84 | 70 | `William;Kate;Andrew;Charles;Meghan;Camilla` |
| Andrew | 82 | 82 | 69 | `Anne;Edward;Harry;William;Charles;Fergie` |
| George Clooney | 81 | 81 | 66 | `Brad Pitt;Bradley Cooper;Matt Damon;Keanu Reeves;Johnny Depp;Tom Cruise` |
| Bette Davis | 81 | 81 | 69 | `Joan Crawford;Katharine Hepburn;Judy Garland;Barbara Stanwyck;Katherine Hepburn;Marilyn Monroe` |
| Pennsylvania | 80 | 93 | 70 | `Michigan;Wisconsin;Ohio;Maryland;Virginia;Florida` |
| Mariah | 80 | 81 | 61 | `Madonna;Whitney;Celine;Janet;TLC;Britney` |
| Diana | 79 | 79 | 67 | `Fergie;Charles;Aretha;Margaret;Whitney;Camilla` |
| Warren Beatty | 78 | 91 | 41 | `Jack Nicholson;Steve McQueen;Ryan O'Neal;Mick Jagger;Robert Redford;Dennis Hopper` |
| Joe | 78 | 80 | 61 | `Kit;Bash;Will;Yaz;Nicolle;Kamala` |
| Jane Fonda | 78 | 78 | 65 | `Cher;Faye Dunaway;Goldie Hawn;Julie Christie;Diane Keaton;Tuesday Weld` |
| English | 77 | 82 | 61 | `German;French;Irish;Spanish;Scottish;Italian` |
| Will | 77 | 78 | 60 | `Kit;Joe;Tobie;Sonny;Bash;Yaz` |
| Gaga | 76 | 76 | 54 | `Rihanna;Beyonce;Madonna;Britney;Taylor;Katy` |
| Marilyn Monroe | 75 | 82 | 53 | `Judy Garland;Ava Gardner;Joan Crawford;Kim Novak;Zsa Zsa Gabor;Audrey Hepburn` |
| Julia Roberts | 75 | 77 | 57 | `Sandra Bullock;Winona Ryder;Tom Cruise;Demi Moore;Brad Pitt;Angelina Jolie` |
| Ohio | 75 | 75 | 65 | `Pennsylvania;Florida;Iowa;Indiana;Michigan;Wisconsin` |
| George | 74 | 75 | 54 | `Paul;John;Ringo;Charlotte;Kate;William` |
| Biden | 74 | 75 | 66 | `Obama;Trump;Clinton;Harris;Hillary;Sanders` |
| Rihanna | 74 | 74 | 53 | `Beyonce;Gaga;Britney;Katy;Madonna;Taylor Swift` |

---

## LIMITATION — READ BEFORE USING THE RANKINGS

**The ranking does not separate DL-native names from ordinary English lists, and I
expected it to.** When I widened roll-call recall I reasoned that a recurring costume
would appear in many distinct roll-calls while an incidental celebrity would appear in
one or two, so noise would sink. It did not. The top of `rollcall_membership.tsv` is:

`Madonna` (276 roll-calls), `Trump` (220), `France` (165), `Cher` (140), `William` (139),
`Charles` (134), `Beyonce` (133), `Whitney` (130), `Italy` (127), `China` (126)

Those are diva-comparison lists and country lists — the two commonest comma-list shapes
in ordinary forum English. They recur across many threads for exactly the reason a
costume does, so distinct-roll-call count cannot tell them apart.

`positional_callback_personas.tsv` has the same problem from a different direction: its
top rows are `pic`, `guy`, `article`, `clip`, `Look` — the noun phrase before "at R123"
is usually a plain referent ("the pic at r45"), not a persona. The epithet-personas the
net was built for (`idiot`, `asshole`, `frau`) are present but sit lower.

**What would actually discriminate** — a mention-ratio column: roll-call appearances
divided by total corpus mentions. Madonna appears 12,923 times corpus-wide (per
`names_census.tsv`) and 280 times in roll-calls, a ratio near zero; an invented costume
name should appear mostly *inside* roll-calls and score near one. That denominator does
not exist for the 45,677 surfaced names — `names_census.tsv` covers only 3,001 — so it
needs another corpus pass. Not started; it is a real second job, not a tweak.

Until then these three files are **raw surface with a low signal-to-noise ratio at the
top**, not a ranked shortlist. The verbatim source statement on every row is the part
that is reliable.

## NEXT STEP

Joshua reads. The three TSVs are the working surfaces:

- `data/costume_repertoire_seed.tsv` — names the room itself handles as names,
  with a source statement where one exists
- `data/rollcall_membership.tsv` — who appears in roll-calls, and with whom
- `data/positional_callback_personas.tsv` — the "X at R\d+" form

No stance sorting applied — nickname-vs-costume (about-it vs as-it) is the read,
and CC did not make it.
