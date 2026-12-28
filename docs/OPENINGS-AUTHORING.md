# Writing an opening course (Prompt 19)

Every opening course in ChessSplits is one JSON file: `src/openings/<id>.json`. `py src/tools/optools.py build` compiles them into `openings/catalog.json` (the lines, loaded once) and `openings/<id>.json` (notes, plans, traps, loaded when the course opens). The 37 original courses stay inline in `src/openings.js`; their file here *extends* them.

Audience: players from their first games up to about 2000 ("from your first move to 2000"). Most are 600 to 1600 and arrive from TikTok. Write for them.

## Tools (run from the repo root)
- `py src/tools/optools.py skeleton <id>`: starts the file. For an existing course it copies the lines and the old notes.
- `py src/tools/optools.py tree "e4 e5 Nf3"`: what real players reply here (Lichess, Nov 2026, 645k games; one table for 600 to 2000, one for 1800 to 2400).
- `py src/tools/optools.py facts "e4 e5 Nf3 Nc6 Bc4" --depth 14`: for every move, the engine eval and best move, captures, checks, what the moved piece attacks, loose pieces, popularity, and the opening name. **Write notes from these facts.** Don't claim a threat, a hanging piece or "wins a pawn" unless the facts or the engine line show it.
- `py src/tools/optools.py check <id>`: schema, legality, note coverage, wording, Lichess names, rare replies. Must say OK.
- `py src/tools/optools.py check <id> --engine 16`: also checks every learner move with Stockfish (loss over 70 centipawns fails) and that the line doesn't end clearly worse for the learner. Must say OK before you finish.

## File format
```json
{
 "id": "kid",
 "existing": true,
 "name": "King's Indian Defense",
 "side": "black",
 "level": "Advanced",
 "style": "Counterattack",
 "idea": "One or two plain sentences: the whole opening in a nutshell.",
 "family": "King's Indian Defense",
 "eco": ["E60-E99"],
 "lichess": ["King's Indian Defense"],
 "lines": [
  {"id": "kid-mdp-ne1", "n": "Mar del Plata: 9.Ne1", "m": "d4 Nf6 c4 g6 ...", "end": "What to aim for from the last position, 1 to 3 sentences."},
  {"id": "kid-four-pawns", "n": "Four Pawns Attack", "m": "...", "end": "...", "gambit": false, "rare": false}
 ],
 "notes": {
  "d4": "Note for White's first move.",
  "d4 Nf6": "Note for Black's reply.",
  "d4 Nf6 c4": "..."
 },
 "plans": {
  "summary": "Two or three sentences: what each side wants.",
  "bullets": ["3 to 7 short bullets: plans, piece routes, pawn breaks, when to choose what."],
  "structures": [{"name": "Closed center (d5 chain)", "m": "SAN moves from the start that reach it", "text": "What the structure means for both sides."}]
 },
 "traps": [
  {"n": "Short name", "m": "SAN moves from the start", "who": "you", "lesson": "One or two sentences on the idea, so they can use it (who: you) or avoid it (who: them)."}
 ]
}
```
- `side` is the side the learner plays. `level` is Beginner, Intermediate or Advanced.
- `lichess`: exact names from `openings-db.json` (a family like "Caro-Kann Defense" or a "Family: Variation" name). These link a player's own games to the course, so list every name a game in this course would get.
- `eco`: ECO codes or ranges, for example `["B12"]` or `["C60-C99"]`.
- Line `id`: `<course id>-<short-name>`, lowercase with hyphens, unique across all courses, and never changed once written.
- `m`: moves in SAN from the starting position, separated by single spaces, written exactly as `facts` prints them (`O-O`, `Nbd7`, `exd5`, `Qxd8+`).
- `notes`: one note for **every** position along every line and trap. The key is the moves so far, including the move the note explains. Lines that share moves share notes, so write each once.
- `end`: shown right after "Line learned." while the final position is still on the board, so it must be about THAT position, not the opening in general. Say what to do next and why, 70 to 170 characters: which piece still has to come out and where, which pawn push, which weak pawn or open file. Never advise something already done ("castle" after castling, "play Bd3" with a bishop on d3), never name a piece on a square it isn't on, and only the learner's own moves are advice.
- `py src/tools/notecheck.py <id>` checks endings, traps and notes against the board (material, castling, whose move, open files, passed pawns). Fix every real finding. Notes start with a verb or an idea, never with the move number.

## Existing courses (the 37 in src/openings.js)
- Keep every existing line, in order, with the same `n`. Users' progress is stored by line position.
- You may **deepen** an existing line by adding moves at the end: the new `m` must start with the old `m` exactly.
- Add new lines **after** the existing ones only.
- Old notes are copied in by `skeleton`. Many are short or generic; rewrite those to the bar below.

## What a course needs
- **Lines**: 6 to 12 for a big opening, 4 to 8 for a small one or a gambit. Cover what the learner will actually meet: use `tree` at every opponent move and follow the replies played in at least about 10% of games at 600 to 2000, plus the main book move at 1800 to 2400. A line that follows a rare reply gets `"rare": true` and says why in its name ("Rare: 4.Ng5").
- **Depth**: most lines reach move 12 to 18 (24 to 36 plies) and stop at a position where the plan is clear. Gambits and trappy sidelines can be shorter. Every line ends on the learner's move.
- **Soundness**: every learner move holds up in the engine check at depth 16 (loss of 70 centipawns or less) unless the line is a known gambit marked `"gambit": true`, with notes that say plainly what is given up and why.
- **Plans**: a summary, 3 to 7 bullets, and 1 to 3 key pawn structures.
- **Move numbers** in line names, trap titles and lessons must be the real ones (1.e4 c6 2.d4 d5 3.e5 Bf5 4.Nf3, not 6.Nf3). `check` fails on a wrong one. Say "half-open" when the other side still has a pawn on the file.
- **Traps**: 1 to 4 real traps from this opening, checked with `facts` (the engine must agree the trap wins material or mates). No invented "famous" traps.

## The writing bar for notes
- One or two plain sentences, 40 to 250 characters. Say **why**: the idea, the threat, what it prepares or prevents, what the opponent wants. Never "Develops.", "A standard move." or "A normal move."
- Opponent moves get notes too: what they want, and how you react ("White grabs space; now ...c5 or ...e5 hits the center").
- Every concrete claim must be true in that position: threats, attacks, hanging pieces, "wins a pawn", "this is a mistake". Check with `facts`.
- The slips reviewers keep finding, so check these yourself: "defends" or "guards" when the piece can't reach the square; "pins" when another piece stands in between; "open file" with a pawn on it; "wins a pawn" when material is level; "the last minor piece" when one is still at home; "isolated" with a neighbor pawn; advice in the ending that loses a piece one move later (play it out with `facts`).
- Explain chess words the first time they appear in a course ("fianchetto: the bishop goes to g7, behind the pawn").
- Friendly coach. American spelling. No exclamation marks, no gamer words, no em dashes or en dashes (use commas, periods or colons).
- Write moves as SAN with the move number when it helps: "9.Ne1", "...f5".
- No links, and don't send people to other sites' lessons. Famous games can be mentioned as plain facts only.
- Don't quote books or websites. Write in your own words.

## Common mistakes
`py src/tools/slips.py <ids>` finds them after a course is done, so you don't write them. It only looks at positions someone following the course can reach. Run it again whenever a course's lines change, then `optools.py build`. If it finds nothing, try `--loose`; some openings have none, and then the lesson leaves that chapter out.

## When you're done
`check <id> --engine 16` says OK for every course you own. Touch only your own `src/openings/<id>.json` files: no git, no build, no other files.
