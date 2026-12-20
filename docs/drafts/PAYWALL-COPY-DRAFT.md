# DRAFT: first screen and paywall copy

> **Not live.** Drafted by Claude on Dec 20, 2026 for LAUNCH-PLAN items 5, 7 and 9. Marcus approves the words before anything changes in the app. Nothing here changes the price or the trial: $4/month, $35/year, 7-day trial (14 with a creator code), card up front.

Decisions this draft follows (LAUNCH-PLAN): audience is "from your first move to 2000"; lead message "a coach and a plan, not just puzzles"; best-value claim; price comparison **without naming competitors**; yearly selected by default, monthly just as visible; refund rule in plain words; support address shown.

## 1. First screen (onboarding hero)

| | Now | Draft |
|---|---|---|
| Headline | Anyone can learn chess. | Anyone can learn chess. *(keep)* |
| Line under it | Answer a few quick questions and we'll build your training plan. It takes about a minute. | A coach and a plan, not just puzzles. From your first move to 2000. |
| Second line | — | Answer a few questions and get your plan. About a minute. |
| Buttons | Get started / I already have an account | Get started / I already have an account *(keep)* |

## 2. Trial screen (`openTrialIntro`, the hard paywall)

**Heading** (keep): Start your 7-day free trial

**Under the heading** (new, one line): Your coach for every part of your game, for less than a coffee a month.

**Bullet list** (keep the current four; add one at the top, because it's the lead message):
- A plan for your rating, and what to do next every day
- *(then the existing: lessons for every level · rated puzzles and the ideas players at your rating miss most · opening practice with a reason for every move · review of your Lichess or Chess.com games)*

**Plans**: select **Yearly** by default (now Monthly is). Both cards stay the same size.

**Price comparison** (new, small text under the plans; no competitor names):
> Other apps charge $80 or more a year for unlimited game review.

This is the line decided in LAUNCH-PLAN. Backing, from the Dec 18 research (recheck monthly): unlimited game review costs $79.99/yr on a large chess site's top tier and $84/yr in a game-review app. ($79.99 rounds to "$80 or more" only loosely: if Marcus wants it airtight, say "about $80 or more".) Don't use the line if a recheck shows lower prices.

**Green check line** (keep the current text).

**Bill note** (keep, it already shows the real charge): "7 days free, then **$35 a year** plus sales tax where it applies."

**Refund line** (new, under the bill note):
> Changed your mind? Full refund if you ask within 7 days of any charge.

**Reminder line** (new, only once the trial-ending email exists, LAUNCH-PLAN item 10):
> We'll email you 3 days before your trial ends.

**Footer** (new, small): Questions? marcus@chesssplits.com · Terms · Privacy

## 3. Pro paywall card (`#paywall`, inside the goal planner)

The heading "Pro: Rating goal planner" reads like a separate upsell, but there is no free tier, so everyone who sees it is in the trial or signed out. Draft:
- Heading: **Your rating plan**
- Line: Included in your ChessSplits membership.
- Same refund line and footer as the trial screen.
- **Launch blocker:** the line "Test mode: checkout is a Stripe test page. Use card 4242..." (`#demoNote`, template.html line ~975) is fixed text: it does **not** hide itself. It must be removed at the switch to live mode (LAUNCH-PLAN item 10), or members would be told no real money moves.

## 4. Places the support address should appear (item 9)
- Trial screen footer (above).
- Account menu: "Help: marcus@chesssplits.com".
- privacy.html contact (still the old Gmail address; fixed on this branch, see below).
- Terms section 12 (draft).

## What else is on this branch
- `docs/drafts/TERMS-DRAFT.md`: terms of service draft.
- `privacy.html`: hosting is now Cloudflare (it still said GitHub) and the contact is marcus@chesssplits.com (it still said the old Gmail). Both are facts that changed on Dec 18–19; the page date moves to the publish date.
