# Overnight work, Dec 22, 2026: what to keep

Everything is on branch **`overnight-dec22`**. Nothing is live: main and chesssplits.com are unchanged (still ?v=39). Each item below is its own commit, so we can keep some and drop others.

How to look at it before deciding: I can put it on a preview, or you can say "push it live" for all of it, or list the parts to keep.

## 1. Getting around the app (your "make it simpler" ask)

| What | Where | Keep? |
|---|---|---|
| **Tab bar**: Home, Learn, Puzzles, Practice, More. On phones it sits at the bottom and hides itself while a board is on screen (lessons, drills, review, play), so the pinned board keeps its room. On computers it sits in the header and adds Review. | every screen | |
| **All features screen** (More): every feature in one list with one line on what it does, grouped Train / Openings / Your games / Progress / Account and help, plus links to the legal pages. Explorer, Repertoire, Endgames, Stats and Play were hard to find before. | More tab | |
| **Manage plan in the Account menu.** Cancelling used to be reachable only from the Goal planner screen. California's auto-renewal law wants cancel to be as easy as signing up. | Account, and More | |
| **First-time tour**: 6 short spotlight steps on Home (Continue button, Learn, Today's 10, Review, More). It shows once, has a step counter, can be skipped (Escape works) and can be replayed from More, "Show me around". | Home, first visit after onboarding | |
| **Thank-you card**: right after paying, the tour's first card says "Thanks for joining ChessSplits" and gives the real first-charge date. It replaces a separate thank-you page, because Stripe sends people back into the app. | after checkout | |

## 2. New training features (from the competitor research)

| What | Copied idea from | Keep? |
|---|---|---|
| **Board vision**: the coach names a square and you tap it, 30 seconds, best saved per side. Options are White, Black or both, and coordinates shown or hidden. A second drill, **Name it**, lights up a square and you pick its name from 4 buttons (its own best). | Chess.com Vision, Lichess Coordinates | |
| **Puzzle sprint**: 3 minutes, 3 mistakes end it. Puzzles start about 300 under your puzzle rating and get harder with each solve. It never changes your puzzle rating, and your best is saved. Open it from Puzzles, Sprint, or from More. | Chess.com Puzzle Rush, Lichess Storm | |
| **Blunder warning vs the engine**: before a move that leaves a piece worth 3+ free to take, the coach says "Careful. After this move your queen on g4 could be taken for free." and offers Pick another move or Play it anyway. Pawns and fair trades are never flagged. There is a Settings switch, on by default. | Chess.com coach | |
| **Fork intro tutorial (Prompt 20E)**: the first time you open a fork lesson, a full-screen tutorial plays before it. (1) what a fork is, (2) the knight jumps to c7 with check and wins the rook, (3) a pawn forks a knight and a rook, (4) the queen gives check and wins a bishop, (5) "Now you find one" with a Show the answer button. It has Back, Next, Replay, Skip, swipe and Escape, and "Watch the fork intro" stays on the lesson card. Every position is checked by the test (legal, and the forking piece can't be taken). Text only, with room for your recorded voice later. **The spec says to show you forks before writing pins, skewers and the rest.** | your complaint from Dec 21 | |
| **Keyboard on the board**: arrow keys move between squares, and Enter picks up and places a piece. Squares already had spoken names. | accessibility (WCAG) | |

The full ranked list of 12 features competitors have and we don't is in `docs/research/OVERNIGHT-DEC22-RESEARCH.md`. Not built yet, biggest first: human-like named bots, a per-phase coach report after importing games, a blindfold/visualisation drill, notes on positions, and a per-motif mastery meter.

## 3. Website basics (your checklist)

| Item | Status |
|---|---|
| Custom 404 page | **New** `404.html`. Cloudflare must be set to serve it (see "You need to do" below). |
| Main button above the fold, sticky on mobile | Already true: "Get started" is pinned to the bottom of the first screen on phones. |
| Meta title and description per page | **New**: the app now has a real title, description and canonical link. Every static page has its own. |
| Open Graph image | Already there (1200x630). Added size and alt tags. |
| Favicon set | Already there (ico, svg, apple-touch, 192, 512, maskable, manifest). |
| robots.txt and sitemap.xml | **New**. The sitemap rebuilds with `py src/build.py`. |
| Alt text, colour contrast, labels, clear button names | **New check** `tests/a11y.py` (in CI): 0 problems on 11 app screens in phone/desktop and light/dark, and on every static page. |
| Mobile breakpoints | Already covered: smoke runs at 390 and 1280. The tab bar switches at 760. |
| Loading and form error states | Already in place (puzzle loading, sign-in errors, creator-code errors). Sprint says so if puzzles fail to load. |
| Thank-you page | In-app thank-you card (above). |
| Privacy policy | **Rewritten**: legal bases, your rights, transfers to the US, retention, children under 13, security. It keeps your existing facts. |
| Terms | Unchanged wording, now with the shared site style and footer. |
| Cookie policy and consent | **New** `cookies.html` lists every browser storage item. No banner: we use no tracking cookies, so consent isn't required (ePrivacy "strictly necessary"). The welcome screen now has one line: "No ads, no tracking cookies. Storage · Privacy · Terms". |
| Refund policy | **New** `refunds.html`: how to cancel (Manage plan) and the 7-day refund. Same rules as the terms. |
| Accessibility statement | **New** `accessibility.html`. |
| Contact page and business details | **New** `contact.html`. Postal address says "available on request by email" (see below). |
| Analytics | Already installed: our own cookieless visit counter (no IP, respects Do Not Track). No Google Analytics, so no banner needed. |
| Fake reviews and testimonials | None found anywhere. |
| Form consent | The paywall already says "By starting your trial you agree to the Terms and Privacy Policy", with the real price and renewal next to the button. |

## 4. You need to do (I couldn't or shouldn't)

1. **Postal address.** No US law requires a street address on the site. But CAN-SPAM needs one in marketing emails (trial reminders are borderline), and EU rules want one. A PO box or a registered virtual mailbox keeps your home address private. Tell me the address and I'll add it to Contact and the footer.
2. **Trial-ending reminder email** (launch item 11). California's auto-renewal law expects a reminder before a free trial turns paid. I removed a sentence from the refunds page that promised one, because it isn't built yet.
3. **Washington sales tax.** Since Oct 1, 2025, Washington taxes digital services like ours (ESSB 5814). Check with the Department of Revenue or an accountant. Stripe Tax can collect it.
4. **Cloudflare 404 setting.** If the site runs as a Worker with static assets, set `not_found_handling = "404-page"` (dashboard or wrangler config), or the new 404 page won't show. Pages projects pick up 404.html by themselves.
5. **Claims to double-check:** the welcome screen says "From your first move to 2000", and the paywall says "Other apps charge about $80 or more a year for unlimited game review". Both look fair to me, but they are yours to stand behind.
6. **Creators:** their videos must say #ad or "I earn commission" in the video itself (FTC). Worth a line in the creator agreement.
7. **Backups:** the privacy policy says deleted accounts leave backup copies "normally within 30 days". The off-site copies on your PC should follow that too (delete ones older than 30 days).

## 5. Tests

`tests/p20e.py` (new, in CI) covers the fork tutorial. `tests/nav.py` (new, in CI) covers the tab bar, All features, the tour and thank-you, Board vision, Puzzle sprint, the blunder warning and the keyboard. `tests/a11y.py` (new, in CI) covers alt text, names, labels and contrast. Smoke, p20d, p20, launch, migrate, p19 and p18 all pass.

A separate code review of everything built tonight found six things, all fixed: (1) arrow keys on a focused square were blocking left/right move stepping in Learn and game review; (2) Puzzle sprint could double-end a run if you tapped fast after the third mistake or pressed Go again quickly; (3) the tab bar was re-checking the page on every board redraw (now only when screens open and close); (4) Play it anyway now checks it is still your turn; (5) the fork intro could leave a stray animation if reopened mid-play; (6) Tab now stays inside the fork intro and the tour.
