---
name: chess-shorts
description: Make ChessSplits faceless chess short videos (TikTok, Reels, Shorts) - pick a real puzzle, fill a format template, check, render, write captions and stage for Marcus's approval. Use for the daily video run (docs/prompts/DAILY-SHORTS.md), any single chess short, voiced-video scripts, or questions about our formats, safe zones, sounds or posting rules.
---

# Chess shorts (ChessSplits)

The daily routine is `docs/prompts/DAILY-SHORTS.md`. This skill holds the fixed parts it relies on. Read `marketing/video/LOG.md` before picking anything.

## Hard rules
- Never post, schedule to go live, send or sign up for anything. Marcus approves every video and taps Post himself.
- No AI voices. A video is either text-only or voiced by Marcus (a recording in `marketing/video/inbox/`).
- Every claim on screen comes from the repo: puzzles from `puzzles/r2/` (Lichess puzzle database, CC0), prices and trial from `CLAUDE.md`. No made-up numbers. There is no free tier, so never say "free forever".
- Every video is a new position with its own wording. Never re-upload a video or post it on two accounts (TikTok keeps unoriginal content off For You; YouTube favours original Shorts).
- Music on TikTok: only the Commercial Music Library, tracks marked approved for business, or our own sounds. Never a trending song outside it.
- Videos that show the app: TikTok's "Disclose commercial content, Your brand" switched on.
- The repo is public: stats, creator names and contacts go in `marketing/private/` (git-ignored) or the Google Sheet, never in tracked files.
- House voice: a friendly coach for beginners. Plain, warm, never childish, never gamer-neon. Run every caption and line through the `humanizer` skill.
- Never send people to free lessons elsewhere. Only to play a game and come back to review it.

