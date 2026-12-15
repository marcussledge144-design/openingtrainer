---
name: Opening Trainer
description: A dark, focused chess study room that lights up like an arcade when you get it right.
colors:
  felt-night: "#14161a"
  panel-slate: "#1d2026"
  panel-raised: "#252932"
  hairline: "#333845"
  chalk: "#e8eaf0"
  smoke: "#9aa1b2"
  correct-mint: "#6ee7a8"
  trophy-gold: "#f5c451"
  miss-coral: "#ff7a7a"
  board-maple: "#ead9b8"
  board-walnut: "#a07c55"
  paper: "#f4f1ea"
  forest: "#157a4b"
typography:
  display:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "26px"
    fontWeight: 800
    lineHeight: 1.1
  headline:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "20px"
    fontWeight: 700
    lineHeight: 1.25
  title:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "17px"
    fontWeight: 700
    lineHeight: 1.3
  body:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.45
  label:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.4
  mono:
    fontFamily: "ui-monospace, Menlo, Consolas, monospace"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.8
rounded:
  sm: "8px"
  md: "12px"
  lg: "16px"
  pill: "99px"
spacing:
  xs: "6px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "20px"
components:
  button-primary:
    backgroundColor: "{colors.correct-mint}"
    textColor: "#0b1a12"
    rounded: "{rounded.sm}"
    padding: "8px 12px"
  button-secondary:
    backgroundColor: "{colors.panel-raised}"
    textColor: "{colors.chalk}"
    rounded: "{rounded.sm}"
    padding: "8px 12px"
  chip:
    backgroundColor: "{colors.panel-raised}"
    textColor: "{colors.chalk}"
    rounded: "{rounded.pill}"
    padding: "6px 12px"
  chip-active:
    backgroundColor: "{colors.correct-mint}"
    textColor: "#0b1a12"
    rounded: "{rounded.pill}"
  card:
    backgroundColor: "{colors.panel-slate}"
    textColor: "{colors.chalk}"
    rounded: "{rounded.md}"
    padding: "12px"
  home-tile:
    backgroundColor: "{colors.panel-slate}"
    textColor: "{colors.chalk}"
    rounded: "{rounded.lg}"
    padding: "20px 18px"
  input:
    backgroundColor: "{colors.panel-raised}"
    textColor: "{colors.chalk}"
    rounded: "{rounded.sm}"
    padding: "9px 10px"
  pro-badge:
    backgroundColor: "{colors.trophy-gold}"
    textColor: "#14161a"
    rounded: "{rounded.pill}"
    padding: "3px 10px"
---

# Design System: Opening Trainer

## Overview
**Creative North Star: "The After-Hours Arcade Club"**

A chess club room late at night: dark slate walls, a single warm wooden board under the lamp, nothing on the table that isn't the game. The room is calm on purpose, because studying openings and tactics takes focus and the user is often on a phone for a few minutes a day. The arcade half shows up only when it is earned. A correct move, a nailed line, a three-in-a-row streak or a kept daily streak lights the room with mint green, a sound, and a small, quick reward. Then it goes quiet again.

The interface is calm with rewarding moments, not loud everywhere. The board is the brightest, warmest object on screen; chrome recedes into slate. Mint means "right / go / you did it", gold means "premium / trophy", coral means "miss". Those three meanings never swap. The look rejects generic SaaS dashboards (gradients, glassmorphism, stock illustrations) and the cluttered sidebar-heavy layout of big chess sites.

**Key Characteristics:**
- Dark slate room, warm wood board as the focal point
- One accent family with fixed meanings: mint correct, gold premium, coral miss
- Flat surfaces separated by 1px hairlines, not shadows
- Rewards are short bursts (color, sound, dots filling), never persistent noise
- Phone-first: one column, big tap targets, board as wide as the screen allows

## Colors
A near-black slate room with one bright mint signal, a gold trophy and a warm wooden board.

