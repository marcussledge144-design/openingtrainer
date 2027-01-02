-- Creator codes and the creator payout ledger (docs/CREATOR-LEDGER.md).
-- NOT APPLIED. Marcus applies it himself (SQL editor or `supabase db push`) before deploying the new stripe-webhook.
--
-- Who can see what: nobody but the service role (the stripe-webhook function) and the dashboard / SQL editor.
-- RLS is on for every table with no policies, and the app's roles (anon, authenticated) have no grants at all,
-- so creator names, PayPal emails, members and earnings can never be read or written through the public API.
-- Money is in US cents. Times are UTC.

-- ---------- settings (one row) ----------
create table if not exists public.creator_settings (
  id               boolean primary key default true check (id),
  -- OPEN QUESTION FOR MARCUS: is commission on the gross payment (price before tax) or on what's left after
  -- Stripe's fees? 'gross' until he decides. Changing it affects lines written after the change; the doc has the
  -- query to recompute lines that aren't paid out yet.
  commission_basis text not null default 'gross' check (commission_basis in ('gross','net')),
  hold_days        integer not null default 30 check (hold_days between 0 and 120),
  min_payout_cents integer not null default 2500 check (min_payout_cents >= 0),
  updated_at       timestamptz not null default now()
);
insert into public.creator_settings (id) values (true) on conflict (id) do nothing;

-- ---------- creators ----------
create table if not exists public.creators (
  id                    uuid primary key default gen_random_uuid(),
  code                  text not null unique check (code ~ '^[A-Z0-9][A-Z0-9_-]{2,31}$'),
  name                  text not null check (char_length(name) <= 120),
  email                 text check (char_length(email) <= 200),
  user_id               uuid unique references auth.users(id) on delete set null,   -- their own ChessSplits account, if any
  stripe_promotion_code text unique check (stripe_promotion_code ~ '^promo_[A-Za-z0-9]+$'), -- the live promo code's id
  status                text not null default 'active' check (status in ('active','paused','forfeited')),
  paypal_email          text check (char_length(paypal_email) <= 200),
  tax_form_on_file      boolean not null default false,  -- W-9 / W-8BEN received (the form itself is never stored here)
  agreed_at             timestamptz,                      -- the date of their email reply agreeing to the terms
  forfeited_at          timestamptz,
  notes                 text check (char_length(notes) <= 2000),
  created_at            timestamptz not null default now()
);

-- ---------- attribution: which creator brought each member (first touch, locked) ----------
create table if not exists public.creator_attributions (
  subscriber_id   uuid primary key,              -- auth user id; no foreign key so payment history outlives a deleted account
  creator_id      uuid not null references public.creators(id),
  code            text not null,
  source          text not null check (source in ('promo_code','checkout_metadata','link_code','invoice_promo','manual')),
  stripe_customer text unique,
  self_referral   boolean not null default false, -- the creator's own purchase: recorded, never paid
  first_seen_at   timestamptz not null default now()
);
create index if not exists creator_attributions_creator_idx on public.creator_attributions (creator_id);

-- The creator on an attribution never changes. To fix a genuine mistake, delete the row and insert a 'manual' one.
create or replace function public.creator_attribution_lock() returns trigger
language plpgsql set search_path = '' as $$
begin
  if new.subscriber_id is distinct from old.subscriber_id or new.creator_id is distinct from old.creator_id
     or new.code is distinct from old.code or new.source is distinct from old.source
     or new.first_seen_at is distinct from old.first_seen_at or new.self_referral is distinct from old.self_referral then
    raise exception 'creator attribution is locked (first touch); delete and re-insert as manual to correct it';
  end if;
  return new;
end $$;
drop trigger if exists creator_attribution_lock on public.creator_attributions;
create trigger creator_attribution_lock before update on public.creator_attributions
  for each row execute function public.creator_attribution_lock();

-- ---------- payouts: one per creator per statement month ----------
create table if not exists public.creator_payouts (
  id           bigint generated always as identity primary key,
  creator_id   uuid not null references public.creators(id),
  period       date not null check (extract(day from period) = 1), -- the statement month (paid by the 10th of it)
  amount_cents integer not null check (amount_cents > 0),
  lines        integer not null,
  method       text not null default 'paypal',
  reference    text check (char_length(reference) <= 200),          -- PayPal transaction id
  paid_at      timestamptz not null default now(),
  unique (creator_id, period)
);

