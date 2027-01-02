# Data

## Saved settings (localStorage)

All app state is in `localStorage` under keys starting `ot_`. Read/write through `store.get(key, default)` / `store.set(key, value)` (JSON). When signed in, every `ot_` key except `ot_sess` is synced to Supabase `progress.data` (`syncPush`/`syncPull`; `wipeLocal` clears them on account switch; `ot_owner` remembers which account the local data belongs to).

Changing the shape of any of these needs a migration so existing users keep their progress (see the `ot_lvmap` and `ot_mins` migrations for examples).

| Key | What it holds |
|---|---|
| `ot_setup` | onboarding choices: piece style, level, sound, theme |
| `ot_pro`, `ot_sub` | Pro flag and subscription info (plan, trial, server copy). Overwritten from Supabase `profiles` on sign-in by `proPull`. |
| `ot_iapdiag` | iPhone app only: the last free-week check it reported (so each result is sent to `client_errors` once per device). |
| `ot_code` | creator code entered; ignored unless it is in `CREATOR_CODES` |
| `ot_trialseen`, `ot_paidat` | trial intro shown; time of last return from Stripe checkout (grace period before `proPull` can revoke Pro) |
| `ot_sess`, `ot_synced`, `ot_owner` | Supabase session, last sync, account whose progress this device holds. `ot_owner` is set only once that account's saved progress has loaded; `syncPush` saves nothing until it matches the signed-in account and this visit has read the account's saved copy |
| `ot_rev` | the account copy this device last saw: `{u: account, at: that copy's own time stamp, h: {key: fingerprint}}`. Device-only (in `NOSYNC`). It lets a save tell "changed here" from "changed on the other device". Without it (older versions) the newer time stamp wins, once |
| `ot_accts`, `ot_ratings` | linked Lichess/Chess.com usernames; imported ratings `{site, u, at, r: {rapid: {r, n, prov, t}}}` (`t` = when the last game in that time control ended, Chess.com only; may be missing) |
| `ot_elo`, `ot_hr`, `ot_rhist` | current rating, home rating, rating history (one point per day, last 400) |
| `ot_goal`, `ot_goalpick` | rating goal; what the player wants (win more, etc.) |
| `ot_mins`, `ot_daily`, `ot_streak` | minutes per day; Today's 10 state `{last, streak}`; daily puzzle streak |
| `ot_day` | the daily plan (Jan 2027): `{d, at, st:"ok"\|"none"\|"err", from, n, w, l, dr, tot, ids, fin, adj, ft}`. `d` = the day it was made, `from` = the day the games are from, `n/w/l/dr` = games, won, lost, drawn, `ids` = the `ot_blunders` ids picked from them, `fin` 1 = check finished, `adj` = puzzle difficulty shift (-300 to 200), `ft` = `[right first try, total]` of the last set. `c` and `done` exist only while games are being checked. Missing = nothing checked yet |
| `ot_plan` | weekly plan check-offs by day |
| `ot_wk` | what was done each day, for the "Your week" card: `{dayNumber: {p:[solved, tried], l: lessons finished, t: Today's 10 finished, m: {theme: [missed, seen]}}}`, last 35 days, synced (the larger number wins when two devices differ) |
| `ot_wkseen` | the Monday (day number) whose recap card was closed |
| `ot_basics` | finished Learn lessons `{lessonId: 1}` |
| `ot_stars` | Learn stars per lesson `{lessonId: 1–3}` |
| `ot_lv` | current Learn level (1–20) |
| `ot_gstats` | Prompt 17 game summaries `{gameKey: {d,s,c,r,tc,base,inc,eco,op,myElo,oppElo,acc:{o,m,e},n,tt,ta30,at,sk:{skill:[found,missed]},rv?}}`, newest 100 by date; `sk` feeds the live skill shape |
| `ot_endg` | Endgame practice bests `{posId: {best:"win"|"hold"|"loss", moves:n}}` (Prompt 16; positions in `GAMES.endg`) |
| `ot_camp` | passed camp checks `{tierIndex: 1}` |
| `ot_lvpass` | old 5-level checks (kept for migration) |
| `ot_lvmap` | 1 = old 5 levels already migrated to the 20 new ones (old 1→1, 2→7, 3→11, 4→14, 5→18) |
| `ot_mtopen` | which tiers are expanded on the Learn map, `{tierIndex: true|false|"shut"}`. Your current tier is open unless you closed it (`"shut"`) |
| `ot_rl` | spaced review of lessons (intervals 1/3/7/21/60 days) |
| `ot_seen` | puzzle ids already shown |
| `ot_placed` | skills check done |
| `ot_diag` | skills test history `{hist:[...]}`; an entry has `low:1` when someone with no rating solved under a quarter (they start at level 1) |
| `ot_diagrun` | a skills test stopped partway `{t, base, open, est, areas, order, qn, used}`. This device only (in `NOSYNC`), kept 7 days, removed at the end |
| `ot_goalauto` | the suggested goal Home is showing, so it stays the same between visits until it is reached |
| `ot_prate`, `ot_pn`, `ot_pg`, `ot_phist` | puzzle rating, puzzles played, Glicko state, puzzle rating history |
| `ot_pthm` | puzzle results by theme (finds weak themes) |
| `ot_pchunk` | position within each rated-puzzle shard per band |
| `ot_puz` | daily/famous puzzle results |
| `ot_prog`, `ot_course` | opening lines learned, `{"italian:0":{best,b,d}}` (`best` = fewest mistakes; `b` = review box and `d` = day it's due, added Dec 2026, older entries have only `best`); lesson progress per opening, `{i,at,x}` (`i` = old step number, never lowered; `at` = when it was last used; `x` = finished traps, mistakes and plans) |
| `ot_dgave` | the day you looked at the daily puzzle's answer first, so it doesn't count for the streak |
| `ot_rep` | Prompt 18 repertoire `{w:{lines:[{id,n,m,src,at}]},b:{...}}`: id = stable 6-char id (never an index), n = name, m = SAN moves, src = user/course/explorer/game/pgn, at = day number added. Max 200 lines per color |
| `ot_repp` | repertoire progress `{lineId:{s,b,d,miss}}`: Leitner box b (0 new, 1 to 5), s = clean runs in a row while new (3 learns it), d = due day number, miss = total misses. Reviews after 1, 3, 7, 14, 30 days; a miss sends the line to box 1 |
| `ot_conv` | "convert it" list (won positions you let slip, replayed vs full strength) |
| `ot_habits`, `ot_blunders`, `ot_bres` | mistake habits per game (`dp:1` = noted by the daily plan, replaced by a full review of that game); blunder training cards; blunder results log (last 300) |
| `ot_board` | board controls: `{marks:true, premove:true, warn:true}` (Settings, "Board: arrows and marks", "Board: premoves", and "Warn me before I give away a piece" in games vs the engine). Missing = all on. |
| `ot_tour` | `1` once the first-time tour was finished or skipped (synced). Missing = show it on Home for a member who finished onboarding. Replay from More, Show me around. |
| `ot_vision` | Board vision bests: `{w, b, r, last:[{d, s, n}]}` (best squares in 30 s as White, Black, Both; last 20 runs). Missing = no runs yet. |
| `ot_sprint` | Puzzle sprint: `{best, top, last:[{d, n, top}]}` (most solved in one 3-minute run, hardest puzzle rating solved, last 20 runs). Unrated: never changes `ot_prate`. |
| `ot_intro` | Prompt 20E: list of intro tutorials already seen, e.g. `["fork"]`. Missing theme = show its tutorial over that theme's first lesson. |
| `ot_okn` | Overnight Dec 23 motion pass: how many success pulses this device has shown (plain localStorage, not synced). Under 30 = full pulse, under 150 = soft, then a calm glow. |
| `ot_ladder` | Checkmate ladder: `{r: rung 1-4, i: {rung: next index in the easiest-first list}, n: {rung: mates solved with no miss}, back: {rung: [puzzle ids to try again]}}`. Rung k+1 opens at n[k] >= 25. Synced. |
| `ot_models` | Guess the move: `{gameId: {best: most moves found, n: times played}}`. Synced. |
| `ot_spot` | Spot the idea: `{best: best round out of 20, fork|pin|skewer|disc|back|hang|trap: {r: named right, n: seen}}`. Synced. |
| `ot_safe` | Blunder check: `{best: best "Is my move safe?" round, tbest: best "What do they threaten?" round, n: rounds played}`. Synced. |
| `ot_justpaid` | sessionStorage only: set by the `?paid=1` return so the tour's first card is the thank-you with the first charge date; removed when read. |
| `ot_retry` | stats for "retry the key moment" in review |
| `ot_plstr` | Play from here engine strength |
| `ot_pb`, `ot_last` | personal-best times (splits); last result per area |
| `ot_visited` | `"1"` once this device has logged a visit (makes `is_new` false in the visit log). Device-only: in `NOSYNC`, never synced. |

Session-only (`sessionStorage`, cleared when the tab closes): `ot_visit` (this session's landing link tags, JSON; also the "already logged" flag), `ot_visit_trial_start` (trial start already logged this session).

## Data files inlined by the build (`src/`)

| File | Contents |
|---|---|
| `openings.js` | `OPENINGS`: the 37 original courses (inline so Home and the list work at once). Prompt 19 extends them from `openings/catalog.json` |
| `samples.js` | sample games for demo/review |
| `explain.final.js` | `WHY`: the old per-line move notes for the 37 original courses (fallback when `openings/<id>.json` can't load) |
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
| `openings-db.json` | 3,865 named openings from the Lichess chess-openings list (CC0): `[ECO, name, SAN, score]`. Feeds the Explorer, `BOOK` and the course aliases |
| `openings/catalog.json` | Prompt 19: every opening course's lines. `{v, courses:[{id,name,side,level,style,idea,family,eco,lichess,pop,lines:[{id,n,m,gambit?}]}], ext:{<id of an original course>:{family,eco,lichess,pop,lines}}}`. Fetched once and merged into `OPENINGS`: original lines keep their index (progress is keyed by it) and may only grow at the end; new lines are appended. `pop` = percent of 600 to 2000 games that reach the opening. |
| `openings/<id>.json` | Prompt 19: one course's teaching content, fetched when the course opens: `{notes:{"<SAN moves so far>":"note"}, plans:{summary,bullets,structures:[{name,m,text}]}, traps:[{n,m,who:"you"|"them",lesson}], ends:{<lineId>:"plan from here"}, slips:[{m,x,p,n,who,a,b,l,e}]}`. `slips` = common mistakes: moves before it, the mistake, percent who play it, games counted, whose mistake, the engine's best line after it, the better move, cost and the result in centipawns. From `src/openings-slips.json`, made by `py src/tools/slips.py` |
| `engine/` | Stockfish (GPLv3) |
| `fonts/` | Rubik |
| `brand/` | Split Pawn logo files |

Puzzle and game data come from the Lichess open database (CC0). Generators are in `src/tools/` but need the raw Lichess files, which are not in the repo.

### Opening courses (Prompt 19)
- Source: `src/openings/<id>.json`, one per course (the 37 originals extended, 63 from Prompt 19, and the batches added since; see `docs/OPENINGS-LIST.md`). Format and quality bar: `docs/OPENINGS-AUTHORING.md`. The list and how it was picked: `docs/OPENINGS-LIST.md`.
- `py src/tools/optools.py check --all [--engine 16]` validates them (legal moves, a note on every move, Lichess names, engine soundness of the learner's moves). `py src/tools/optools.py build` writes `openings/catalog.json` and `openings/<id>.json`; `src/build.py` stamps a hash of them into the page (`OPV`) so browsers fetch new versions.
- Line ids (`<course>-<name>`) are permanent and lines are never reordered: learned lines are saved as `<course>:<line index>` in `ot_prog`, and the repertoire uses the ids. The shown name (`n`) can be corrected; for the original courses change it in `src/openings.js` too.
- `src/tools/optree_low.json` / `optree_high.json`: move counts from the first 645k games of the Lichess November 2026 database (600 to 2000 and 1800 to 2400, blitz and slower), and `opcounts.json`: opening-name counts. Used by the tools only, not by the app.
