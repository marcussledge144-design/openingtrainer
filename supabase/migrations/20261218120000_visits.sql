-- Anonymous visit log (marketing): which posts and creator codes bring people in.
-- No IP, no user agent, no user id, no cookies. The app may only INSERT; nobody reads it through the API.
-- Read it in the Supabase table editor / SQL editor (service role), e.g.
--   select utm_source, utm_campaign, ref_code, event, count(*) from public.visits
--   where created_at > now() - interval '7 days' group by 1,2,3,4 order by 5 desc;

create table if not exists public.visits (
  id           bigint generated always as identity primary key,
  created_at   timestamptz not null default now(),
  event        text not null check (event in ('visit','trial_start','signup')),
  utm_source   text check (char_length(utm_source)   <= 100),
  utm_medium   text check (char_length(utm_medium)   <= 100),
  utm_campaign text check (char_length(utm_campaign) <= 100),
  utm_content  text check (char_length(utm_content)  <= 100),
  ref_code     text check (char_length(ref_code) <= 32 and ref_code ~ '^[A-Z0-9_-]+$'),
  path         text check (char_length(path) <= 200),
  is_new       boolean not null default false
);

create index if not exists visits_created_at_idx on public.visits (created_at);

alter table public.visits enable row level security;

-- Only INSERT of these columns; no SELECT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER for app roles.
revoke all on table public.visits from public, anon, authenticated;
grant insert (event, utm_source, utm_medium, utm_campaign, utm_content, ref_code, path, is_new)
  on table public.visits to anon, authenticated;

drop policy if exists "log a visit" on public.visits;
create policy "log a visit" on public.visits
  for insert to anon, authenticated
  with check (event in ('visit','trial_start','signup') and created_at > now() - interval '1 minute');
-- No SELECT/UPDATE/DELETE policies: with RLS on, those are denied for every API role.

-- Spam guard: silently drop inserts past 5,000 in the last hour.
create or replace function public.visits_cap() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if (select count(*) from public.visits where created_at > now() - interval '1 hour') >= 5000 then
    return null;
  end if;
  return new;
end $$;
revoke all on function public.visits_cap() from public, anon, authenticated;

drop trigger if exists visits_cap on public.visits;
create trigger visits_cap before insert on public.visits
  for each row execute function public.visits_cap();

-- Keep about 13 months (the privacy policy says so). pg_cron is already enabled (client-errors-30d).
select cron.schedule('visits-400d', '23 3 * * *',
  $$delete from public.visits where created_at < now() - interval '400 days'$$);
