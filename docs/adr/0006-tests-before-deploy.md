# 6. Smoke 0/0/0 before every deploy, checked by CI
Date: Dec 17, 2026; CI added Dec 20. Status: accepted.

**Decision.** `tests/smoke.py` drives the whole app on phone and desktop, light and dark, and must report 0 blockers, 0 majors and 0 minors before anything goes to `main`. Since Dec 20 GitHub Actions runs it (`--strict`), the old-saves test and the opening-catalog sample on every push.
**Why.** The app is one large file changed by many prompts; a full click-through is the only cheap way to catch a screen one change broke elsewhere.
**Rule.** Any change to the shape of an `ot_*` key keeps reading the old shape, and `tests/migrate.py` must still pass.
