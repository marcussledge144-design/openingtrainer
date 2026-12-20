# 1. The whole app is one page built from one file
Date: Dec 2026 (recorded Dec 20). Status: accepted.

**Context.** ChessSplits started as a single HTML opening trainer and grew screen by screen, built mostly by Claude from numbered prompts.
**Decision.** Keep all app code in `src/template.html`; `src/build.py` inlines chess.js and small data files into `index.html`. Big data (puzzles, opening courses, the engine) is fetched when needed.
**Why.** No framework or bundler to maintain, one file to deploy, works on any static host, and every feature module can wrap the ones before it.
**Costs.** A large file (~850 KB built). Some functions sit in nested scopes and can't be wrapped from outside (ARCHITECTURE.md, "Scope gotcha"). CSS is layered, so the last matching rule wins.
