# Backend: Supabase and Stripe

Nothing secret is in this repo. Secrets live only in the Supabase and Stripe dashboards, and Marcus enters them himself.

## Supabase
- Project ref `yjrdzbxigktpqspdiqzm` (`https://yjrdzbxigktpqspdiqzm.supabase.co`). The publishable (anon) key is in the page, which is normal.
- Auth: email with a password or an emailed code (OTP), Google, and Apple (iPhone app only). Passwords (Jan 1, 2027) use Supabase's own email provider: `POST /auth/v1/token?grant_type=password` to sign in, and `PUT /auth/v1/user` to set one after a code is checked. The app never calls `/auth/v1/signup` or `/recover`, so no extra email templates are needed. The app asks for 8 to 72 characters; Supabase's own minimum is a dashboard setting (not checked). Nightly snapshots don't include password hashes.
- Migration: `accounts_progress_pro` (Dec 15, 2026).
- Tables (both with row-level security on):
  - `profiles`: `id` (= auth user id), `email`, `pro` (bool), `plan`, `pro_until`, `stripe_customer` (unique), `stripe_subscription`, `created_at`, `updated_at`. A row is created for each new user by the `on_auth_user_created` trigger (`handle_new_user`). Policy: "read own profile" (SELECT only). No user can write it; only the webhook (service role) changes `pro`.
  - `progress`: `user_id`, `data` (jsonb, all `ot_` keys, < 2 MB), `updated_at`. Policies: read / insert / update own row.
- Edge functions (source copied into `supabase/functions/`, deployed with JWT verification off; each checks what it needs itself):
  - `stripe-webhook`: verifies Stripe's signature, then on `checkout.session.completed` updates the profile whose `id` = the checkout's `client_reference_id` (the app adds the user id to the Payment Link URL); on `customer.subscription.*` it updates by `stripe_customer`, and `customer.subscription.deleted` sets `pro=false`.
  - `delete-account`: checks the user's own token, cancels their Stripe subscription, deletes their data and account.
  - `chesscom`: proxy for public Chess.com player data (profile, stats, game archives only), because browsers can't send the User-Agent Chess.com wants.
  - `revenuecat-webhook` (Dec 24): App Store subscriptions from the iPhone app. Checks the Authorization header against `REVENUECAT_WEBHOOK_AUTH` (constant time), then turns `pro` / `plan` / `pro_until` on or off for the profile whose `id` is RevenueCat's app user id (entitlement `chesssplits_pro`). Keeps Pro on when a Stripe subscription is still active, and forgets an ended one. When one Apple ID is used on a second account, RevenueCat sends `TRANSFER` (no product or end date) and Pro moves with it. See docs/IOS-BUILD.md. The app reads `stripe_subscription` to know who bills a plan: null means the App Store.
- Secrets used by the functions (set in the Supabase dashboard): `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `REVENUECAT_WEBHOOK_AUTH`, `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`.
- To redeploy a function after editing it here: `supabase functions deploy <name> --no-verify-jwt` (Supabase CLI, logged in by Marcus), or the Supabase MCP `deploy_edge_function`.

## Stripe
- **Live since Dec 27, 2026 (?v=44).** `var STRIPE={...}` near the top of the main script holds the live Payment Links: `monthly` ($4/mo, 7-day trial), `yearly` ($35/yr, 7-day trial), `creatorMonthly` / `creatorYearly` (14-day trial), and `portal` (customer portal login). Never put secret keys in the page. If any link contains `/test_`, `STRIPE_TEST` turns true and the Pro card shows the "Test mode... 4242" note (`#demoNote`) again. `tests/launch.py` fails if a test link comes back.
- Live setup in the Stripe dashboard (account still named "LearnChess" there; the test account is its "ChessSplits sandbox"): Managed Payments on (Stripe is the seller of record and handles sales tax, receipts and disputes), webhook "ChessSplits Pro" with 4 events (`checkout.session.completed`, `customer.subscription.created/updated/deleted`), portal set to cancel at period end, switch monthly/yearly without ending a trial, and return to chesssplits.com. `STRIPE_SECRET_KEY` and `STRIPE_WEBHOOK_SECRET` in Supabase are the live ones, so test-mode checkouts no longer turn Pro on.
- Emails: with Managed Payments, Stripe sends a trial-ending reminder only for trials longer than 7 days, so the 7-day trial gets none and the site must not promise one. It does email before a yearly renewal (15 days before by default, 7 at the least).
- Checkout needs an account first (`goCheckout`), so the payment is tied to a Supabase user (`client_reference_id`).
- **Free Pro given by Marcus:** `plan = 'comp'`, `pro = true`, `pro_until = null`. It never ends: since Dec 28 both webhooks leave `pro`, `plan` and `pro_until` alone on such an account, and the app shows "Free Pro, no end date" with no Manage plan button. To give it: `update profiles set pro=true, plan='comp', pro_until=null where email='...'`. Test: `node tests/webhooks.mjs` (fake Stripe, fake database).
- **Trial reminder email:** `stripe-webhook` sends it on `customer.subscription.trial_will_end` (3 days before the first charge), through Resend as marcus@chesssplits.com. Needs the secret `RESEND_API_KEY` (sending access, chesssplits.com only). 7-day trials only (Stripe reminds longer ones itself), never after a cancel, once per subscription (`metadata.trial_reminder`). Approved wording: `docs/drafts/trial-reminder-email.md`; change it there and in the function together.
- The customer portal finds people by the email they paid with, which can differ from their ChessSplits email (Stripe Link fills in its own). Every Manage plan button says so.
- Creator codes: `CREATOR_CODES` in the page (empty since Dec 27; the demo `CHESS10` was removed because live Stripe has no such code). To add a creator: make the promotion code in live Stripe first (20% off first payment), then add the entry. Creator payouts (30/35/40%) are not automated yet.
- After checkout the app sets `ot_paidat` and polls `proPull` at 4s, 12s and 30s until the webhook has set `pro`.

