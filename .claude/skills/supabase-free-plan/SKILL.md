---
name: supabase-free-plan
description: Keep ChessSplits' Supabase project alive, backed up and inside the free plan until the app makes enough profit to pay for Pro. Use on the scheduled check (every 2 days), when Marcus asks "is the database ok / check supabase / take a backup", when the keep-alive GitHub Action fails, or when the app can't sign in or sync.
---

# Keep the Supabase free plan running

ChessSplits runs on the Supabase **free plan** (project ref `yjrdzbxigktpqspdiqzm`) on purpose, until profit covers Pro ($25/month). The free plan has three risks, and this skill covers each one:

| Risk | Guard |
|---|---|
| **Pauses after 7 days with no API traffic**, which locks every member out | The GitHub Action `.github/workflows/keepalive.yml` pings twice a day. This skill pings too, checks that the Action is still on, and restores the project if it's paused. |
| **No backups** | pg_cron job `nightly-snapshot` (03:30 UTC) runs `backup.take_snapshot()`, which copies profiles, progress and auth users into `backup.snapshots` and keeps 14 days. This skill also copies the latest snapshot off Supabase, to `C:\Users\marcu\Documents\ChessSplits-backups\` (outside the public repo, because it holds member emails). |
| **Limits**: 500 MB database, 5 GB transfer/month, 50,000 monthly users, 500k function calls/month | This skill measures usage and warns early. |

## Hard rules
- **Never** upgrade the plan, add-ons or compute, or spend money in any way. Recommend it to Marcus with the numbers.
- **Never** type or ask for secrets (database password, service key, access tokens). Marcus types those himself.
- **Never** pause, delete or reset the project. Never create another project (the free plan allows 2).
- Restoring a paused project is allowed: it's free and it's the whole point of this skill.
- Backups contain member emails. Never write them inside the repo, and never print them in chat.
- Report in plain words, 3 to 8 lines, results first.

## Two runners
- **Cloud scheduled task** "ChessSplits: Supabase free-plan check" (every 2 days, runs without the desktop app). It runs steps 1, 2, 3, 5 and 6. It **skips step 4** (the off-site copy needs Marcus's PC) and **skips the log file in step 7**: its report is the run's final message on claude.ai/code. It must never write backups or emails anywhere in the cloud checkout, and never commit or push. Its sandbox blocks direct calls to `*.supabase.co`, so the step 1 curl returns `000`. That's expected: skip it and rely on `get_project` plus the GitHub Action's pings (step 2).
- **Local scheduled task** `supabase-free-plan-check` (weekly, in the desktop app; catches up on the next launch if the PC was off). It does step 4 (off-site copy) plus a quick step 1 ping, and appends the step 7 log line.

## The check (run every step and report each)

Use the Supabase MCP tools (`get_project`, `restore_project`, `execute_sql`) with project id `yjrdzbxigktpqspdiqzm`. If a tool isn't loaded, load it with ToolSearch.

**1. Is it awake?** Call `get_project`.
- If the status is anything other than `ACTIVE_HEALTHY` and looks paused (`INACTIVE`, `PAUSED` or similar): call `restore_project`, then check `get_project` again every minute or so until it's healthy (restores take a few minutes). Tell Marcus it was paused and is back.
- Then ping the API (this counts as activity):
  ```
  curl -s -o /dev/null -w "%{http_code}" "https://yjrdzbxigktpqspdiqzm.supabase.co/rest/v1/profiles?select=id&limit=1" -H "apikey: sb_publishable_OOX4TCVROZly0qi_sbNRBw_3Tw9RG-I"
  ```
  Expect `200`. Anything else is a problem worth reporting.

**2. Is the GitHub Action still on and passing?** The repo is public, so no login is needed:
```
curl -s https://api.github.com/repos/marcussledge144-design/openingtrainer/actions/workflows/keepalive.yml
curl -s "https://api.github.com/repos/marcussledge144-design/openingtrainer/actions/workflows/keepalive.yml/runs?per_page=3"
```
- `state` must be `active`. If it's `disabled_inactivity` (GitHub turns schedules off after 60 days with no commits) or `disabled_manually`, tell Marcus: *open github.com/marcussledge144-design/openingtrainer/actions, pick "Supabase keep-alive" and press "Enable workflow"*. Until then, this skill's own ping is the only guard, so suggest running this check daily.
- The latest runs should be `conclusion: success` and less than 14 hours old. Report any failures.

**3. Are the nightly snapshots happening?**
```sql
select id, taken_at, length(payload::text) bytes, jsonb_array_length(payload->'auth_users') users,
       jsonb_array_length(payload->'progress') progress
