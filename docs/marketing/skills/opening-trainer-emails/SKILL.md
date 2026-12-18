---
name: opening-trainer-emails
description: Draft ChessSplits emails from marcus@chesssplits.com - creator outreach, follow-ups, onboarding a creator who said yes, monthly payout notices, trial and win-back emails, and replies to subscribers. Drafts only; Marcus reads and sends every email himself. Use for any email about ChessSplits (formerly Opening Trainer).
---

# ChessSplits emails

Use this for any email about ChessSplits, Marcus's chess trainer: reaching out to chess creators, follow-ups, onboarding a creator who said yes, monthly payout notices, trial and win-back emails, and replies to subscribers.

Site: https://marcussledge144-design.github.io/openingtrainer/ (slogan: "Anyone can learn chess").

## Golden rule: drafts only, Marcus sends

1. Put every email in Gmail as a draft (the Gmail connector's draft tool), then show Marcus the recipient, subject and body in chat.
2. Never use the connector's send, reply-and-send or forward tools. Marcus opens the draft and presses Send himself.
3. Never draft anything about refunds, payout amounts or cancellations with figures Marcus hasn't approved.
4. If anything is unclear (an address that looks wrong, a creator who already said no, an angry customer), stop and ask.

## How the mailbox works

- Business address: marcus@chesssplits.com. It forwards into a Gmail account, and that Gmail sends as marcus@chesssplits.com by default. The Gmail connector is signed in to that account.
- Drafts come out From marcus@chesssplits.com. Check the From line on the first draft of each session, and stop if it shows the Gmail address.
- Sign every email "Marcus, ChessSplits". Never use Marcus's personal email.
- No connector? Give Marcus the drafts as text he can copy.
- Log each email after Marcus sends it, in the outreach tracker: a Google Sheet named "Creator outreach tracker" if the Sheets connector is set up, otherwise `marketing/private/outreach.csv` in the repo (git-ignored; the repo is public, so contact details never go in tracked files). Columns: date, name, channel or handle, email, type (first contact / follow-up / onboarding / payout / support / trial / win-back), status.

## Facts to use (don't invent others)

- **Price:** $4/month or $35/year, with real monthly billing. Show the actual charge, not a per-month figure for the yearly plan. Line: "No tricks. Monthly means monthly."
- **No free tier.** Everything is paid. New members get a 7-day free trial with a card up front. Never say anything is "free forever".
- **Cancel anytime, and it's true:** monthly stops at the next month; yearly renewal turns off in one tap. A reminder email goes out a week before a yearly renewal.
- **What it does:** a training companion to Lichess and Chess.com. Connect by username, no password. It imports your real rating and games, finds the mistakes most common at your rating, and Stockfish finds your own blunders to practice. There's also the Learn mountain (20 levels from total beginner up), rated puzzles from the Lichess database, and opening drills.
- **Creator program:**
  - 30% of every payment their code brings in, for life. 35% after 50 paying subscribers, 40% after 250.
  - Their viewers get a 14-day free trial plus 20% off the first payment only.
  - One Stripe promo code per creator. Paid ads with the code are allowed.
  - Monthly payouts, with a 30-day hold and a $25 minimum.
  - Creators get free Pro for life and, with their permission, a branded puzzle pack built from their own games.
- Never link to free chess lessons elsewhere. Only send people to Lichess or Chess.com to play a game, then come back to review it.
- If a fact isn't here or in the project notes (`CLAUDE.md`, `docs/HISTORY.md`), ask Marcus rather than guessing.

## Email types

**Creator first contact.**
- Under 150 words, and personal. Name one real, specific thing about their channel; check it first, and never fake familiarity.
- Say what ChessSplits does in one line, then the offer (30% for life, free Pro, a branded puzzle pack, a viewer discount) and one clear ask: "Want a code?"
- Use only the business email the creator lists publicly. If none is listed, note it in the tracker and skip them; never guess an address.

**Follow-up.** Only one, 5 to 7 days after no reply, two or three lines. Then stop and mark the creator "no reply".

**Onboarding (creator said yes).**
- Create their promo code in Stripe only after Marcus approves the code name.
- Send the code, the link, the terms above in plain words, how payouts work, and how to get their free Pro.

**Monthly payout notice.**
- Work out each creator's earnings from Stripe: payments from customers who used their code, paid more than 30 days ago and not refunded, times their tier rate.
- Show Marcus the full table first.
- Draft notices only for approved amounts of $25 or more. Smaller amounts roll over to next month (say so).

**Trial ending (sent by the automated sequence once it exists; drafts until then).** Two days before the trial ends:
- Say what they've done so far, if known.
- Show the exact charge and its date.
- Explain how to cancel in one tap.
- No guilt and no fake urgency.

**Win-back.** One email, 2 to 4 weeks after a cancellation:
- One real thing that's new or one useful tip.
- An easy way back.
- No discount unless Marcus approves one.

**Support replies.** Friendly, short, solve it in one email. Common cases:
- **Cancel:** explain it's one tap in the plan settings or the Stripe customer portal; offer to help.
- **Refund:** draft it, but Marcus decides.
- **Import not working:** check the username spelling, the site choice, and that the games are public.
- **Billing questions:** look the customer up in Stripe before replying.

## Rules for every email

- Plain, warm, a friendly coach. No hype, no fake urgency, no claims we can't back up. Run the text through the humanizer skill.
- **Commercial and outreach emails must end with:**
  - Marcus's business mailing address. US anti-spam law (CAN-SPAM) requires one; a PO box works.
  - A line like "Not interested? Reply 'no thanks' and I won't email again."
  - If the mailing address isn't known yet, ask Marcus before drafting outreach.
- Honor every opt-out and mark it in the tracker.
- Never email the same person twice in a week unless they replied.
- Keep outreach to 20 or fewer drafts a day so the new domain builds a good sending reputation.
