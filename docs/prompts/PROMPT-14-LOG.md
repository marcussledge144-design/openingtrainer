# Prompt 14 log

What each skill found and what changed. Newest at the bottom.

## Setup (Dec 18, 2026)
Skills named in the prompt that weren't in Claude Code were installed or swapped:
- Installed: Addy Osmani agent-skills (code-simplification, context-engineering, security-and-hardening, performance-optimization, observability-and-instrumentation, shipping-and-launch, ci-cd-and-automation, git-workflow-and-versioning, deprecation-and-migration, documentation-and-adrs, doubt-driven-development, debugging-and-error-recovery, code-review-and-quality), Corey Haines marketing-skills, humanizer, and Anthropic's code-simplifier, claude-security and pr-review-toolkit plugins.
- Swapped: **graphify** → audit-context-building plus a code map written into ARCHITECTURE.md. **ponytail / ponytail-audit** → code-simplification + simplify. **ponytail-debt** → same idea, written by hand to `PONYTAIL-DEBT.md`. **supply-chain-risk-auditor** → a manual check (the app has no npm packages; it vendors chess.js and Stockfish; the edge functions import `npm:stripe@17` and `npm:@supabase/supabase-js@2`).
- Test setup on this PC: Python is `py` (3.14), Playwright + Chromium installed. `py src/build.py` reproduces the committed `index.html` byte for byte.

## Phase 1: Understand the codebase
- audit-context-building: checked every function named in ARCHITECTURE.md still exists (all do). Added a "Code map" section: wrapper-chain counts (bGotOne ×4, homeRender ×3, six functions ×2, nine ×1), every outside service the page talks to, where data and Pro status live.
- No third-party `<script>` tags; nothing loads from a CDN.
- Found `supabase/functions/null/index.ts` containing only `null`, likely a copy mistake.
- Webhook first read (full review in Phase 3): signature checked, updates are whole-state writes so Stripe retries are safe. To look at in Phase 3: events arriving out of order could overwrite newer subscription state; anyone can pay with someone else's user id in the link (harmless to us, but worth noting).
- Wrote `docs/APP-STORE.md`: everything left before the App Store.

## Phase 2: Code quality and simplicity (Dec 18, 2026)
- code-simplification (swap for ponytail-audit/ponytail): used a JavaScript parser (acorn) to find the exact scope of every wrapper, then removed 14 wrapper layers without changing behaviour:
  - folded into the original function: `bMsg`, `bHead` (x2), `placeResult`, `bNextItem`, `blunderResult`, `intro`, `outro`
  - original renamed `xxxBase`, wrapper became a plain function: `poolFor`, `openLesson`, `openSkills`
  - several wrappers merged into one that calls named steps: `bDraw`, `bGotOne` (`blunderWeekNote`), `grDraw` (`grCoachPanel`); `homeRender`'s steps are now named (`homePlanCards`, `homeTierName`)
- Dead code: removed `mbLoad()` and `MB_PATH` (the data was already inlined). A parser scan found no other unused functions.
- Left alone on purpose: wrappers that cross nested blocks (listed in `PONYTAIL-DEBT.md` with the reason).
- doubt-driven-development / requesting-code-review: a separate agent checked every changed function against the old code. It found one real regression: Home's load-time first paint ran before the merged `homeRender` wrapper, so the skills card and weekly plan would have been missing on first load (bringing back the layout jump fixed in b2efd90). Fixed by keeping that step's wrapper before the first paint. It also noted `blunderResult` would pick the last rather than the first duplicate id; changed to first to match exactly.
- ponytail-debt: wrote `PONYTAIL-DEBT.md`.
- Test environment note: a leftover `http.server` with a closed output pipe returned empty responses and made the first smoke run hang. Start the server fresh (`py -m http.server 8765 --bind 127.0.0.1`).

