# Architecture

How ChessSplits is put together. Written Dec 17, 2026 from the code at commit after Prompt 13. Line numbers drift; search for the names instead.

## The big picture

- **One static page.** No framework, no server rendering. `src/build.py` stitches `src/template.html` + data files + chess.js into `index.html`, which Cloudflare serves at chesssplits.com (see HOSTING-MOVE.md). (PRODUCT.md still says "no build step"; that was true before the source moved into `src/`. There is now a one-command build.)
- **Everything runs in the browser:** chess rules (chess.js), engine analysis (Stockfish WASM in `engine/`, run in a Web Worker), game import from Lichess/Chess.com by username, puzzle selection, ratings, spaced review.
- **Progress lives in `localStorage`** (keys starting `ot_`, see DATA.md). When signed in, the whole `ot_` set is synced to Supabase as one JSON blob (`progress.data`).
- **Two devices, one account** (`syncTake`, `syncPush`, `syncCheck`): a save names the copy it was based on (`updated_at=eq.…`). If another device saved first, no row changes, so the app loads that copy, combines it with this device's (`MERGE` says how for each key) and saves again. Coming back to the app checks for a newer copy and redraws Home without a reload. On the iPhone, the app's own `pause` and `resume` signals also do this (`syncAway`, `syncBack`), because an app can stay in memory for days. A new `ot_*` key that both devices can add to needs a line in `MERGE`; otherwise this device's value wins.
- **Automatic import** (Prompt 21; `aiRun`, `cnImport({s,u})`, `cnRun`, `CNI`): on opening, and on coming back after 5 minutes, the linked name's games and rating are imported once Home is idle. Review, the daily plan and this share one import. `rateTake` replaces the Home number only when the official rating has changed, and never moves the Learn level. `leaksWarm` does the heavy reading in short steps; `gameRead` remembers each game, so treat its answer as read-only. Off in `test.html` unless `window.__AI_AUTO` is set.
- **Payments:** Stripe Payment Links (live since Dec 27, 2026). Stripe calls the `stripe-webhook` edge function, which sets `profiles.pro`. The app reads `profiles.pro` after sign-in (`proPull`). See BACKEND.md.

## The file `src/template.html` (about 4,600 lines)

Order inside the file:

1. `<head>`, then CSS. CSS has grown in layers; later blocks override earlier ones. Main CSS blocks, in order:
   - base styles, then `WORLD: speedrun splits` (the older dark "splits" look: gold = personal best, green = ahead)
   - `finish-review fixes`, `TYPE PASS` (type scale)
   - `WORLD: The climb` (the current light theme: Rubik, ink actions, green = progress; dark kept behind `data-theme="dark"`)
   - `Feel (Emil Kowalski's design-engineering rules)` (press states, easing, reduced motion)
   - `review round 1 fixes`, `Prompt 11` (ladder list, skills results, weekly plan), `Prompt 12 Part B`, `review round 2`, `Prompt 13: the Learn mountain`
   When changing a style, search for the selector from the bottom up: the last matching rule usually wins.
2. HTML for every screen (all present at once; `showTab(name)` hides the others) plus modals (onboarding, trial intro / paywall, account, lesson intro `#lintro`).
3. `<!--CHESSJS-->` and `<!--DATA-->` placeholders the build fills.
4. The main script: one big `(function(){ ... })();` that holds almost all app code. **Feature modules are appended at the end of it** (Prompt 11, 13 blocks).

### Scope gotcha (important)
A few modules are wrapped in their own nested `(function(){ ... })();` inside the main one: the spaced-review + level-check module (`rlAll`, `rlOk`, `checkItems`, `checkDone`, `openLevelCheck`, `passMark`), and a couple of one-liners. Functions defined inside those are **not visible** from code appended at the end of the main script. Reassigning them from outside silently creates a new variable instead of overriding. That's why `checkDone` hands off to `window.__campDone` and the module exports `window.__lc = {rlOk, passMark}`. Check which scope a function lives in before wrapping it.

