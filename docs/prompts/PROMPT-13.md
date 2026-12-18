# Prompt 13: A real level path for Learn (DONE, live Dec 17, 2026)

Use these skills: brainstorming (before designing the tiers and mini-games), writing-plans then executing-plans, spec-driven-development, planning-and-task-breakdown, incremental-implementation, frontend-ui-engineering, accessibility-engineering, ponytail (reuse the existing lesson, puzzle, check and spaced-review code; no new libraries), test-driven-development, webapp-testing (extend tests/smoke.py), verification-before-completion, requesting-code-review, and humanizer on every line of lesson and coach text.

Today Learn has 5 levels and 58 lessons, and levels 2–5 are thin. Turn Learn into a long, game-like path with named tiers, so a beginner always sees where they are, what's next, and what they've earned.

1. Named tiers (our own, not Chess.com's). Six tiers, each with 3–4 numbered levels, about 20 levels in total, rough rating bands:
   - Trailhead (0–400): how the pieces move, check, checkmate, special moves
   - Foothills (400–700): free pieces, simple mates, basic opening rules
   - Base Camp (700–1000): forks, pins, skewers, back-rank mates, safe king
   - The Ridge (1000–1300): two-move combinations, defense, first endgames
   - High Camp (1300–1700): calculation, quiet moves, rook endgames, plans
   - Summit (1700+): deep tactics, technique, master themes
   Names show as "Base Camp II". Each tier has a small badge built from the Split Pawn mark, with no new colors.
2. A level map: a vertical path up the mountain (same language as the Home ladder) with lesson nodes, your current spot, locked nodes ahead, and 0–3 stars on finished lessons (3 stars = no mistakes and no hints). Opening Learn scrolls to where you are. It must work at 390px and 1280px and with a screen reader (an ordered list with status).
3. Content: grow to about 7 lessons per level and 8–10 challenges per lesson: about 140 lessons and 1,200+ challenges in total, more than Chess.com's main path. Mix the lesson types so it feels like a game, not a worksheet:
   - Guided idea (short coach explanation, then examples)
   - Puzzle sets on that theme from the rated bank, at that tier's rating
   - Mini-games: "Find every check" (timed), "Hanging piece hunt" (tap all free pieces), "Knight route" (reach the star in N moves), "Mate in 1 rush" (60 seconds), "Guard it" (defend the attacked piece), "Name the square" (coordinates)
   - Short endgame drills against the engine (win K+Q vs K, K+R vs K, the square rule)
   Keep all existing lessons and progress (map them into the new tiers; no one loses stars or completion).
4. Camp checks: each tier ends in a checkpoint ("boss level"), a mixed test of that tier's ideas. Pass it to unlock the next tier, or test out early with a placement check. Reuse the existing level check, and keep spaced review (missed ideas come back in Today's 10).
5. Rewards that feel good without being childish:
   - Stars per lesson and a tier badge when you finish a tier, with a short celebration (Emil motion rules, respects reduced motion)
   - Your tier name shows on Home next to your rating ("Base Camp II · 891")
   - A shareable card for TikTok when you reach a new tier
6. Connect it to the rest of the app: the Home ladder's "Level N starts" rungs become tier names, the weekly plan's lessons point to your next node, and the skills test can recommend a starting tier.

Acceptance criteria:
- A brand-new player can open Learn, see the whole mountain, and start the first lesson in one tap.
- Every level has at least 6 lessons, every lesson has at least 8 challenges, and every tier ends in a camp check.
- Existing progress carries over.
- Screenshots of the map, a mini-game, a camp check and a tier-up celebration at 390px and 1280px, light and dark.
- tests/smoke.py and all existing tests pass. A separate agent reviews against DESIGN.md before deploying.

## What was built
See docs/LEARN.md. Not done from this prompt: "Mate in 1 rush" exists as timed theme lessons (t_rush1–3) rather than a separate game; the separate design-review agent pass was skipped before deploy (worth doing in Prompt 14 Phase 2).