## Security notes (updated Prompt 14 Phase 3, Dec 18, 2026)
- Pro only counts on a signed-in device; `?paid=1` is ignored unless signed in. A signed-in device is re-checked against `profiles.pro` on load (2-minute grace right after paying). A user editing the page's JavaScript can still unlock Pro locally; closing that needs server-checked content.
- Creator codes are still listed in the page source (move server-side before payouts).
- Webhook re-reads the subscription from Stripe on `customer.subscription.*`, so out-of-order events can't undo a cancel.
- Full findings table: `docs/prompts/PROMPT-14-LOG.md`, Phase 3.

## Error reports (Prompt 14 Phase 4)
Table `client_errors` (msg ≤300, src, line, col, screen, build = deploy date, ua). RLS on; `anon`/`authenticated` may only INSERT those columns; nobody but the service role/dashboard can read. Trigger `client_errors_cap` drops inserts past 300 in the last hour. pg_cron job `client-errors-30d` (03:17 daily) deletes rows older than 30 days (the privacy policy promises this). Client code: the small script before `<!--CHESSJS-->` in `src/template.html`.

## Free plan safety (Dec 18 2026)
Staying on the free plan until profit covers Pro. Guards:
- `.github/workflows/keepalive.yml` pings the API twice a day (free projects pause after 7 days with no API traffic). A failed run emails the owner.
- Schema `backup` (not exposed to the API): `backup.snapshots` + `backup.take_snapshot()`; pg_cron `nightly-snapshot` 03:30 UTC keeps 14 days of profiles, progress and auth-user summaries.
- Off-site copies: `C:\Users\marcu\Documents\ChessSplits-backups\` on Marcus's PC (never in the repo: emails), md5-checked against the database.
- Skill `.claude/skills/supabase-free-plan` (run every 2 days by the scheduled task "ChessSplits: keep Supabase free plan alive"): restores if paused, checks the Action, backups, limits, and says when profit (≥ $50/month net) makes Pro worth it.

## Visit log (marketing, Dec 18 2026)
Table `visits`: `id`, `created_at`, `event` (`visit` | `trial_start` | `signup` | `test_start` | `test_done` | `paywall_view`; the last three since Dec 28, migration `20261228120000_visits_funnel_events.sql`), `utm_source`/`utm_medium`/`utm_campaign`/`utm_content` (≤100 each), `ref_code` (creator code from `?code=` or `?ref=`, ≤32, `A-Z0-9_-`), `path` (≤200), `is_new` (first visit on this device). No IP, user agent, user id or cookies. RLS on; `anon`/`authenticated` may only INSERT those columns (everything else, TRUNCATE included, revoked); no read policies, so only the dashboard/service role can read. Trigger `visits_cap` drops inserts past 5,000 in the last hour. pg_cron job `visits-400d` (03:23 daily) deletes rows older than 400 days (privacy policy says ~13 months). Migration: `supabase/migrations/20261218120000_visits.sql`.
Client: the "Visit log" script next to the error-report script. One `visit` per browser session (on load + 1.5s), `trial_start` from `goCheckout` just before going to Stripe (once per session, keeps the landing link's tags). Skipped when `__OT_TEST` is set, with Do Not Track / Global Privacy Control, and off https. Fire-and-forget `fetch` with `keepalive`; errors ignored. Since Dec 28: `test_start` / `test_done` from the free skills test (`freeTest`, `diagFinish`), `paywall_view` from `openTrialIntro`, and `signup` when someone signs in at "Step 1 of 2" before checkout. `trial_start` means checkout was opened, not that a trial began: count real trials in Stripe. Visiting once with `?notrack=1` sets `ot_notrack` on that device and stops all logging there (for Marcus's own devices).
Claude is the dashboard: e.g. `select utm_source, utm_campaign, ref_code, event, count(*) from visits where created_at > now() - interval '7 days' group by 1,2,3,4 order by 5 desc;`
