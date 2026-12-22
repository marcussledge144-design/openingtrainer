# Prompt 20: Fixes from Marcus's own training (Dec 21, 2026)

Marcus trained in the app himself and found five problems. Each part below is its own prompt: run them one at a time, in the order given (A and B are small and high impact; C, D and E are bigger). Every part **starts by checking**: reproduce the problem and write down what you found before changing anything. If you can't reproduce it, say so and stop that part.

Read first for every part: CLAUDE.md, PRODUCT.md, DESIGN.md, docs/ARCHITECTURE.md, docs/TESTING.md, docs/WORKING-WITH-MARCUS.md. Edit `src/template.html` only, rebuild with `py src/build.py` and `py tests/mktest2.py`, and test on a phone size (390x844) and desktop, in light and dark. Smoke must stay 0/0/0. Add a check for each fix to an existing test file (or a new `tests/p20.py`, added to CI). Ship each part on its own branch: green CI, then push to `main`.

Line numbers below are approximate (checked Dec 21). Search before editing.

---

## A. Buttons are finicky on mobile (highest priority) — DONE Dec 21, ?v=36: click handlers read `e.target.id`, so taps on a button's label or icon did nothing; fixed with `eid(e)`, test `tests/p20.py`

**Marcus:** "the buttons are also finnicky on mobile, i was having to press them many times to get to the next move when trying to learn kings indian."

