# The opening courses

How the list was picked (Dec 19, 2026). We counted 366,572 rated blitz, rapid and classical games from players averaging 600 to 2000, taken from the first 645,272 games of the Lichess November 2026 database, which is public and free to use (CC0). We combined that with the main openings strong players use, so a learner can grow into them, and with "answer" courses for the annoying openings people meet most, such as the early queen attack, the Englund Gambit and the Stafford Gambit. The counts are in `src/tools/opcounts.json`, and the move trees the tools use are in `src/tools/optree_low.json` and `optree_high.json`.

Opening names and ECO codes come from the Lichess chess-openings list (CC0), which is already in the app as `openings-db.json` (3,865 named openings).

The 37 original courses are kept and deepened. 63 new courses are added. Batch letters are the work packages used to build them.

| Batch | Courses (id: name, side) |
|---|---|
| A | kid: King's Indian Defense (Black, flagship, full course) · antikid: Against the King's Indian (White) |
| B | italian, ruy, scotch (existing, White) · friedliver: Fried Liver Attack (White) · evans: Evans Gambit (White) · scotchgambit: Scotch Gambit (White) |
| C | vienna, kingsgambit (existing, White) · bishops: Bishop's Opening · fourknights: Four Knights Game · danish: Danish Gambit · centergame: Center Game · ponziani: Ponziani Opening (all White) |
| D | petrov, philidor, giuocoblack (existing, Black) · twoknights: Two Knights Defense · antiqueen: Against the Early Queen Attack · e5sidelines: 1...e5 against White's sidelines · kgblack: Facing the King's Gambit · stafford: Stafford Gambit (all Black) |
| E | berlin: Berlin Defense · marshall: Marshall Attack · ruyclosedb: Closed Ruy Lopez (all Black) · antipetrov: Against the Petrov and Stafford · antiphilidor: Against the Philidor (White) |
| F | najdorf, dragon, sveshnikov (existing, Black) · accdragon: Accelerated Dragon · taimanov: Sicilian Taimanov · kan: Sicilian Kan (Black) |
| G | morra, alapin (existing, White) · opensicilian: Open Sicilian · grandprix: Grand Prix Attack · closedsicilian: Closed Sicilian · rossolimo: Rossolimo Attack (White) |
| H1 | frenchadv (existing, White) · winawer, frenchclassical (existing, Black) · frenchrubinstein: French Rubinstein · frenchbasics: French Defense for beginners (Black) · frenchtarrasch: Tarrasch against the French (White) |
| H2 | caroclassical, caroadv, scandi (existing, Black) · caroexchange: Caro-Kann against the Exchange and Panov · scandimodern: Scandinavian 2...Nf6 (Black) · caropanov: Panov Attack · antiscandi: Against the Scandinavian (White) |
| I | pirc, alekhine (existing, Black) · modern: Modern Defense · nimzowitschdef: Nimzowitsch Defense 1...Nc6 (Black) · attack150: 150 Attack against the Pirc and Modern · antinimzowitsch: Against 1...Nc6 · antioffbeat: Against offbeat defenses: Owen, St. George, Borg (White) |
| J | london, colle, qg (existing, White) · jobava: Jobava London · stonewall: Stonewall Attack · bdg: Blackmar-Diemer Gambit · torre: Torre Attack (White) |
| K | qgdblack, slav, qga (existing, Black) · semislav: Semi-Slav · tarraschdef: Tarrasch Defense · chigorin: Chigorin Defense · albin: Albin Countergambit (Black) |
| L | nimzo, grunfeld (existing, Black) · qid: Queen's Indian · bogo: Bogo-Indian · oldindian: Old Indian · benko: Benko Gambit (Black) |
| M | dutch, benoni, budapest (existing, Black) · stonewalldutch: Stonewall Dutch · englund: Englund Gambit (Black) · antidutch: Against the Dutch · antibenoni: Against the Benoni · antienglund: Against the Englund Gambit (White) |
| N | english, reti, catalan, trompowsky (existing, White) · kia: King's Indian Attack · bird: Bird Opening · larsen: Nimzo-Larsen Attack 1.b3 (White) |
| O | antilondon: Black against the London and Jobava · antiqp: Black against the Colle, Stonewall, Veresov and other d4 systems · antienglishb: Black against the English · antireti: Black against 1.Nf3 and the King's Indian Attack · antiflank: Black against 1.e3, 1.g3, 1.b3 and the Bird (all Black) |

## Every opening that isn't refuted (Marcus, Dec 28, 2026): all 8 batches done, 175 courses
113 named openings were checked with Stockfish at depth 20 (score from the side that chose the opening, in pawns). A course is worth making when the opening keeps at least -1.2 there. Gambits below -0.7 are marked `"gambit": true` and the notes say what is given up.

