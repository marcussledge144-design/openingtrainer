# Running costs and speed (Prompt 14, Phase 4, Dec 18 2026)

Prices are from the providers' pages as of Dec 2026. Check them again before relying on them.

## What a member costs us

| Item | Monthly plan ($4) | Yearly plan ($35) |
|---|---|---|
| Stripe card fee (2.9% + 30¢) | $0.42 | $1.32 |
| Stripe Billing fee (0.7%) | $0.03 | $0.25 |
| **We keep** | **$3.56 a month (89%)** | **$33.44 a year (96%)** |

The fixed 30¢ is what makes monthly expensive: it's 7.5% of a $4 charge. Every member who picks yearly saves about $3.70 a year in fees. Foreign cards add about 1.5%, and currency conversion about 1% more. Creator shares (30–40%) come on top of this for members who came through a creator code.

## Totals at 1,000 and 10,000 members

Assumes 70% monthly and 30% yearly, so about $3.68 a member each month.

| | 1,000 members | 10,000 members |
|---|---|---|
| Money in, per month | ~$3,680 | ~$36,750 |
| Stripe fees | ~$350 | ~$3,500 |
| Supabase | $25 (Pro) | $25–60 (Pro, maybe a bigger database machine) |
| Website hosting | $0 | $0 (if moved, see below) |
| Apple developer account | ~$8 ($99/yr) | ~$8 |
| Domain | ~$1 | ~$1 |
| **Running costs** | **~$385 (10%)** | **~$3,550 (10%)** |

Stripe is about 90% of running costs at every size. The servers barely matter.

## Supabase

Live usage today: database 12 MB, 2 accounts, saved progress about 2.4 KB each.

- **Free plan:** 500 MB database, 5 GB transfer, 50,000 monthly users. **Free projects pause after a week with no activity**, which would lock out every member. Move to **Pro ($25/month)** before taking real money. It also adds daily backups.
- **Pro plan** includes 8 GB database, 250 GB transfer, 100,000 monthly users and 2 million function calls.
- **At 10,000 members:** each member's saved progress is a few KB to maybe 50 KB, so up to about 0.5 GB in total. Transfer is about 1–2 MB per member a month (sign-in plus loading progress on each visit), so 10–20 GB. Both fit in Pro with room to spare.
- **Error reports:** capped at 300 an hour and deleted after 30 days, so they stay tiny.

## Website hosting (GitHub Pages): two problems before launch

> Solved Dec 18, 2026: moved to Cloudflare on chesssplits.com (free, no bandwidth cap). See HOSTING-MOVE.md.

1. **GitHub's terms.** GitHub says Pages isn't meant to host a site whose main purpose is commercial transactions or commercial SaaS. A paid subscription app fits that description, so they could take the site down.
2. **Traffic.** Pages has a soft limit of 100 GB a month. Rough download per active member per month:
   - the app page a few times: ~1.2 MB
   - the chess engine a few times: ~3.6 MB
   - about 30 puzzle files: ~2 MB
   - lessons and opening data: ~1 MB

   That's about 8 MB per member, so about 80 GB at 10,000 members, plus TikTok visitors at about 0.35 MB each. 10,000 members would sit right at the limit.
3. **Caching.** Pages can't change its 10-minute cache, so returning members re-check every file after 10 minutes. The engine, puzzles and fonts never change, so they could be cached for a year.

**Recommendation:** move the site to Cloudflare Pages before launch. It's free, has no bandwidth limit, and allows a `_headers` file for long caching. The site is about 280 MB in about 2,000 files, well under Cloudflare's per-site limits (20,000 files, 25 MB per file; worth checking). It's a one-time move that needs Marcus's Cloudflare account and a domain. The App Store build bundles these files anyway.

## Speed on a mid-range phone

Test profile: CPU slowed 4×, 1.6 Mbps download, 150 ms latency, empty cache (Lighthouse's phone profile). Measured with `tests`-style Playwright scripts against a copy served compressed the same way GitHub serves it.

| What | Time |
|---|---|
| First text on screen | 0.4 s |
| Home usable (returning member) | 2.1–2.3 s (live site: 1.9 s) |
| New visitor, first screen usable | 2.1 s |
| Rated puzzle opens (after tapping) | 1.6 s |
| Game review: first feedback | 0.7 s (book moves) |
| Game review: 42-move game fully analyzed | 70 s (includes a 1.2 MB engine download, about 6 s on this connection) |

**Why Home takes about 2 seconds:** the whole app is one 284 KB compressed page, and on a slow connection the download alone is about 1.4 s. The code itself runs fast (under 50 ms of blocking work). What the page is made of: app code 126 KB, built-in data 52 KB, three built-in fonts 73 KB, styles 14 KB, markup 14 KB.

**Speed experiments run** (target 1.6 s; full notes in `.lab/` on Marcus's PC):
1. *Move two seemingly unused fonts to separate files.* Slower. The price screens use them, so the browser downloaded them anyway. Kept as is.
2. *Drop the early font downloads.* The page finished loading 0.3 s sooner, but the late font swap added a re-layout afterwards, so it was usable 0.1 s later overall. Kept as is.

Not reached. The remaining options each save about 3–6% and have a cost:
- shrink the code with a minifier, saving about 15–27 KB (adds Node to the build)
- load opening data and explanations only when needed, saving about 14 KB

**Bigger issue found:** on a slow load the page shifts around a lot as it fills in (layout shift score about 0.9; under 0.1 is good). Fixing that would make more visible difference than shaving 0.1 s.
