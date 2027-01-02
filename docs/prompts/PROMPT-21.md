# Prompt 21: your games and rating update by themselves

Marcus, Jan 1, 2027: "make the game importing automatic upon opening the app, because sometimes it gives a stale rating."

Read first: CLAUDE.md, docs/ARCHITECTURE.md (scope gotcha), docs/DATA.md, DESIGN.md.

## Goal
Play a game on Chess.com or Lichess, open ChessSplits, and your new rating and games are already there. No button.

## Why the rating went stale (checked in the code, Jan 1)
- The rating was only read when someone opened Review (`cnImport`). The daily plan fetched new games once a day, but never the rating.
- Chess.com's stats page can be hours behind. Every game it hands out carries the rating after that game, so the newest game can be fresher.
- Importing again set the member's Learn level from the rating and dropped what they had gained from puzzles. Run on every opening, that would undo their work each day.

## Build
1. **When:** on opening, once Home is drawn, and on coming back after 5 minutes or more. Members with a linked name only. Never in the middle of a lesson, game, puzzle or review: wait until they're done.
2. **After the account check:** wait for progress from another device to load first (`SYNC_P`), so the import never works from old data.
3. **One import, not two:** use the same import Review uses, so Review opens with the games already listed. The daily plan reuses what was fetched. Opening Review during an import joins it.
4. **Freshest rating:** for Chess.com, if a game ended after the time on the stats page, use that game's rating for that time control. Skip variants.
5. **Whose number wins:** a new rating from real games replaces the number on Home. If it hasn't changed, puzzle gains stay. The Learn level changes only when a new name is linked.
6. **Say where it's from:** one quiet line under the rating: the site, the time control and when it was checked. If the site can't be reached, say so and give the last time it worked. No pop-ups.
7. **Easy on phones:** keep finished months of Chess.com games in memory, skip the work if nothing is new, and check 10 games at most in the background until Review or Your stats is opened.

## Rules
- No change to the shape of an `ot_*` key that needs a migration. Adding `t` (time of the last game) inside `ot_ratings` is fine.
- No `alert()` or `confirm()`. Wrap globals at the end of the file, and check scope first.
- A failed import changes nothing that was already there.

## Done means
- Opening the app with a new game played shows the new rating on Home, and Review lists the game, with no tap.
- The Learn level, puzzle gains and a goal the member set all survive it.
- It holds with the site down, a name that no longer exists, both sites linked, and a slow phone (no freeze over 200 ms at 4x slower).
- `tests/autoimport.py` covers all of this and fails on the version before. Smoke 0/0/0. Screens checked at 390 and 1280, light and dark.
- Don't publish: show Marcus first.
