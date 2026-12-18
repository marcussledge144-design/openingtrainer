# Prompt 17: Stats from your games (NOT RUN YET)

Why: club players want to know *where* they lose: which phase, which openings, and how often the clock beats them. Aimchess charges about $8–10/month for this; we include it. About 2 days. One of three pre-launch features (Prompts 16–18).

Read first: CLAUDE.md, docs/ARCHITECTURE.md, docs/DATA.md, DESIGN.md, and the dataviz skill before drawing any chart.

## What exists (checked Dec 18; line numbers in src/template.html, re-check before editing)
- `cnImport()` (~2278) fetches games by username. **Lichess:** `/api/games/user/{u}?max=50&moves=true&tags=true&clocks=false&evals=false&opening=true` (clocks are OFF). **Chess.com:** last 3 monthly archives as PGN through the `chesscom` edge function (`ccFetch` ~2312); these include `%clk` comments.
- The raw PGN only lands in the `#pgnIn` textarea; **games are not saved**. `grParse` (~1589) keeps `{pgn, col, me, opp, oppElo, myElo, res, opening, tc, date, when, moves, site}`; no ECO code; clocks survive only inside `g.pgn` (chess.js `history()` drops comments).
- Review: `openGameReview` → `grAnalyse` (~1685) runs `engEval(fen,10,1)` per ply into in-memory `GR.an[...]` = `{ev[], loss[], cls[], acc, habits, opening, ...}`; `moveAcc` / `winPct` (~1607–1608). **Nothing per-ply survives a reload**, and only opened games get analysed.
- Saved today: `ot_habits` (last 30 games' habit tags), `ot_blunders`, `ot_ratings`, `ot_bres`, `ot_conv`. `scanBlunders` (~2865) re-evaluates the last 12 games at depth 9.
- Sync: `snapLocal()` pushes every `ot_*` key (except `NOSYNC`) as one jsonb row in `progress`. Keep new data compact.

## Build
1. **Turn Lichess clocks on** in the import URL (`clocks=true`) and parse `%clk` from both sites' PGN with a regex over `g.pgn`. Keep ECO (Lichess `opening=true` and Chess.com headers both have it).
2. **Per-game summary store** `ot_gstats` = `{gameKey: {d:date, s:site, c:color, r:"W|L|D", tc, eco, op:openingName, myElo, oppElo, acc:{o,m,e}, n:plies, tt:bool, cl:[...]?}}`. Phase split: opening = until book ends or move 12, endgame = when both sides have ≤ 13 points of non-pawn material (or queens off and ≤ 1 minor + 1 rook each); middlegame between. `tt` = lost (or blundered the result) with < 10% of base time left. Cap at the last 100 games; drop clock arrays after summarising. Use the same `gameKey` as `ot_habits` (~1738).
3. **Background analysis:** after import, analyse games that have no summary yet, in the background, newest first, at a cheaper depth (8) with a progress line ("Reading your games: 12 of 50"). Pause when the user opens anything engine-heavy; resume later. Never block the UI. Opening a game in review should reuse/fill the same summary.
4. **"Your stats" screen** (from Review, and a card on Home once 10+ games are summarised):
   - Accuracy by phase (three bars with a plain sentence: "You play the opening well and lose it in the endgame").
   - Results by opening, as white and as black (top 6 by games; win/draw/loss; tap one to open that opening in the trainer or, after Prompt 18, add it to your repertoire).
   - Time trouble: share of losses where you were low on time, and your average time left at move 30.
   - Trend: accuracy over the last 30 games.
   - One "what to work on" line that links to the matching Learn level or drill (endgame weak → Endgame practice from Prompt 16; opening weak → the trainer).
5. Keep copy friendly-coach, numbers honest ("based on 23 games"), no gamer-neon. Follow DESIGN.md and the dataviz skill for colors in light and dark.

## Rules
- New keys need no migration; don't change existing key shapes. No `alert()`/`confirm()`. Wrap globals at the end of the file (many review functions are reassigned in the IIFE at ~3638–3798; `grCoachPanel` etc. can't be called from outside).
- Watch the synced blob size: check `JSON.stringify(snapLocal()).length` with 100 summaries and keep it under ~150 KB.
- Tests: import a fixture PGN set (both sites, with clocks) via test hooks, run the summary on 3–5 games, assert phases/clock parsing, and render the stats screen in all 4 smoke configs. Smoke 0/0/0, `p13u` and `p13t` clean.
- Don't deploy: branch, show me, push after I approve. Log it in `docs/HISTORY.md` and document `ot_gstats` in `docs/DATA.md`.
