# Design review: making ChessSplits look hand-made (Dec 23, overnight)

You asked two things: which tools people use to keep AI-built sites from looking AI-made, and what we should change on ours. **Update, Dec 23 (after Marcus said go):** items 1, 2, 3, 4, 5, 6 and the welcome-screen copy from 7 are built and shipped in ?v=41; see "What got built" at the end. Item 8 (share image) shipped in ?v=42. The tool research is in `docs/research/design-tools.md`.

## Short answer

The app already avoids the loudest tells: no purple gradients, no glass effects, no sparkle icons, no fake reviews, no "Unlock your potential" copy. What gives it away now is quieter:

1. **The first screen has no chess on it.** A new visitor from TikTok sees a headline, two paragraphs and a big empty middle. Every chess site a person trusts shows a board right away.
2. **Home is a stack of identical cards.** Six white boxes with a small icon, a bold title and a grey line, all the same size. That is the most common AI layout.
3. **Too many small type sizes and corner shapes.** The CSS uses 14 different font sizes (11–40 px) and 8 different corner radii. A designer picks about 5 sizes and 2–3 radii and repeats them. The mix reads as assembled, not designed.
4. **Three buttons compete at the top of Home:** "Find your strengths", "Quick 2-minute level check" and "Continue: The rook". None of them is clearly the next step.
5. **A coloured stripe down the left side of some boxes** (7 places). Roundups list this as a standard AI tell.

## Changes I recommend, in order

Each item has the effort, the risk, and what you'd see.

### 1. Put a live board on the welcome screen (small, low risk)
- **Now:** text only, with a big empty middle on phone and desktop.
- **Change:** a small board under the headline that plays one 4-move idea on a loop, such as the fork from the new intro (knight jumps, arrows appear). No video, no stock image. It's our own board.
- **Why:** it's the clearest "this is a real chess product" signal, and it shows the teaching style before the paywall.

