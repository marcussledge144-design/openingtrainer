-- Checks the creator-ledger migration against a real, empty, throwaway Postgres (never the live project).
-- Run by tests/creator_sql.sh, which first loads the Supabase stand-ins and the migration.
\set ON_ERROR_STOP 1
set client_min_messages = notice;
create or replace function pg_temp.ok(cond boolean, what text) returns void language plpgsql as $$
begin
  if cond is not true then raise exception 'FAIL: %', what; end if;
  raise notice 'PASS %', what;
end $$;

-- four creators: one to pay, one under the minimum, one without a tax form, one who bought sign-ups
insert into public.creators (id, code, name, paypal_email, tax_form_on_file) values
  ('aaaaaaaa-0000-4000-8000-000000000001', 'MAYA10', 'Maya', 'pay@maya.tv', true),
  ('aaaaaaaa-0000-4000-8000-000000000002', 'SMALL1', 'Small', 'pay@small.tv', true),
  ('aaaaaaaa-0000-4000-8000-000000000003', 'NOFORM', 'No Form', 'pay@noform.tv', false),
  ('aaaaaaaa-0000-4000-8000-000000000004', 'FAKE1', 'Fake', 'pay@fake.tv', true);

do $$ begin
  begin insert into public.creators (code, name) values ('bad code', 'x'); raise exception 'FAIL: bad code accepted';
  exception when check_violation then raise notice 'PASS a code with a space is refused'; end;
end $$;

-- statement month March 2027: cleared in February = new; cleared before February = carried
insert into public.creator_ledger (dedupe_key, kind, creator_id, subscriber_id, commission_cents, rate_pct, paid_at, hold_until, status) values
  ('inv:a1', 'commission', 'aaaaaaaa-0000-4000-8000-000000000001', gen_random_uuid(), 1050, 30, '2027-01-11', '2027-02-10', 'open'),
  ('inv:a2', 'commission', 'aaaaaaaa-0000-4000-8000-000000000001', gen_random_uuid(), 1400, 40, '2027-01-12', '2027-02-11', 'open'),
  ('inv:a3', 'commission', 'aaaaaaaa-0000-4000-8000-000000000001', gen_random_uuid(),  120, 30, '2026-12-16', '2027-01-15', 'open'),
  ('inv:a4', 'commission', 'aaaaaaaa-0000-4000-8000-000000000001', gen_random_uuid(),  120, 30, '2027-02-03', '2027-03-05', 'open'),
  ('inv:a5', 'commission', 'aaaaaaaa-0000-4000-8000-000000000001', gen_random_uuid(),  120, 30, '2027-01-13', '2027-02-12', 'void'),
  ('inv:a6', 'commission', 'aaaaaaaa-0000-4000-8000-000000000001', gen_random_uuid(),  null, 30, '2027-01-04', '2027-02-03', 'open'),
  ('inv:b1', 'commission', 'aaaaaaaa-0000-4000-8000-000000000002', gen_random_uuid(),  900, 30, '2027-01-20', '2027-02-19', 'open'),
  ('inv:c1', 'commission', 'aaaaaaaa-0000-4000-8000-000000000003', gen_random_uuid(), 3000, 30, '2027-01-20', '2027-02-19', 'open'),
  ('inv:d1', 'commission', 'aaaaaaaa-0000-4000-8000-000000000004', gen_random_uuid(), 3000, 30, '2027-01-20', '2027-02-19', 'open');
-- one of Maya's January lines was paid out in February, then refunded: 60 cents come back off March
insert into public.creator_payouts (creator_id, period, amount_cents, lines, reference, paid_at)
  values ('aaaaaaaa-0000-4000-8000-000000000001', '2027-02-01', 2600, 1, 'PP-JAN', '2027-02-08');
insert into public.creator_ledger (dedupe_key, kind, creator_id, commission_cents, rate_pct, paid_at, hold_until, status, payout_id)
  values ('inv:a0', 'commission', 'aaaaaaaa-0000-4000-8000-000000000001', 2600, 30, '2026-12-01', '2026-12-31', 'paid',
          (select id from public.creator_payouts where reference = 'PP-JAN'));
insert into public.creator_ledger (dedupe_key, kind, creator_id, reverses, commission_cents, paid_at, hold_until)
  values ('rev:ch_a0:200', 'reversal', 'aaaaaaaa-0000-4000-8000-000000000001', (select id from public.creator_ledger where dedupe_key = 'inv:a0'), -60, '2027-02-20', '2027-02-20');

select public.creator_forfeit('aaaaaaaa-0000-4000-8000-000000000004', 'bought sign-ups') as forfeited \gset
select pg_temp.ok(:forfeited = 1, 'forfeit marks the unpaid line');

