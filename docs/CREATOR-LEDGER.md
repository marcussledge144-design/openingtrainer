# Creator codes and the payout ledger

Status (Jan 2, 2027): built on branch `creator-ledger`. Nothing is applied, deployed or turned on. Go-live steps are at the end, and each one needs Marcus.

## The rules it follows
- A creator earns 30% of every payment from members who came with their code, for as long as each member pays. New payments earn 35% once 50 of their members have a cleared payment, and 40% from 250.
- A payment only earns once it clears a 30-day hold with no refund and no dispute. Creators earn nothing on their own purchases.
- Payouts go out from $25. Smaller balances carry over to the next month.
- Viewers get a 14-day trial and 20% off their first payment through one Stripe promotion code per creator.
- Fake or bought sign-ups: the unpaid balance is forfeited and the deal ends.
- Claude prepares the statement on the 5th. Marcus pays by PayPal by the 10th, for payments that cleared the month before.

**OPEN QUESTION FOR MARCUS: is the 30% taken from the gross payment or from what's left after Stripe's fees?** One setting controls it: `creator_settings.commission_basis`, which defaults to `'gross'`. Gross means the price paid before sales tax; sales tax is never commissioned either way. With Managed Payments, the fee on a $4 payment is about 56 cents, so a creator would earn $1.20 on gross or $1.03 on net. Changing the setting only affects lines written after the change. To recompute lines that haven't been paid out yet, use the query under "Changing the basis" below.

## Data flow
```
TikTok link chesssplits.com/?code=MAYA10
  -> the app keeps the first code it saw (ot_ref) and applies the offer if the code is in CREATOR_CODES
  -> checkout: Payment Link + client_reference_id "<account id>__MAYA10" (only once REF_CHECKOUT is on)
               + prefilled_promo_code=MAYA10 when the code is in CREATOR_CODES (as today)
Stripe events -> stripe-webhook (signature checked, as today)
  checkout.session.completed  -> Pro on (unchanged), then creator_attributions (first touch, locked)
  invoice.paid                -> one creator_ledger line: amount, fee, rate, commission, hold_until = paid + 30 days
  charge.refunded             -> not paid out yet: the line is voided. Already paid out: a negative line takes the refunded share back
  charge.dispute.created      -> handled like a full refund
On the 5th: select * from creator_statement('<this month>-01')  (read-only)
After PayPal: select creator_record_payout(<creator>, '<this month>-01', '<PayPal id>')
```
Which creator gets the member is decided in this order: the promotion code used at checkout (on the session, subscription or invoice), then `metadata.creator_code` on the checkout, then the code from the link. The first creator recorded for an account keeps that member for life. Paused or forfeited creators take no new members. If an invoice with a creator's promotion code arrives before its checkout event, the webhook attributes the member from the invoice when it already knows the account. When it doesn't, it returns 500 so Stripe tries again later. Invoices without a creator code never cause a retry.

A problem in the creator code during checkout is logged and never blocks Pro. Stripe isn't asked to retry, because Pro is already saved. Problems on invoice, refund and dispute events return 500, so Stripe retries them. Setting the function setting `CREATOR_LEDGER=off` (not a secret) turns every creator path off without a redeploy.

## Tables (migration `supabase/migrations/20270102120000_creator_ledger.sql`)
| Table | What it holds |
|---|---|
| `creator_settings` | one row: `commission_basis` (`gross`/`net`), `hold_days` (30), `min_payout_cents` (2500) |
| `creators` | code, name, contact email, their own account (`user_id`), live promotion code id (`promo_...`), status (`active`/`paused`/`forfeited`), PayPal email, `tax_form_on_file` (true/false only; the form itself is never stored), `agreed_at` |
| `creator_attributions` | one row per member: creator, code, source, Stripe customer, `self_referral`. A trigger refuses any change of creator. |
| `creator_ledger` | one line per referred payment (`commission`), plus `reversal` (take-back after payout) and `adjustment` (manual) lines. `dedupe_key` (`inv:<invoice>`, `rev:<charge>:<refunded>`, `dsp:<dispute>`) makes repeated Stripe events harmless. Lines are never deleted, and a paid, void or forfeited line never changes. |
| `creator_payouts` | one per creator per month: amount, number of lines, PayPal reference. `unique (creator_id, period)` stops paying twice. |

Views: `creator_balances` (members, paying members, in hold, cleared but unpaid, paid out) for the dashboard, and `creator_yearly_totals` (flags $600 or more for the 1099-NEC).

## Who can see it (RLS)
RLS is on for all five tables, with no policies. `anon` and `authenticated` have no grants on the tables, views or functions, so nothing creator-related can be read or written through the public API, not even by a creator. `service_role` (the webhook) can select, insert and update, count tiers and read the statement. It cannot delete or truncate, record a payout, or forfeit. Payouts and forfeits run only in the SQL editor. Subscriber ids have no foreign key to `auth.users`, so payment history outlives a deleted account. `tests/creator_sql.sh` checks all of this on a throwaway Postgres.

## Tiers
When an invoice is paid, the webhook calls `creator_qualified_count(creator)`: the number of distinct referred members with a payment past its hold and not refunded. It then applies 30% below 50, 35% from 50 and 40% from 250 (`ratePct` in `supabase/functions/_shared/creators.ts`). The rate is stored on the line. Counting only cleared payments means refunded or bought sign-ups can't push a creator up a tier. A tier is reached up to 30 days later than a count of all sign-ups would give.

