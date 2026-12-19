# The 100 opening courses (Prompt 19)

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