create temp table st as select * from public.creator_statement('2027-03-01');
select pg_temp.ok((select new_lines = 2 and earned_cents = 2450 and carried_cents = 120 and taken_back_cents = -60 and owed_cents = 2510
  and pay_now and why_not is null and in_hold_cents = 120 and needs_a_look = 1 and paid_this_year_cents = 2600 from st where code = 'MAYA10'),
  'statement: new + carried - taken back, in hold and needs-a-look shown apart');
select pg_temp.ok((select owed_cents = 900 and not pay_now and why_not = 'under the minimum, carries over' from st where code = 'SMALL1'), 'statement: under $25 carries over');
select pg_temp.ok((select owed_cents = 3000 and not pay_now and why_not like 'needs a W-9%' from st where code = 'NOFORM'), 'statement: no tax form, no payout');
select pg_temp.ok((select owed_cents = 0 and not pay_now and why_not = 'forfeited' and status = 'forfeited' from st where code = 'FAKE1'), 'statement: forfeited balance is gone');
select pg_temp.ok((select count(*) = 4 from st), 'statement lists every creator');
select pg_temp.ok((select owed_cents = 0 from public.creator_statement('2027-02-01') where code = 'SMALL1'), 'statement for February does not count lines clearing in February');

select (public.creator_record_payout('aaaaaaaa-0000-4000-8000-000000000001', '2027-03-01', 'PP-MAR')).amount_cents as paid \gset
select pg_temp.ok(:paid = 2510, 'payout records exactly what the statement owed');
select pg_temp.ok((select lines = 4 from public.creator_payouts where reference = 'PP-MAR'), 'payout counts the lines it paid');
select pg_temp.ok((select count(*) = 4 from public.creator_ledger where payout_id = (select id from public.creator_payouts where reference = 'PP-MAR') and status = 'paid'), 'those lines are marked paid');
select pg_temp.ok((select status = 'open' from public.creator_ledger where dedupe_key = 'inv:a4'), 'a line still in its hold stays open');
select pg_temp.ok((select status = 'open' from public.creator_ledger where dedupe_key = 'inv:a6'), 'a line that needs a look is never paid blind');
select pg_temp.ok((select owed_cents = 0 from public.creator_statement('2027-03-01') where code = 'MAYA10'), 'after paying, nothing is owed for March');

do $$ begin
  begin perform public.creator_record_payout('aaaaaaaa-0000-4000-8000-000000000001', '2027-03-01', 'PP-AGAIN'); raise exception 'FAIL: paid twice';
  exception when raise_exception then if sqlerrm like 'FAIL%' then raise; end if; raise notice 'PASS cannot pay the same month twice (%)', sqlerrm; end;
  begin perform public.creator_record_payout('aaaaaaaa-0000-4000-8000-000000000002', '2027-03-01', 'PP-SMALL'); raise exception 'FAIL: paid under the minimum';
  exception when raise_exception then if sqlerrm like 'FAIL%' then raise; end if; raise notice 'PASS cannot pay under the minimum'; end;
  begin perform public.creator_record_payout('aaaaaaaa-0000-4000-8000-000000000003', '2027-03-01', 'PP-NOFORM'); raise exception 'FAIL: paid without a tax form';
  exception when raise_exception then if sqlerrm like 'FAIL%' then raise; end if; raise notice 'PASS cannot pay without a tax form'; end;
  begin update public.creator_ledger set commission_cents = 99999 where dedupe_key = 'inv:a1'; raise exception 'FAIL: changed a paid line';
  exception when raise_exception then if sqlerrm like 'FAIL%' then raise; end if; raise notice 'PASS a paid line can never change'; end;
  begin delete from public.creator_ledger where dedupe_key = 'inv:a4'; raise exception 'FAIL: deleted a line';
  exception when raise_exception then if sqlerrm like 'FAIL%' then raise; end if; raise notice 'PASS ledger lines are never deleted'; end;
  begin insert into public.creator_ledger (dedupe_key, kind, creator_id, commission_cents, paid_at, hold_until) values ('inv:a1', 'commission', 'aaaaaaaa-0000-4000-8000-000000000001', 1, now(), now()); raise exception 'FAIL: same invoice twice';
  exception when unique_violation then raise notice 'PASS one line per invoice'; end;
  begin insert into public.creator_ledger (dedupe_key, kind, creator_id, commission_cents, paid_at, hold_until) values ('rev:x', 'reversal', 'aaaaaaaa-0000-4000-8000-000000000001', 50, now(), now()); raise exception 'FAIL: positive reversal';
  exception when check_violation then raise notice 'PASS a take-back is always negative and points at its payment'; end;
end $$;

-- attribution: first touch, locked
insert into public.creator_attributions (subscriber_id, creator_id, code, source) values
  ('bbbbbbbb-0000-4000-8000-000000000001', 'aaaaaaaa-0000-4000-8000-000000000001', 'MAYA10', 'promo_code');
