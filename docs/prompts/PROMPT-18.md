# Prompt 18: My repertoire (BUILT Dec 20 on branch prompt-18-repertoire; waiting for Marcus to approve before it goes live)

Why: club players want to drill *their own* openings, not only our courses. Chessbook charges $8/month for this; we include it. About 2–3 days. One of three pre-launch features (Prompts 16–18).

Read first: CLAUDE.md, docs/ARCHITECTURE.md, docs/DATA.md, DESIGN.md.

## What exists (checked Dec 18; line numbers in src/template.html, re-check before editing)
- Courses: `OPENINGS=[{id,name,side,level,style,idea,lines:[{n,m:"SAN ..."}]}]` (src/openings.js). Notes via `WHY["id:lineIndex"][ply]` / `noteFor` (~1344).
- Course flow (~1350–1419): `courseSteps(o)` builds watch → drill per line, then mixes; `NEED=3`; `courseAfterFinish` counts a clean run when `T.mist===0`; `nextMixLine` shuffle bag; "Review all" when done. No date-based spaced repetition yet.
- Trainer: `openTrainer(id)` (~1420) looks up `OPENINGS` by id; `loadLine`, `autoOpp`, `finishLine`, `renderLines`. Globals `T`, `C`. `runStep` is reassigned in the IIFE at ~3595.
- Progress keys are **keyed by line index**: `ot_prog` (`"openingId:lineIndex"`), `ot_course`, `ot_pb` (`"C:id:li"`). User lines get edited and reordered, so **use stable line ids** for repertoire progress.
- Book data: `openings-db.json` (~3,865 `[ECO, name, SAN, score]` lines), `bookLoad()` (~1769) builds `BOOK` by FEN key; Explorer uses `loadDB()` (~2003).
- Imported games are not stored (see Prompt 17); after 17, `ot_gstats` has color, ECO and opening per game.

## Build
1. **Repertoire store** `ot_rep` = `{w:{lines:[{id, n, m:"SAN ...", src:"user|game|course", at}]}, b:{...}}` plus progress `ot_repp` = `{lineId: {streak, best, due, box}}`. Stable ids (short random), never indexes. Both sync via `snapLocal`; keep them compact (cap 200 lines per color, warn kindly at the cap).
2. **Build your lines:** a board editor for White and for Black. Play moves on the board to add a line, branch from any move, rename, delete (with an in-page undo toast, no `confirm()`), and see the opening name and book popularity from `BOOK` / `openings-db.json` at each move. Flag moves that are rare or that the engine (quick `engEval`, depth 10) rates as a mistake, with a plain note, but let the user keep them.
3. **Add lines from elsewhere:** "Add to my repertoire" on any of our course lines, from the Explorer, and from imported games ("You played this as Black in 7 games: save it?"), cutting each at the point where it leaves book or at move 12.
4. **Drill it:** reuse the trainer (`openTrainer` path, `T`, `autoOpp`, `finishLine`) with a repertoire source instead of `OPENINGS`, without breaking course progress. The opponent picks among your branches (weighted toward lines you miss). Add real spaced repetition for repertoire lines: Leitner boxes with due dates (1, 3, 7, 14, 30 days), a "Due today" count on Home, and the existing 3-in-a-row rule for new lines.
5. **Check against your games** (after Prompt 17): "Where you left your repertoire" list from imported games, with a one-tap drill.
6. Import/export as PGN (paste in, copy out) so people can bring lines from Lichess studies or Chessbook. Parse defensively (length cap, legal moves only) and never render PGN text as HTML.

## Rules
- Don't change the shape of `ot_prog`, `ot_course`, `ot_pb`; course progress must keep working untouched. No `alert()`/`confirm()`. Wrap globals at the end of the file; `runStep` is already reassigned in an IIFE.
- Synced blob size: test with 200 lines per color and keep `JSON.stringify(snapLocal()).length` under ~150 KB together with Prompt 17's data.
- Tests: create lines with test hooks, branch, rename, delete/undo, drill one to 3 clean runs, check due dates move, import/export round-trip, and confirm an existing course still drills. Smoke 0/0/0 in all 4 configs, `p13u` and `p13t` clean.
- Don't deploy: branch, show me, push after I approve. Log it in `docs/HISTORY.md`; document both keys in `docs/DATA.md`.
