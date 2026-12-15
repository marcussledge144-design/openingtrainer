---
name: Opening Trainer
description: Chess training as a speedrun toward your rating goal, where every lesson, line and session is a split with a personal best to beat.
colors:
  ink-navy: "#0b0e14"
  panel-navy: "#121722"
  panel-raised: "#181e2b"
  hairline: "#222938"
  chalk: "#e8ebf1"
  slate-mute: "#8d96a7"
  pb-gold: "#f2c94c"
  ahead-green: "#3ddc84"
  behind-red: "#ff5c5c"
  on-gold: "#15110a"
  on-green: "#06140c"
typography:
  display:
    fontFamily: "JetBrains Mono, ui-monospace, Menlo, Consolas, monospace"
    fontSize: "52px"
    fontWeight: 500
    lineHeight: 1
    letterSpacing: "-0.02em"
  split-time:
    fontFamily: "JetBrains Mono, ui-monospace, Menlo, Consolas, monospace"
    fontSize: "24px"
    fontWeight: 500
    letterSpacing: "-0.02em"
  headline:
    fontFamily: "Barlow, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "18px"
    fontWeight: 700
    lineHeight: 1.25
    letterSpacing: "-0.01em"
  title:
    fontFamily: "Barlow, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "17px"
    fontWeight: 700
    lineHeight: 1.3
  body:
    fontFamily: "Barlow, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "16px"
    fontWeight: 500
    lineHeight: 1.45
    letterSpacing: "0.005em"
    fontFeature: "tnum"
  body-small:
    fontFamily: "Barlow, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "14px"
    fontWeight: 500
    lineHeight: 1.3
  number:
    fontFamily: "JetBrains Mono, ui-monospace, Menlo, Consolas, monospace"
    fontSize: "15px"
    fontWeight: 500
    letterSpacing: "-0.02em"
  label:
    fontFamily: "Barlow, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "11px"
    fontWeight: 700
    letterSpacing: "0.08em"
rounded:
  tag: "3px"
  chip: "4px"
  r: "6px"
spacing:
  row-y: "13px"
  row-x: "14px"
  gap: "12px"
  panel: "16px"
components:
  button-primary:
    backgroundColor: "{colors.pb-gold}"
    textColor: "{colors.on-gold}"
    rounded: "{rounded.r}"
    padding: "8px 12px"
    height: "40px"
  button-go:
    backgroundColor: "{colors.pb-gold}"
    textColor: "{colors.on-gold}"
    rounded: "{rounded.r}"
    height: "52px"
    width: "100%"
  button-secondary:
    backgroundColor: "{colors.panel-raised}"
    textColor: "{colors.chalk}"
    rounded: "{rounded.r}"
    padding: "8px 12px"
    height: "40px"
  segment-on:
    backgroundColor: "{colors.chalk}"
    textColor: "{colors.ink-navy}"
    rounded: "{rounded.r}"
  run-panel:
    backgroundColor: "{colors.panel-navy}"
    textColor: "{colors.chalk}"
    rounded: "{rounded.r}"
    padding: "16px"
  split-row:
    backgroundColor: "{colors.panel-navy}"
    textColor: "{colors.chalk}"
    typography: "{typography.title}"
    padding: "13px 14px"
    height: "60px"
  split-row-current:
    backgroundColor: "{colors.panel-raised}"
    textColor: "{colors.chalk}"
  pill:
    backgroundColor: "{colors.ink-navy}"
    textColor: "{colors.slate-mute}"
    rounded: "{rounded.chip}"
    typography: "{typography.label}"
  input:
    backgroundColor: "{colors.panel-raised}"
    textColor: "{colors.chalk}"
    rounded: "{rounded.r}"
    height: "42px"
---

# Design System: Opening Trainer

## Overview

**Creative North Star: "Speedrun Splits"**

Training is a run toward your rating goal. Every lesson, opening line and session is a split with a personal best you can beat, and the interface reads like a speedrunner's split list: a dense column of rows on an ink-navy ground, each with its stat and its delta against your best, numbers set in a monospace so they line up and tick like a timer. The home screen opens on the run itself (current rating large, the goal beside it, the change and the distance left) and one gold button to pick up the next split.

Color carries meaning, never decoration. Three signal colors each have one fixed job: gold for a personal best and the single main action, green for ahead or correct, red for behind or wrong. Everything else is navy, chalk and muted slate, so a lit color always tells the player something. The reward moment is a split result: time and delta against the best, turning gold with a "PB" badge when the player beats it. Every wrong move gets a plain-language explanation of why it misses and why the book move is better, so being behind is always a lesson, not just a red mark.

