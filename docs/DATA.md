# Data

## Saved settings (localStorage)

All app state is in `localStorage` under keys starting `ot_`. Read/write through `store.get(key, default)` / `store.set(key, value)` (JSON). When signed in, every `ot_` key except `ot_sess` is synced to Supabase `progress.data` (`syncPush`/`syncPull`; `wipeLocal` clears them on account switch; `ot_owner` remembers which account the local data belongs to).

Changing the shape of any of these needs a migration so existing users keep their progress (see the `ot_lvmap` and `ot_mins` migrations for examples).

| Key | What it holds |
|---|---|
| `ot_setup` | onboarding choices: piece style, level, sound, theme |
| `ot_pro`, `ot_sub` | Pro flag and subscription info (plan, trial, server copy). Overwritten from Supabase `profiles` on sign-in by `proPull`. |
| `ot_code` | creator code entered (e.g. `CHESS10`) |
| `ot_trialseen`, `ot_paidat` | trial intro shown; time of last return from Stripe checkout (grace period before `proPull` can revoke Pro) |
| `ot_sess`, `ot_synced`, `ot_owner` | Supabase session, last sync, account that owns local data |
| `ot_accts`, `ot_ratings` | linked Lichess/Chess.com usernames; imported ratings |
| `ot_elo`, `ot_hr`, `ot_rhist` | current rating, home rating, rating history (one point per day, last 400) |
| `ot_goal`, `ot_goalpick` | rating goal; what the player wants (win more, etc.) |
| `ot_mins`, `ot_daily`, `ot_streak` | minutes per day; Today's 10 state `{last, streak}`; daily puzzle streak |
| `ot_plan` | weekly plan check-offs by day |
| `ot_basics` | finished Learn lessons `{lessonId: 1}` |
| `ot_stars` | Learn stars per lesson `{lessonId: 1–3}` |
| `ot_lv` | current Learn level (1–20) |
| `ot_gstats` | Prompt 17 game summaries `{gameKey: {d,s,c,r,tc,base,inc,eco,op,myElo,oppElo,acc:{o,m,e},n,tt,ta30,at,sk:{skill:[found,missed]},rv?}}`, newest 100 by date; `sk` feeds the live skill shape |
| `ot_endg` | Endgame practice bests `{posId: {best:"win"|"hold"|"loss", moves:n}}` (Prompt 16; positions in `GAMES.endg`) |
| `ot_camp` | passed camp checks `{tierIndex: 1}` |
| `ot_lvpass` | old 5-level checks (kept for migration) |
| `ot_lvmap` | 1 = old 5 levels already migrated to the 20 new ones (old 1→1, 2→7, 3→11, 4→14, 5→18) |
| `ot_mtopen` | which tiers are expanded on the Learn map |
| `ot_rl` | spaced review of lessons (intervals 1/3/7/21/60 days) |
| `ot_seen` | puzzle ids already shown |
| `ot_placed` | skills check done |
| `ot_diag` | skills test history `{hist:[...]}` |
| `ot_prate`, `ot_pn`, `ot_pg`, `ot_phist` | puzzle rating, puzzles played, Glicko state, puzzle rating history |
| `ot_pthm` | puzzle results by theme (finds weak themes) |
| `ot_pchunk` | position within each rated-puzzle shard per band |
| `ot_puz` | daily/famous puzzle results |
| `ot_prog`, `ot_course` | opening lines learned; course progress |
| `ot_conv` | "convert it" list (won positions you let slip, replayed vs full strength) |
| `ot_habits`, `ot_blunders`, `ot_bres` | mistake habits per game; blunder training cards; blunder results log (last 300) |
| `ot_retry` | stats for "retry the key moment" in review |
| `ot_plstr` | Play from here engine strength |
| `ot_pb`, `ot_last` | personal-best times (splits); last result per area |
| `ot_visited` | `"1"` once this device has logged a visit (makes `is_new` false in the visit log). Device-only: in `NOSYNC`, never synced. |

Session-only (`sessionStorage`, cleared when the tab closes): `ot_visit` (this session's landing link tags, JSON; also the "already logged" flag), `ot_visit_trial_start` (trial start already logged this session).

## Data files inlined by the build (`src/`)

| File | Contents |
|---|---|
| `openings.js` | `OPENINGS`: courses (Italian, London, Sicilian…) with lines, move notes and tips |
| `samples.js` | sample games for demo/review |
| `explain.final.js` | "why was that wrong" explanation templates |
| `puzzles.js` | daily famous-game puzzles |
| `basics.js` | `BASICS`: original Level 1 lessons (pieces, check, mate…) |
| `basics_sets.json` → `basics_sets.js` | `BASICS_SETS`: star boards and task positions for basics lessons (the build writes the .js) |
| `learn.js` | `LEARN`: original levels 2–5 (tactics themes) |
| `curriculum.js` | `TIERS`, `LEVELS2`, `GAMES`: the 20-level Learn mountain (see LEARN.md) |
| `vendor/chess.js` | chess.js |

## Files fetched at runtime (repo root)

| Path | Contents |
|---|---|
| `puzzles/<lessonId>.json` | Learn lesson puzzle sets (60 each). Entry = `[fen, "uci moves", rating, id]`; the first move is the opponent's, then the player's solution alternates. `x_*.json` are top-ups for lessons that needed more items. |
| `puzzles/index.json` | themes list and band info for the rated bank |
| `puzzles/r2/<band>_<chunk>.json` | the rated puzzle bank (~2.7M Lichess puzzles, ~277 MB total), sharded by rating band; loaded a chunk at a time (`r2Load`) |
| `puzzles/r2/missed-by-band.json` | most-missed themes per rating band (also inlined) |
| `puzzles/diag.json` | skills test items by area |
| `puzzles/typical-shape.json` | typical skill shape per 100-point band, built from Lichess game data (used by the skills radar) |
| `openings-db.json` | opening explorer tree |
| `engine/` | Stockfish (GPLv3) |
| `fonts/` | Rubik |
| `brand/` | Split Pawn logo files |

Puzzle and game data come from the Lichess open database (CC0). Generators are in `src/tools/` but need the raw Lichess files, which are not in the repo.
