# Deferred shortcuts (tech debt)

Things left as they are on purpose, with why and what it would take. Started in Prompt 14 Phase 2 (Dec 18, 2026).

## Wrappers that still cross nested blocks
These functions are still wrapped by code inside a nested `(function(){...})();` block that uses that block's private variables. Folding them into the original would mean moving those private variables out to the main script first. Safe to do, but it touches a lot of lines for little gain, so it waits until someone is working in that area anyway.

| Function | Wrapper(s) still in place | Nested block |
|---|---|---|
| `bGotOne` | `bGotOne0`, `bGotOne1` | Prompt 11 spaced-review block, "the idea" block |
| `homeRender` | `homeRender0` (nested), `homeRender11`, `homeRender13` | spaced-review block; `homeRender11` must stay before the load-time first paint ("no jump" fix) |
| `basicsList` | `basicsList0` (nested), `basicsList13` (main) | spaced-review block |
| `openDaily` | `openDaily0` | spaced-review block |
| `runStep` | `runStep0` | spaced-review block |
| `grSummary` | `grSummary0` (nested), `grSummary2` (main) | game-review block |
| `openGameReview` | `ogr0` (nested), `openGameReview2` (main) | game-review block |
| `bDraw` | `wrap(bDraw, …)` timing helper (nested), then `bDrawPrev` (main) | timing block |

Rule for new code until then: add behaviour the same way, and name the saved original `xxxPrev` or after the prompt (`xxx15`).

## Other shortcuts
- **Pro content is client-side.** Since Phase 3, Pro needs a signed-in device and is re-checked with the server, but someone editing the page's JavaScript can still unlock it locally. Closing that fully needs server-checked content.
- **Creator codes are in the page source** (`CREATOR_CODES`). Should move to a server check before creators go live.
- **Creator payouts are manual.**
- **`puzzles/r2/missed-by-band.json`** is no longer fetched (its data is inlined as `MB`). Left in place because the generator in `src/tools/` still writes it; remove both together if it stays unused.
- **CSS layers.** Styles are stacked in prompt-by-prompt blocks where the last match wins. A real cleanup would merge them per component; not attempted, because the smoke suite can't catch every visual change.
- **One 4,600-line file.** Fine for now; the build already concatenates data files, so splitting the script into modules later is possible without a framework.
