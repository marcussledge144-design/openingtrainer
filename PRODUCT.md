# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Static single-file site: vanilla HTML/CSS/JS, chess.js for rules, in-browser Stockfish (WASM) for engine analysis. No framework, no build step. Hosted free on Cloudflare Pages at chesssplits.com; data (openings DB, puzzle sets) shipped as JSON alongside `index.html`.

## Users

Chess players across the full skill spectrum, from people who started playing today to near-grandmaster level, with no single primary segment — the product is built to meet each user where they are and advance them from there. A meaningful share arrive via chess's current social-media/streamer-driven popularity and are brand new to the game.

## Product Purpose

A paid-subscription chess training app that teaches openings, tactics, and error correction through spaced repetition. Users drill openings/defenses until mastered (3-in-a-row correct, then mixed review), solve puzzles leveled 1–5 from true beginner through advanced, train the specific mistakes most common at their own rating, and review their real games (imported from Lichess/Chess.com) to find recurring blunders. Success = measurable rating improvement and retention via daily training habits (streaks, daily puzzle).

## Positioning

Unlike Chess.com or Chessable, this trains toward the user's actual weaknesses rather than a generic curriculum: it imports the user's real Elo and recent games, identifies the most common mistakes for players at that exact rating band (derived from the Lichess puzzle database), and runs a mastery-based repetition engine (watch the correct line with "why" explanations, then recall it from memory, 3x before moving on, then mixed review) rather than one-and-done lessons. It also scans the user's own imported games with an in-browser Stockfish engine to find and spaced-repeat their personal recurring blunders — training on their own mistakes, not just canned puzzles.

## Operating Context

Used solo, self-directed, typically short daily sessions (puzzle-of-the-day, streak-driven). No classroom/instructor context. Users connect their existing Lichess and/or Chess.com usernames (no OAuth, just remembered usernames in localStorage) to pull games/PGNs for the Review/leak-finder feature.

## Capabilities and Constraints

- Home screen: Practice (openings/defenses), Puzzles, Review — plus a "Start here" beginner path and a daily puzzle/streak card.
- Practice: 157 opening courses with about 2,820 curated lines, 600 traps and the mistakes real players make most, every line legality- and Stockfish-checked; plus the full Lichess opening database (all mainlines + sidelines) with Stockfish-checked "why" explanations per move; one simple lesson flow (one coach message, one main button, then play the line once from memory), with learned lines coming back days later.
- Learn chess: Level 1 "Start here" (25 beginner lessons: piece movement, special moves, check/mate, material, simple tactics) plus Levels 2–5 backed by the real Lichess puzzle database (~71,000 puzzles total: ~33,500 lesson-specific + ~37,500 rating-banded), with an adaptive 8-puzzle skill-check to place new users.
- "Train my blunders": in-browser Stockfish scans the user's own imported games for ≥200cp losing moves, then spaced-repeats (Leitner-style) those specific blunder positions.
- "Most-missed ideas"/common-mistakes trainer: per-100-point rating band, surfaces the top Lichess puzzle themes players at that level miss most, with practice sets.
- Review: Connect Lichess/Chess.com by username (remembered across visits, no OAuth); live API fetch of games where the hosting origin allows cross-origin requests (does not work from inside a Claude artifact sandbox, works from the real GitHub Pages site); manual PGN paste as fallback.
- Creator packs: puzzle sets built from specific games/players (e.g., a demo "Classic masters" pack from historic games), engine-verified.
- 12 piece styles, 13 board themes, synthesized (non-copyrighted) move/capture/check/castle/checkmate/promotion sound effects, mute toggle.
- First-run flow: one-question-per-screen quiz (play online? → Lichess/Chess.com username pulls real ratings, or pick a level / take the skill check → main goal → daily time → piece style) ending in a personal plan with the first step; then the required free-trial screen (card up front, no free tier; "Already subscribed? Sign in" for returning subscribers), then straight into that first step. Without an active subscription the app stays on the trial screen. Returning users can sign in from the first screen.
- Accounts: email-code sign-in (Supabase), progress synced per account, Pro status set server-side from Stripe webhooks, in-app account deletion.
- Monetization: Stripe subscription paywall ($4/mo or $35/yr, live since Dec 27, 2026), 7-day free trial standard / 14-day for creator-code referrals, creator affiliate program with tiered commission and one-time 20%-off-first-payment promo codes.
- Constraint: must not incorporate proprietary training material from the owner's union/apprenticeship program (separate confidentiality constraint, unrelated to chess content).
- Constraint: cannot import copyrighted creator video content (e.g., specific YouTuber commentary) directly — common-mistake-by-rating data is derived from the open Lichess puzzle database instead, not from any creator's proprietary material.

