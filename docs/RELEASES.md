# Releases and rollback

ChessSplits ships by pushing to `main`. Cloudflare (Worker `chesssplits` with static assets) deploys every push to `main` in about 75 seconds. The app page is always re-checked, so a deploy reaches everyone on their next visit. `?v=N` on the URL is only a way to dodge a stale cache when checking a deploy by hand.

## Release checklist
1. Work on a branch, never straight on `main`.
2. `python3 src/build.py`, commit the rebuilt `index.html` with the `src/` change (CI fails if they don't match).
3. Push the branch and wait for the green **Tests** run on GitHub (smoke strict 0/0/0, old saves, opening catalog). Run the feature's own test locally too (`tests/p18.py`, `p13u.py`, ...).
4. Marcus approves anything that changes what members see, money, the trial, or the database.
5. Merge to `main` and push. Check the live site with the next `?v=N`, then add a row below and update CLAUDE.md's "last given".

## Release log

| ?v | Date | Commit on main | What shipped |
|---|---|---|---|
| 22 | Dec 17 | (before log) | Learn mountain (Prompt 13) |
| 25 | Dec 18 | `dbb4237` | Hosting moved to chesssplits.com (Cloudflare); includes Prompt 14 Phases 1–4 (`8f9ec97`: cleanup, security fixes, error reports) |
| 26 | Dec 18 | `a2ec2f8` | Prompt 16: play endgames out against the engine |
| 27 | Dec 18 | `65b970d` | Prompt 17: stats from your games |
| 28 | Dec 19 | `e028965` | Prompt 19: 100 opening courses, 2,165 lines, a note on every move |
| 29 | Dec 19 | `5cae4cd` | 110 engine-checked trap lines in 11 courses |
| 30 | Dec 20 | `c35b80c` | CI on every push; damaged saves no longer crash the page; 54 opening notes fixed; README, rollback plan, decision records |
| 31 | Dec 20 | `a956e82` | Test-mode note on the Pro card hides by itself once the Stripe links are live |
| 32 | Dec 20 | `208970c` | My repertoire (Prompt 18); privacy page names Cloudflare and marcus@chesssplits.com; terms and paywall copy drafts in docs/drafts |
| 33 | Dec 20 | `287ad48` | Free skills test before the card; yearly selected by default; refund rule and support address on the paywall, Pro card and account box; tests/launch.py in CI |
| 34 | Dec 20 | `1d4f4ef` | Approved paywall copy (first screen, trial subhead and first bullet, price comparison, "Your rating plan" card); opening search ignores apostrophes, word order, hyphens, accents and "defence" (Marcus: King's Indian not showing) |
| 35 | Dec 21 | `bbd46e6` | Terms of service (terms.html) linked from the trial screen, Pro card, account box and privacy page; Prompt 20 written |
| 36 | Dec 21 | `691e988` | Prompt 20A: buttons work on the first tap on phones (27 click handlers read the tapped label instead of the button); tests/p20.py in CI |
| 37 | Dec 21 | `3718516` | Prompt 20B: game review on phones/tablets keeps the board pinned and the coach note right under it; tests/p20.py checks every step at 375x667 and 1280x800 |
| 38 | Dec 21 | `4ee9e1d` | Prompt 20B for lessons: Learn, puzzles, Today's 10 and drills keep the board pinned on phones/tablets with the coach message right under it (`bFit`); p20 checks Today's 10 |
| 39 | Dec 22 | `7872471` | Prompt 20D: right-click rings and right-drag arrows (Shift/Ctrl/Alt colors), premoves in drills, courses, play vs engine and mate drills, press-and-hold marks on phones, two Settings switches (`ot_board`); p20d.py added to CI |
| 40 | Dec 23 | `aedd804` | Overnight Dec 22 (branch overnight-dec22): tab bar, All features screen, first-time tour and thank-you; Board vision (find / name the square), Puzzle sprint, blunder warning vs the engine, keyboard arrows on boards; Prompt 20E fork intro; static legal pages (privacy rewrite, cookies, refunds, contact, accessibility, 404), sitemap.xml, robots.txt, page meta; Manage plan in Account; nav.py, p20e.py and a11y.py added to CI. See docs/OVERNIGHT-DEC22.md |
| 41 | Dec 23 | (this push) | Overnight Dec 23 (branch overnight-dec23): 10 more tactic intros (pin, skewer, discovered, double check, back rank, free piece, trapped piece, remove the defender, deflection, attraction); motion pass (success pulse that calms with use, dimmed board on the blunder warning, rubber-band swipes, wipe headings); new Quick drills: Checkmate ladder, Guess the move (4 classic games), Spot the idea, Blunder check (safe move / what do they threaten); design pass: welcome-screen fork board, one next step on Home, bigger current row with Learn progress, no left stripes, Barlow and mono fonts removed (-86 KB), one type scale and radius scale, DESIGN.md tokens rewritten; fix: Home's Learn row named a lesson from the old level map on first load; ladder/guess/spot/safe/home tests in CI |
| 42 | Dec 23 | (this push) | New link-preview image (og-image.png): light theme, logo and "Anyone can learn chess.", plus the app's own board showing the Nc7+ fork with arrows; meta tags on every page point at og-image.png?v=42 so sites fetch the new one; alt text describes the board |
| 43 | Dec 27 | (this push) | iPhone app groundwork (branch app-store): App Store purchase, refund and privacy wording in terms.html, refunds.html and privacy.html; app-only code in the page that stays off in a browser; the Capacitor iPhone project, cloud build file and RevenueCat webhook source; tests/native.py in CI |
| 44 | Dec 27 | (this push) | Live Stripe payments: live links for all four plans and the customer portal, test-card note gone; demo code CHESS10 removed; no more promise of an email before the 7-day trial ends; a member who just paid can only cancel in Stripe (the old on-device Cancel button did nothing in Stripe); launch.py checks all of it. To undo: put the test links back only together with the test codes in Supabase |
| 45 | Dec 28 | 951ec86 | A note by every Manage plan button and on the refund page: use the email you paid with. Free Pro accounts show "Free Pro, no end date" and no Manage plan button. Webhooks (deployed separately to Supabase, Dec 28): free Pro survives any Stripe or App Store message; new tests/webhooks.mjs |
| 46 | Dec 28 | e221771 | Privacy page: trial reminder emails, and Resend named as the service that sends them. Trial reminder itself runs in Supabase (`stripe-webhook`) |
| 47 | Dec 28 | cdb49c9 | Design pass: real board positions on opening cards, the trial screen, the Puzzles tab and Home; Learn camps drawn on one mountain; Home and All features as single lists; trial screen rewritten (real numbers, two plan rows, reminder email promise back for 7-day web trials); Goal planner bars; plainer words ("Time", "Best", "First time" instead of split and PB). Fix: the starting level now uses the 20-level scale. Fix: Get started stays on screen on short phones, the header fits at 320px, and the trial screen no longer opens with an outline around the plan that isn't chosen. Fix: slow phones showed the retired dark look for about a second and then jumped; now a plain page with the pawn waits until the screen is ready |
| 48 | Dec 30 | f5b5966 | The simple opening lesson: one coach message, one main button, an arrow shows your move, then play the line once from memory. Traps, common mistakes and middlegame plans are lessons in the same list; learned lines come back days later. Old progress kept. Old course screen (77 steps, three clean runs, timer, fold-outs) removed. Common mistakes for most openings, found in real games, checked with Stockfish, and only from positions the course itself reaches. 75 new courses: against the Caro-Kann (Advance, Classical and Two Knights, Fantasy), the French Exchange, against the Alekhine, the Austrian Attack against the Pirc, the Max Lange, against the Budapest, the Queen's Gambit Declined (Tartakower and Cambridge Springs), the Symmetrical English, against the Grunfeld, the Milner-Barry Gambit, the Bowdler Attack, the Barry Attack, the Sicilian Four Knights, the Caro-Kann with 4...Nd7, the Hungarian Defense, the French Burn and McCutcheon, the Goring Gambit, the Veresov, the Botvinnik English, the Sämisch against the Nimzo-Indian, the Sicilian Classical, Scheveningen and Kalashnikov, the Open Ruy Lopez, Bird's Defense, the Rosentreter, Urusov and Belgrade Gambits, the Wing Gambits against the French and the Sicilian, five more ways to meet the Ruy Lopez (Classical, Schliemann, Modern Steinitz, Arkhangelsk and Smyslov ...g6), the Polish, Van Geet, King's Fianchetto, Mieses and Saragossa openings, the Chebanenko and Schlechter Slavs, the Noteboom, and the Vienna, Austrian and Schara Gambit lines of the Queen's Gambit Declined, the Blumenfeld Gambit, the Keres, English, Owen, Classical Dutch, Polish, St. George, Hippopotamus, Pterodactyl, Lion, Czech Pirc, Wade, Baltic, Marshall, Gurgenidze and Averbakh defenses, the Black Knights' Tango, the O'Kelly, Nimzowitsch and Pin Sicilians, the Bronstein-Larsen Caro-Kann, the Botvinnik Semi-Slav, the Snake and Czech Benonis, the Elephant Gambit, the Bishop's Gambit, and the Cochrane Gambit. More traps: 4 each for the 16 thinnest openings, and a second one for 33 openings that had only one. Better moves in 12 lines that Stockfish disliked. Line endings rewritten to fit the final board, and wrong move numbers in about 170 line names and trap titles corrected. Pieces stand near the bottom of their square and are centered. Bugs: wrong side to move in mini-games, answers playing on into the next puzzle, drills restarting inside another lesson, rows in the games list opening the wrong game, midnight and clock-change streaks, half-saved theme, the last person's numbers showing after another account signs in, the sign-in window losing a tap or closing the keyboard on slow connections, Learn camps jumping away from the one you tapped and your current camp never closing, keyboard focus lost after Hint or Show answer in Puzzles. Time a day can be changed in Settings. My repertoire and Play boards fit a laptop screen. New tests/lesson.py and tests/bugs.py |
| 49 | Dec 30 | `85ba93f` | Sign-up fixes from the marketing review: the welcome leads with "Take the free skills test" (no quiz, account or card), "Start my free week" second with the price under it; setup quiz drops the time, scoring and piece-style screens; skipping the test says a card is needed; "Step 1 of 2: save your plan" before Stripe; price on the test result; no Google button inside TikTok/Instagram browsers; funnel events `test_start`/`test_done`/`paywall_view`/`signup` (migration `20261228120000_visits_funnel_events.sql` applied Dec 30); `?notrack=1`; privacy page updated. Test: `tests/funnel.py` |
| 50 | Dec 31 | 0527b82 | Manage plan goes to whoever bills the plan: Apple for App Store members, Stripe for web members; deleting an account warns App Store members that Apple's plan keeps running. The welcome, skills-test result and More take their price line from one place (text unchanged on the web). `revenuecat-webhook` version 5 (deployed Dec 30): Pro moves along when one Apple ID is used on a second account. iPhone build 1.0.1 (6) has the same code |
| 51 | Jan 1 | 373d304 | Importing games no longer replays every opening line with chess.js, which froze the page for 21 s (and 12 s when opening a game). Continue with Apple is black on the light theme. Reading the imported games still took 2.6 s for 50 games and longer for Chess.com: fixed in 52 |
| 52 | Jan 1 | 4c8060c | Importing many games no longer locks the page: `gameRead()` reads ordinary games without chess.js (50 games: longest pause 0.16 s on the live site; 1,000 games: 0.4 s in all). Same results as before. iPhone build 1.0.1 (7) has the same code |

Waiting for approval (not on `main`): Prompt 18 My repertoire (branch `prompt-18-repertoire`); launch drafts: terms, paywall copy, privacy fixes (branch `launch-drafts`).

## Rollback plan

**When:** the live site shows a blank page, a crash on load, broken sign-in or checkout, or lost progress. (Client errors also land in the Supabase `client_errors` table, so check it first to see how many people are hit.)

**App or data files (everything served from the repo):** revert, don't rewrite history.
```
git checkout main && git pull
git revert --no-edit <bad commit>      # or a range: git revert --no-edit <first>^..<last>
python3 src/build.py                   # only if the revert touched src/
git commit -am "Rebuild after revert"  # only if build.py changed index.html
git push origin main
```
Cloudflare redeploys in about 75 seconds. Open `https://chesssplits.com/?v=<next>` and check Home, one lesson, one opening and the paywall. Never `git push --force` on `main`.

**Faster, while a revert is prepared:** in the Cloudflare dashboard (Workers & Pages, `chesssplits`, Deployments) roll back to the previous deployment. This changes nothing in git, so follow it with the revert above or the next push will redeploy the bad version.

**Members' saved progress:** progress lives in each browser's localStorage and in Supabase `progress`. A code rollback doesn't touch it. A release that changed the shape of an `ot_*` key must keep reading the old shape (see DATA.md), so rolling back the code is safe as long as the new code never deleted the old key. `tests/migrate.py` checks old saves load.

**Database or edge functions:** these do not roll back with git. Migrations need a reverse migration written and applied (Marcus approves). Edge functions: redeploy the previous source from `supabase/functions/`. Nightly snapshots are described in the `supabase-free-plan` skill.

**Stripe:** never roll back by editing prices or products. Ask Marcus.
