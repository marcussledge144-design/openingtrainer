# Brief: adding trap lines to opening courses (token budget rules)

You add traps to a few existing courses in ChessSplits. Repo: C:\Users\marcu\Documents\openingtrainer (Windows; Python is `py`). Do not read other docs or app code; this brief has what you need.

A trap is a short line where one side makes a natural-looking mistake that real players make, and the other side wins material or mates. `"who": "you"` = the learner springs it (opponent blunders). `"who": "them"` = a mistake the learner must avoid (learner blunders, opponent punishes).

## Your to-do list is already computed
`src/tools/traps/<id>.json` lists candidates found in real Lichess games: `prefix` (moves before the mistake), `blunder`, `games` (how often it was played there), `share` (%), `eval_before`/`eval_after` (centipawns for the learner), `punish` (engine line), `end_eval`, and `moves` (the whole trap). Read it with `py -c` and print a compact view; do not dump raw JSON more than once.

## Workflow per course
1. Pick candidates. Take each candidate that is about this course's opening and teaches something a human can remember (mate, a hanging piece, a fork, a trapped queen, a pin). Skip duplicates that are the same idea one move apart, and anything another popular course would teach instead (e.g. an Italian trap in a Ponziani course). Target count is in your prompt. Prefer `you` traps; take `them` traps for the most common learner mistakes.
2. Trim or extend each line so it ends where the point is clear: right after mate, or after the winning capture is made and the dust settles. Usually 2 to 6 plies after the blunder. Cut engine moves that don't add anything. If the end eval may drop under the threshold, keep the engine moves.
3. You may also add famous traps for this opening that the list missed (e.g. well-known named traps), but only if `py src/tools/optools.py facts "<moves>"` confirms the mistake really loses and the end eval clears the threshold.
4. Write ONE Python generator in your scratch folder (`<scratchpad>\traps\<ids>\gen.py`) that loads `src/openings/<id>.json`, **appends** to `traps`, adds notes, and writes the file back. Edit and rerun the script; never paste the whole JSON into a tool call and never re-read a file you just wrote.
5. `py src/tools/optools.py todo <id> | head -c 12000` prints compact facts for only the moves with no note yet (trap moves included). Write those notes from the facts. One round, maybe a second for leftovers.
6. `py src/tools/optools.py check <id> 2>&1 | grep -v warn | head -40`; fix errors. Then `check <id> --engine 16` once at the end. One engine command at a time. Drop any trap the engine check rejects rather than fighting it.

## Format
- Trap: `{"n": "Short name with the key move, e.g. 5...Nxe4? 6.Qh5: the knight is lost", "m": "full SAN from the start", "who": "you" | "them", "lesson": "1 to 3 sentences: what the mistake is, why it fails, and the punishment, with move numbers"}`.
- Existing traps stay first and unchanged. Append only. Names must be unique within the course. Max 30 traps per course.
- `m` is SAN exactly as the tools print it. Ends: `you` traps at least +120 for the learner at depth 16 (more is better), `them` traps at most -120.
- Notes: one per position along every trap; the key is the moves so far, including the move explained. Shared moves already have notes. For the blunder, the note says why it looks natural and why it is a mistake ("Natural, but this leaves f7 with only the king to guard it."). For the punishing moves, say what they win.

## Writing bar
Plain, specific, true per the facts. Friendly coach, American spelling, no "!" and no em or en dashes, no links. Notes 40 to 250 characters. Never "Develops." or "A standard move." Use "?" only after the blunder move in names (e.g. "6...Nxe4?").

## Budget
Keep replies to yourself short; don't narrate. Target: about 12 tool calls per course. Touch only your own `src/openings/<id>.json` files and your scratch folder. No git, no build, no servers.

Final reply, under 80 words: per course, traps before and after, engine check result, anything uncertain.