## Phase 3: Security (Dec 18, 2026)
Skills: security-and-hardening, sharp-edges, differential-review (as a separate agent tracing imported data), Supabase security advisors, and a manual supply-chain check (swap for supply-chain-risk-auditor). Semgrep: plan below, not run yet (needs Marcus's OK).

| # | Severity | Finding | Status |
|---|---|---|---|
| 1 | **High** | Opening the site with `?paid=1` turned Pro on with no payment and no account, forever (nothing re-checked it for signed-out visitors). Shareable as a "free Pro" trick. | **Fixed**: `?paid=1` only counts when signed in; signed-out visitors are asked to sign in. |
| 2 | **High** | Setting `ot_pro=true` in localStorage unlocked Pro on a device that isn't signed in. | **Fixed**: Pro only counts on a signed-in device (`proDeviceOK`); signed-in devices are re-checked against `profiles.pro` on load. Every real customer has an account, because checkout requires one. A determined user can still edit the page's JavaScript; closing that fully needs server-checked content (see PONYTAIL-DEBT.md). |
| 3 | Medium | If a Payment Link were ever missing, two buttons granted Pro locally instead of going to checkout. | **Fixed**: shows "Checkout isn't available right now" instead; removed the dead branches (`obAfterTrial`). |
| 4 | Medium | Stripe webhook trusted the event's copy of the subscription. Stripe doesn't guarantee order, so a late "updated" could turn Pro back on after a cancel. | **Fixed and deployed** (re-reads the subscription from Stripe; `stripe-webhook` version 4, Dec 18). |
| 5 | Low | Chess.com rating numbers went into the page unescaped (only exploitable if Chess.com/the proxy were compromised, or via your own synced data). | Fixed: numbers are coerced. |
| 6 | Low | Chess.com username wasn't encoded on its own in the proxy path. The proxy's allow-list already blocked misuse. | Fixed: `encodeURIComponent`. |
| 7 | Low | `esc()` didn't escape `'`. No single-quoted attributes use it today. | Fixed: escapes `'` too. |
| 8 | Low | `anon`/`authenticated` roles hold TRUNCATE on `profiles`/`progress`. Not reachable through Supabase's REST API, but unneeded. | Open: one-line `revoke truncate` migration; needs OK (live database). |
| 9 | Low | Creator codes are visible in page source; someone could use a creator's code without being referred, which would credit that creator. | Open: move code check server-side before creator payouts go live. |
| 10 | Low | `chesscom` proxy can be called by anyone (only public Chess.com paths). Uses function invocations. | Open: fine at current scale; add a rate limit if abuse shows up. |
| 11 | Low | Edge functions import `npm:stripe@17` and `npm:@supabase/supabase-js@2` (major version only). | Open: pin exact versions on next redeploy. |
| 12 | Info | Supabase advisor: leaked-password protection off. The app uses magic links and Google only, so it doesn't apply. | No action. |
| 13 | Info | No Content-Security-Policy (GitHub Pages can't set headers; a `<meta>` CSP would need inline-script hashes). | Later, with the Capacitor build. |

Checked and fine: RLS on `profiles` (read own, no user writes) and `progress` (own row only, 2 MB cap); `handle_new_user` is security-definer with an empty search_path and not callable by users; `delete-account` checks the caller's own token; webhook checks Stripe's signature and its writes are whole-state, so retries are safe; imported PGN/usernames are escaped everywhere they reach the page (agent traced every sink); no third-party scripts or CDNs; chess.js and Stockfish 19 are vendored.

Semgrep plan (for approval): install `semgrep` with pip, run the `p/javascript`, `p/typescript`, `p/secrets` and `p/xss` rulesets over `src/` and `supabase/functions/` (not `puzzles/` or the generated `index.html`), "important only" mode first.

### Phase 3 follow-ups (approved Dec 18)
- **TRUNCATE revoked**: migration `revoke_unused_table_privileges` removes TRUNCATE, REFERENCES and TRIGGER from `anon`/`authenticated` on `profiles` and `progress`. Left: anon/auth SELECT on profiles (row rules still apply), auth INSERT/SELECT/UPDATE/DELETE on progress (own row only).
- **Versions pinned** in both functions (`stripe@17.7.0`, `@supabase/supabase-js@2.120.1`, what `@17`/`@2` already resolved to). Redeployed: `delete-account` v4, `stripe-webhook` v5. All three functions checked live: webhook rejects unsigned calls, delete-account rejects a bad token, chesscom proxy answers.
- **Semgrep 1.190** (OSS, `--metrics=off`), rulesets `p/javascript`, `p/typescript`, `p/secrets`, `p/xss`, WARNING/ERROR only. Targets: the app's script blocks pulled out of `src/template.html` (line numbers kept) and the three edge functions. Run by hand rather than through the skill's runner, which needs `jq` (not installed; CLAUDE.md rules out downloading executables). One rule (`raw-html-concat`) timed out on the big script at first; re-ran with a 600 s timeout, it completed clean.
  - Result: **1 finding, false positive**: `react-unsanitized-method` at template.html:1294 (`insertAdjacentHTML(deep)`); `deep` is built from app text, engine move names and `esc()`-escaped values.
  - Not run: Trail of Bits third-party rules (the skill recommends them; not in the approved plan).

## Phase 4: speed and cost (Dec 18)
Full write-up: `docs/COSTS.md`.
- **Measured** on a mid-range phone profile (4× CPU, 1.6 Mbps, 150 ms): Home usable 2.1–2.3 s (live 1.9 s), rated puzzle opens in 1.6 s, review gives first feedback in 0.7 s and finishes a 42-move game in 70 s.
- **Speed loop** (researcher skill; target 1.6 s): 2 experiments, both slower than the current page, so no change shipped. The page is network-bound (one 284 KB gzip page). Found a large load-time layout shift (CLS ≈ 0.9), which is worth fixing later.
- **Error reporting added**: a small `<script>` before the app catches uncaught errors and promise failures and posts them to the new `client_errors` table. It sends at most 3 per visit, skips duplicates, blanks emails, sends only from the live https site (never tests or localhost), and ignores errors from other origins and browser extensions. Table: insert-only for the app (no reads), length checks, a 300-an-hour cap trigger, and a nightly pg_cron job that deletes rows older than 30 days. Privacy policy updated ("Error reports"). Read them in the Supabase table editor, or with `select * from client_errors order by at desc`.
- **Costs**: Stripe is about 90% of running costs. Supabase should go to Pro ($25) before launch, because free projects pause. GitHub Pages' terms don't allow commercial SaaS, and the bandwidth gets tight around 10k members. Recommend moving to Cloudflare Pages (needs Marcus's account).

## Phase 5: ship checklist (Dec 20, overnight)
- **CI** (`.github/workflows/tests.yml`): on every push and PR, build, check `index.html` matches, `smoke.py --strict` (0/0/0 or fail), `migrate.py`, `p19.py --quick`. First run green in about 7 minutes. Report and screenshots attached on failure. Doesn't block Cloudflare deploys (they deploy `main` on their own), so the rule is a green branch run before pushing to `main`.
- **Old saves** (`tests/migrate.py`): an old 5-level save migrates to the mountain once; course progress, lessons, rating history, blunder cards and bests survive. Found and fixed a crash: a saved value of the wrong type (bad sync, hand edit) broke the page at load. `store.get(k, d)` now returns `d` when the stored value's type differs from `d`'s; checked against every key in the real `progress` rows first (types only, no contents): all match their defaults. `curLv()` clamps a bad level.
- **Versioning and rollback**: `docs/RELEASES.md` (checklist, release log ?v=22–29 with commits, rollback by `git revert` or the Cloudflare dashboard, what doesn't roll back with git).
- **Docs**: `README.md`, `docs/adr/` with 6 short decision records.
- Not done: git tags for releases (the log table carries the commits instead).