**Refuted or close to it, no course:** Grob 1.g4 (-1.3), Halloween (-1.6), Fajarowicz (-1.2), Old Benoni ...e5 (-1.3), Latvian (-1.6), Damiano (-1.9), Borg 1...g5 (-2.0). The answer to them can still be a trap or common mistake in another course.

**Batches**, most-played first. The ids of the finished ones: 1 `antiadvcaro`, `anticaronc3`, `frenchexchange`, `antialekhine`; 2 `carofantasy`, `maxlange`, `antibudapest`, `austrian`, `tartakower`, `symenglish`; 3 `antigrunfeld`, `milnerbarry`, `bowdler`, `barry`, `sicfourknights`, `carond7`, `hungarian`, `frenchburn`; 4 `goring`, `veresov`, `botvinnik`, `samnimzo`, `sicclassical`, `kalashnikov`, `scheveningen`, `openruy`, `birddefense`; 5 `rosentreter`, `urusov`, `belgrade`, `frenchwing`, `sicwing`, `ruyclassical`, `schliemann`, `ruysteinitz`, `arkhangelsk`, `smyslovruy`; 6 `polish`, `vangeet`, `g3opening`, `mieses`, `saragossa`, `chebanenko`, `qgdvienna`, `noteboom`, `schara`, `schlechter`, `qgdaustrian`; 7 `blumenfeld`, `keresdef`, `tango`, `owen`, `okelly`, `bishopsgambit`, `cochrane`, `classicaldutch`, `englishdef`, `nimzosicilian`, `pinsicilian`; 8 `hippo`, `botvinnikslav`, `averbakh`, `pterodactyl`, `baltic`, `marshalldef`, `bronsteinlarsen`, `gurgenidze`, `lion`, `czechpirc`, `wade`, `elephant`, `snakebenoni`, `czechbenoni`, `polishdef`, `stgeorge`. Read every note and test the closing advice with the engine before adding a course: each finished draft so far had 15 to 25 wrong or empty claims that `check` can't see.

How to work: Two courses per agent, `check --engine 16` must say OK, then `py src/tools/slips.py <ids>` for common mistakes and `optools.py build`.

| Batch | White | Black |
|---|---|---|
| 1 (done) | Caro-Kann Advance · Caro-Kann Classical and Two Knights · French Exchange · against the Alekhine (Four Pawns) | |
| 2 (done) | Caro-Kann Fantasy · Max Lange · against the Budapest · Austrian Attack against the Pirc | QGD Tartakower and Cambridge Springs · Symmetrical English |
| 3 (done) | against the Grunfeld (Exchange) · Milner-Barry Gambit · Bowdler Attack 2.Bc4 · Barry Attack | Sicilian Four Knights · Caro-Kann ...Nd7 · Hungarian Defense · French Burn and McCutcheon |
| 4 (done) | Goring Gambit · Veresov · Botvinnik English · Samisch against the Nimzo | Sicilian Classical · Kalashnikov · Scheveningen · Open Ruy Lopez · Bird's Defense |
| 5 (done) | Rosentreter · Urusov · Belgrade · French Wing · Sicilian Wing | Classical Ruy · Schliemann · Modern Steinitz · Arkhangelsk · Smyslov ...g6 |
| 6 (done) | Polish 1.b4 · 1.g3 · Van Geet 1.Nc3 · Saragossa 1.c3 · 1.d3 | Vienna QGD · Noteboom · Chebanenko · Schlechter · Austrian 2...c5 · Hennig-Schara |
| 7 (done) | Bishop's Gambit · Cochrane | Keres 1...e6 2...Bb4+ · Tango · Classical Dutch · Blumenfeld · English Defense · Owen · O'Kelly · Nimzowitsch Sicilian · Pin |
| 8 (done) | | Hippopotamus · Botvinnik Semi-Slav · Averbakh ...Nc6 · Pterodactyl · Baltic · Marshall 2...Nf6 · Bronstein-Larsen · Gurgenidze · Lion · Czech Pirc · Wade · Elephant · Snake Benoni · Czech Benoni · Polish 1...b5 · St. George |

Already covered inside another course: Exchange Ruy, Vienna Gambit, From's Gambit, Moscow, KIA against the French, Colle-Zukertort, Carlsbad, Samisch King's Indian, Hyperaccelerated Dragon, Icelandic, Portuguese, Meran, Leningrad, Semi-Tarrasch, Ragozin, Lasker, Neo-Grunfeld, Hanham.