### 2. Give Home one next step (medium, low risk)
- **Now:** three stacked buttons plus six equal cards.
- **Change:** one large "Your next step" card at the top that says exactly what to do ("Lesson 3 of Base Camp: forks. About 6 minutes") with a single button. Under it, two smaller rows (Today's 10 and Review). Everything else stays in More.
- **Why:** this covers your Hick's law and Fitts's law points, and it stops looking like a feature grid.

### 3. Vary the Home blocks by importance (medium, low risk)
- **Change:** make the Learn card wide with the mountain progress drawn in (the level dots you already have), make Today's 10 show its 10 small squares filling in, and make Review a plain text row. Sizes should differ because importance differs.

### 4. Pick a type scale and a radius scale (medium, medium risk because it touches every screen)
- **Type:** 13 / 15 / 17 / 22 / 30 / 40 px, mapped to small, body, lead, h3, h2, h1. Merge 11→13, 12→13, 14→15, 16→17, 18→17, 20→22, 24/26→22 or 30.
- **Radius:** 8 px for buttons and inputs, 14 px for panels, and round for pills and dots. Drop 4, 12 and 18.
- **How:** CSS variables, one screen at a time, with smoke screenshots before and after.

### 5. Remove the left-stripe boxes (small, low risk)
- Swap the 7 coloured left borders for a light tinted background, or a small label at the top ("Coach", "Your mistake").

### 6. Drop the unused Barlow font (small, no visual risk if unused)
- Two weights of Barlow (about 57 KB) and a mono font (about 28 KB) are embedded in the page as base64, for 8 old rules, while the site is otherwise Rubik. Removing it makes the type consistent and the page lighter. It needs a quick check of the 8 places Barlow is still used.

### 7. Write copy from real moments, not features (ongoing)
- Good: "Castle kingside: move your king from e1 to g1."
- Weaker: "A coach and a plan, not just puzzles." It's fine, but it's a pattern ("not X, but Y") that roundups flag. Try: "Learn the moves, the tricks and the plans, one short lesson at a time."
- Keep "From your first move to 2000" only if we can back the 2000 (it's on the open list from last night).

### 8. Use real screens in marketing and the share image
- The share image (og-image) and any TikTok end card should show an actual board from the app, not an illustration.

## Your 10 UI notes: what I did and what I'd skip

| Note | Verdict | What happened tonight |
|---|---|---|
| Pulse to confirm success | **Keep** | Done. Right answers, solved puzzles, mates and every "Saved" button now pulse. |
| Expand the same element, don't swap it | **Keep, later** | Best fit is the lesson start card growing into the board, and Home cards growing into their screen. That's a bigger change, and it belongs with item 2 above. |
| Crossfade icons with a blur | **Small win** | Few icons swap in the app now (the sound and theme toggles). Worth doing when we touch Settings. |
| Rubber band past the edge | **Keep where it fits** | Done on the intro walkthrough swipes. Scrolling lists already rubber-band on iPhone. Don't add it to boards: dragging pieces needs a hard edge. |
| Reveal with masks (wipe) | **Use sparingly** | Done on the intro headings and tour headings. I'd keep it off everyday screens so it stays special. |
| Stage the focus: dim the rest | **Keep** | Done. The tour already dims the page. Now the blunder warning dims the board except your move and the piece in danger. |
| Frequency of use: animate less over time | **Keep** | Done. The success pulse is full for your first 30 successes, softer up to 150, then a calm glow. |
| Fitts's law | **Keep** | Bottom tab bar on phones (from last night), 44 px minimum tap areas (checked by smoke), full-width main buttons. Item 2 above takes it further. |
| Hick's law | **Keep** | The new drills went into a separate "Quick drills" group, so the Train list got shorter. Item 2 is the big one. |
| Doherty threshold (under 400 ms) | **Already met** | Every button reacts on press. Moves draw immediately. "Thinking…" shows while the engine works, and the new drills show "Loading…" while their puzzles download. Engine replies take longer by design, but the move you made appears at once. |

## Tools I'd use, and how
1. **Impeccable** (already installed): its `critique` and `audit` commands on Home, Learn and the paywall. Its detector needs `npx`, which downloads and runs a package. Under our rules I didn't run it. If you're OK with it, it's the quickest objective check.
2. **emil-design-eng** (installed): for the "expand, don't swap" and blur-crossfade work.
3. **Taste Skill's copywriting skill** (not installed): only if you want a second pass on copy. It's MIT, but it needs installing, so that's your call.
4. **Skip:** big style catalogues (ui-ux-pro-max, style-recipe skills). They push toward whatever is trendy, which is how the AI look spreads.

## Decisions for you
- Items 1, 2, 3 and 5: OK to build as shown?
- Item 4 (type and radius scale): go ahead screen by screen?
- Item 6: remove Barlow?
- OK to run `npx impeccable detect` once?

## What got built (Dec 23, after your go-ahead)
- **Welcome board:** a small board under the headline plays a knight fork on a loop (Nc7+, the king moves, Nxa8), with one caption line per step. Reduced-motion users see the fork position still. "Get started" stays on screen at 375x812 and 1280x720.
- **Copy:** "A coach and a plan, not just puzzles. From your first move to 2000." is now "The moves, the tricks and the plans, one short lesson at a time." (the unproven 2000 claim is gone). The legal links no longer wrap one word onto its own line.
- **Home, one next step:** a beginner with no lessons done sees "Start with lesson 1." and a single ink "Start: The rook" button, with "Already know the rules? Find your strengths" as a text link. Anyone else sees "Find your strengths" as the button and the quick check and lessons as "Or…" links. Rated players keep the climb ladder, which already had one main action.
- **Home rows:** the current row (Learn or Today's 10) is taller with a bigger title; Learn shows a progress bar for the level; Goal planner is a quiet dashed row.
- **Stripes:** the two left-stripe notes in game review are now tinted boxes.
- **Fonts:** Barlow and the mono font are gone; everything is Rubik with even-width digits. The page is 86 KB lighter.
- **Scales:** font sizes went from 29 values to 14 (10 in the scale, 4 tiny evaluation-bar labels kept); radii from 17 to 6. DESIGN.md's token header now describes the real light theme instead of the retired dark one.
- **Impeccable detector:** 77 findings before, 35 after. What's left: 29 one-off colours (move-quality colours, piece sets, share-card art), the evaluation-bar micro labels, the optional Neon piece set's glow and one fallback font name. None are layout problems.
- **Bug found on the way (already live before this):** on first load the Home Learn row could name a lesson from the old 5-level map (for example "Level 2 · next: Free pieces") while the button opened a different one. Home now refreshes once the 20-level Learn code is ready, so the row, the button and the lesson that opens always match. `tests/home.py` checks it.
- **Share image (?v=42):** the link preview is now the light theme with the app's own board showing the knight fork, instead of the dark logo card.