-- ---------- the ledger: one line per referred payment, plus take-backs ----------
create table if not exists public.creator_ledger (
  id               bigint generated always as identity primary key,
  dedupe_key       text not null unique,          -- inv:<invoice> | rev:<charge>:<refunded> | dsp:<dispute> | adj:<anything>
  kind             text not null check (kind in ('commission','reversal','adjustment')),
  creator_id       uuid not null references public.creators(id),
  subscriber_id    uuid,
  stripe_customer  text,
  stripe_invoice   text,
  stripe_charge    text,
  reverses         bigint references public.creator_ledger(id),
  charged_cents    integer,                        -- what the card paid, tax included, in charged_currency
  charged_currency text,
  tax_cents        integer,
  gross_cents      integer,                        -- price paid before tax, in US cents
  fee_cents        integer,                        -- Stripe's fees on the charge, US cents
  basis            text check (basis in ('gross','net')),
  basis_cents      integer,
  rate_pct         smallint check (rate_pct in (30,35,40)),
  commission_cents integer,                        -- null = amount needs a look (shown on the statement, never paid)
  paid_at          timestamptz not null,
  hold_until       timestamptz not null,           -- paid_at + hold_days; earns only if still 'open' after this
  status           text not null default 'open' check (status in ('open','void','forfeited','paid')),
  void_reason      text,
  voided_at        timestamptz,
  payout_id        bigint references public.creator_payouts(id),
  note             text,
  created_at       timestamptz not null default now(),
  check (kind <> 'commission' or commission_cents is null or commission_cents >= 0),
  check (kind <> 'reversal' or (commission_cents < 0 and reverses is not null)),
  check ((status = 'paid') = (payout_id is not null))
);
create index if not exists creator_ledger_creator_idx on public.creator_ledger (creator_id, status, hold_until);
create index if not exists creator_ledger_charge_idx  on public.creator_ledger (stripe_charge);
create index if not exists creator_ledger_invoice_idx on public.creator_ledger (stripe_invoice);
create index if not exists creator_ledger_reverses_idx on public.creator_ledger (reverses);

-- Lines are never deleted, and a line that is paid, void or forfeited never changes again.
create or replace function public.creator_ledger_guard() returns trigger
language plpgsql set search_path = '' as $$
begin
  if tg_op = 'DELETE' then
    raise exception 'creator ledger lines are never deleted; void them instead';
  end if;
  if old.status <> 'open' then
    raise exception 'ledger line % is % and can no longer change', old.id, old.status;
  end if;
  if new.dedupe_key is distinct from old.dedupe_key or new.kind is distinct from old.kind
     or new.creator_id is distinct from old.creator_id or new.paid_at is distinct from old.paid_at then
    raise exception 'ledger line % keeps its key, kind, creator and payment date', old.id;
  end if;
  return new;
end $$;
drop trigger if exists creator_ledger_guard on public.creator_ledger;
create trigger creator_ledger_guard before update or delete on public.creator_ledger
  for each row execute function public.creator_ledger_guard();

