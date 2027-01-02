# Testing

Needs Python 3 with Playwright (`pip install playwright && playwright install chromium`).

```
python3 src/build.py          # index.html
python3 tests/mktest2.py      # test.html = index.html + test hooks (git-ignored)
python3 -m http.server 8765   # from the repo root, leave running
python3 tests/smoke.py        # or --quick, --only=phone-light, --flows=<name>
python3 tests/p13u.py         # Learn mini-games, camp check, badge
python3 tests/p13t.py         # 20 levels, 6+ lessons each, every pool >= need, migration
python3 tests/p17data.py 8765 # game summaries and skill shape from imported games
python3 tests/migrate.py 8765 # old-shape saves migrate once and keep progress; a broken save (bad JSON, wrong types) does not crash
python3 tests/launch.py 8765  # free skills test with no card, results show level + weekly plan + Start your free week; refund rule and support address on the paywall; yearly default
- `tests/p20.py`: Prompt 20 checks. Part A: every button works on the first tap on a touch phone (King's Indian course), and no click handler reads `e.target.id` (use `eid(e)`). Part B: in game review the board and the whole coach note are visible together at every step (375x667 and 1280x800), and the same for the lesson screen (Today's 10, at the start and after a wrong move). In CI.
- `tests/p20d.py`: Prompt 20D. Right-click ring, Shift+right-drag arrow, left-click clears, marks never count as moves, a premove played after the scripted reply (Italian drill) and after the engine's reply (play vs engine), an illegal premove dropped, right-click cancels a premove, the setting turns marks off; on a touch phone press-and-hold rings a square, hold-and-slide draws an arrow, and tap-tap still moves. Test hook `window.__bd` (test.html only). In CI.
- `tests/nav.py`: overnight Dec 22. Tab bar on phones (bottom, hides while a board or dialog is up) and desktop (in the header), every tab and every All features row opens its screen, the first-time tour starts once on Home, walks 6 steps, thanks a member who just paid, and Escape ends it for good. The tour is off under `__OT_TEST` unless `window.__TOUR_TEST` is set.
- `tests/p20e.py`: Prompt 20E. The fork intro tutorial: every scene verified with chess.js (legal moves, the forking piece can't be taken, targets are enemy pieces); it opens once over the first fork lesson's start card, Next/Back/Replay/Show the answer/Skip/Escape work, Watch the fork intro replays it, and the lesson still starts. Off under `__OT_TEST` unless `window.__INTRO_TEST` is set.
- `tests/ladder.py`: Checkmate ladder (More > Checkmate ladder). Solve counts, a miss keeps the position, a second miss shows the mate and queues it, Mate in 2 opens after 25 mates and plays replies.
- `tests/guess.py`: Guess the move. Every model game legal, ends in mate, one note per guessed move; a perfect run scores and saves; a wrong guess plays the real move.
- `tests/spot.py`: Spot the idea. 4 choices include the right idea, name then move scoring, wrong move shows the answer, round saves per-theme counts and best.
- `tests/safe.py`: Blunder check. Re-verifies every generated position (bad move hangs a 3+ piece for free; safe moves leave nothing free, no check, no mate in one), scoring, board side, best saved.
- `tests/home.py`: welcome fork board (shows, loops, Get started on screen), Home has one ink button, its lesson matches the Learn row and opens that lesson; starting level by rating and by onboarding answer; the trial screen's board and reminder line; opening cards seen from your side.
- `tests/lesson.py`: the simple opening lesson. Arrow, Next and Back, wrong move, hints, from memory, saved progress and review days, common mistakes, Black openings, 1600+ start, desktop keys.
- `tests/signin.py`: the Sign in button, passwords, emailed codes, a forgotten password, and setting a password later. Also: progress that fails to load is never saved over, members aren't sent to checkout, closing the window mid-request, keyboard focus, and the top menu from 760 to 1024 wide. Supabase is faked, so a real sign-up is never tested here.
- `tests/sync.py`: one account on two devices, against a pretend server that behaves like the real table. Work done on either one is kept: coming back to an open device, saving from a device that is behind, the same key changed on both, mid-puzzle, signing out, and 24 random steps.
- `tests/autoimport.py`: games and rating update by themselves (fake Lichess and Chess.com): new rating on Home, puzzle gains kept, Chess.com's stats page being behind, the site down, a name that is gone, waiting while you're busy, one shared import, and no long freeze with 700 games at 4x slower.
- Checking against the real Lichess: its games address answers 404 to anything it takes for a robot (curl, headless Chrome) even when the player exists, while the rating address answers normally. That is not an outage and members' browsers are fine. Use an ordinary browser for that check. Chess.com goes through our own `chesscom` function and works from anywhere.
- GitHub runs Playwright 1.49.1, older than a local install. Its address patterns are stricter: `**stripe.com/**` never matches `https://buy.stripe.com/...`, so use a regular expression in `wait_for_url`.
- `tests/bugs.py`: fixed bugs that must not come back: piece placement, puzzle and drill timers, games list, midnight, clock change, settings, the habit tip under a lost piece.
- `tests/native.py`: the iPhone app's own paths with pretend plugins: App Store prices and buying, sign-in, Manage plan, and saving and updating when the app is put away and opened again.
- `tests/a11y.py`: overnight Dec 22. No downloaded audit tool: checks every visible `<img>` has alt, every button/link has a name, every field has a label, and text meets WCAG AA contrast, on 11 app screens and the opening lesson's five states (first note, line list, wrong move, common mistake, end of a line), phone/desktop x light/dark, and every static page. Chess pieces and boards are skipped (they are pictures). Set `PYTHONIOENCODING=utf-8` on Windows if a problem line has a symbol in it.
python3 tests/p18.py 8765     # My repertoire: board editor, branch, rename, delete/undo, 3 clean runs, due dates, practice-all branching, PGN round trip, 200-line cap, games, course untouched
python3 tests/p19.py 8765     # opening catalog: every course opens, a note on every move, plans, traps, play it out, old progress kept (--quick for a sample, --part=2/8 to run all of them side by side)
python3 src/tools/optools.py check --all   # opening course sources (add --engine 16 for the engine check)
```
`tests/with_server.py` starts and stops the server for you:
`python3 tests/with_server.py --server "python3 -m http.server 8765" --port 8765 -- python3 tests/smoke.py`

## Test hooks
`tests/mktest2.py` injects `window.__t` and `window.__p` before the main script closes, exposing internals: `showTab, openTrialIntro, openOnboard, unlockApp, levels, bProg, openDaily, BZ() (current lesson state), got, grParse, GR, ogr, openDiag, diagResult, openSkills, openThemed, openArea, planMix, planToday, diagNext, homeRender, openBlunders, obSteps, onbAfter (finish onboarding + set Pro + unlock), poolFor, openNode, openCamp, campAll, starsAll, curLv, getJSON, lessonPath`. If you add a feature that tests need to reach, add it to the hook string there.

## Smoke suite
Runs every main flow at 390px and 1280px, light and dark. It flags console errors, page errors, overflow, tiny tap targets, clipped text, overlapping elements and broken buttons, and writes `tests/out/report.json` plus screenshots. **Deploy only at 0 blockers / 0 majors / 0 minors.**

Things the suite already works around (don't "fix" them back):
- The trial intro is a hard paywall, so tests call `__p.onbAfter()`.
- Lesson intros: click `#lintro [data-li=go]`.
- Buttons under the paywall overlay, inside closed `<details>`, sticky headers, screen-reader-only text and icon buttons are excluded from the checks.

## Seeding a fresh state in a test
```js
localStorage.setItem('ot_setup', JSON.stringify({style:'classic',level:'beginner',sound:false,theme:'light'}));
localStorage.setItem('ot_pro','true'); localStorage.setItem('ot_mins','15'); localStorage.setItem('ot_trialseen','1');
```

## Live site
Can't be checked from a cloud sandbox (the site is often blocked there). After pushing, open `https://chesssplits.com/?v=<N+1>`.


## CI (GitHub Actions, `.github/workflows/tests.yml`)
Every push and pull request: build, check the committed `index.html` matches the build, then `smoke.py --strict` (fails on any blocker, major or minor), `migrate.py`, `launch.py`, `p19.py --quick`. About 7 minutes. On failure the report and screenshots are attached to the run as `test-report`. Cloudflare deploys `main` on its own, so CI does not block a deploy: wait for a green run on the branch before pushing to `main`.

## The daily plan
`python tests/plan.py` plays Today's 10 with made-up games dated yesterday: what goes in the set, the fetch and check of a linked account, the site being down, no internet, honest first-try counts, and ideas staying hidden until solved. Automatic fetching is off in test pages unless the test sets `window.__DP_AUTO`. About 90 seconds.

## Payment handlers
`python tests/freeze.py` imports 120 games and opens one, and fails if the page can't react to a tap for 2 seconds. `node tests/book.mjs` checks that `bookPlay()`, the fast reader behind the book moves, matches chess.js on every opening line, and that `gameRead()`, which reads imported games, gives the same tags and moves as chess.js on whole games (25 seconds). Never replay all openings with `new Chess()`: it took 21 seconds and froze the page (fixed Dec 31).

`node tests/webhooks.mjs` runs `stripe-webhook` and `revenuecat-webhook` against a fake Stripe and a fake database (Node 23.2 or newer). Run it before deploying either function. CI runs it on every push.

`node tests/creators.mjs` checks the creator commission math (`supabase/functions/_shared/creators.ts`: tiers, hold, gross/net, refunds, own purchases) and the webhook's creator paths (attribution, invoice lines, refunds, disputes, event order) with a fake Stripe and database. `bash tests/creator_sql.sh` loads the creator-ledger migration into a throwaway local Postgres (CI starts the runner's own) and runs `tests/creator_ledger.sql`: the statement, payouts, forfeits, locks, and that `anon`/`authenticated` can touch nothing. It never connects to the live project. Both run in CI.
