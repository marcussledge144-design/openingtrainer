# 4. Stay on the Supabase free plan until there is profit
Date: Dec 18, 2026. Status: accepted.

**Decision.** Accounts, progress sync and the Stripe webhook run on Supabase's free plan. Never upgrade, pause or delete the project without Marcus.
**Why.** Supabase Pro ($25/month) was recommended for launch and declined: costs should follow revenue.
**Safeguards.** A GitHub Action pings the database twice a day (free projects pause after 7 idle days); nightly snapshots and off-site copies; the `supabase-free-plan` skill checks usage every 2 days.
