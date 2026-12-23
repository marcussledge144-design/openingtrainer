# Overnight Dec 23: what I built, and what you need to decide

Everything is on the branch **`overnight-dec23`**. Nothing is on `main` or the live site. Pick what to keep and I'll push it as one release.

Three other files go with this one:
- `docs/DESIGN-REVIEW-DEC23.md`: what makes the site look AI-made, what to change, and my verdict on each of your 10 UI notes.
- `docs/research/books-a.md`, `books-b.md`, `books-c.md`: the chess book research.
- `docs/research/design-tools.md`: the skills and plugins people use to avoid the AI look.

To see the new things: open the app, tap **More**, and look under **Quick drills**. The walkthroughs open on the first lesson of each tactic.

---

## 1. Tactic walkthroughs (you said yes to this last night)

The fork walkthrough now has 10 siblings. Each one plays once, full screen, the first time a lesson on that idea opens:

| Walkthrough | Scenes |
|---|---|
| Pins | what a pin is · attack the pinned piece (d5 wins the knight) · find the pin |
| Skewers | a pin turned around · Bc4+ then Bxf7 · find the rook skewer |
| Discovered attacks | the hidden rook · Nf5+ uncovers the rook on the queen · find one |
| Double check | Nf6 plus the rook, and why taking the knight doesn't help · the king must move · find one |
| Back-rank mates | Re8# · give your king air (h3 saves it) · find the mate |
| Free pieces | an undefended knight · take it · find the free rook |
| Trapped pieces | b3 traps the bishop · go and win it · find the trap |
| Remove the defender | spot the guard · take it, then take the piece · find one |
| Deflection and overload | one defender with two jobs · Bxa5, then the rook wins e5 · find one |
| Attraction | the sacrifice drags the king · Rf8+, Kxf8, Ne6 forks · find one |

- Every position was checked by the chess engine: legal, and every move in the scenes is legal. The test runs on every push.
- The replay link on the lesson card now reads "Watch the intro: Pins" and so on.
- **Your call:** read a few on your phone. If any wording or position feels off, tell me which and I'll fix it.

## 2. Your UI notes (the motion pass)

The full verdict on all 10 is in `DESIGN-REVIEW-DEC23.md`. What I built:
- **Pulse on success.** Right answers, solved puzzles, mates and every "Saved…" button pulse.
- **Calms down with use.** The pulse is full for your first 30 successes, softer up to 150, then a gentle glow.
- **Stage the focus.** When the blunder warning fires, the board dims except your move and the piece in danger.
- **Rubber band.** Swiping past the first or last scene of a walkthrough drags with resistance and springs back.
- **Wipe reveals.** These are only on walkthrough and tour headings, so they stay special.
- **Hick's law.** The new drills went into their own **Quick drills** group, so the main Train list has 5 items and the 6 drills sit apart.
- Turned off for anyone whose phone asks for reduced motion.

## 3. Ideas from chess books, built

I took one idea from each source and made it ours. No text or positions were copied.

| New drill | From | What it does |
|---|---|---|
| **Checkmate ladder** | Polgar's 5,000-position mate book (sheer volume of easy mates), plus Fischer's book (retry the same position) | About 5,000 mates in four rungs: mate in 1, 2, 3, 4. Easiest first, with a running count ("212 of 1,995"). Miss one and you retry the same position. Miss twice and it shows the mate, and the puzzle comes back later. The next rung opens after 25 mates. |
| **Guess the move** | Chernev's *Logical Chess: Move by Move* | Four famous short games (Légal's trap from 1750, the Opera Game, Réti vs Tartakower, the Lasker vs Thomas king hunt). You play the winner and guess each move. Every move gets one sentence on why, in my own words. Scores and best are saved. |
| **Spot the idea** | Seirawan's tactic books (name the pattern first) and Yusupov (scores per theme) | You see a position, name the idea from 4 choices (fork, pin, skewer…), then play the move. At the end: "how often you name each idea: forks 8 of 10, pins 3 of 7", and your weakest one. |
| **Blunder check** | Dan Heisman's "Is your move safe?" habit | Three moves are shown, and one puts a piece where it can be taken for free. Find it. The app checks every position with the same logic as the blunder warning, and the test re-checks it. |

## 4. Book ideas not built yet (pick the ones you want)

| Idea | From | My take |
|---|---|---|
| Candidate moves: in puzzles, tap up to 3 moves you'd consider, then see if the winner was on your list | Kotov | **Strong.** It trains the hardest habit. It touches the shared lesson engine, so it needs care. |
| "Why not?" for the most tempting wrong move in each puzzle | Fischer | **Strong** but needs data: we'd have to find the common wrong move for each puzzle. |
| Per-tier diploma with Pass / Good / Excellent grades instead of just pass | Steps method, Yusupov | **Good.** It extends the camp checks you already have. |
| Rating-band endgame checklist ("at 700–1000 you must know…") with ticks | Silman | **Good** and small. |
| Circles: replay the same 50 puzzles in laps, faster each lap, accuracy first | de la Maza | **Optional.** It works for some people, but critics say it burns people out. Keep it short if we do it. |
| More model games (10–15) for Guess the move | Chernev | **Easy** once you like the format. Old games only (public domain), with my own notes. |
| "Who is better, and why?" quiz for levels 8+ | Silman | **Later.** It's hard to write well for beginners. |
| A two-question recap at the end of each early lesson | Pandolfini | **Good, small.** |
| Ask "what does your opponent threaten?" before the blunder warning shows the answer | Heisman, Aagaard | **Good, small.** |

## 5. Making the site look less AI-made

All of this is in `DESIGN-REVIEW-DEC23.md`. In short: the loud tells are already gone. The quiet ones are:
- a welcome screen with no chess on it
- a Home screen of identical cards with three competing buttons
- too many font sizes and corner shapes
- coloured left stripes on some boxes

I changed none of these, as you asked. The plan for each is in that file, plus the tools I'd use and the ones I'd skip.

## 6. Tests

- New tests, all running on every push: `tests/ladder.py`, `tests/guess.py`, `tests/spot.py`, `tests/safe.py`. `tests/p20e.py` now checks all 11 walkthroughs, and `tests/nav.py` checks the board dimming.
- Full smoke run (phone and desktop, light and dark): 0 blockers, 0 majors, 0 minors. Accessibility check: 0 problems. The Learn mini-games, launch, migrate, p20d, p20 and p19 suites all pass.

## 7. Decisions for you

1. Keep the 10 new walkthroughs as they are?
2. Keep each of the 4 new drills? Or rename any (for example "Checkmate ladder" to "Mate ladder")?
3. Which of the not-built book ideas next? I'd start with candidate moves and the threat question.
4. The design items in `DESIGN-REVIEW-DEC23.md`: which to build?
5. Push this branch live as ?v=41 when you're happy?