## Tools
- HyperFrames: `node C:\Users\marcu\.hyperframes-launcher\hyperframes\scripts\plugin-cli.mjs --cli-version 0.10.46 <command>`, with `HYPERFRAMES_NO_TELEMETRY=1`, `DO_NOT_TRACK=1`, and `%LOCALAPPDATA%\Microsoft\WinGet\Links` on PATH (FFmpeg). Local render only: never `share`, `cloud`, `lambda`, HeyGen sign-in or the usage beacon.
- Puzzle picker: `py -I marketing/video/tools/pick.py --band 8 --theme fork` (see `--help`). It skips puzzle IDs already in `LOG.md`.
- Builders (from the repo root; each replays every move with chess.js, so an illegal move stops it, and writes a project to `marketing/video/out/<date>/<id>/` with index.html, assets, video.json and, for voiced formats, script.txt). Optional `--hook "Line one|Line two"` and `--out dir` on all of them:
  - `node marketing/video/tools/new.mjs find-move <id> --puzzle <file.json>` (puzzle from pick.py)
  - `node marketing/video/tools/tiers.mjs <id> --puzzle <file.json> [--tiers 1000,1500,2000]` (shows the estimated solve chance per rating from the puzzle's rating; label it "est." on screen. `--moves <file>` mode for real per-rating move data is untested)
  - `node marketing/video/tools/blunder.mjs --list`, then `blunder.mjs <id> --trap "<opening>:<n>"` (traps come from "Trap:" lines in `src/openings.js`; only one exists so far, so add more before using this format often. On-screen notes per trap live in the NOTES map in blunder.mjs)
  - `node marketing/video/tools/famous.mjs --list`, then `famous.mjs <id> --game opera|immortal|evergreen` (games before 1930 only, in `famous-games.json`; only the Opera Game has a hand-written script)
  - `node marketing/video/tools/howto.mjs list`, then `howto.mjs <id> --topic castle` (topics in `howto-topics.json`: castle, en-passant, promotion, two-rooks, king-rook, scholars-mate)
  - App screens: serve the repo (`py -m http.server 8766`), run `py marketing/video/tools/app_capture.py` (builds from test.html, no sign-in, no Stripe), stop the server, then `node marketing/video/tools/app.mjs <id>`. Always disclose as "Your brand".
  Then from the project folder: `check --json` (ok=true), `snapshot --at ... --no-end`, look at contact-sheet.jpg, `render --output ../<id>.mp4`.
- Hook and caption help: the project skills `viral-hooks` and `viral-captions-and-ctas`.

## Formats (templates in `marketing/video/templates/<format>/`)
| Format | Length | Voiced | Shape |
|---|---|---|---|
| `find-move` | 12-20 s | no | Hook text + board at frame 0, 3 s countdown, the natural wrong move gets punished (if the data has one) or a red flash, rewind, the real line plays with arrows, one-line idea name, end card |
| `blunder` | 25-45 s | often | The position, the beginner move, what it costs, the better move, the idea in one line |
| `tiers` | 15-25 s | no | "1000 vs 2000: who finds this?": one real puzzle, estimated solve chance at three ratings as bars, then the answer. Never claim what a rating "plays" without real data |
| `famous` | 45-90 s | yes | A public-domain game moment told as a story; board plus short titles |
| `howto` | 30-60 s | sometimes | One fundamental for search ("how to castle"), shown on the board step by step |
| `app` | 15-30 s | sometimes | The app at work with real screens (captured from the live site), disclosed as Your brand |

## Look
- 1080 x 1920, 30 fps. Background `#eef1ee`, ink `#101418`, progress green `#1f9d63` (rationed: the payoff and the end card), Rubik from `fonts/`.
- Board: Sage `#f0ede4` / `#86a38f`, last-move tint, glyph pieces in the app's NotoChess font (white glyphs with a dark outline, black glyphs dark). Arrows in green for the answer, red `#c0392b` for the mistake.
- Logo: `brand/symbol-on-light.svg` and `brand/lockup-on-light.svg`, once, on the end card.
- Sounds: new.mjs renders `assets/sfx.wav` per video from the app's own synthesized sounds (move, capture, castle, check, mate, good, tick), timed to the moves.
- Vary per video: board size and vertical position (within the safe zone), hook text placement (top or above the board), highlight colour for the key square, end-card line.

## Safe zone (all three apps)
Text and the board stay inside 288-1248 px down and 120-888 px across, narrowing to 780 px wide below 840 px. Burned-in captions sit at the bottom of that band. Frame 0 is the thumbnail: board and hook already on screen.

## Hooks and text
- Hook 3-7 words, in the top-middle third, readable at 5-10 words a second. The point lands within 3 seconds.
- A pattern interrupt at 1.5-3 s: piece snap, zoom on the key square, or red flash.
- The chess keyword appears in the on-screen text, the first caption line and the first spoken sentence: "beginner chess trap", "how to checkmate", "800 rated chess mistake", "chess puzzle", "fork in chess".
- Write 6-10 hooks across at least 3 archetypes with `viral-hooks`, then pick one. The promise must match the payoff.

## Captions (per platform)
- First line: the keyword and the promise. Then one or two short lines. 3-5 specific hashtags (`#chess #chesspuzzle #chessforbeginners` plus 1-2 for the idea).
- Pinned comment: a real question ("Which move did you pick?").
- Call to action at the end only: "Free 7-day trial, link in bio". Never "comment X for the link", never asking for likes or follows.
- Bio link UTM per platform only (`utm_source=tiktok|instagram|youtube`). The bio link is shared by every video, so match visits and trials to post times for per-video results.

## Voiced videos
1. Write the script to `marketing/video/out/<date>/SCRIPTS-TO-RECORD.md`: 20-60 s, short spoken sentences, keyword in the first sentence, a file name per script (`v1.m4a`). Run it through humanizer.
2. When the recording lands in `inbox/`: normalize loudness (`ffmpeg -af loudnorm`), trim silence, then `transcribe <file> --engine parakeet --json` (local, installed) for word times. The model mishears chess words ("night" for "knight"), so keep its timings but take the words from the script wherever the two line up. Time the captions and the board moves to his words.
3. No recording by build time: swap in a text-only video and keep the script.

## Checks before a video counts as done
- `check --json` has no errors. Snapshot frame 0, the hook, the payoff and the end card, and look at them.
- Every move is legal (chess.js) and the answer matches the Lichess solution.
- Nothing outside the safe zone. No typos. Humanizer pass on all text.
- Rendered MP4 in `marketing/video/out/<date>/`, plus its lines in `POST-SHEET.md` or a Buffer draft, and its plan line in `LOG.md`.
