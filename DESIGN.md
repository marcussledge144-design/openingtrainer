---
name: ChessSplits
description: "Chess lessons, puzzles and game review for beginners. World: The climb (light, Rubik, ink actions, green means progress). Rewritten Dec 23, 2026 to match the shipped app."
colors:
  background: "#eef1ee"
  panel: "#ffffff"
  panel-soft: "#f4f6f4"
  hairline: "#dde3df"
  ink: "#101418"
  mute: "#5e6a66"
  progress-green: "#1f9d63"
  text-green: "#177a4c"
  gold: "#a36b00"
  bad: "#c0392b"
  on-ink: "#ffffff"
  board-light: "#f0ede4"
  board-dark: "#86a38f"
  dark-background: "#121619"
  dark-panel: "#1b2024"
  dark-panel-soft: "#22282d"
  dark-hairline: "#2c343a"
  dark-text: "#eef1ee"
  dark-mute: "#9aa7a1"
  dark-green: "#6ee7a8"
  dark-gold: "#f5c451"
  dark-bad: "#ff7a7a"
typography:
  display:
    fontFamily: "Rubik, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "52px"
    fontWeight: 600
    lineHeight: 1.05
  hero:
    fontFamily: "Rubik, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "40px"
    fontWeight: 600
    lineHeight: 1.1
  hero-compact:
    fontFamily: "Rubik, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "34px"
    fontWeight: 600
    lineHeight: 1.1
  page-title:
    fontFamily: "Rubik, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "28px"
    fontWeight: 600
    lineHeight: 1.15
  section:
    fontFamily: "Rubik, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "22px"
    fontWeight: 600
    lineHeight: 1.2
  title:
    fontFamily: "Rubik, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "18px"
    fontWeight: 600
    lineHeight: 1.3
  body:
    fontFamily: "Rubik, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.45
  body-small:
    fontFamily: "Rubik, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.4
  caption:
    fontFamily: "Rubik, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.35
  micro:
    fontFamily: "Rubik, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "11px"
    fontWeight: 500
    lineHeight: 1.2
  pieces:
    fontFamily: "NotoChess"
    fontSize: "1em"
    fontWeight: 400
rounded:
  tag: "4px"
  chip: "8px"
  control: "12px"
  card: "16px"
  sheet: "22px"
  pill: "99px"
spacing:
  row-y: "12px"
  row-x: "14px"
  gap: "12px"
  panel: "16px"
components:
  button-primary:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.on-ink}"
    rounded: "{rounded.control}"
    height: "52px"
  button-secondary:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    height: "44px"
  text-link:
    textColor: "{colors.ink}"
    height: "44px"
  card:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    padding: "16px"
  home-row:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    typography: "{typography.body}"
    height: "58px"
  home-row-current:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    typography: "{typography.title}"
    height: "84px"
  coach-sheet:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sheet}"
    padding: "16px"
  pill:
    backgroundColor: "{colors.panel-soft}"
    textColor: "{colors.mute}"
    rounded: "{rounded.pill}"
    typography: "{typography.caption}"
---

> **Current world: The climb (Dec 17, 2026; header tokens rewritten Dec 23).** Type scale: 11 / 13 / 15 / 16 / 18 / 22 / 28 / 34 / 40 / 52 px (sizes under 11 only on the evaluation bar). Radii: 4 / 8 / 12 / 16 / 22 / pill. No coloured left stripes on boxes; tint the background instead. Light by default, Rubik everywhere (tabular figures for numbers), ink `#101418` main buttons, text green `#177a4c`, progress green `#1f9d63`, background `#eef1ee`, white cards, radius 16–22, sentence-case labels (no uppercase tracking), sage last-move tint. Dark is an optional Settings theme. Where older sections below mention gold main actions, JetBrains Mono numbers, 6px radii or "dark only", they describe the retired Splits world and no longer apply.

# Design System: ChessSplits

