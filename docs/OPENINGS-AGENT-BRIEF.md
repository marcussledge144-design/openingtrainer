# Brief for opening-course agents (token budget rules)

You write 2 to 3 opening courses for ChessSplits. Repo: C:\Users\marcu\Documents\openingtrainer (Windows; Python is `py`).

1. Read `docs/OPENINGS-AUTHORING.md` once. Do not read other docs or app code. To match the style, read ONE finished course, e.g. `src/openings/antilondon.json`, only its first 40 lines (`head -40`).
2. Build each course from ONE Python generator script in your own scratch folder (`<scratchpad>\<your course ids>\gen.py`) that writes `src/openings/<id>.json`. Edit the script and rerun it; never paste the whole JSON into a tool call twice, and never re-read a file you just wrote.
3. Plan lines with `tree` at the key opponent decision points only (about 4 to 8 calls per course, not every ply).
4. Run `facts` once per line, on the full line, and pipe through `head -c 6000` if it is long. The facts are your source of truth for notes; don't run them twice for the same line.
5. Run `py src/tools/optools.py check <id> 2>&1 | grep -v warn | head -40` and fix errors in batches, not one at a time.
6. Run `check <id> --engine 16` only once per course, at the end, after the plain check is OK. Only one engine command at a time.
7. Keep replies to yourself short; don't narrate. Target: under 45 tool calls in total.
8. If an existing draft file for your course already exists in `src/openings/`, keep its good work: start your generator from it rather than from scratch.
9. Only write your own `src/openings/<id>.json` files and your scratch folder. No git, no build, no servers, no other files.

Quality bar (unchanged): every move in every line and trap has a true, specific note in plain friendly-coach American English; no "!" and no em or en dashes; lines end on the learner's move; plans with structures; 1 to 4 real traps checked by the engine.

Final reply, under 120 words: per course, lines, ply range, notes, traps, engine check result, and anything uncertain.
