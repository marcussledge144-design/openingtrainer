# Launch plan (decided with Marcus in the /grill-me session, Dec 18–19, 2026)

These are Marcus's decisions. Don't reverse them without asking.

## Shape of the launch
- Web launch first on chesssplits.com; iPhone app work starts right after the web launch ships (Marcus has an Apple developer account).
- Launch with Marcus's own TikTok only. Creators come after server-side creator codes and the payout ledger are built; they can be lined up meanwhile.
- No launch discount: $4/month or $35/year from day one. Yearly is selected by default on the paywall; monthly is just as visible.
- Launch when the checklist below is done (was "about a week"; now about two weeks because of Prompts 16–18).

## Audience and value
- Audience: from your first move to 2000. Beginners stay the way in. (Update PRODUCT.md and paywall copy to match.)
- "Best value" is the claim, in all three senses: cheapest paid trainer, most features per dollar, and nothing at $4 or less does as much.
- Price comparison on the paywall **without naming competitors** (e.g. "Other apps charge $80 or more a year for unlimited game review"). Back every figure with dated research and recheck monthly. Research of Dec 18 is summarised in the session notes: Chess.com Gold $6.99/$49.99, Platinum $10.99/$79.99, DecodeChess $8.25/$84, Noctie €14/€96, Dr. Wolf ~$6/~$40, Lichess free.
- Lead message: "a coach and a plan, not just puzzles". Show the plain-words blunder explanations as proof.

## Before launch (web checklist)
1. **Done.** Prompt 16: play endgames out against the engine (also fixes "Play from here" stranding people on Home).
2. **Done.** Prompt 17: stats from your games (accuracy by phase, results by opening, time trouble).
3. **Done (?v=32).** Prompt 18: my repertoire (own lines, from games and courses, spaced repetition, PGN import/export).
4. **Done (?v=33).** Free skills test with no card and no account; result shows level and weekly plan, then "Start your free week" creates the account and asks for the card together.
5. **Done (?v=34).** New paywall and first screen copy (friendly coach), drafted by Claude, approved by Marcus before it goes live.
6. **Done (?v=35, Dec 21).** Marcus said "Build it now" without a legal check of sections 8, 9, 11 (his call; worth a lawyer or template service later). The trial-ending email line is left out of section 3 until item 10 builds that email. terms.html drafted by Claude, approved by Marcus. Covers the subscription, trial, refund rule, account deletion, "as is" engine and puzzle data.
7. **Done (paywall ?v=33, terms ?v=35).** Refund rule in plain words on the paywall and in the terms: full refund if asked within 7 days of any charge.
8. **Done.** "Continue with Google" button above the email option (Google provider already on in Supabase).
9. **Done (?v=33): on the trial screen, the Pro card and the account box.** Support address marcus@chesssplits.com shown in the app and on the paywall. Claude drafts replies in Gmail; Marcus sends; reply within 2 days.
10. Stripe: live mode (Marcus activates: business and bank details), Stripe managed payments stays on, sell as a sole proprietor (consider an LLC once revenue is steady; check with an accountant), live Payment Links redirect to chesssplits.com, trial-ending reminder email 3 days before the first charge, customer portal link switched to live. **Done Dec 27 (?v=44), except the reminder email: Stripe doesn't send one for 7-day trials, so the promise came off the site until we build our own.**
11. At the switch: delete test subscription data (show Marcus the list first), keep Marcus's account with free Pro. **Done Dec 28: test-payment details cleared; two family/friend accounts Marcus chose moved to free Pro (`plan = comp`), one test account's Pro turned off. No accounts or progress deleted.**
12. Full test pass and one real $4 purchase Marcus refunds to himself. **Dec 28: live trial sign-up turned Pro on in seconds, and canceling in the Stripe portal kept Pro until the trial's end (Jan 4). A real $4 charge has not been seen yet.**
13. **Done (Dec 19).** TikTok Business account made now with marcus@chesssplits.com (code arrives in the easychessapplication Gmail via Cloudflare forwarding) and warmed up 3–7 days.

## iPhone app (starts after the web launch)
- Apple In-App Purchase through RevenueCat (feeds Supabase `profiles.pro`); Stripe stays on the web. Add a US link-out later only if Apple's fee stays at zero.
- Same price on iPhone ($4 / $35); absorb Apple's 15% (Small Business Program).
- Keep Stockfish with its source published and a notice in the app; get a quick legal opinion before submitting.
- Build on Codemagic's free tier (no Mac). Marcus makes the RevenueCat and Codemagic accounts and types Apple keys himself.
- Full list: docs/APP-STORE.md.

## Creators (before the first creator posts)
- Server-side creator codes.
- One-page creator agreement drafted by Claude, approved by Marcus; each creator agrees by email reply before their code is made.
- Commission only on payments that clear the 30-day hold without a refund; balances under $25 carry over. Nothing on a creator's own purchases. Fake or bought sign-ups forfeit unpaid balances and end the deal. Otherwise commission lasts as long as each referred member pays.
- Ledger: private Supabase table built from Stripe data; owed totals on Marcus's dashboard. Claude prepares a statement on the 5th; Marcus pays by PayPal by the 10th, for payments that cleared the month before.
- Collect a W-9 (US) or W-8BEN (non-US) through a private link before the first payout; track yearly totals for 1099-NEC ($600+). Never store tax forms in the repo or chat. Confirm with a tax person.
