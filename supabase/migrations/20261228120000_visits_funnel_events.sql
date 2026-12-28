-- Funnel events for the free skills test and the trial screen (Dec 28, 2026).
-- test_start / test_done: the free skills test began / finished (no account, no card).
-- paywall_view: the trial screen opened. Still no IP, browser info, account or cookies.
alter table public.visits drop constraint visits_event_check;
alter table public.visits add constraint visits_event_check
  check (event in ('visit','trial_start','signup','test_start','test_done','paywall_view'));
drop policy if exists "log a visit" on public.visits;
create policy "log a visit" on public.visits for insert to anon, authenticated
  with check (event in ('visit','trial_start','signup','test_start','test_done','paywall_view') and created_at > now() - interval '1 minute');
