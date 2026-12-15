---
version: 1
slug: "index-html"
primary_target: "index.html"
related_targets: []
---

# Surface brief: Opening Trainer app (all screens)

Scope: whole app shell and every screen (home, Learn, lessons, Practice trainer, Explorer, Puzzles, Review, paywall, onboarding). Mode: operate.
Audience first: online players (Lichess / Chess.com) climbing their rating; newcomers second.
Job: short daily training sessions on phone, longer on desktop.
Constraints: one offline HTML file (fonts inlined), board themes and piece styles stay user-selectable, all current functions and tests keep working, no copying any other chess site's branding.
User answers (Dec 2026): nothing is sacred; must not feel childish/cartoony or generic; chose the "Speedrun splits" direction over "Bouldering gym" (assigned) and "The usual" (canon).

## Direction contract

THESIS: Training is a run toward your rating goal. Every lesson, line and session is a split with a personal best you can beat. Refuses the category default of a dark slate app with one green accent.

OWN-WORLD: Ink-navy ground (#0b0e14), panel #121722, hairline #1e2430. Three signal colors with fixed meaning: gold = personal best and the main action, green = ahead / correct, red = behind / wrong. Barlow for UI, JetBrains Mono only for numbers (ratings, counts, split times, deltas). Flat rows separated by hairlines, dense like a split list; 6px radius.

STORY: The player sees their rating vs goal, picks up the next split (today's 10, a lesson, a line), plays it, and gets a split result: time and delta vs their best, gold when it's a new PB.

FIRST VIEWPORT: Header (logo, rating chip). Run panel: current rating large in mono, goal, recent change. Primary gold button to resume the next split. Split rows for Learn, Practice, Puzzles, Review, each with its stat and delta column, all inside one phone screen.

FORM: Pick card (top grounded candidate, speedrun split timer), position 1 of my grounded list. seed:97eb6daf96182da6

FINISH: "unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"
