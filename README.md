# ChessSplits

**Anyone can learn chess.** A chess trainer for players from their first move to about 2000: a 20-level Learn mountain, Today's 10, rated puzzles, 100+ opening courses with a reason for every move, review of your own Lichess and Chess.com games in the browser, endgames played out against the engine, and stats from your games.

Live at **https://chesssplits.com/**. $4/month or $35/year with a 7-day trial.

## How it's built
- One page: `src/template.html` holds all the HTML, CSS and JavaScript. `src/build.py` inlines chess.js and the data files and writes `index.html` (never edit `index.html` by hand).
- Fetched at runtime: puzzle sets (`puzzles/`), opening courses (`openings/`), the openings database, Stockfish (`engine/`, GPLv3) and fonts.
- Backend: Supabase (accounts, progress sync, Stripe webhook edge functions in `supabase/functions/`) and Stripe.
- Hosting: Cloudflare serves the repo root from `main`.

## Build and test
```
python3 src/build.py              # writes index.html
python3 tests/mktest2.py          # writes test.html with test hooks
python3 -m http.server 8765       # serve the repo root
python3 tests/smoke.py --strict   # whole app, phone and desktop, light and dark: must be 0/0/0
python3 tests/migrate.py 8765     # old saves still load
python3 tests/p19.py 8765 --quick # opening catalog
```
Tests need Python 3 and Playwright (`pip install playwright && python -m playwright install chromium`). GitHub Actions runs the same checks on every push (`.github/workflows/tests.yml`).

## Docs
- `PRODUCT.md`, `DESIGN.md`: who it's for and how it looks.
- `docs/ARCHITECTURE.md`, `docs/DATA.md`, `docs/BACKEND.md`, `docs/LEARN.md`, `docs/TESTING.md`.
- `docs/RELEASES.md`: release checklist, release log, rollback plan.
- `docs/adr/`: short records of the big decisions and why.
- `docs/HISTORY.md`: every product decision in order.

## Licenses
chess.js is BSD (Jeff Hlywa). Stockfish is GPLv3: the license is in `engine/STOCKFISH-LICENSE.txt`, the source is the official Stockfish project (stockfishchess.org). Puzzle and opening data come from the Lichess open database (CC0).