<!-- impeccable:design-map -->
Name: ChessSplits
Colors: primary: pb-gold #f2c94c; secondary: ahead-green #3ddc84; tertiary: behind-red #ff5c5c; neutral: ink-navy #0b0e14; neutral: panel-navy #121722; neutral: panel-raised #181e2b (+5 more in the sidecar)
Fonts: JetBrains Mono (display, split-time, number); Barlow (headline, title, body, body-small, label)
Type sizes: page-title 26px, display 52px, split-time 24px, headline 18px, title 17px, body 16px, body-small 14px, number 15px, label 11px
Spacing: row-y 13px, row-x 14px, gap 12px, panel 16px
Radius: tag 3px, chip 4px, r 6px
North Star: "Speedrun Splits"
Rules:
- The Three Signals Rule. Gold means personal best or the main action, green means ahead or correct, red means behind or wrong.
- The One Gold Action Rule. A screen has at most one gold button.
- The Board Is the Player's Rule. Board themes and piece styles are user-selectable and are not part of this palette; never theme the board from chrome tokens.
- The Mono Means Number Rule. JetBrains Mono sets numbers and nothing else; words, even inside a split result or pill, return to Barlow.
- The Two Weights Rule. Barlow ships only 500 and 700, mono only 500.
- The Earned Bold Rule. Bold (700) is for headings, row titles and the one gold action; secondary buttons, tabs, segments and tags are 500.
- One type scale: page title 26px, section heading 18px, body 16px, small 14px, label 11px uppercase. Prose digits are proportional; tabular figures only in mono numbers and tables.
- US English spelling throughout.
- The Hairline Not Shadow Rule. Separate surfaces with a 1px hairline (#222938) or a tonal step.
Don't:
- Don't add a light theme; the app is dark only.
- Don't use gold for selection, tabs, links, focus rings or decoration; those are chalk.
- Don't put a second gold button on a screen.
- Don't add drop shadows to panels or cards; the paywall card is the only floating surface.
- Don't nest a split result in a box inside a box; it is one flat line under a hairline.
- Don't put small uppercase eyebrow or kicker labels above headings; uppercase labels only name a value or a column.
- Don't let the chrome feel childish, cartoony or generic, and don't copy any other chess site's branding.
Do:
- Do keep gold (#f2c94c) for personal bests and the single main action only.
- Do use green (#3ddc84) only for ahead or correct and red (#ff5c5c) only for behind or wrong.
- Do set every rating, count, time, delta and price in JetBrains Mono 500; set all words in Barlow 500 or 700.
- Do separate rows with 1px hairlines (#222938) and keep corners at 6px for surfaces.
- Do give every wrong move a plain-language explanation.
- Do keep board themes and piece styles user-selectable and outside the chrome palette.
- Do let `pcFit()` place the pieces: it measures the chess font on each device so every piece stands on one line near the bottom of its square, centered left to right. Don't nudge pieces by hand in CSS.
- Do honor prefers-reduced-motion by turning off animation and transitions.
Components (18): Buttons, Pills, Inputs, Messages and verdicts, Signature: Run panel, Signature: Split list, First-run quiz, Signature: Split result, Primary Button, Go Button, Secondary Button, Segmented Control, Pill, Input, Run Panel, Split List, Split Result, Wrong-move Message
Full: .impeccable/design-full.md (read a section when you need its detail)

## Brand mark (Dec 2026)

**Split Pawn.** A pawn split down the middle; the right half sits one step higher. Idea: every session moves you one step ahead of yesterday. Files live in `/brand`.

- **Colours:** left half = text colour (`#e9ecf1` on dark, `#0b0e14` on light); raised half = accent green (`#6ee7a8` on dark, `#1f9d63` on light). One-colour black and white versions exist for single-colour use.
- **Wordmark:** "Chess" in the text colour, "Splits" in accent green, Barlow Bold, tracking −12/1000, drawn as outlines in the lockup files.
- **Clear space:** at least the width of the pawn's head on every side. **Minimum size:** 16 px for the symbol (favicon cut uses a dark tile); 96 px wide for the horizontal lockup.
- **App icon and favicon:** dark tile `#0b0e14` with the two-tone pawn; never the transparent light version on white.
- **Don't:** rejoin the halves, swap which half is raised, add gradients, shadows or outlines, or recolour the halves outside the palette.

## World: The climb (Dec 2026, approved: "i like the climb")

Light by default (dark is a Settings option). Rubik for everything, numbers in tabular figures. Surfaces: background `#eef1ee`, cards `#fff` with a `#dde3df` hairline and a soft green-tinted shadow, radius 16–22. Main actions are ink (`#101418`) buttons; green `#1f9d63` means progress only (the climb rail, done rungs, "+" deltas). Default board: Sage (`#f0ede4` / `#86a38f`).

Home is the climb: your rating on a vertical ladder from where you started to your goal, level milestones as rungs, then one ink "Continue" button and the activity list. Review keeps the board full width with the coach in a raised sheet below it.

Rules added in the design pass (Dec 28, 2026):

- **Show chess.** A card about a position shows that position, drawn by `mbHTML`. Icons are for actions and rows with nothing to picture.
- **One list, not a stack of cards.** Rows of the same kind share one panel with hairlines between them (Home, All features).
- **Bars are ink, green is progress.** A bar that shows a share or a plan is ink; only a bar that fills as you train is green.
- **Labels are sentence case.** No capital-letter labels above headings, no typed arrows; the back chevron is drawn in CSS.
- **Plans are two rows** with the price on the right, and the chosen one has the ink border.
- **Words:** real numbers instead of claims. Avoid "honest", "actually", "everything in one place", and speedrun terms.