## Brand Commitments

Name: "ChessSplits" (chosen Dec 2026; the repo is still named openingtrainer).

## Evidence on Hand

- Full Lichess chess-openings dataset (CC0 licensed), `openings-db.json`.
- Lichess puzzle database (CC0 licensed), filtered into ~71,000 verified puzzles across lesson, rating-band, and common-mistake sets.
- Stockfish WASM engine (GPLv3; license file and credit included in-app).
- No testimonials, case studies, press, or real user data yet (pre-launch, test-mode Stripe).

## Teaching Approach (research-backed)

Use this as context whenever writing lessons, explanations or training flows.
- Deliberate practice drives improvement. Serious study alone (focused, effortful, with feedback) is the strongest measured predictor of chess rating (Charness et al. 2005; Burgoyne et al. 2019 reanalysis). Formal instruction adds little on its own, so every lesson ends in the player doing, not reading.
- Skill is pattern recognition built from many small "chunks" (de Groot; Chase & Simon 1973; Gobet & Simon). Teach one pattern at a time with many varied examples, then mix them.
- Retrieval and spacing beat rereading (Carpenter, Pan & Butler 2022; Dunlosky et al. 2013). Show briefly, then make the player recall it, then bring it back days later. Mixed practice comes after each pattern is learned.
- Small, ordered steps with prerequisites checked, as in the Steps Method (Brunia & van Wijgerden, official method of the Royal Dutch Chess Federation): rules, then material, then tactics, then planning.
- Tactics and safety first for players under ~1500; openings stay light until then (Dan Heisman's coaching advice).
- Play slow games and review them. Slow games build thinking habits; reviewing your own games finds your real mistakes (Heisman). The app sends players out to play only for this play-then-review loop, never to outside lessons.
- Explain every wrong move in plain words, and ask the player to think before showing the answer.

General learning science the app is built on (Dec 2026):
- Practice testing and spaced practice are the two highest-utility techniques (Dunlosky et al. 2013); rereading and highlighting are low utility. The app tests, it doesn't lecture.
- Successive relearning: learn to criterion, then relearn in spaced sessions (Rawson & Dunlosky). Finished lessons return in Today's 10 after 1, 3, 7, 21 and 60 days (at most 2 a day; a miss steps back two intervals; retired after passing at 60 days).
- Pretesting / errorful generation: a guess before the answer improves retention even when wrong (Kornell, Hays & Bjork 2009). The star "show best move" button gives a hint first, and the first wrong move in a line is explained without naming the answer. Idea names stay hidden in mixed sets until solved.
- Interleaving helps most when categories look alike (Brunmair & Richter 2019, g = 0.42), so tactics are mixed in Today's 10, mixed review and the level check, after each is first learned on its own.
- Mastery learning (Kulik et al. 1990, about 0.5 SD): a level check of 10 mixed positions, 8 right on the first try, before moving up.
- Worked examples help novices but slow experts (expertise reversal; Kalyuga et al. 2003): beginners watch a line first; from 1600 players guess each move first.
- Self-explanation prompts (Bisra et al. 2018, 64 studies): after mixed puzzles, a quick "which idea won it?" choice.
- Feedback is immediate and specific for novices: what the opponent does next, what it costs, and why the better move works.

## Product Principles

- Train the person's actual weaknesses (their rating, their games, their mistakes), not a fixed generic curriculum.
- Repetition to real mastery (3-in-a-row, then mixed review) rather than one-pass lessons.
- Meet true beginners with real depth and pacing, not an afterthought bolted onto an advanced tool.
- Make daily practice feel good (satisfying feedback, sounds, streaks) so habits form.
- Respect data licensing and give credit (Lichess, Stockfish) without implying endorsement.

## Accessibility & Inclusion

Not yet established.