**Check first:**
- Open the King's Indian course (`kid`) on a phone viewport with touch emulation (Playwright `has_touch=True`, `is_mobile=True`) and step through the watch and drill steps with real taps (`page.tap`), not `.click()`. Count the taps it takes to move forward.
- Candidates to rule in or out:
  - a `pointerdown` handler on the document (~3538) that eats the tap;
  - the board's `touch-action:none` (~916) swallowing taps near the buttons;
  - a button that re-renders on `pointerdown`, so the `click` lands on a new element;
  - a move animation or timer that ignores taps while it runs;
  - a hover-only style;
  - buttons too small or overlapped by another element (check `elementFromPoint` at the button's center);
  - a `disabled` state during the engine's reply.
- Check every "next" control: `#bNext`, `#bNextStep`, `#lcNext`, `#bNextL` and the course step buttons. Also check the board itself: tap a piece, then tap its target square.

**Build:** fix the root cause, not by adding more listeners. Every button needs to work on the first tap. Add a test that taps through 10 course steps with `page.tap` and fails if any tap doesn't advance.

---

## B. Review: long notes push the board off screen — DONE for game review Dec 21, ?v=37 (sticky board, note first, `grFit`); lessons, puzzles, Today's 10 and drills (`#bLesson`, `bFit`) done in ?v=38

**Marcus:** "when prompts are a bit longer in review, you cannot see the whole board and the prompt at the same time."

**Check first:** in game review (Lichess and Chess.com review, with the `demo` sample game) and in blunder drills, find the longest coach notes, e.g. from `deepWhy` / `explainWrong` and `bookLeftText` (~1860). Screenshot 390x844, 375x667 (small iPhone) and 1280x800. Measure whether the board and the full note fit in the viewport together.

**Build:** board and note always visible together, without scrolling:
- On phones, the note sits in a fixed-height area under the board that scrolls inside itself (with a fade hint when there's more), or the board shrinks to fit (`min(100vw, 100dvh - note height - controls)`).
- On desktop, the note sits beside the board.
- Keep the move controls reachable with a thumb.
- Don't cut text. The test asserts the board and note are both fully inside the viewport for the longest note at 375x667.

---

## C. Brilliant moves don't match Chess.com

**Marcus:** "chess.com has reported a few of my moves brilliants and chesssplits does not say the same."

**Check first:**
- The brilliant rule is at ~1789: best move (or ≤20 cp loss), the position before is under +400, the position after is ≥ −100, and the move gives up material worth at least 2 (3 when it mates).
- Ask Marcus for 2–3 of his games where Chess.com said "Brilliant". He can paste the game links or his username plus the dates; never ask for a password.
- Run them through our review and log, for each move Chess.com marked: our class, the loss, the eval before and after, `sacSize`, and the engine depth.
- Find which condition fails. Likely ones:
  - engine depth too low to see the sacrifice work;
  - `sacSize` missing pieces that are left hanging rather than captured;
  - the before-eval cap;
  - only counting the moving piece.

**Build:** move our rule closer to Chess.com's published idea: a good piece sacrifice, where you weren't already completely winning and the move isn't the only obvious recapture. Don't copy Chess.com's code or wording. Re-analyze the moves Marcus marked at a higher depth before deciding. False brilliants are worse than missed ones: keep a test set of 10 known positions (5 brilliant, 5 not) and require all 10 to come out right. If our label still disagrees with Chess.com on purpose, add one line in the review explaining what "Brilliant" means here.

---

## D. Chess.com-style board controls: arrows, marks, premoves — DONE Dec 21: one module for every board (Prompt 20D block, overlay `svg.bd-ov`); phones use press-and-hold to mark and hold-and-slide for arrows instead of a draw toggle; test `tests/p20d.py`

**Marcus:** "we also need to add chess.com pre move mechanics, such as the arrows, right clicking to mark, and actual pre moves."

**Check first:** list every board in the app (`#board`, `#xboard`, `#pboard`, `#bboard`, `#yboard`, `#rboard`, the Learn boards) and how each takes input (click-to-move, drag, or both). Note which ones play against the engine or an opponent's reply; only those need premoves.

**Build, as a shared board module all boards use (no copy per board):**
1. **Right-click a square** to mark it with a colored ring. Right-click again to clear it.
2. **Right-drag** draws an arrow. Holding Shift, Ctrl or Alt changes the color, like Chess.com. Left-click anywhere clears marks and arrows.
3. **Premoves:** on boards where the engine or a scripted reply moves next, the player can make a move while it's not their turn. Show it highlighted. It plays right after the reply if it's still legal; otherwise it's dropped quietly. Right-click cancels it. Allow one premove (more is optional).
4. **Phones have no right-click.** Use long-press on a square to mark it. For arrows, add a small "draw" toggle in the board toolbar. Long-press must not break normal taps (see part A).
5. **Settings:** "Show arrows and marks" (on) and "Premoves" (on), stored in a new `ot_board` key as `{marks:true, premove:true}`. Old users get the defaults; no migration is needed for a new key.
6. Marks and arrows are visual only. They never count as a move, a wrong answer or a hint in lessons, drills or puzzles.

Test it: right-click marks, the arrow drag, a premove played after the engine's reply, an illegal premove dropped, and the long-press mark on a phone viewport.

---

## E. Intro lessons start with a full-screen tutorial — FORKS BUILT Dec 22 on branch overnight-dec22 (5 scenes, `INTROS.fork`, test `tests/p20e.py`), waiting for Marcus before writing pins, skewers and the rest

**Marcus:** "in introductory courses it should start with a full screen tutorial. for example, when first learning forks the board should come up, a narrator or text tells you what a fork is and then shows you how it may look with different pieces."

**Check first:**
- List every introductory lesson in `curriculum.js` (`LEVELS2`): the first lesson of each tactic theme (forks, pins, skewers, discovered attacks, double check, mate patterns, and so on) and the basics.
- For each, note what the player sees before the first puzzle today.
- Check what `docs/LEARN.md` says about lesson kinds.

**Build:** a new lesson step kind, `intro`, that runs before the first puzzle of a theme the first time a player meets it:
- **Full screen:** a board and a short caption area. The caption is text only. No AI voice: Marcus rejected AI voiceovers as too robotic. Leave room for a recorded voice later.
- **3–5 scenes per theme.** Each scene sets a position, animates one or two moves, and draws arrows on the attacked pieces (reuse part D's arrows, or build them here first if D isn't done).
- Fork example:
  1. "A fork is one piece attacking two things at once."
  2. Knight fork on king and rook.
  3. Pawn fork on two pieces.
  4. Queen fork.
  5. "Now you find one."
- **Controls:** Next, Back, Skip and Replay. Swipe left or right on phones. "Watch again" later from the lesson card.
- **Seen state:** a new key `ot_intro` = list of theme ids already seen. Never block a returning player; Skip is always visible.
- **Writing:** friendly-coach tone, plain words, beginner level (PRODUCT.md). Positions must be legal and the idea must be the only thing happening on the board. Verify every position with chess.js.
- **Order:** build forks first. Show it to Marcus before writing the rest.

Test: the intro shows once, Skip works, Replay works, and puzzle progress and stars are unchanged.

---

## Done means
- Each part is shipped on its own `?v=N` with a line in docs/RELEASES.md and docs/HISTORY.md.
- Each part has a test in CI.
- Marcus has re-tried the King's Indian course on his phone (part A) and the review notes (part B).
