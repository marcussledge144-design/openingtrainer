# 5. Host on Cloudflare at chesssplits.com
Date: Dec 18, 2026. Status: accepted.

**Context.** GitHub Pages' terms don't allow a commercial SaaS, and its bandwidth gets tight around 10k members.
**Decision.** A Cloudflare Worker with static assets serves the repo root from `main` at chesssplits.com; `_headers` sets security and cache headers. The old GitHub Pages address redirects.
**Consequence.** Every push to `main` is a deploy. CI (ADR 6) runs on every push but doesn't block deploys, so branches are checked before they are merged.