from backup.snapshots order by id desc limit 3;
select status, return_message, start_time from cron.job_run_details
where jobid in (select jobid from cron.job where jobname in ('nightly-snapshot','client-errors-30d'))
order by start_time desc limit 6;
```
- The newest snapshot should be under 26 hours old. If not, take one now with `select backup.take_snapshot();` and report that the nightly job missed.
- Sanity check: the `users` count should be close to `select count(*) from auth.users`. A snapshot with far fewer rows than the previous one means data may have been lost. **Stop and tell Marcus right away**, and don't let old snapshots age out unnoticed: say which snapshot id still has the good data.

**4. Off-site copy (weekly).** If the newest file in `C:\Users\marcu\Documents\ChessSplits-backups\` (`*-snapshot-*.json`) is 6+ days old:
- If the newest snapshot is **under 200 KB** (the `bytes` from step 3):
  1. `select id, md5(payload::text) md5, length(payload::text) bytes from backup.snapshots order by id desc limit 1;`
  2. `select payload::text as t from backup.snapshots where id = <that id>;`
  3. Write the text exactly, unchanged, to `C:\Users\marcu\Documents\ChessSplits-backups\<YYYY-MM-DD>-snapshot-<id>.json`.
  4. Verify: `py -c "import hashlib;b=open(r'<file>','rb').read();print(len(b),hashlib.md5(b).hexdigest())"`. Both the size and the md5 must match step 1. If not, delete that file, retry once, and report it if it still fails.
- If it's **200 KB or more**, copying through chat is no longer reliable. Tell Marcus the off-site copy needs to move to an automatic job: a GitHub Action that runs `pg_dump`, encrypts it, and uploads it. That needs him to paste the database password and a passphrase into GitHub → Settings → Secrets himself. Alternatively, Pro (which includes daily backups) may be worth it by then (see step 6). The in-database snapshots keep running either way.
- Don't delete old off-site files (they're small). Mention the count and folder size if it goes over 100 MB.

**5. Free-plan limits.**
```sql
select pg_database_size(current_database())/1024/1024 as db_mb,
  (select count(*) from auth.users) as users,
  (select count(*) from auth.users where last_sign_in_at > now() - interval '30 days') as active_30d,
  (select pg_total_relation_size('backup.snapshots')/1024/1024) as snapshots_mb,
  (select pg_total_relation_size('public.progress')/1024/1024) as progress_mb;
```
- Database: **warn at 300 MB, urgent at 400 MB** (limit 500 MB). If snapshots are a big share, shorten their retention from 14 days to 7 (`backup.take_snapshot()` delete line) before anything else.
- Monthly users: warn at 30,000 (limit 50,000).
- Transfer and function calls can't be read with SQL. Estimate transfer as `active_30d × 2 MB` against 5 GB (warn at 3 GB), and once a month remind Marcus to glance at Dashboard → Usage.
- Supabase emails the owner when a free project goes over a limit. If Marcus mentions such an email, treat it as urgent.

**6. Is it time for Pro?**
```sql
select count(*) filter (where plan='month') monthly, count(*) filter (where plan='year') yearly
from public.profiles where pro and stripe_subscription is not null;
```
While Stripe is still in **test mode** (until Marcus switches to live), these counts are test checkouts: report them as "test data, $0 real profit". After the switch, old test-mode rows may linger; count only profiles updated after the go-live date if Marcus has given it.
Net per month ≈ `monthly × $3.56 + yearly × $33.44 / 12` (after Stripe fees; comp/owner accounts don't count). Creator shares come out of this too, so use `× 0.75` as a safe figure if creators are live.
- If safe net profit **≥ $50/month** (twice the cost of Pro), recommend upgrading. It removes the pause risk, adds daily backups and makes this skill mostly unnecessary. Marcus decides and clicks; never do it yourself.
- Otherwise report the figure and how far it is from $50.

**7. Log it.** Append one line to `C:\Users\marcu\Documents\ChessSplits-backups\keepalive-log.md`:
`YYYY-MM-DD HH:MM | status | ping | action | snapshot age, bytes | offsite | db MB | users/active | paying m/y, net $ | notes`

## Report format (to Marcus)
Lead with "All good" or the problem. Then one line each for: awake, keep-alive Action, backups (in-database and off-site), limits, and profit vs. Pro. End with what he needs to do, if anything. Use plain words and no SQL.

## Where things live
- Snapshot table and function: schema `backup` (not reachable from the API). Migrations: `nightly_snapshots`, `client_errors`, `client_errors_daily_cleanup`.
- Restoring a member from a snapshot: `payload->'progress'` holds `{user_id, data, updated_at}` rows and `payload->'profiles'` holds profile rows. Restore one user with an `insert ... on conflict (user_id) do update` from `jsonb_to_recordset`. Show Marcus the exact rows and get his OK before writing to live tables.
- Auth users can't be re-created from a snapshot with their old ids. The snapshot keeps emails so members can be told to sign in again, and their progress re-attached to the new id.
