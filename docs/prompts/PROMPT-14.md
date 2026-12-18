# Prompt 14: Launch-readiness pass with the new skills (NOT RUN YET)

Work through these phases in order. Each phase lists the skills to use. Fix what you find before moving on, and keep a short log of what each skill found and what changed. Never paste or type secrets, never deploy without tests passing, never send anything to anyone without my approval.

Phase 1 - Understand the codebase
- graphify: build a knowledge graph of the app (template, modules, puzzle data, Supabase functions, tests) so later phases work from the map instead of re-reading files.
- audit-context-building and context-engineering: write a short architecture note (main modules, data in localStorage vs Supabase, payment flow, where engine work happens).

Phase 2 - Code quality and simplicity
- ponytail-audit, then ponytail and code-simplification: remove dead code, duplicate helpers and the stacked wrapper functions added over many prompts (wrap-on-wrap of homeRender, bGotOne, bMsg, etc.) where it is safe. No behavior changes.
- ponytail-debt: list deferred shortcuts in PONYTAIL-DEBT.md.
- code-review-and-quality, doubt-driven-development and requesting-code-review / receiving-code-review: have a separate agent review the result.
- systematic-debugging and debugging-and-error-recovery for anything that breaks.

Phase 3 - Security
- sharp-edges, differential-review, supply-chain-risk-auditor, semgrep (present the scan plan for my approval first), and security-and-hardening.
- Focus: Supabase row-level security and edge functions, the Stripe webhook (signature check, idempotency), the creator-code system, anything in localStorage that could be edited to unlock Pro, third-party scripts and npm packages (stockfish), and the PGN/username import inputs.
- Output: findings ranked by severity with fixes; fix Critical and High.
- (entry-point-analyzer and secure-workflow-guide are built for smart contracts; skip them unless something fits.)

Phase 4 - Speed and cost
- performance-optimization and observability-and-instrumentation: measure first load, Home, puzzle load and review analysis on a slow phone profile; add lightweight error logging.
- cost-reducer: check Supabase and hosting costs, puzzle file sizes and caching (the 268 MB bank, chunk sizes, cache headers), and what will cost money at 1,000 and 10,000 subscribers.
- researcher: run an experiment loop on one measurable goal: time until Home is usable on a mid-range phone. Set the target first, then iterate until it's hit or stops improving.

Phase 5 - Ship checklist
- shipping-and-launch, ci-cd-and-automation and git-workflow-and-versioning: a GitHub Action that runs tests/smoke.py on every push, a versioned release note, and a rollback plan.
- deprecation-and-migration: make sure old saved progress still loads after all changes.
- documentation-and-adrs: README for the project and short records of the big decisions.

Phase 6 - Marketing setup (Corey Haines skills)
- product-marketing first: write .claude/product-marketing.md from what we already know (ChessSplits, $4/month or $35/year, 7-day card-up-front trial, "Anyone can learn chess", beginners from TikTok, faceless content, creator codes). Every other marketing skill reads this.
- marketing-plan and marketing-council: a 90-day launch plan.
- copywriting, copy-editing, cro, signup, onboarding, paywalls, pricing and offers: review the landing page, onboarding, trial screen and paywall, and propose changes (show me before changing pricing or the trial).
- social, video, content-strategy, ad-creative and influencer-marketing: a TikTok content system for faceless chess videos (30 hooks, 10 full scripts, a weekly posting plan) and a creator-outreach plan that uses the existing email skill.
- referrals, lead-magnets, free-tools, launch, aso, seo-audit, ai-seo, schema, analytics, conversion-tracking and ab-testing: a referral idea, one free tool, App Store listing draft, basic SEO and tracking plan.
- emails, churn-prevention: trial-ending and win-back email drafts (drafts only).
- humanizer: run every piece of marketing copy through it.

Phase 7 - Videos
- hyperframes, hyperframes-cli and media-use: make 3 short vertical (9:16) TikTok videos from the scripts: one "blunder of the day" breakdown, one "you're 800 and you miss this" lesson, and one app walkthrough. Faceless, captions on, Climb colors, Split Pawn logo. Show me the drafts; don't post anything.

Acceptance criteria:
- All tests pass, plus the new GitHub Action.
- No Critical or High security issues left open.
- Docs and the marketing files are saved in the repo.
- 3 draft videos to review, and a one-page summary of what every skill changed or found.

## Notes added when moving to Claude Code
- Phase 1's architecture note already exists: docs/ARCHITECTURE.md, DATA.md, BACKEND.md. Update them rather than starting over.
- The puzzle bank is ~277 MB now. Edge function source is in supabase/functions/.
- If running in smaller pieces, Phases 1–3 matter most before taking real payments.
