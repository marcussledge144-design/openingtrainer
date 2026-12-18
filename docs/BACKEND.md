# Backend: Supabase and Stripe

Nothing secret is in this repo. Secrets live only in the Supabase and Stripe dashboards, and Marcus enters them himself.

## Supabase
- Project ref `yjrdzbxigktpqspdiqzm` (`https://yjrdzbxigktpqspdiqzm.supabase.co`). The publishable (anon) key is in the page, which is normal.
- Auth: email magic link (OTP) and Google. Sign in with Apple is still to do.
- Migration: `accounts_progress_pro` (Dec 15, 2026).
- Tables (both with row-level security on):
  - `profiles`: `id` (= auth user id), `email`, `pro` (bool), `plan`, `pro_until`, `stripe_customer` (unique), `stripe_subscription`, `created_at`, `updated_at`. A row is created for each new user by the `on_auth_user_created` trigger (`handle_new_user`). Policy: "read own profile" (SELECT only). No user can write it; only the webhook (service role) changes `pro`.
  - `progress`: `user_id`, `data` (jsonb, all `ot_` keys, < 2 MB), `updated_at`. Policies: read / insert / update own row.
- Edge functions (source copied into `supabase/functions/`, deployed with JWT verification off; each checks what it needs itself):
  - `stripe-webhook`: verifies Stripe's signature, then on `checkout.session.completed` updates the profile whose `id` = the checkout's `client_reference_id` (the app adds the user id to the Payment Link URL); on `customer.subscription.*` it updates by `stripe_customer`, and `customer.subscription.deleted` sets `pro=false`.
  - `delete-account`: checks the user's own token, cancels their Stripe subscription, deletes their data and account.
  - `chesscom`: proxy for public Chess.com player data (profile, stats, game archives only), because browsers can't send the User-Agent Chess.com wants.
- Secrets used by the functions (set in the Supabase dashboard): `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`.
- To redeploy a function after editing it here: `supabase functions deploy <name> --no-verify-jwt` (Supabase CLI, logged in by Marcus), or the Supabase MCP `deploy_edge_function`.

## Stripe
- **Still in test mode.** `var STRIPE={...}` near the top of the main script holds Payment Links: `monthly` ($4/mo, 7-day trial), `yearly` ($35/yr, 7-day trial), `creatorMonthly` / `creatorYearly` (14-day trial), and `portal` (customer portal login). Going live = Marcus creates live Payment Links and a live webhook endpoint, then the URLs here are swapped. Never put secret keys in the page.
- Checkout needs an account first (`goCheckout`), so the payment is tied to a Supabase user (`client_reference_id`).
- Creator codes: `CREATOR_CODES` in the page (demo `CHESS10`). Each code must also exist as a Stripe promotion code (20% off first payment). Creator payouts (30/35/40%) are not automated yet.
- After checkout the app sets `ot_paidat` and polls `proPull` at 4s, 12s and 30s until the webhook has set `pro`.

## Security notes (updated Prompt 14 Phase 3, Dec 18, 2026)
- Pro only counts on a signed-in device; `?paid=1` is ignored unless signed in. A signed-in device is re-checked against `profiles.pro` on load (2-minute grace right after paying). A user editing the page's JavaScript can still unlock Pro locally; closing that needs server-checked content.
- Creator codes are still listed in the page source (move server-side before payouts).
- Webhook re-reads the subscription from Stripe on `customer.subscription.*`, so out-of-order events can't undo a cancel.
- Full findings table: `docs/prompts/PROMPT-14-LOG.md`, Phase 3.

## Error reports (Prompt 14 Phase 4)
Table `client_errors` (msg ≤300, src, line, col, screen, build = deploy date, ua). RLS on; `anon`/`authenticated` may only INSERT those columns; nobody but the service role/dashboard can read. Trigger `client_errors_cap` drops inserts past 300 in the last hour. pg_cron job `client-errors-30d` (03:17 daily) deletes rows older than 30 days (the privacy policy promises this). Client code: the small script before `<!--CHESSJS-->` in `src/template.html`.
