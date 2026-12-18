# Shared brief for agents building video formats (2026-12-18)

Repo: C:\Users\marcu\Documents\openingtrainer (Windows; use PowerShell or Git Bash; `py` not `python`).

## Read first
- `.claude/skills/chess-shorts/SKILL.md` (formats, look, safe zone, hooks, captions, rules)
- `marketing/video/tools/new.mjs` (the working find-move builder: board layout, pieces, arrows, sounds, end card, video.json). Copy what you need from it.
- `docs/prompts/DAILY-SHORTS.md` (weekly mix table and research rules)
- `DESIGN.md` for the app look if needed.

## Hard rules
- Do NOT edit `new.mjs`, `pick.py`, the skill files, `.gitignore`, LOG.md, or any file another agent owns. Write only the files your task names.
- No git commands that change anything (no add, commit, checkout, switch, stash, clean). Another session owns the checked-out branch.
- Never post, send, sign up, or type secrets. Don't download executables or run install scripts. npm/pip installs only if truly needed, and say so in your report.
- No AI voices. Voiced formats get a script file (`script.txt`) Marcus records himself; the video must also work silent with on-screen text.
- Facts: $4/month or $35/year, 7-day free trial (card up front), no free tier, "Cancel anytime". Slogan "Anyone can learn chess". Never "free forever". Never link to outside free lessons.
- Voice: friendly coach, plain, never childish or gamer-neon. No fake numbers.
- Every move shown must be replayed with chess.js (`src/vendor/chess.js`, 0.x API) so illegal moves throw.
- Compositions: deterministic (no Date.now, no unseeded random, no network in the page). GSAP from the same CDN new.mjs uses. 1080x1920, 30 fps.
- Safe zone: content 288–1248 px down, 120–888 px across; right edge <= 780 below y=840.

## HyperFrames CLI (run inside the video's folder)
PowerShell setup each call:
`$env:HYPERFRAMES_NO_TELEMETRY="1"; $env:DO_NOT_TRACK="1"; $env:Path = "$env:LOCALAPPDATA\Microsoft\WinGet\Links;" + $env:Path`
Then `node C:\Users\marcu\.hyperframes-launcher\hyperframes\scripts\plugin-cli.mjs --cli-version 0.10.46 <cmd>`:
- `check --json` must be ok=true (the `nested_structure_needs_subcomposition` warning is acceptable). Attributes `data-layout-ignore` (pieces), `data-layout-allow-occlusion` (end card) exist for intended overlaps.
- `snapshot --at 0,2,5,... --no-end --output <scratch dir> --json` then LOOK at contact-sheet.jpg with the Read tool and fix what looks wrong.
- `render --output ..\<id>.mp4 --json`
Never tween display/visibility/autoAlpha on a `.clip` element itself; animate children.

## Output
- Builder: `marketing/video/tools/<format>.mjs`, usage `node marketing/video/tools/<format>.mjs <video-id> [options] [--out dir]`, default out `marketing/video/out/2026-12-18/<id>`. Writes index.html, assets/, video.json (same fields as new.mjs plus `format`), and script.txt if voiced.
- One sample rendered MP4 per format in `marketing/video/out/2026-12-18/`, checked and looked at.
- Final report: files made, how to run, sample path, check result, what you saw in the snapshots, anything unfinished or doubtful. Under 300 words.
