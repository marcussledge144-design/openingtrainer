# Brief: expanding opening courses (token budget rules)

You add lines to a few existing courses in ChessSplits so each course covers every realistic reply. Repo: C:\Users\marcu\Documents\openingtrainer (Windows; Python is `py`). Do not read other docs or app code; this brief has what you need.

## Workflow per course
1. `py src/tools/optools.py gaps <id>` lists the opponent replies (played 5%+ of the time in real games) that no line covers yet, and named variations one move off your lines. That list is your to-do list.
2. Write ONE Python generator in your scratch folder (`<scratchpad>\expand\<ids>\gen.py`). It loads `src/openings/<id>.json`, **appends** new lines to `lines`, adds notes, and writes the file back. Edit and rerun the script; never paste the whole JSON into a tool call and never re-read a file you just wrote.
3. For each gap, add one line: the gap's moves, then good play for both sides until the plan is clear. Main systems go 20 to 30 plies. A bad or offbeat reply gets a short "punish it" line that stops once your advantage is clear (end on your move, eval clearly in your favor). Use `tree "<moves>"` only where you need to know the most played continuation (a few calls per course), and pick your own moves from the engine's best move.
4. Skip a gap if it transposes into an existing line, or it's marked "(taught in course X)" and isn't needed here. Use a named variation only if it's a real main line players meet.
5. After adding lines, run `py src/tools/optools.py todo <id>`. It prints compact facts (eval, best move, captures, checks, what is attacked, what is loose) for **only** the moves that still have no note. Write those notes from the facts. Run it once per round, piped through `head -c 12000` if long.
6. Run `gaps <id>` once more. New lines may open new realistic gaps; cover them the same way (one more round at most).
7. `py src/tools/optools.py check <id> 2>&1 | grep -v warn | head -40`; fix errors in batches. Then `check <id> --engine 16` once, at the end. One engine command at a time.

## Format rules
- New line: `{"id": "<course id>-<short-name>", "n": "Name with move, e.g. 6.Be3 Najdorf: English Attack", "m": "full SAN from the start", "end": "1 to 3 sentences: the plan from the last position"}`. Add `"rare": true` for an offbeat reply and say so in `n` ("Rare: 4.Ng5"). Ids are lowercase with hyphens, unique, never changed.
- Never change, reorder or remove existing lines (progress is saved by line position). Append only.
- `m` is SAN exactly as the tools print it (`O-O`, `Nbd7`, `exd5`, `Qxd8+`). Every line ends on the learner's move (`side` in the file).
- Notes: one per position along every line; the key is the moves so far, including the move explained. Shared moves share one note, so existing notes cover the start of your lines.
- Learner moves may lose at most 70 centipawns at depth 16; the line must not end below -120 for the learner. The checker tells you.

## Writing bar
One or two plain sentences, 40 to 250 characters, saying why: the idea, the threat, what it prepares or prevents. Opponent moves get notes too: what they want and how to react. Every concrete claim must be true per the facts. Friendly coach, American spelling, no "!" and no em or en dashes, no links. Never "Develops." or "A standard move."

## Budget
Keep replies to yourself short; don't narrate. Target: about 15 tool calls per course. Touch only your own `src/openings/<id>.json` files and your scratch folder. No git, no build, no servers.

Final reply, under 100 words: per course, lines before and after, new notes, engine check result, anything uncertain.

## Thin-course pass (only when your prompt says "thin pass")
Game data runs out early in these openings, so `gaps` misses real main lines. Also add the main named variations a club player meets (the "Named variations" list from `gaps`, plus the main systems you know for this opening), each as a line verified by `todo` and the engine. Aim for about 18 to 25 lines for a main opening, about 12 to 16 for a narrow system. Skip anything another course teaches.
