# Learn (the mountain), built in Prompt 13

## Structure
- `TIERS` (curriculum.js): Trailhead 0–400, Foothills 400–700, Base Camp 700–1000, The Ridge 1000–1300, High Camp 1300–1700, Summit 1700+. Each has `id, name, min, max, sub`.
- `LEVELS2`: 20 levels, 3–4 per tier, named "Base Camp II" etc. 140 lessons total, 6+ per level. Each level `{lv, tier, name, topic, lessons:[...]}`.
- `levels()` is overridden by `buildLevels()` to return the 20 levels in the old shape `[{lv, name, sub, ch:[{name, lessons}]}]` (one chapter per level), so all older code (`curCh`, `openLesson(ci, li)`, spaced review, level checks) still works.

## Lesson specs
- `{ref:"rook", need:8, extra?:"x_castle"}`: reuses an existing BASICS/LEARN lesson by id (so finished lessons stay finished). `need` = items to finish. `extra` = a top-up puzzle file appended to the pool. Old "info" lessons with an extra become puzzle lessons (`wasInfo`).
- Theme lessons: `{id, title, theme, min, max, text, need, timed?}`. Pool = `puzzles/<id>.json`.
- Mini-games (`kind`):
  - `squares`: tap the named square (`g_sq2` is a 60s sprint)
  - route (`stars` with `lo/hi`): knight to the star in the fewest moves; using more than `par` costs the star
  - `checks`: find every check (sets `checks1–3` in `GAMES`)
  - `hunt`: tap every undefended enemy piece (`hunt1–3`)
  - `guard`: save the attacked piece; becomes a task lesson with an accept list (`guard1–2`)
  - `drill`: K+Q or K+R vs K against the engine; `limit` moves max, `par` for 3 stars; stalemate or losing a piece restarts
  - `quiz`: square rule, Yes/No (`sq1–3`; data = `[fen, catches]`)
- `timed`: seconds; finishing late caps stars at 2. Clock shows in the lesson header.
- Custom kinds run through `CK`, a capture-phase click listener on `#bboard`, and the `bNextItem` / `bDraw` wrappers (`ckStart`, `ckTap`, `ckCheck`, `ckDrill`, `ckQuiz`).

## Stars, unlocks, camp checks
- Stars (`ot_stars`): 3 = no misses or hints, 2 = up to 2, 1 = done. Saved on lesson finish in the `bGotOne` wrapper.
- A tier is unlocked if it's the first, the previous camp check is passed, your rating ≥ its min, your current level is in or above it, or you've finished any lesson in it.
- Camp pictures: `peakSVG(t)` draws the same mountain for every camp with the flag at that camp's height. At 1000px and wider, `mtSide()` puts a large mountain with six camp buttons beside the list.
- Starting level: `obLevel()` turns the onboarding answer into a level through `lvFromR` (none 1, some 800, lots 1200). With no saved `ot_lv`, the level follows the rating.
- Camp check (`openCamp(t)`): 12 positions mixed from the tier's puzzle lessons, pass = 10/12 first try. Runs through the old level-check module, which calls `window.__campDone`. Passing sets `ot_camp[t]`, moves you to the next tier's first level, shows the badge and "Share my badge".
- Test out: locked tiers offer the previous tier's camp check.
- `shareTier(t)` draws a 1080×1920 PNG (canvas) and uses the share sheet, or downloads it.

## Map
`mapHTML()` renders an ordered list from Summit (top) down to Trailhead, lessons bottom-up within each level so you climb upward. The current tier starts expanded; every tier, that one included, toggles where you tap it and the page stays put (`mtRedraw()`, `ot_mtopen`). The next lesson has `aria-current="step"` and scrolls into view when you open the tab, not when you toggle a tier.

## Regenerating content
`src/tools/build_learn2.py` writes `curriculum.js` and the lesson puzzle files from the Lichess puzzle CSV (not in the repo). To add a lesson by hand, add a spec to `LEVELS2` and, for theme lessons, a `puzzles/<id>.json` in the format in DATA.md.