### The wrapper pattern
Later features change earlier behaviour by wrapping functions, e.g.
```js
var bGotOne13=bGotOne; bGotOne=function(t){ ...extra...; bGotOne13(t) };
```
Prompt 14 Phase 2 (Dec 18) flattened most of these. `bMsg`, `bHead`, `placeResult`, `bNextItem`, `blunderResult`, `intro` and `outro` are now single functions. `poolFor`, `openLesson` and `openSkills` call an explicit `xxxBase` (the older version). `bDraw`, `bGotOne` and `grDraw` have one wrapper each (`xxxPrev`) that calls named steps in order (`blunderWeekNote`, `grCoachPanel`). `homeRender` keeps its wrappers (the Prompt 11 one must run before Home's first paint at load), but their bodies are now the named steps `homePlanCards` and `homeTierName`. What is still wrapped, and why, is in `PONYTAIL-DEBT.md`. For new behaviour, prefer adding to the function itself; if a nested-block wrapper is in the way, wrap once and name the saved original `xxxPrev`.

## Screens (tab ids)

`showTab(id)` switches screens. Ids are old; labels are what users see.

| id | Label / screen | Main functions |
|---|---|---|
| `home` | Home: rating ladder ("the climb"), Continue button, rows for Learn, Today's 10, Puzzles, Review, Practice, Goal planner, Today's plan card (`#weekPlan`) | `homeRender`, `climbHTML`, `homeTiles`, `dailyCard`, `planCardHTML`, `basicsHomeCard` |
| `basics` | Learn: the mountain map (6 tiers, 20 levels), lessons, mini-games, camp checks | `basicsList`, `mapHTML`, `openLesson`, `bNextItem`, `bDraw`, `bGotOne`, `openCamp` (see LEARN.md) |
| `puzzles` | Puzzles: rated puzzles (Glicko-style rating), daily famous-game puzzle, themes | `openRated`, `ratedNext`, `r2Load`, `r2Pick`, `puzRate`, `g2get/g2upd`, `thStats` |
| `openings` | Practice: 100+ opening courses (37 inline in `openings.js`, the rest and all deeper lines from `openings/catalog.json`), grouped by side and family. Tapping one opens the simple lesson (`#trainer.ol`): arrow and reason, then once from memory; lines, traps, common mistakes and plans are lessons in one list (`docs/prompts/OPENING-LESSON.md`) | `openTrainer` → `olOpen`; state `OL`; phases `see`, `ask`, `mem`, `watch`, `slip`, `page`, `end`; `olLessons`, `olGo`, `olRun`, `olPaint`, `olMove`, `olHint`, `olEnd`, `olGrade` (spaced review), `olLast` (Home's Continue), `bdGuide` (the arrow), `explainWrong`; Prompt 19: `opCatalog`, `opContent`, `opMerge`, `opRenderList`, `noteFor` (prefix notes first, then the old `WHY`). `runStep`, `courseTry`, `drawCourse` and `finishLine` are empty here and filled in by My repertoire. Test hook: `window.__ol` |
| `rep` | My repertoire (Prompt 18): build your own lines on a board for White and Black, branch, rename, delete with undo, PGN import/export, lines from games, the Explorer and courses; drills reuse the trainer with `T.o._rep` and Leitner spaced review | `rpShow`, `rpRender`, `rpAdd`, `rpOpen`, `rpStep`, `rpFinish`, `rpGrade`, `rpLeft`, `rpSugs`, `rpImport`, `rpExport`; wrappers on `runStep`, `finishLine`, `drawCourse`, `renderLines`, `courseTry`, `autoOpp`, `tryMove`, `noteFor`, `learnStep` only act while `T.o._rep` is set |
| `explorer` | Explorer: opening tree from `openings-db.json` | `initExplorer`, `loadDB`, `xRender`, `xTryMove` |
| `play` | Play from here: play any position against the engine | `playOpen`, `plEngine`, `plDraw`, `bPlayable`, `grPlayEnsure` |
| `leaks` | Review your games: import by username, opening leaks, guided game review with eval bar, badges (Brilliant/Great/Miss), retry the key moment, blunder habits | `cnImport`, `runLeaks`, `openGameReview`, `grAnalyse`, `grBadge`, `grHeadline`, `rtOn` (retry), `habitsFor`, `scanBlunders` |
| `goal` | Rating goal planner: goal rating, weeks, Begin Training next step | `runGoal`, `drawPlan`, `nextStep`, `doStep` |
| `skills` | Skills test results: radar vs typical shape for your rating, weak areas | `openSkills`, `radarSVG`, `skillRows` |

Other flows:
- **Onboarding** (`openOnboard`, `obSteps`, `obFinish`): piece style, level, goal, minutes a day, optional skills test, then the trial intro.
- **Trial intro / paywall** (`openTrialIntro`, `goCheckout`, `payLink`): hard paywall. Card up front, 7-day trial (14 with a creator code). `lockApp` / `unlockApp`.
- **Account** (`acctOpen`, `oauthGo`, `syncBoot`, `syncPush/Pull`, `wipeLocal`): password, emailed code (OTP), Google, or Apple (iPhone app only) through Supabase Auth. `ACCT.step` is `email` (`ACCT.mode` `in` or `up`), `code` or `newpw`. A new password is saved only after the emailed code is checked (`create`, `forgot`), and every route ends in `acctIn()`, which loads the account's progress before this device saves anything. While a forgotten password is being replaced, the session waits in `ACCT.hold` and isn't stored yet, so nothing syncs. Test: `tests/signin.py`.
- **Skills test** (`openDiag`, `diagNext`, `diagResult`, `diagPerf`): mixed puzzles by area, rating estimate per area.
- **Today's plan and Today's 10** (`dpCardHTML`, `dpMix`, `openDaily`, `dailyState`; the `dp*` block at the end of the main script): always 10 positions from yesterday's games, common mistakes and puzzles. `dpCheck` fetches a linked account's games once a day, `dpPush` puts them at the front of the background analysis (`GST.q`), `gstBuild` hands each result to `dpMoments`, and `dpFinish` re-checks the worst moments and saves up to 3 to `ot_blunders`. The reasons are in `docs/research/DAILY-PLAN.md`.
- **Blunder training** (`openBlunders`, `blunders`, `BOX_DAYS`): your own mistakes from imported games, Leitner boxes 0/1/3/7/14/30 days.
- **Weekly mix** (`planMix`, `planToday`, `planBars`; a fold-out on the plan card, and the whole card on the free skills-test result through `planCardHTML`): minutes split across Learn / puzzles / review / practice by rating band.
- **Coach voice** (`speak`, `voToggle`): browser speech for coach lines.
- **Splits / personal bests** (`splitResult`, `pbGet`): timing per lesson shown like speedrun splits.
- **Board input shared by every board:** boards are drawn with `boardHTML` into `innerHTML`, and each screen has its own click handler. Two document-level modules sit on top: drag-and-drop (replays a drag as two taps) and Prompt 20D marks/arrows/premoves (`bdOpt`, overlay `svg.bd-ov` redrawn by a MutationObserver after each render; premoves are saved while the other side is to move and replayed as taps; per-board side-to-move comes from its `adapt()` table). A new interactive board only needs its id added to their board lists.
- **Small still boards** (`mbHTML(fen,opts)`, `mbLine`, `mbOpening(id)`): non-interactive positions for cards. Put `data-mb` on a placeholder and `mbFill()` draws it when it scrolls into view. `opCardHTML(o,meta,foot)` is the one opening card used by the starter list, the opening list and My repertoire. Keep them out of tap handlers: they aren't `.board`.

## Engine

`engEval(fen, depth, multipv)` returns a promise of lines `[{move:"e2e4", cp, mate, pv}]`. One Stockfish worker, queued. Used by review analysis, Play from here, endgame drills (Learn), and "why was that wrong" explanations.

## Ratings and levels

- `curRating()` = best known rating (imported, skills test, or puzzle rating). `hiddenR()` hidden estimate. `prate()` puzzle rating.
- `lvFromR(r)` maps a rating to a Learn level (1–20) by tier band. `applyRating(r)` sets rating, level and goal defaults.
- Home ladder rungs = tier starts (400/700/1000/1300/1700) plus your goal.

## Loading
The newest styles (`<style id="climb">`) are at the end of the file, after the scripts. `html.boot` (set in the head, light or dark from `ot_setup`) hides the body behind a plain page with the pawn until `DOMContentLoaded`, then `__bootDone()` shows it. It also lets go after 8 seconds if something fails. `tests/home.py` checks that nothing jumps on a slow phone.

## Build output
`index.html` ~780 KB (all code + inlined data). Puzzles and the engine load on demand.

## Code map (Prompt 14, Phase 1, Dec 18, 2026)

Checked against the source: every function named in this file still exists in `src/template.html`.

**Wrapper chains** before Phase 2 (`var xN=x; x=function(){...}`): `bGotOne` x4, `homeRender` x3, `openGameReview`/`grSummary`/`grDraw`/`basicsList`/`bHead`/`bDraw` x2, nine others x1. After Phase 2: 14 layers removed; what is left crosses nested blocks and is listed in `PONYTAIL-DEBT.md`.

**What talks to the outside world** (all from the browser; no third-party `<script>` tags are loaded):
- `yjrdzbxigktpqspdiqzm.supabase.co`: auth, `profiles`, `progress`, and the `chesscom` / `delete-account` functions.
- `lichess.org` (public game export API), `api.chess.com` via the `chesscom` proxy.
- `buy.stripe.com` Payment Links and `billing.stripe.com` customer portal (links only, no Stripe.js).
- Same-origin fetches: `puzzles/*.json`, `openings-db.json`, `engine/` (Stockfish worker), `fonts/`.

**Where data lives:** progress in `localStorage` (`ot_*`, see DATA.md), mirrored to `progress.data` when signed in. Pro status: `profiles.pro` (server, set only by the Stripe webhook) copied into `ot_pro` (device). Payment: Stripe Payment Link carrying `client_reference_id` = Supabase user id → `stripe-webhook` → `profiles`.

**Odd file:** `supabase/functions/null/index.ts` holds only the text `null`. It looks like a copy mistake, not a deployed function. Check the Supabase dashboard before deleting it.
