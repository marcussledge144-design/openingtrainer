#!/usr/bin/env bash
# Loads supabase/migrations/20270102120000_creator_ledger.sql into a throwaway local Postgres and runs
# tests/creator_ledger.sql against it. Never touches the live Supabase project.
# CI (ubuntu-latest has PostgreSQL installed): bash tests/creator_sql.sh
# Elsewhere: set PSQL to a psql command for an EMPTY scratch database, e.g. PSQL="psql -h localhost -U postgres scratch".
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -z "${PSQL:-}" ]; then
  sudo systemctl start postgresql.service
  sudo -u postgres psql -q -c "drop database if exists creator_test" -c "create database creator_test"
  PSQL="sudo -u postgres psql -q -X -v ON_ERROR_STOP=1 -d creator_test"
fi
# Stand-ins for what Supabase already has: the API roles, auth.users, and its default grants to the API roles
# (so the test proves the migration takes them away again).
$PSQL <<'SQL'
do $$ begin
  if not exists (select 1 from pg_roles where rolname = 'anon') then create role anon nologin; end if;
  if not exists (select 1 from pg_roles where rolname = 'authenticated') then create role authenticated nologin; end if;
  if not exists (select 1 from pg_roles where rolname = 'service_role') then create role service_role nologin bypassrls; end if;
end $$;
create schema if not exists auth;
create table if not exists auth.users (id uuid primary key);
grant usage on schema public to anon, authenticated, service_role;
alter default privileges in schema public grant all on tables to anon, authenticated, service_role;
alter default privileges in schema public grant all on functions to anon, authenticated, service_role;
alter default privileges in schema public grant all on sequences to anon, authenticated, service_role;
SQL
$PSQL -f supabase/migrations/20270102120000_creator_ledger.sql
$PSQL -f supabase/migrations/20270102120000_creator_ledger.sql   # running it twice must be harmless
$PSQL -f tests/creator_ledger.sql 2>&1 | tee /tmp/creator_sql.log
grep -q "ALL CREATOR SQL CHECKS PASSED" /tmp/creator_sql.log
