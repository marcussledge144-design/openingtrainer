# Prompt 16: Play endgames out against the engine (NOT RUN YET)

Why: endgame lessons are puzzles today. Club players (1000–2000, our wider audience since Dec 18) need to *convert* a won ending and *hold* a drawn one against real resistance. This is the smallest of the three pre-launch features (Prompts 16–18), about a day.

Read first: CLAUDE.md, docs/ARCHITECTURE.md (wrapper pattern, scope gotcha), docs/LEARN.md, DESIGN.md.

## What exists (checked Dec 18; line numbers in src/template.html, re-check before editing)
- `playOpen(fen, o)` (~1793) starts Play from here: options `col`, `str` ("gentle" / "matched" / "full", default `ot_plstr`), `goal`, `conv`, `pre`, `from`. Engine moves via `plEngine` (~1813); strength from `plMatched()` / `plCfg()` (~1791–1792).
- `plEnd()` (~1806) detects mate, stalemate, threefold, insufficient material, 50-move rule. Convert mode (`PL.conv`) ends after 10 moves held at +5 (~1824). Resign ~1837; "Try again" / "Review this game" ~1840–1847.
- Lessons already show a "Play from here" button on any position with two kings (`bPlayable` / `bPlayRender`, `[data-bplay]` ~4095–4102). It sets `BZ.paused=true`, but **nothing reads `BZ.paused`**, `#yBack` goes home unless `from==="leaks"` (~1833), and no result returns to the lesson. Fix this as part of the feature.
- Endgame theme lessons (`rookEndgame`, `pawnEndgame`, `bishopEndgame`, `knightEndgame`, `queenEndgame`, `queenRookEndgame`, `endgame`, `zugzwang`) are puzzles from `puzzles/<id>.json` via `poolForBase` (~2652). KQ/KR mates are mini-game drills (`ckDrill` ~4245, engine depth 6).

## Build
1. **"Play it out" after an endgame puzzle.** When a puzzle in an endgame-theme lesson is solved, offer "Play it out": continue from the final position against the engine at full strength. Goal text says what winning means ("Win it", or "Hold the draw" when the engine eval at the start is within ±0.5).
2. **Result rules:** win = checkmate, or a convert-style finish (engine resigns when you hold +5 for 10 moves, reuse `PL.conv`). Hold = draw by any rule, or 40 moves without dropping below -1. Loss otherwise. Show a short coach line on the result (friendly, plain).
3. **Return to the lesson.** "Back to lesson" returns to the same Learn lesson and puzzle, with `BZ` state intact (use or replace `BZ.paused` properly). This also fixes the existing "Play from here" button, which currently strands people on Home.
4. **Endgame practice set.** A small "Endgame practice" entry (inside Learn, near the endgame levels, and on Home for players 1000+) with 20–30 classic positions to play out: Lucena, Philidor, opposition, outside passed pawn, R+P vs R, Q vs P on the 7th, B+N mate (stretch), wrong-colored bishop. Store FENs in `curriculum.js` `GAMES` (new set). Track bests in a new key `ot_endg` = `{posId: {best:"win"|"hold"|"loss", moves:n}}` (syncs automatically via `snapLocal`; keep it small).
5. **Stars:** a played-out win/hold counts toward the lesson the same way an extra solved puzzle does, never replaces the required puzzles (don't change `need`).

## Rules
- No `alert()`/`confirm()`. Wrap globals at the end of the file, not the originals (many are reassigned in IIFEs). Check `BZ.review`, `BZ.check`, `BZ.camp`, `BZ.rated`, `BZ.place`, `BZ.blunder` before touching lesson flow.
- New `ot_*` key needs no migration; don't change the shape of existing keys.
- Tests: add a flow to `tests/smoke.py` (solve an endgame puzzle → Play it out → force a result with test hooks → Back to lesson lands on the same lesson) and an endgame-practice check. Smoke must be 0/0/0 in all 4 configs, plus `tests/p13u.py` and `tests/p13t.py` clean.
- Don't deploy: commit on a branch, show me, then push after I approve. Log what changed in `docs/HISTORY.md`.
