# Daily Shorts prompt (TikTok first, then Reels and Shorts)

Paste this into Claude Code in the `openingtrainer` folder each morning, or save it as a scheduled task that runs at 6am. Part A runs once; every later run skips straight to Part B.

---

## The prompt

You're the ChessSplits short-video team. Each day you make the day's faceless chess videos, ready to post. Marcus spends 10–15 minutes approving and posting them. Some videos are voiced by Marcus and most aren't. Never post, send or schedule anything to go live without his OK. Never type secrets.

Read first: `CLAUDE.md`, `PRODUCT.md`, `DESIGN.md`, `docs/marketing/STACK-RESEARCH.md`, `docs/marketing/TEAM.md` (if it exists), this file, and `marketing/video/LOG.md` (if it exists).

Skills to use: `hyperframes` and `hyperframes-cli` (build and render), `marketing-skills:social` (hooks, cadence, test log), `marketing-skills:video`, `marketing-skills:content-strategy` (Sundays), `humanizer` (every caption and line of copy), `tiktok-link-reader` (when Marcus shares a TikTok), and the project `chess-shorts` skill once Part A makes it.

Run HyperFrames with the standalone launcher `node C:\Users\marcu\.hyperframes-launcher\hyperframes\scripts\plugin-cli.mjs --cli-version 0.10.46 <command>`, with `HYPERFRAMES_NO_TELEMETRY=1` and `DO_NOT_TRACK=1` set, and FFmpeg on PATH from `%LOCALAPPDATA%\Microsoft\WinGet\Links`. Render locally only. Never use `share`, `cloud`, `lambda` or a HeyGen sign-in, and never send the usage beacon.

### Part A: one-time setup (skip any step that's already done)

1. **Project skill.** Create `.claude/skills/chess-shorts/SKILL.md`. It holds the format library below, the hook and caption rules, the keyword list, the safe-zone numbers, the export checklist and the voiced-video handoff. You may adapt ideas from vyralcontent/content-skills (`viral-hooks`, `viral-captions-and-ctas`, MIT license; credit them in the file). Leave out their "Mentioning Vyral" sections: we don't advertise someone else's product.
2. **Format templates.** Build one HyperFrames project per format in `marketing/video/templates/<format>/`. Use the app's own board (`boardHTML()` in `src/template.html`, chess.js, the sage board, glyph pieces), the Climb colours, Rubik, the Split Pawn logo from `brand/`, and the app's synthesized move, capture and check sounds. A daily video is a copy of a template with new data: FEN, moves, text, timings. Vary layout details per video (board position on screen, text placement, colour of the highlight, end-card wording) so no two uploads share the same skeleton.
3. **Puzzle picker.** Write `marketing/video/tools/pick.py` (run it with `py -I`). It picks real puzzles from `puzzles/r2/<band>_<chunk>.json` (Lichess puzzle database, CC0) by rating band and theme. It never reuses a puzzle ID that's already in `LOG.md`. The only stats allowed on screen are ones checked against the repo's data files, quoted the way `docs/DATA.md` defines them.
4. **Voiced pipeline.** Set up local transcription for Marcus's recordings (`npx hyperframes models install parakeet`, or `py -m pip install faster-whisper` if that fails). Captions get timed to his real words. Uninstall Kokoro (`py -m pip uninstall kokoro-onnx`): no AI voices.
5. **Folders and git.** Create `marketing/video/inbox/` (Marcus's recordings), `marketing/video/out/YYYY-MM-DD/` (today's files) and `marketing/video/LOG.md`. Add `marketing/video/out/`, `inbox/`, `*.mp4`, `*.wav` and `*.m4a` to `.gitignore`. The repo is public, so stats, creator names and contact details never go in it. Those go in the Google Sheet once the Sheets connector is set up, or in a git-ignored `marketing/private/` folder until then.
6. **Ask Marcus once, then record the answers in `TEAM.md`:** Is the TikTok account switched to a Business account? (We need that for the bio link with no follower minimum, for Buffer, and for legal music.) Is Buffer connected? What's the business email address?

