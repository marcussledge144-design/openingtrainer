# Marketing stack research (Prompt 15, steps 1–4)

Checked 2026-12-18. Nothing installed yet. Waiting on Marcus's approval.

## 1. What you already have

| Have | What it covers |
|---|---|
| marketing-skills plugin (Corey Haines, 40+ skills) | Strategy and planning (product-marketing, marketing-plan, content-strategy, social, video, influencer-marketing, prospecting, emails, churn-prevention, analytics, attribution, competitor-profiling, aso, seo-audit, marketing-loops, image) |
| hyperframes, hyperframes-cli, media-use | HTML-to-video, 9:16, captions, local voice (Kokoro), local transcription |
| humanizer, impeccable, logo-design, huashu-design, emil-design-eng | Copy polish, design, brand |
| opening-trainer-emails | Email rules and templates (has wrong facts, see below) |
| tiktok-link-reader, deep-research | Reading TikToks, web research |
| Stripe, Supabase connectors | Trials, promo codes per creator, payments, user data |
| Claude in Chrome, built-in browser | Reading TikTok Creative Center, TikTok One, Studio pages |
| scheduled-tasks | The Sunday and daily routine |
| Not connected | Gmail, Google Sheets/Drive, any social scheduler, any site analytics |

| Job | Status |
|---|---|
| Strategy, scripts, captions | Covered (marketing-skills + humanizer) |
| Short-form video | Partly: HyperFrames has no chess board; Node 20 is too old (needs 22.19+); no FFmpeg |
| Posting and scheduling | Missing |
| Social analytics | Missing |
| Site analytics and attribution | Missing (Stripe holds promo-code data only) |
| Creator research and CRM | Partly: skills only, no data source or tracker |
| Email | Partly: skill exists, no site address, no sender, no inbox connector |
| Design assets | Covered (design skills + Playwright HTML-to-PNG) |
| Trend watching | Partly: browser + tiktok-link-reader, no routine |
| App Store / SEO | Covered for now (aso, seo-audit) |

## 2. What the platforms allow (official APIs)

- **TikTok:** an unaudited app's direct posts are forced private. "Upload to inbox" sends a draft you finish in the TikTok app. Display API gives views, likes, comments, shares; no watch time, no link clicks.
- **Instagram Reels:** professional account needed. Publishing API works; insights include views, shares, saves, average watch time. No link clicks.
- **YouTube Shorts:** uploads from an unaudited project are likely locked private. Analytics API has views, average view duration, shares. No link clicks.
- **No platform reports link clicks per video.** Those come from UTM tags and creator codes on the site.

Building our own posting app means three audits, so use a scheduler that already passed them.

## 3. Candidates and verdicts

Posting: Buffer (official MCP, free 3 channels, drafts, TikTok notification publishing) **pick**. Postiz Cloud ($29/mo, TikTok drafts) fallback. Metricool (registry lists "for review" tools; duplicates Buffer). Ayrshare ($149/mo), Zernio, Postiz self-host, scrapers: rejected.

Video: HyperFrames (Apache-2.0, HeyGen, very active, local render; telemetry on by default, turn off) **keep**. Board: build from our own `boardHTML()` (`src/template.html:1142`) + chess.js; no new package. cm-chessboard (MIT, but default pieces are non-commercial) fallback. chessground/python-chess fine as code but their default piece art is GPL or non-commercial. Voice: Kokoro via `npx hyperframes tts` (local, free) **pick**; ElevenLabs Starter $6/mo optional. Captions: timed from the script, no transcription; faster-whisper fallback. Rejected: lila-gif, chess MCP servers, chess-narrator (Microsoft Edge TTS endpoint, 16:9), edge-tts, hexgrad/kokoro, whisper.cpp prebuilt exes.

Site analytics: Plausible (official read-only MCP, OAuth, 30-day free trial, then $19/mo) **pick**, GoatCounter (free, API, no MCP, commercial terms unverified) free fallback. Rejected: Umami free (no API), Cloudflare WA (no events), PostHog (heavy, write tools), third-party analytics MCPs.

Email: domain (~$10–15/yr) + Cloudflare Email Routing (free, receive) + Resend (free 3,000/mo, send) + Gmail connector (official, drafts) **pick**. Trial-ending/win-back run from a Supabase edge function with the Resend key in Supabase secrets. Resend MCP **skipped**: it can send and create API keys with no approval step.

Creators: Lichess `/api/streamer/live` and Chess.com `/pub/streamers` (free, no key), YouTube Data API (free key, optional), TikTok One by hand. CRM: Google Sheets connector. **Not a CSV in this repo**: the repo serves GitHub Pages and is likely public, so contacts and stats would be public.

Trends: TikTok Creative Center through Chrome, weekly. Rejected: Apify TikTok scrapers (terms), Firecrawl/Exa (not needed).

Design: nothing new. Canva MCP skipped.

ASO/SEO: skip for now; community Search Console MCPs rejected.

## 3b. The $0 version (asked 2026-12-18)

- Site analytics: instead of Plausible, log anonymous visits (page, utm tags, creator code, trial started) to a Supabase table we already pay nothing for. Insert-only for the public, no IPs, no cookies. Claude reads it through the Supabase connector. Needs an update to the privacy page.
- Email address: a free Gmail address for the business instead of a domain. Outreach is drafted through the Gmail connector. Trial-ending reminders: Stripe's own free reminder email. Win-back: Gmail drafts, sent by hand.
- Resend and Cloudflare: not needed until a domain is bought.
- Buffer free: likely caps the queue at about 10 posts per channel, so at 3–5 posts a day it gets refilled every 2–3 days. Confirm when testing.
- Trade-offs: a Gmail address looks less polished; the home-made analytics has no dashboard (Claude's weekly report is the dashboard); Gmail sending limits are fine at under 20 outreach emails a day.

## 3c. Marcus's pick (2026-12-18)

- Keep the domain (about $10–15/yr), used for email: Cloudflare Email Routing (receive) + Resend free (send) + Gmail connector (drafts). The web app stays at the github.io address, so web users keep their progress.
- Site tracking: the free Supabase visit log. Claude is the dashboard (weekly report). No Plausible.
- Everything else as in the $0 version.

## 3d. Voice and sound (2026-12-18)

- Kokoro voices rejected as sounding too AI. Videos are text-only or voiced by Marcus. See `docs/prompts/DAILY-SHORTS.md`.
- Correction: TikTok Business accounts can only use the Commercial Music Library, not trending songs, and trending songs are non-commercial on personal accounts too. Use CML sounds marked approved for business, or the app's own sounds.

## 4. Problems found

- `opening-trainer-emails` says "Free forever: lessons, puzzles, practice and game review", which contradicts no free tier, and has "what/month" where the price should be. Fix before any email goes out.
- Moving the app to a custom domain would strand every `ot_*` localStorage key on the old origin. Use the domain for email only.
- supply-chain-risk-auditor is not installed; vetting used sharp-edges plus reading repos and docs.