insert into public.creator_attributions (subscriber_id, creator_id, code, source) values
  ('bbbbbbbb-0000-4000-8000-000000000001', 'aaaaaaaa-0000-4000-8000-000000000002', 'SMALL1', 'link_code') on conflict (subscriber_id) do nothing;
select pg_temp.ok((select creator_id = 'aaaaaaaa-0000-4000-8000-000000000001' from public.creator_attributions where subscriber_id = 'bbbbbbbb-0000-4000-8000-000000000001'), 'a second code never replaces the first');
update public.creator_attributions set stripe_customer = 'cus_1' where subscriber_id = 'bbbbbbbb-0000-4000-8000-000000000001';
select pg_temp.ok((select stripe_customer = 'cus_1' from public.creator_attributions where subscriber_id = 'bbbbbbbb-0000-4000-8000-000000000001'), 'the Stripe customer can be filled in later');
do $$ begin
  begin update public.creator_attributions set creator_id = 'aaaaaaaa-0000-4000-8000-000000000002' where subscriber_id = 'bbbbbbbb-0000-4000-8000-000000000001'; raise exception 'FAIL: moved a member';
  exception when raise_exception then if sqlerrm like 'FAIL%' then raise; end if; raise notice 'PASS a member never moves to another creator'; end;
end $$;

-- tier count: cleared payments only, one per member
insert into public.creator_ledger (dedupe_key, kind, creator_id, subscriber_id, commission_cents, paid_at, hold_until, status) values
  ('t1', 'commission', 'aaaaaaaa-0000-4000-8000-000000000002', 'cccccccc-0000-4000-8000-000000000001', 120, now() - interval '40 days', now() - interval '10 days', 'open'),
  ('t2', 'commission', 'aaaaaaaa-0000-4000-8000-000000000002', 'cccccccc-0000-4000-8000-000000000001', 120, now() - interval '35 days', now() - interval '5 days', 'open'),
  ('t3', 'commission', 'aaaaaaaa-0000-4000-8000-000000000002', 'cccccccc-0000-4000-8000-000000000002', 120, now() - interval '5 days', now() + interval '25 days', 'open'),
  ('t4', 'commission', 'aaaaaaaa-0000-4000-8000-000000000002', 'cccccccc-0000-4000-8000-000000000003', 120, now() - interval '40 days', now() - interval '10 days', 'void');
select pg_temp.ok(public.creator_qualified_count('aaaaaaaa-0000-4000-8000-000000000002') = 2, 'tier count: members with a cleared payment, each once');

select pg_temp.ok((select members = 1 and paid_out_cents = 2600 + 2510 from public.creator_balances where code = 'MAYA10'), 'balances view: members and paid out');
select pg_temp.ok((select count(*) >= 1 from public.creator_yearly_totals where code = 'MAYA10' and year = 2027), 'yearly totals view works');

-- nobody outside the dashboard can see or touch any of it
do $$
declare r text; q text;
begin
  foreach r in array array['anon','authenticated'] loop
    execute format('set local role %I', r);
    foreach q in array array[
      'select 1 from public.creators', 'select 1 from public.creator_attributions', 'select 1 from public.creator_ledger',
      'select 1 from public.creator_payouts', 'select 1 from public.creator_settings', 'select 1 from public.creator_balances',
      'select 1 from public.creator_yearly_totals', 'select public.creator_statement()', 'select public.creator_qualified_count(gen_random_uuid())',
      $q$insert into public.creator_ledger (dedupe_key, kind, creator_id, paid_at, hold_until) values ('x','adjustment','aaaaaaaa-0000-4000-8000-000000000001',now(),now())$q$,
      $q$update public.creator_settings set commission_basis = 'net'$q$] loop
      begin
        execute q;
        raise exception 'FAIL: % could run: %', r, q;
      exception when insufficient_privilege then null;
      end;
    end loop;
    reset role;
    raise notice 'PASS % can read, write or run nothing creator-related', r;
  end loop;
  set local role service_role;
  perform 1 from public.creator_ledger; perform public.creator_qualified_count(gen_random_uuid()); perform public.creator_statement();
  foreach q in array array[
    $q$select public.creator_record_payout('aaaaaaaa-0000-4000-8000-000000000001', '2027-04-01', 'x')$q$,
    $q$select public.creator_forfeit('aaaaaaaa-0000-4000-8000-000000000001', 'x')$q$,
    'delete from public.creator_ledger', 'truncate public.creator_ledger'] loop
    begin
      execute q;
      raise exception 'FAIL: service_role could run: %', q;
    exception when insufficient_privilege then null;
    end;
  end loop;
  reset role;
  raise notice 'PASS the webhook''s role can write lines and read the statement, but never pay, forfeit, delete or truncate';
end $$;

select 'ALL CREATOR SQL CHECKS PASSED' as result;