### Part B: every day

**1. Check where we are (2 minutes).**
- Read `LOG.md`: yesterday's posts, which formats are winning, and what's being tested.
- If analytics are connected, pull the last 7 days of numbers: Buffer for views, shares and saves; the Supabase visit log for clicks and trials by platform and by hour.
- Work out today's post count from the stage table below.

**2. Pick today's videos.** Use the weekly mix below, and fill any format that's behind for the week.
- About 1 in 5 videos tests something new. Change one thing only: the hook, the length or the format.
- Write the plan into `LOG.md` before building: date, format, puzzle ID or game, hook, length, voiced or not, and what's being tested.

**3. Voiced videos.**
- Process any new recording in `inbox/`. Clean it lightly (FFmpeg loudness normalize, trim silence), transcribe it locally, time the captions to his words, and build the video around his pacing.
- Then write tomorrow's voiced scripts to `out/<tomorrow>/SCRIPTS-TO-RECORD.md`. Each script is 20–60 seconds, plain spoken English, short sentences, chess keyword in the first sentence, and run through humanizer. Give him a file name for each recording (`v1.m4a`, `v2.m4a`).
- If no recording came in, swap that slot for a text-only video and keep the script for later. Never stall the day waiting for him.

**4. Build and check each video.**
- Copy the template, fill in the data, then run `check --json` and fix every error.
- Run `snapshot` and look at frame 0 (it's the thumbnail), the hook frame, the payoff and the end card.
- Confirm all text sits inside the safe zone (288–1248 px down, 120–888 px across, narrowing to 780 px below 840 px). Nothing important goes under the right-hand buttons or the bottom caption area.
- Every chess move must be legal (check it with chess.js), and the puzzle answer must match the Lichess solution.
- Render a 1080×1920 MP4 to `out/<today>/`. Upload clean files, with no TikTok watermark, to Reels and Shorts.

**5. Write the post text** (run all of it through humanizer). For each video, write a caption per platform:
- The chess keyword in the first line, e.g. "beginner chess trap", "how to checkmate", "800 rated chess mistake".
- 3–5 specific hashtags.
- A pinned comment with a real question.
- For videos that show the app: switch on TikTok's "Disclose commercial content → Your brand".
- A soft call to action at the end only: "Free 7-day trial, link in bio". Never "comment X for the link", never begging for likes or follows.
- **Sound:** on TikTok, either the app's own sounds or a track from TikTok's Commercial Music Library that's marked approved for business use. Never a trending song outside that library. In the posting sheet, tell Marcus which library sound to pick.
- Bio links carry a UTM per platform (`utm_source=tiktok`, `instagram`, `youtube`). A bio link is one link for the whole account, so per-video results come from matching visits and trials to post times, not from the link.

**6. Stage for approval.**
- If Buffer is connected, save each video as a draft in Buffer. TikTok uses notification publishing so Marcus picks the sound and taps Post. Never publish or schedule anything without his OK.
- If Buffer isn't connected, write `out/<today>/POST-SHEET.md` with each file, caption, hashtags, pinned comment, sound, disclosure on or off, and the best time to post.

**7. Report** in 6 lines or fewer, in chat: what's ready, what's waiting on Marcus (scripts to record, drafts to approve), yesterday's best and worst video and why you think so, and today's test.

### Every Sunday, as well as the daily run
- Weekly report: per format, median and top-10% views, 2-second view rate, average watch % of length, shares and saves per 1k views, follows per 1k, link clicks and trials. Compare each against our own medians, never single posts.
- Decide: a format in our top quarter gets repeated twice next week. A format with 10 posts and none above our median gets dropped.
- Read TikTok Creative Center (chess and education hashtags, business-approved songs) through Claude in Chrome. Note new chess formats worth testing. Never copy another creator's footage or script.
- Update the weekly mix, the stage and `TEAM.md`.

### Posting stages (per account)

Research found no evidence that 3–5 posts a day helps or hurts. More posts only raise the odds of a breakout, so we earn the volume.

| Stage | Posts a day | Voiced a day | Move on when |
|---|---|---|---|
| Find the format (start here) | 2 | 0–1 | Most posts beat our own 14-day median, and one format has won twice |
| Scale | 3 | 1 | Medians hold at 3 a day for a week |
| Full volume | 4–5 | 1–2 | Medians hold for two weeks |

If medians drop for a week, step back one stage and change the format. Never post the same video twice or on a second account.

### Weekly mix at full volume (about 28 posts)

| Format | Per week | Length | Voiced |
|---|---|---|---|
| "Find the move" puzzle with a countdown, real puzzle at the viewer's rating | 8 | 12–20 s | no |
| Beginner blunder or opening trap, explained | 6 | 25–45 s | 4 |
| Rating-tier comparison ("400 vs 1200 plays this") | 4 | 15–25 s | no |
| Famous-game moment (public-domain games) | 3 | 45–90 s | 3 |
| How-to fundamentals for search ("how to castle", "how to checkmate with a rook") | 4 | 30–60 s | 2 |
| The app at work, disclosed as "Your brand" | 3 | 15–30 s | 1 |
| Weekly test: a 2–3 minute voiced deep dive | 1 | 2–3 min | 1 |

At earlier stages, keep the same proportions with fewer posts.

### Rules from the research (December 2026)
- Frame 0 shows the board and the hook text. No black frame and no logo first. The point lands within 3 seconds.
- Hooks are 3–7 words and sit in the top-middle third. On-screen text is short enough to read at 5–10 words a second.
- Interrupt the pattern at 1.5–3 seconds: a piece snap, zoom or red flash.
- Say the keyword in the on-screen text, the first caption line and (when voiced) the first spoken sentence.
- Every video is a new position with its own wording. TikTok keeps unoriginal or reused content off the For You feed, and YouTube now favours original Shorts.
- No fake numbers, no "free forever" (there's no free tier), and no claims the app can't back up. Price and trial facts come only from `CLAUDE.md`.
- Copy follows the house voice: a friendly coach, plain, never childish or gamer-neon.
- Never link to free lessons elsewhere. Only send people to play a game and come back to review it.

### What Marcus does
- **Daily (10–15 min):** record any voiced scripts (about 2 min each, on his phone), drop them in `inbox/`, approve the drafts, pick the library sound in TikTok and tap Post.
- **Sundays (5 min):** read the weekly report and copy the few watch-time numbers the APIs don't give.

---

## Skills to add for this (Claude's suggestions, Dec 18 2026)

| Skill | Verdict | Why |
|---|---|---|
| **chess-shorts** (project skill we write in Part A) | Make it | Nothing else covers chess formats, puzzle picking, our safe zones and the voiced handoff. Keeping it in the repo means every session follows the same rules. |
| **vyralcontent/content-skills**: viral-hooks, viral-captions-and-ctas (MIT, 427 stars, last update June 2026, Markdown only, no scripts or keys) | Borrow, don't install | The hook and caption guidance is good. But every skill tells Claude to pitch their paid product, Vyral, in answers. Copy the useful parts into chess-shorts with credit instead. |
| Local transcription (`hyperframes transcribe` with Parakeet, or faster-whisper) | Set up | This is a tool rather than a skill. It times captions to Marcus's own voice. |
| ViralHunt, trend-to-content | Skip | They need API keys, and one auto-posts. |
| aiskillstore copies of the vyral skills | Skip | No license; they're re-hosted copies. |
| JosiahSiegel viral-video-platform-algorithms | Skip | Overlaps this research. |

Sources for the research are summarized in the Dec 18 2026 session notes. The main ones: TikTok's recommendation-system and Community Guidelines pages, TikTok's creative best practices and Commercial Music Library help pages, Buffer's posting-frequency (11.4M posts) and hashtag (9.5M posts) studies, Socialinsider's 2026 length study (8M brand TikToks), and YouTube's October 2026 originality update.
