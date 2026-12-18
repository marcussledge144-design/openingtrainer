# The ChessSplits marketing team

One person (Marcus) plus Claude. Claude makes, drafts, checks and reports. Marcus approves, posts and sends. Last updated 2026-12-18.

Background: `docs/marketing/STACK-RESEARCH.md` (why each tool was picked or skipped), `docs/prompts/DAILY-SHORTS.md` (the daily video prompt).

## The rule above all

Nothing is posted, sent, paid for or signed up for without Marcus. Claude never types a password, API key or secret, and never accepts a service's terms. Marcus does every login and key himself.

## Tools

| Job | Tool | Cost | Status |
|---|---|---|---|
| Short videos | HyperFrames (local, telemetry off) + `marketing/video/tools/` | $0 | Working: all six formats (find-move, tiers, blunder, famous, howto, app). Samples rendered 2026-12-18 |
| Video know-how | Skills: `chess-shorts`, `viral-hooks`, `viral-captions-and-ctas`, `marketing-skills:social`, `humanizer` | $0 | Installed |
| Voiceovers | Marcus records on his phone; local Parakeet transcription for timed captions | $0 | Working. No AI voices |
| Puzzles for videos | `pick.py` over the app's Lichess puzzle bank (CC0) | $0 | Working |
| Business email | marcus@chesssplits.com: Cloudflare Email Routing in, Resend out, Gmail "send as" | domain only | Working. SPF, DKIM, DMARC pass |
| Email drafts | Gmail connector + `opening-trainer-emails` skill (drafts only) | $0 | Working |
| Scheduling posts | Buffer free (TikTok, Instagram, YouTube), drafts approved by Marcus | $0 | Waiting for the TikTok account |
| Creator tracker | Google Sheet "Creator Outreach Tracker" (tabs: Creators, Email log), owned by the business Gmail. `marketing/private/creators.csv` is the local copy | $0 | Working: 20 creators in, grouped First wave / Check first / Reach goal |
| Site visits and trials | Anonymous `visits` table in Supabase, read by Claude | $0 | Live since 2026-12-18 |
| Dashboard | Private Claude artifact, refreshed every Sunday: https://claude.ai/artifact/XBXkXWQPpCqvXXaVnRyEBQ (owner only; prompt: `docs/prompts/DASHBOARD.md`) | $0 | Built 2026-12-18. Members, traffic, creators and app health load live (read-only) from Stripe, Supabase and the Google Sheet each time it opens |
| Payments and creator codes | Stripe connector (test mode until live) | Stripe fees | Connected |

Skipped, and why, is in STACK-RESEARCH.md section 3. In short: anything that auto-posts, wants keys typed into chat, sends data somewhere unknown, or costs money we don't need to spend yet.

## Who approves what

| Action | Claude | Marcus |
|---|---|---|
| Make a video, captions, post sheet | Does it | Watches it |
| Put a post in Buffer as a draft | Does it | Approves it, picks the sound, taps Post |
| Write an email | Leaves a Gmail draft | Reads it and presses Send |
| Creator promo code in Stripe | Proposes the code name | Approves before it's made |
| Payout amounts | Builds the table from Stripe | Approves every figure, pays it |
| New tool, account or paid plan | Researches and recommends | Decides, signs up, types the keys |
| Site changes (tracking) | Builds and tests | Approves the deploy |

## Weekly routine

**Every day (Marcus: 10–15 min)**
- Claude runs Part B of `docs/prompts/DAILY-SHORTS.md`: picks puzzles, builds and checks the videos, writes the post sheet or Buffer drafts.
- Marcus records any voiced scripts into `marketing/video/inbox/`, approves the drafts, picks a Commercial Music Library sound, posts.
- Claude drafts any creator emails due that day (20 at most), Marcus sends them.

**Sunday (Marcus: 5 min)**
- Claude's report: views, watch %, shares, saves and follows per format, link clicks and trials, creator replies. Formats are judged against our own medians, never one post.
- Claude updates the weekly mix, the posting stage, and this file.
- Marcus copies the few watch-time numbers the APIs don't give.
- Claude refreshes the dashboard's two copied files: the video log (from `marketing/video/LOG.md`) and the next-actions list (source in `marketing/private/dashboard/`, git-ignored). Everything else on it is live. Keep it owner-only; never share it or reuse the look in anything public.

**Monthly**
- Creator payout table from Stripe (30-day hold, $25 minimum). Marcus approves and pays.

## How to run each tool

**Videos** (from the repo root; see `.claude/skills/chess-shorts/SKILL.md` for the full steps)
```
py -I marketing/video/tools/pick.py --band 8 --theme fork --count 3
node marketing/video/tools/new.mjs find-move <date>-<n> --puzzle <file.json>
```
The other formats have their own builders (`tiers.mjs`, `blunder.mjs`, `famous.mjs`, `howto.mjs`, `app.mjs`); the chess-shorts skill lists each one's options.
Then, inside `marketing/video/out/<date>/<id>/`, run the HyperFrames CLI with telemetry off (`HYPERFRAMES_NO_TELEMETRY=1`, `DO_NOT_TRACK=1`) and FFmpeg on the PATH:
```
node C:\Users\marcu\.hyperframes-launcher\hyperframes\scripts\plugin-cli.mjs --cli-version 0.10.46 check --json
node C:\Users\marcu\.hyperframes-launcher\hyperframes\scripts\plugin-cli.mjs --cli-version 0.10.46 snapshot --at 0,4,11 --no-end --output <dir>
node C:\Users\marcu\.hyperframes-launcher\hyperframes\scripts\plugin-cli.mjs --cli-version 0.10.46 render --output ..\<id>.mp4
```
Log every video in `marketing/video/LOG.md` with its `lichess:<id>` tag so puzzles never repeat. Renders and recordings stay out of git.

**Email.** Ask Claude for the email ("draft a first contact to <creator>"). It uses the `opening-trainer-emails` skill and leaves a draft from marcus@chesssplits.com. Before any outreach, a business mailing address is needed for the footer (US anti-spam law; a PO box works).

**Buffer** (once the TikTok exists). Marcus signs up at buffer.com, connects TikTok, then connects Buffer in Claude's connectors. Claude only ever creates drafts.

**Creator tracker.** The "Creator Outreach Tracker" Google Sheet. Claude reads and updates it through the Google Sheets connector: new creators go in Creators (public business emails only), every sent email gets a row in Email log, and Status changes as replies come in.

## Accounts

| Account | Status |
|---|---|
| chesssplits.com (Cloudflare) | Done |
| marcus@chesssplits.com | Done |
| TikTok (Business, Education) | Not made yet. Warm up 3–7 days before the first post |
| Buffer | After TikTok |
| Instagram, YouTube | Later, through Buffer |
