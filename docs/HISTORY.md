# History and decisions

Why things are the way they are. Built Dec 13–17, 2026 in a long claude.ai chat, then moved to Claude Code.

## Product decisions (Marcus's calls; don't reverse without asking)
- **What it is:** a $4 companion to Chess.com/Lichess that gives the training value of Chess.com's top (Diamond) membership. Not a place to play games. Picked over other ideas (reseller tools, Roblox games) as less saturated.
- **Name and slogan:** ChessSplits (Dec 15; "EasyChess" was considered). "Anyone can learn chess".
- **Pricing (Dec 15):** $4/month or $35/year, real monthly billing. He dislikes competitors (e.g. ChessReps) that advertise an annual plan as a monthly price. Show the actual charge big, per-month equivalent small. "Cancel anytime" must be literally true: monthly stops next month, yearly renewal off in one tap. Email a reminder a week before a yearly renewal. Line: "No tricks. Monthly means monthly."
- **No free tier (Dec 15):** everything is paid, 7-day trial with card up front. No "continue with the free version".
- **Creator program:** 30% of every payment for life, 35% after 50 paying subs, 40% after 250. Viewers get a 14-day trial + 20% off the first payment only. Paid ads allowed. Monthly payouts, 30-day hold, $25 minimum. One Stripe promo code per creator. Creators get free Pro for life and a branded puzzle pack from their own games (with permission).
- **Game import:** by username in the browser, no OAuth, no server. Lichess is the default tab. Ratings from both sites load into the app and set the starting level.
- **Begin Training (Goal planner):** a big button giving a personal next step by rating band (0–400, 400–800, 800–1200, above): a lesson, review a recent game, or play a ranked game.
- **Outside links:** never link to free lessons elsewhere. Only send people to chess sites to play a game, then come back to review it.
- **Learning approach:** lessons built on documented learning science (spaced review, interleaving, retrieval practice, first-try scoring).
- **Review rating** only needs to land close to Chess.com's and Chessigma's.
- **Logo (Dec 17):** "Split Pawn". **Visual direction (Dec 17):** "The climb": light, home screen as a rating ladder toward your goal.
- **Puzzles (Dec 17):** millions of rated puzzles; Marcus supplied the Lichess puzzle database (~2.7M used).
- **Goals:** 2,500 paying members. Post 3–5 times a day, faceless content, mainly TikTok. Claude acts as the marketing team after the app is done, while Marcus is in school. Possible later: a language option for global users; hiring overseas promoters.
- **Accounts before App Store** (Dec 15). Marcus has an Apple developer account but no Mac.