### Primary
- **Correct Mint** (#6ee7a8): the only "go" color. Primary buttons, active tabs/chips, selected square outline, correct-move messages, streak dots, progress fills. In light mode it becomes **Forest** (#157a4b).

### Secondary
- **Trophy Gold** (#f5c451): Pro badge, paywall card border, "save" ribbons, hint ring on the board. Never used for plain actions. Light mode: #a36b00.

### Tertiary
- **Miss Coral** (#ff7a7a): wrong-move messages and error verdicts only. Light mode: #c0392b.

### Neutral
- **Felt Night** (#14161a): page background. Light mode **Paper** (#f4f1ea).
- **Panel Slate** (#1d2026): cards, tiles, top bar, modals. Light mode #fff.
- **Panel Raised** (#252932): inputs, chips, secondary buttons, message wells. Light mode #f0ece2.
- **Hairline** (#333845): every border and divider. Light mode #d9d3c4.
- **Chalk** (#e8eaf0): primary text. **Smoke** (#9aa1b2): secondary text, captions, inactive tabs.
- **Board Maple / Board Walnut** (#ead9b8 / #a07c55): default board squares, overridden per board theme (`.bt-*`).

### Named Rules
**The Three Signals Rule.** Mint is right, gold is premium, coral is wrong. A screen that uses gold for a normal button or mint for a warning is broken.
**The Lamp Rule.** The board is the warmest, brightest thing on screen. Chrome never competes with it in saturation.

## Typography
**Body Font:** the device's system UI font (system-ui, -apple-system, Segoe UI, Roboto). No web fonts: the app ships as one offline file. **Mono:** ui-monospace for move lists and pasted PGN, so notation lines up.

### Hierarchy
- **Display** (800, 26px, 1.1): prices and big numbers on plan cards.
- **Headline** (700, 20px, 1.25): home tile titles, stat numbers.
- **Title** (700, 17px, 1.3): panel and section headings, logo.
- **Body** (400, 15px, 1.45): all running text and buttons.
- **Label** (400, 13px, 1.4): captions, chip text, helper notes, in Smoke. 12px is the floor for anything a user must read.
- **Mono** (400, 13px, 1.8): move lists.

## Layout
Single centered column, max 1100px, page padding 14px 12px 60px. Home is a vertical stack of full-width tiles (12px gap). The trainer is a two-column grid (board up to 440px, side panel fills the rest, 16px gap) that collapses to one column under 760px. Spacing steps: 6, 8, 12, 16, 20px. Card grids use auto-fill with a 250px minimum.

## Elevation & Depth
Flat. Depth comes from tonal layers (Felt Night → Panel Slate → Panel Raised) and 1px Hairline borders. The only shadow is the paywall card, which floats over a blurred preview.

**Shadow Vocabulary:**
- `0 12px 40px rgba(0,0,0,.35)`: paywall card over blurred content only.

## Shapes
Gently rounded. 8px for buttons, inputs, message wells and the board; 12px for cards, panels and option tiles; 16px for home tiles and modals; full pill (99px) for chips, tabs-as-chips, tags and the Pro badge. Borders are 1px Hairline; selection states thicken to 2px in Correct Mint.

## Components
**Buttons.** Quiet by default. Secondary: Panel Raised fill, Hairline border, 8px radius, 8px 12px padding. Primary: Correct Mint fill with dark green text (#0b1a12), weight 600. Disabled: 40% opacity. One primary per view.

**Chips.** Pill-shaped filters and level/line pickers. Panel Raised fill, Hairline border; active state is either filled mint (level tabs) or mint border and text (line chips, completed lessons).

**Cards and tiles.** Panel Slate, Hairline border; hover turns the border Correct Mint. Home tiles carry a large chess glyph in mint as the icon.

**Message well (.msg).** Panel Raised, 8px radius, 44px min height. Correct: full 1px mint border with a 10% mint tint; miss: the same in coral. Never a one-sided bar. The "why" notes sit beneath in Smoke, and a wrong move always gets a plain-language "Why that move is a problem" line. Milestones (line learned, lesson complete) use the larger centered `.done` state.

**Board markers.** Pieces always sit above overlays. Selection and hint are two-tone rings (color plus a dark inner ring) so they read on every board theme; legal targets are dark translucent dots, captures a ring; a wrong move flashes coral on its two squares for about 0.6s.

**Signature: the board.** Square 8x8 grid, equal rows and columns, 8px radius, 2px Hairline frame. Selected square: 3px inset mint outline. Last move: translucent yellow wash. Legal targets: small mint dots. Hint: gold inset ring. Pieces are Unicode glyphs styled per piece theme (`.ps-*`).

**Streak dots.** Small mint rings that fill as a line is recalled correctly, the main "arcade" reward in the course flow.

## Do's and Don'ts
### Do:
- **Do** keep Correct Mint (#6ee7a8) as the single action and success color.
- **Do** keep surfaces flat with 1px Hairline (#333845) borders.
- **Do** keep readable text at 12px or larger, and touch targets at 44px on touch screens.
- **Do** explain every wrong move in short, plain sentences a beginner can follow.
- **Do** make rewards short and specific: dots filling, a sound, a mint flash.

### Don't:
- **Don't** add web fonts, gradients, glass effects or decorative shadows.
- **Don't** use Trophy Gold (#f5c451) for anything that isn't premium or a hint.
- **Don't** let any UI chrome be brighter or warmer than the board.
- **Don't** add persistent animation or noise outside reward moments.