-- ---------- lock it all down ----------
alter table public.creator_settings     enable row level security;
alter table public.creators             enable row level security;
alter table public.creator_attributions enable row level security;
alter table public.creator_payouts      enable row level security;
alter table public.creator_ledger       enable row level security;
-- No policies on purpose: with RLS on and no policy, every API role is denied. The grants below make it doubly so.
-- service_role loses DELETE and TRUNCATE too (TRUNCATE would skip the ledger's guard trigger).
revoke all on table public.creator_settings, public.creators, public.creator_attributions,
  public.creator_payouts, public.creator_ledger from public, anon, authenticated, service_role;
grant select, insert, update on table public.creator_settings, public.creators, public.creator_attributions,
  public.creator_payouts, public.creator_ledger to service_role;
grant delete on table public.creator_attributions to service_role;  -- only for a 'manual' correction
revoke all on function public.creator_attribution_lock(), public.creator_ledger_guard() from public, anon, authenticated, service_role;

-- ---------- tier count: referred members with a payment that already cleared the hold ----------
create or replace function public.creator_qualified_count(p_creator uuid) returns integer
language sql stable set search_path = '' as $$
  select count(distinct subscriber_id)::int
  from public.creator_ledger
  where creator_id = p_creator and kind = 'commission' and status in ('open','paid') and hold_until <= now()
$$;

-- ---------- the statement on the 5th (read-only) ----------
-- p_month = the month being paid (first day). It covers every line that cleared before that month began and
-- hasn't been paid: last month's new earnings plus anything carried over (balances under the minimum).
-- Example: select * from public.creator_statement('2027-03-01');
create or replace function public.creator_statement(p_month date default (date_trunc('month', now() at time zone 'utc'))::date)
returns table (
  creator_id uuid, code text, name text, status text, paypal_email text, tax_form_on_file boolean,
  new_lines integer, earned_cents bigint, carried_cents bigint, taken_back_cents bigint, owed_cents bigint,
  pay_now boolean, why_not text, in_hold_cents bigint, needs_a_look integer, paid_this_year_cents bigint
)
language sql stable set search_path = '' as $$
  with s as (select min_payout_cents from public.creator_settings where id),
  b as (select (p_month::timestamp at time zone 'utc') as cutoff,
               ((p_month - interval '1 month')::timestamp at time zone 'utc') as prev),
  l as (
    select c.id as cid,
      count(*) filter (where x.kind in ('commission','adjustment') and x.status = 'open' and x.commission_cents is not null
                         and x.hold_until < b.cutoff and x.hold_until >= b.prev)::int as new_lines,
      coalesce(sum(x.commission_cents) filter (where x.kind in ('commission','adjustment') and x.status = 'open'
                         and x.hold_until < b.cutoff and x.hold_until >= b.prev), 0) as earned,
      coalesce(sum(x.commission_cents) filter (where x.kind in ('commission','adjustment') and x.status = 'open'
                         and x.hold_until < b.prev), 0) as carried,
      coalesce(sum(x.commission_cents) filter (where x.kind = 'reversal' and x.status = 'open' and x.hold_until < b.cutoff), 0) as back,
      coalesce(sum(x.commission_cents) filter (where x.kind = 'commission' and x.status = 'open' and x.hold_until >= b.cutoff), 0) as hold,
      count(*) filter (where x.kind = 'commission' and x.status = 'open' and x.commission_cents is null and x.hold_until < b.cutoff)::int as look
    from public.creators c cross join b
    left join public.creator_ledger x on x.creator_id = c.id
    group by c.id
  ),
  y as (
    select p.creator_id as cid, sum(p.amount_cents) as paid
    from public.creator_payouts p
    where extract(year from p.paid_at at time zone 'utc') = extract(year from p_month)
    group by p.creator_id
  )
  select c.id, c.code, c.name, c.status, c.paypal_email, c.tax_form_on_file,
    l.new_lines, l.earned::bigint, l.carried::bigint, l.back::bigint, (l.earned + l.carried + l.back)::bigint as owed,
    (c.status <> 'forfeited' and (l.earned + l.carried + l.back) >= s.min_payout_cents and c.tax_form_on_file and c.paypal_email is not null),
    case when c.status = 'forfeited' then 'forfeited'
         when (l.earned + l.carried + l.back) < s.min_payout_cents then 'under the minimum, carries over'
         when not c.tax_form_on_file then 'needs a W-9 or W-8BEN first'
         when c.paypal_email is null then 'no PayPal email'
    end,
    l.hold::bigint, l.look, coalesce(y.paid, 0)::bigint
  from public.creators c
  join l on l.cid = c.id
  cross join s
  left join y on y.cid = c.id
  order by (l.earned + l.carried + l.back) desc, c.code
$$;

-- Owed totals for the dashboard (read-only). security_invoker, so it obeys the same lock-down as the tables.
create or replace view public.creator_balances with (security_invoker = true) as
  select c.id as creator_id, c.code, c.name, c.status,
    (select count(*) from public.creator_attributions a where a.creator_id = c.id and not a.self_referral) as members,
    public.creator_qualified_count(c.id) as paying_members,
    coalesce(sum(x.commission_cents) filter (where x.status = 'open' and x.kind = 'commission' and x.hold_until > now()), 0) as in_hold_cents,
    coalesce(sum(x.commission_cents) filter (where x.status = 'open' and x.hold_until <= now()), 0) as cleared_unpaid_cents,
    coalesce(sum(x.commission_cents) filter (where x.status = 'paid'), 0) as paid_out_cents
  from public.creators c
  left join public.creator_ledger x on x.creator_id = c.id
  group by c.id;

-- Yearly totals for the 1099-NEC ($600 or more in a calendar year).
create or replace view public.creator_yearly_totals with (security_invoker = true) as
  select p.creator_id, c.code, c.name, extract(year from p.paid_at at time zone 'utc')::int as year,
    sum(p.amount_cents)::bigint as paid_cents, (sum(p.amount_cents) >= 60000) as needs_1099
  from public.creator_payouts p join public.creators c on c.id = p.creator_id
  group by 1, 2, 3, 4;

-- ---------- Marcus's two write actions (run in the SQL editor) ----------
-- After paying by PayPal: records the payout and marks exactly the lines the statement counted as paid.
-- select public.creator_record_payout('<creator id>', '2027-03-01', '<PayPal transaction id>');
create or replace function public.creator_record_payout(p_creator uuid, p_month date, p_reference text)
returns public.creator_payouts
language plpgsql set search_path = '' as $$
declare
  st record; v_cut timestamptz := p_month::timestamp at time zone 'utc'; v_row public.creator_payouts; v_n int;
begin
  if extract(day from p_month) <> 1 then raise exception 'p_month must be the first day of a month'; end if;
  perform 1 from public.creators where id = p_creator for update;
  select * into st from public.creator_statement(p_month) where creator_id = p_creator;
  if not found then raise exception 'no such creator'; end if;
  if not st.pay_now then raise exception 'not payable: %', st.why_not; end if;
  select count(*) into v_n from public.creator_ledger
    where creator_id = p_creator and status = 'open' and commission_cents is not null and hold_until < v_cut;
  insert into public.creator_payouts (creator_id, period, amount_cents, lines, reference)
    values (p_creator, p_month, st.owed_cents, v_n, p_reference) returning * into v_row;
  update public.creator_ledger set status = 'paid', payout_id = v_row.id
    where creator_id = p_creator and status = 'open' and commission_cents is not null and hold_until < v_cut;
  return v_row;
end $$;

-- Fake or bought sign-ups: unpaid balance is forfeited and the deal ends. Paid payouts stay as they were.
-- select public.creator_forfeit('<creator id>', 'bought sign-ups, see email of 2027-03-02');
create or replace function public.creator_forfeit(p_creator uuid, p_reason text) returns integer
language plpgsql set search_path = '' as $$
declare v_n int;
begin
  update public.creators set status = 'forfeited', forfeited_at = now(),
    notes = left(coalesce(notes || E'\n', '') || 'Forfeited ' || now()::date || ': ' || coalesce(p_reason, ''), 2000)
    where id = p_creator;
  if not found then raise exception 'no such creator'; end if;
  update public.creator_ledger set status = 'forfeited', void_reason = left(coalesce(p_reason, 'forfeited'), 200), voided_at = now()
    where creator_id = p_creator and status = 'open';
  get diagnostics v_n = row_count;
  return v_n;
end $$;

-- The webhook (service role) may count and read; only the dashboard / SQL editor (postgres) can pay out or forfeit.
revoke all on function public.creator_qualified_count(uuid), public.creator_statement(date),
  public.creator_record_payout(uuid, date, text), public.creator_forfeit(uuid, text) from public, anon, authenticated, service_role;
grant execute on function public.creator_qualified_count(uuid), public.creator_statement(date) to service_role;
revoke all on table public.creator_balances, public.creator_yearly_totals from public, anon, authenticated, service_role;
grant select on table public.creator_balances, public.creator_yearly_totals to service_role;