This world replaced the earlier "After-Hours Arcade Club" world in a full redesign; it was not seeded. It rejects the category default of a dark slate app with one green accent, and it must never feel childish, cartoony or generic. Board themes and piece styles stay user-selectable and sit outside the chrome palette.

**Key Characteristics:**
- Dark only: one ink-navy ground, no light theme (the light media query is pinned to the same dark values).
- Flat rows separated by 1px hairlines, dense like a split list, 6px corners.
- Three signal colors with fixed meaning; gold is scarce.
- Barlow for all UI text; JetBrains Mono only for numbers (ratings, counts, split times, deltas).
- Stat and delta columns right-aligned so values scan down the list.

## Colors

A near-black navy field with chalk text and three signal colors whose meaning never changes.

### Primary
- **PB Gold** (#f2c94c): Personal best and the single main action on a screen, nothing else. The primary button, the "Start today's 10" go button, the PB badge, a beaten split's delta, the rating progress fill and the PB pill. Text on gold is **On-Gold** (#15110a).

### Secondary
- **Ahead Green** (#3ddc84): Ahead or correct. Correct-move messages, positive rating change, completed lessons, mastery dots, progress bars, an "ahead" split delta, the on-state of switches. Text on green is **On-Green** (#06140c).

### Tertiary
- **Behind Red** (#ff5c5c): Behind or wrong. Wrong-move messages, negative rating change, a "behind" split delta.

### Neutral
- **Ink Navy** (#0b0e14): The page ground and the header bar.
- **Panel Navy** (#121722): Run panel, split list, trainer side panel, cards.
- **Panel Raised** (#181e2b): Buttons, inputs, the current split row, row hover, selected options.
- **Hairline** (#222938): Every border and row divider.
- **Chalk** (#e8ebf1): Primary text, and the selected state of segments, level tabs and options (chalk fill, ink text).
- **Slate Mute** (#8d96a7): Secondary text, column headers, labels, row icons.

### Named Rules
**The Three Signals Rule.** Gold means personal best or the main action, green means ahead or correct, red means behind or wrong. A signal color used for any other reason is a bug.

**The One Gold Action Rule.** A screen has at most one gold button. Selection, tabs, links and focus use chalk, never gold.

**The Board Is the Player's Rule.** Board themes and piece styles are user-selectable and are not part of this palette; never theme the board from chrome tokens.

## Typography

**UI Font:** Barlow (500 and 700 only, inlined), fallback system-ui. A condensed-leaning grotesque that reads like a sports or timing readout without getting cute.
**Number Font:** JetBrains Mono (500 only, inlined as "JBMono"), fallback ui-monospace, Menlo, Consolas. Reserved for numbers: ratings, counts, split times, deltas, prices, move lists.

Body runs with tabular numerals so any digits that stay in Barlow still align.

### Hierarchy
- **Display** (JetBrains Mono 500, 52px, line-height 1, -0.02em): The current rating in the run panel. One per screen.
- **Split time** (JetBrains Mono 500, 24px, -0.02em): The time in a split result; the delta beside it at 15px.
- **Headline** (Barlow 700, 18px, -0.01em): Panel and screen headings (trainer side panel, section heads).
- **Title** (Barlow 700, 17px, 1.3): Split row names and list item names.
- **Body** (Barlow 500, 16px, 1.45, 0.005em): Running text and explanations.
- **Body small** (Barlow 500, 14px, 1.3): Row subtitles, crumbs, secondary lines.
- **Number** (JetBrains Mono 500, 15px, -0.02em): Stats and deltas in rows, counts, pills.
- **Label** (Barlow 700, 11px, 0.08em, uppercase): Column headers ("NOW", "VS PB") and data captions that name a value on the same line ("GOAL 1500", timer labels).

### Named Rules
**The Mono Means Number Rule.** JetBrains Mono sets numbers and nothing else; words, even inside a split result or pill, return to Barlow.

**The Two Weights Rule.** Barlow ships only 500 and 700, mono only 500. Do not request other weights.

## Layout

Single column on phones, capped at 640px for home. At 900px and up, home becomes a two-column grid (360px run column, split list beside it, 20px gap, max 1060px). The trainer places the board beside the side panel on desktop (board column up to min(560px, viewport height minus 190px), side panel at least 300px) and stacks them below 760px. Main content is capped at 1100px with 14px/12px padding.

Split rows use a four-column grid: 24px icon, flexible name, 86px stat, 78px delta, 12px gap, 13px by 14px padding, 60px minimum height. Below 420px the columns tighten to 22px / 1fr / 62px / 58px with 10px gap. The whole first viewport on a phone holds the header, the run panel, the gold go button and the split list.

Breakpoints in use: 360, 420, 600, 760/761, 900px, plus hover:hover and pointer:coarse queries. On phones the trainer's action buttons stay in one scrolling row so they never cover feedback.

## Elevation & Depth

Flat. Depth comes from tonal steps (ink navy, panel navy, panel raised) and 1px hairlines, not shadows.

**Shadow Vocabulary:**
- `0 12px 40px rgba(0,0,0,.35)`: The paywall card only, floating over its scrim.
- `inset 0 0 0 3px #fff, inset 0 0 0 5px rgba(0,0,0,.5)`: Selected board square ring, so it reads on any board theme.

### Named Rules
**The Hairline Not Shadow Rule.** Separate surfaces with a 1px hairline (#222938) or a tonal step. The paywall card is the one floating surface.

## Shapes

Small, consistent corners: 6px for panels, cards, buttons, inputs, messages and the board's neighbors; 4px for the board, pills, chips and line buttons; 3px for tags and the PB badge; 2px for progress tracks and mastery dots. Split lists clip their rows inside one 6px container, and rows inside are square with hairline dividers between them. Icons are inline SVG line icons (22px in rows, 18px inline), drawn in currentColor.

## Components

### Buttons
Solid, compact and weighted.
- **Primary** (gold, on-gold text, 6px, 40px min height, 8px 12px, Barlow 700): The one main action. Hover brightens 6%, active dims to 94%.
- **Go button** (gold, full width, 52px min height, 17px): Home's resume-the-next-split action.
- **Secondary** (panel raised, hairline border, chalk text): Everything else. Hover turns the border muted grey on hover-capable devices; active drops to panel navy. Disabled sits at 40% opacity.
- **Focus** uses a chalk outline on all controls (white on board squares).

### Segments, level tabs and options
Selection is chalk, not gold: the on-state fills chalk with ink-navy text; selected options get a chalk border on panel raised.

### Pills
The header stays minimal: logo, Home, Account and Settings only. Personal bests appear where they matter (the timer during play, the split result and the vs PB column), never as an always-on header chip.

### Inputs
Panel raised fill, 6px, 42px minimum height.

### Messages and verdicts
Feedback boxes with a 1px border at 50% signal tint over a 9 to 10% signal-tinted panel: green for correct, red for wrong, gold-tinted for ambiguous verdicts. Every wrong move shows a plain-language "why": what the move misses and why the book move is better.

### Signature: Run panel
Panel navy, 16px padding, 6px. A label caption carrying the goal, the rating at display size with "/ goal" in mute mono, the change line (green up, red down, mono), and a 6px gold progress track.

### Signature: Split list
One clipped container of split rows with a "NOW / VS PB" column header. Each row: line icon, title with a muted subtitle, right-aligned stat and delta in mono. The current split row sits on panel raised; hover and press also go to panel raised. Delta colors follow the Three Signals Rule. Lesson lists reuse the same row grammar with a mono status column (green when done).

### First-run quiz
Full screen on ink navy, one question per screen, max 480px column. A segmented progress bar sits at the top (done segments slate mute, the current one chalk). Answers are 64px option rows on panel navy with a chalk border when chosen; tapping one advances. The only gold is the bottom main button. It ends on a plan panel whose rows fade up one after another (the one authored motion moment), then the free-trial offer in the same full-screen style.

### Signature: Split result
One flat line under a hairline, no box: label, mono time at 24px, delta at 15px (green ahead, red behind). On a new personal best the delta turns gold, the top hairline takes a gold tint and a small gold "PB" badge pops in (0.3s, cubic-bezier(.16,1,.3,1)); reduced-motion turns the pop off.

## Do's and Don'ts

### Do:
- **Do** keep gold (#f2c94c) for personal bests and the single main action only.
- **Do** use green (#3ddc84) only for ahead or correct and red (#ff5c5c) only for behind or wrong.
- **Do** set every rating, count, time, delta and price in JetBrains Mono 500; set all words in Barlow 500 or 700.
- **Do** separate rows with 1px hairlines (#222938) and keep corners at 6px for surfaces.
- **Do** give every wrong move a plain-language explanation.
- **Do** keep board themes and piece styles user-selectable and outside the chrome palette.
- **Do** honor prefers-reduced-motion by turning off animation and transitions.

### Don't:
- **Don't** add a light theme; the app is dark only.
- **Don't** use gold for selection, tabs, links, focus rings or decoration; those are chalk.
- **Don't** put a second gold button on a screen.
- **Don't** add drop shadows to panels or cards; the paywall card is the only floating surface.
- **Don't** nest a split result in a box inside a box; it is one flat line under a hairline.
- **Don't** put small uppercase eyebrow or kicker labels above headings; uppercase labels only name a value or a column.
- **Don't** let the chrome feel childish, cartoony or generic, and don't copy any other chess site's branding.
