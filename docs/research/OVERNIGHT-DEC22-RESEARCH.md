# Overnight research, Dec 22, 2026

Three quick web-research passes (Sonnet agents, ~10 searches each). Secondary sources; anything legal is a practical checklist, not legal advice.

## 1. Features competitors have that we lack (ranked)

| # | Feature | Who has it | Size |
|---|---|---|---|
| 1 | Puzzle sprint: 3 or 5 minutes, 3 strikes, personal best | Chess.com Puzzle Rush, Lichess Storm/Streak | S–M |
| 2 | Daily streak, streak freeze, calendar heatmap, milestones | ChessKid, Chess.com, Chessable, Duolingo | S–M |
| 3 | Coordinates / board-vision trainer (name or tap the square, timed) | Chess.com Vision, Lichess Coordinates | S |
| 4 | Blindfold / visualisation drills | Chess.com Vision, Lichess | M |
| 5 | Endgame practice library (key positions vs engine, win/draw target) | Lichess Practice, Chessable | M |
| 6 | Human-like named bots with hints and takebacks | Chess.com bots, Noctie | M |
| 7 | Live coach warnings while playing ("your queen is hanging") | Chess.com Coach, Noctie | M |
| 8 | Per-phase coach report after import (opening/middlegame/endgame) | Aimchess, Chess.com Insights | M |
| 9 | Your own mistakes auto-queued into the daily set, tagged by habit | Noctie, Aimchess | S |
| 10 | Spaced repetition with visible "due today" count and Again/Good grades | Chessable MoveTrainer, Chessbook | S |
| 11 | Personal notes on positions/lines | Lichess Studies, Chessbook | M |
| 12 | Motif-first tactic trainer with a mastery meter per motif | Chessable, ChessKid | M |

Prices for context: Chessable $11.99/mo, Aimchess $9.99/mo, Noctie about $14/mo. At $4 the gap is retention, not price.

## 2. Teaching-design patterns

- **Tours:** long forced tours get skipped. A good tour is short, skippable and has a counter ("2 of 6"). Each step is one sentence with one highlighted element, and it can be replayed later from Settings. Show it after the first win, not before (Duolingo, Appcues, Shopify guidance).
- **Lessons:** Brilliant and Chess.com use learn by doing: a short coach line, a demo move, then "your turn". When an answer is wrong, the feedback names the specific mistake and gives one line on why. Duolingo Chess uses a hint ladder: first text, then a highlighted piece, then a big arrow after 2 wrong tries.
- **Home:** one dominant next action that says exactly what happens ("Continue: Level 4, Lesson 3"). Daily goal chosen after the first lesson. Streaks should never feel punishing; offer a freeze or rest day.
- **Five small changes to borrow:** a labelled Continue button (Duolingo); a daily goal (Duolingo); account creation after the first win (Duolingo, Brilliant); a hint ladder (Duolingo Chess); specific "why" feedback plus a mute toggle (Brilliant, Chess.com).

## 3. Legal checklist (Washington sole proprietor, US subscription app)

- **Auto-renewal:** The FTC click-to-cancel rule was vacated on Jul 8, 2025, but ROSCA and the FTC Act still apply. California ARL (AB 2863, from Jul 1, 2025) is the safe baseline everywhere and requires:
  - clear terms next to the button;
  - express consent;
  - cancel as easy as signup;
  - a reminder before a trial converts;
  - an annual reminder for yearly plans;
  - price-change notice.

  **Gap:** the trial-ending email isn't built yet (launch item 11).
- **Privacy:** CCPA thresholds aren't met, and the Washington My Health My Data Act doesn't apply to chess data. Assume GDPR applies for EU visitors. That means stating lawful bases, rights (access, deletion, export), international transfers, processors and retention. Supabase and Stripe offer DPAs.
- **Cookies:** ePrivacy covers localStorage too, but strictly necessary storage (sign-in, progress, settings) needs no consent. Our visit counter stores no identifier, so no consent banner is legally required. A non-blocking notice is optional.
- **Minors:** COPPA (amended rule in force Apr 22, 2026) requires stating "13 and older" and deleting under-13 accounts we learn about. Under 18 needs a parent or guardian to pay. Keep marketing aimed at teens and adults.
- **Creators:** FTC Endorsement Guides: creators must disclose (#ad / "I earn commission") in the video itself. Give them approved claims and ban results guarantees. The FTC fake-reviews rule (Oct 2024) means real testimonials only, with permission.
- **Address:** No US law requires a street address on the website. CAN-SPAM needs a postal address (PO box or registered virtual mailbox) in marketing emails, and trial reminders are borderline. The EU e-commerce rules want a geographic address. **Marcus to decide:** get a PO box or virtual mailbox.
- **Accessibility:** WCAG 2.1/2.2 AA is the yardstick. That covers contrast 4.5:1, alt text, keyboard use (including a keyboard way to move pieces), visible focus, labels, and a way to stop motion. Publish an accessibility statement.
- **Tax:** Since Oct 1, 2025, Washington taxes digital automated services/SaaS (ESSB 5814). **Marcus to check** with the DOR or an accountant, and consider Stripe Tax.
- **Other:** Stockfish GPLv3 needs the license text plus a link to the exact source on a credits page. Use "Lichess"/"Chess.com" names only descriptively, with a not-affiliated line (already in the terms). W-9/1099 for creator payouts.