## Hold, refunds, disputes
- `hold_until` = time paid + `hold_days`. A line earns once it is still `open` after that.
- A refund or dispute before payout, full or partial, voids the whole line, because the payment didn't clear without a refund.
- A refund or dispute after payout writes a negative `reversal` line for the refunded share, due at once. It comes off the next balance, and a balance below zero carries over. Payouts already made are never changed. Refunds are only given within 7 days, so this mostly covers disputes.
- If a non-dollar payment has no dollar amount from Stripe, or the basis is net and Stripe's fee isn't known, the line is written with `commission_cents = null`. The statement shows it under `needs_a_look` and never pays it.

## The statement on the 5th (read-only)
```sql
select * from public.creator_statement('2027-03-01');   -- the month being paid; Claude runs this on the 5th
```
It returns one row per creator:
- `new_lines` and `earned_cents`: cleared last month.
- `carried_cents`: cleared earlier and still unpaid.
- `taken_back_cents`: reversals.
- `owed_cents`.
- `pay_now`, or `why_not`: under the minimum, no tax form, no PayPal email, or forfeited.
- `in_hold_cents`, `needs_a_look` and `paid_this_year_cents`.

Month boundaries are UTC. After paying on PayPal:
```sql
select public.creator_record_payout('<creator id>', '2027-03-01', '<PayPal transaction id>');
```
It refuses if the creator isn't payable, or was already paid for that month. It marks exactly the lines the statement counted.

Fake or bought sign-ups: `select public.creator_forfeit('<creator id>', '<reason>');`. Also deactivate their promotion code in Stripe.

Changing the basis (only lines not yet paid; run after updating `creator_settings`):
```sql
update public.creator_ledger set basis = 'net', basis_cents = greatest(gross_cents - fee_cents, 0),
  commission_cents = round(greatest(gross_cents - fee_cents, 0) * rate_pct / 100.0)
where kind = 'commission' and status = 'open' and fee_cents is not null and gross_cents is not null;
```

## Adding a creator (after the go-live steps)
1. Claude drafts the one-page agreement, and the creator agrees by email reply (`agreed_at`).
2. Marcus, in live Stripe: make a coupon (20% off, once) and a promotion code with the creator's code. Copy its id (`promo_...`). Check that both creator Payment Links allow promotion codes.
3. Marcus, in the SQL editor: `insert into public.creators (code, name, email, paypal_email, stripe_promotion_code) values ('MAYA10', 'Maya', '...', '...', 'promo_...');`. Set `user_id` if they have a ChessSplits account.
4. Add the code to `CREATOR_CODES` in `src/template.html` (the offer text and the 14-day Payment Links), rebuild, test and deploy.
5. Set `tax_form_on_file = true` once the W-9 or W-8BEN arrives through the private link.

## Go-live steps (each needs Marcus's yes; Claude does none of them alone)
1. Answer gross or net. If net: `update public.creator_settings set commission_basis = 'net';` after step 2.
2. Apply the migration. Paste it into the Supabase SQL editor, or run `supabase db push`. It only adds new tables and functions and touches nothing that exists.
3. Deploy the function: `supabase functions deploy stripe-webhook --no-verify-jwt`. The CLI includes `_shared/creators.ts`; if you deploy another way, include that file too. Run `node tests/webhooks.mjs` and `node tests/creators.mjs` first. No new secrets are needed.
4. Stripe dashboard > Developers > Webhooks > "ChessSplits Pro": add `invoice.paid`, `charge.refunded` and `charge.dispute.created`. The signing secret stays the same.
5. Only after step 3: set `REF_CHECKOUT=true` in `src/template.html`, rebuild, run the tests and deploy the site. (The old webhook doesn't recognise `<id>__CODE`, so turning this on first would stop Pro turning on after paying.)
6. After the first referred payment, check that its line looks right: `select * from public.creator_ledger order by id desc limit 5;`.

## Calls made while building (say if any should change)
- "Paying members" for tiers means members with at least one cleared, unrefunded payment, counted for life. Tiers never go down.
- A refund before payout voids the whole line, even a partial one. After payout, only the refunded share is taken back from future earnings.
- Commission is on the price before sales tax, in US dollars. Other currencies are converted at Stripe's own rate.
- Self-purchase means the same account, or the creator's email or PayPal email on the buyer's account or checkout.
- Paused creators keep earning on members they already brought but take no new ones.
- A payout also needs `tax_form_on_file` and a PayPal email, besides the $25 minimum.

## Known limits and things to check
- **iPhone app purchases (RevenueCat) aren't attributed.** App Store payments never reach Stripe. Creators are web-only for now.
- The promotion code wins over the link code. A viewer who clicks creator A's link and types creator B's code belongs to B.
- Managed Payments: tax and fee fields on invoices haven't been seen live. Check the first real line (step 6 above).
- `STRIPE.creatorYearly` in `src/template.html` has the same id as the customer portal login (`6oU3cxezGgvx3N58Ai5ZC00`). That looks like a copy-paste slip. Check the creator yearly Payment Link in Stripe before any creator posts.
- Privacy policy: it may need a line saying we keep payment records, including which code a member used, after an account is deleted, for creator payouts and tax.
- Server-side code checking (so `CREATOR_CODES` can leave the page) isn't built. The page list only controls the offer text and trial length. Who gets paid is decided on the server from Stripe data.
