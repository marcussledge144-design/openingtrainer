# Testing

Needs Python 3 with Playwright (`pip install playwright && playwright install chromium`).

```
python3 src/build.py          # index.html
python3 tests/mktest2.py      # test.html = index.html + test hooks (git-ignored)
python3 -m http.server 8765   # from the repo root, leave running
python3 tests/smoke.py        # or --quick, --only=phone-light, --flows=<name>
python3 tests/p13u.py         # Learn mini-games, camp check, badge
python3 tests/p13t.py         # 20 levels, 6+ lessons each, every pool >= need, migration
```
`tests/with_server.py` starts and stops the server for you:
`python3 tests/with_server.py --server "python3 -m http.server 8765" --port 8765 -- python3 tests/smoke.py`

## Test hooks
`tests/mktest2.py` injects `window.__t` and `window.__p` before the main script closes, exposing internals: `showTab, openTrialIntro, openOnboard, unlockApp, levels, bProg, openDaily, BZ() (current lesson state), got, grParse, GR, ogr, openDiag, diagResult, openSkills, openThemed, openArea, planMix, planToday, diagNext, homeRender, openBlunders, obSteps, onbAfter (finish onboarding + set Pro + unlock), poolFor, openNode, openCamp, campAll, starsAll, curLv, getJSON, lessonPath`. If you add a feature that tests need to reach, add it to the hook string there.

## Smoke suite
Runs every main flow at 390px and 1280px, light and dark. It flags console errors, page errors, overflow, tiny tap targets, clipped text, overlapping elements and broken buttons, and writes `tests/out/report.json` plus screenshots. **Deploy only at 0 blockers / 0 majors / 0 minors.**

Things the suite already works around (don't "fix" them back):
- The trial intro is a hard paywall, so tests call `__p.onbAfter()`.
- Lesson intros: click `#lintro [data-li=go]`.
- Buttons under the paywall overlay, inside closed `<details>`, sticky headers, screen-reader-only text and icon buttons are excluded from the checks.

## Seeding a fresh state in a test
```js
localStorage.setItem('ot_setup', JSON.stringify({style:'classic',level:'beginner',sound:false,theme:'light'}));
localStorage.setItem('ot_pro','true'); localStorage.setItem('ot_mins','15'); localStorage.setItem('ot_trialseen','1');
```

## Live site
Can't be checked from a cloud sandbox (github.io is often blocked). After pushing, open `https://marcussledge144-design.github.io/openingtrainer/?v=<N+1>`.