## Build history (the numbered prompts)
Marcus writes feature work as numbered prompts and feeds them one at a time.
- Early (Dec 13–15): opening trainer (courses, lines, drills), leak finder from imported games, goal planner, explorer, famous-game daily puzzle, paywall + Stripe test links, accounts and sync (Supabase), Chess.com proxy, delete account, privacy page, onboarding (piece style, level).
- Dec 16 feature batch: retry the key moment in review, unlimited rated puzzles, Play from here vs the computer, Brilliant/Great/Miss badges, eval bar, labeled puzzle answer button, coach voice.
- Design passes: "speedrun splits" dark look, then the switch to "The climb" (light), type pass, Emil Kowalski motion/feel rules, logo.
- **Prompt 11:** foolproof ladder, skills test (diag), most common mistakes per rating band, blunder training habits, weekly plan, typical skill shape per 100-point band (from Lichess game data).
- **Prompt 12:** full app check with a smoke suite, then the design leftovers (coach bubble, rating card, review headline, desktop review layout, tap targets, font preload). Fixed: blank review after Play from here; stale puzzle timer crash.
- **Prompt 13:** the Learn mountain (see LEARN.md and `docs/prompts/PROMPT-13.md`). Live Dec 17 (?v=22).
- **Prompt 14:** launch-readiness pass. Phases 1–4 done Dec 18 (cleanup, security, speed/cost; log in `docs/prompts/PROMPT-14-LOG.md`). Phases 5–7 not started.
- **Free plan safety (Dec 18):** stay on Supabase free until profit; keep-alive GitHub Action, nightly in-database snapshots, cloud check every 2 days, weekly off-site copy. See BACKEND.md and `.claude/skills/supabase-free-plan`.
- **Hosting move (Dec 18):** moved from GitHub Pages (terms bar paid apps) to Cloudflare on **chesssplits.com**, live as ?v=25. Old address redirects. Details in `docs/HOSTING-MOVE.md`.
- **Prompt 17 (Dec 19, branch `prompt-17-stats`):** stats from your games. Imported games (Lichess now with `clocks=true`; Chess.com) are analysed in the background at depth 8 (paused on busy screens) into `ot_gstats` summaries: accuracy by phase, result, opening/ECO, time trouble, time left at move 30. "Your stats" screen (Review tab button, Home row from 10 games): phase bars, results by opening (links to courses), time trouble, a 30-game trend and one "what to work on" button. Built by two agents in parallel (data layer, screen), then merged.
  - **Skill shape now follows your games (Marcus asked: "first built by the pretest, then on your recent games mistakes and best moves").** Before, the radar came only from the skills test; games added text lines. Now each game summary also counts, at every "only move" (best move 150+ cp better than the second best), whether you found it or missed it, sorted into the test's skills by what the best move does (free piece, fork, pin/skewer, mate, defense against a threat, otherwise calculation); big mistakes elsewhere count against the skill the opponent's best reply uses. Openings/endgames use phase accuracy. `skillNow()` starts from the last test and moves each skill up to 150 points with the last 20 games (newer count more, few count less). Typical rates were measured on 156 public Chess.com games (500-1750): free pieces found 82%, forks 26%, pins 24%, mate 62%, defense 37%, quiet only-moves 16%; phase accuracy 96/83/89. Without that correction every player would have shown calculation -126 and free pieces +135; with it the average player's shift is within 3 points on every skill. The stats screen's strongest/weakest phase uses the same typical accuracies. Skills screen, Home card, weekly plan and climb chips all read the live shape; the dashed shape is the test alone.
- **Prompt 16 (Dec 19, branch `prompt-16-endgames`):** play endgames out against the engine. "Play it out" after a solved puzzle in endgame-theme Learn lessons (win = mate or +5 held 10 moves; hold = any draw or 40 moves above -1; loss = mated, -5 for 6 moves, or resign; Back to lesson keeps the lesson state). Endgame practice: 30 classic positions in `GAMES.endg` (Lucena, Philidor, KPK, Q vs P, B+N mate, Q vs R...), each checked against the Lichess tablebase; entry in Learn and on Home for 1000+. Solved endgame puzzles no longer auto-advance (the Play it out button stays). A draw on a "win" position shows as "Drawn" and doesn't count as done. Not in rated puzzles or Today's 10.
- **Skills (Dec 18):** added `grill-me` / `grilling` (Matt Pocock, MIT) to stress-test plans. Marcus wants to start with `/grill-me` on filling gaps before launch.
- **Visit log (Dec 18; table applied to Supabase and deployed the same day):** Marcus chose a free Supabase visit log with Claude as the dashboard (no analytics service). Anonymous `visits` table (utm tags, creator code, first visit; no IP/cookies), insert-only from the app. See BACKEND.md.

## Still to do
- Prompt 14 Phases 5–7 (CI + ship checklist, marketing, videos).
- Creator codes enforced server-side before any payouts. Load-time layout shift (CLS ~0.9 on slow phones).
- Stripe live mode (Marcus makes live links and webhook; swap URLs in `STRIPE`).
- Sign in with Apple. App Store build (needs a Mac or a cloud Mac build service).
- Spanish and other languages (an earlier "Prompt 8" plan).
- Dedicated site email address (not made as of Dec 15). Creator outreach emails (drafts need Marcus's approval).
- Creator payouts are manual for now.

## Tools Marcus installed (claude.ai skills; many also work in Claude Code)
webapp-testing, cost-reducer, researcher, Superpowers (brainstorming, writing-plans, TDD, systematic-debugging, verification-before-completion, code review…), Trail of Bits security (semgrep, sharp-edges, differential-review…), HyperFrames (video), Ponytail, Graphify, Humanizer, Addy Osmani agent-skills, Corey Haines marketing skills (start with product-marketing), automation-recommender, impeccable and emil-design-eng (design).
Not installed on purpose: OmniRoute (security concerns), Headroom (CLI tool, could be added in Claude Code). Ruflo: being trialled in a separate test folder only.
