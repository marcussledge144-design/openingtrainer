# Dashboard prompt (private Claude artifact)

Written 2026-12-18. Paste everything under "The prompt" into a Claude Code session in this repo. It builds Marcus's private ChessSplits dashboard as a Claude artifact, then explains how the Sunday report keeps it fresh.

---

## The prompt

Build my private ChessSplits command dashboard as a Claude artifact. Read `CLAUDE.md`, `docs/marketing/TEAM.md`, `docs/BACKEND.md` (the `visits` and `client_errors` tables) and `marketing/video/LOG.md` first.

### Rules
- The artifact stays **private to me** (owner only). Never share it, publish it to the web, or change who can see it.
- Read-only everywhere: Supabase `select` queries only, Stripe reads only, Google Sheets reads only. No writes, no migrations, no refunds, no emails.
- No personal data on the page: no customer names or emails, no creator emails, no IPs. Counts and totals only. Creators appear by name and status only.
- Never type or paste a secret. If a connector isn't connected, show that panel as "Not connected" and tell me which connector to add.
- Numbers must be real. Where there's no data yet (the visit log went live 2026-12-18 and no videos are posted), show a clear empty state ("No visits yet"), never sample or made-up numbers. Every number shows the date and time it was pulled.

### Skills to use, in this order
1. `brainstorming`: agree the panels with me in at most 3 short questions, then go.
2. `huashu-design`: make 3 quick directions for the look (below) as rough HTML, show me, I pick one.
3. `dataviz`: every chart, gauge and stat tile follows it (form, colors that pass contrast, labeled axes, no 3D, no pie charts for more than 3 parts).
4. `emil-design-eng`: motion. Boot-up sequence and panel transitions that feel precise and quick (under 600 ms each), and everything still when `prefers-reduced-motion` is on.
5. `impeccable`: final audit (layout, contrast, spacing, states, accessibility). Fix what it finds.
6. `humanizer`: all labels and notes.
Before the first publish, call the artifacts `guide` tool with intent "other", read its `pages` and `design` topics, and call `describe_capabilities` if the page itself will call connectors.

### The look: a holographic heads-up display
A sci-fi assistant HUD, the kind seen in superhero films: an original design in that genre, with no film names, logos, characters or quotes on the page.
- Near-black blue background (around `#05080d`) with a faint grid and very soft vignette. No busy textures.
- Main accent: cold cyan-blue glow (around `#4fd8ff`), thin 1 px lines, corner brackets on panels, small tick marks. Warm amber (around `#ffb347`) only for alerts and the one number that needs attention. Keep the ChessSplits green `#6ee7a8` for "goal reached" moments only.
- A central circular "reactor" gauge: paying members against the 2,500 goal, with concentric rings for monthly vs yearly members and trials in progress.
- Type: a clean geometric sans for numbers (tabular figures) and a small uppercase monospace for labels. Big numbers stay readable: contrast at least 4.5:1 for text.
- Motion: a short boot-up (rings draw in, panels slide in, numbers count up once), a slow idle sweep on the central gauge. Nothing that loops fast or flashes.
- Desktop first (1440 wide), but it must still work on my phone (390 wide): panels stack, the gauge stays on top.
- It's my private tool, so this styling is allowed here even though app and marketing copy stay plain. Never reuse this look in anything public.

### Panels (data source in brackets)
1. **Members** (Stripe): paying members, trials in progress, monthly vs yearly, revenue this month and last 30 days, cancellations in the last 30 days. Progress to 2,500 on the central gauge. Stripe is in test mode until live mode is switched on: label the panel "TEST MODE" in amber until then.
2. **Traffic** (Supabase `public.visits`, project `yjrdzbxigktpqspdiqzm`): visits and trial starts per day for the last 28 days, split by `utm_source`; visit-to-trial rate; top creator codes (`ref_code`) by trials; new vs returning (`is_new`).
3. **Creators** (Google Sheet "Creator Outreach Tracker", id `10UfgjJ-ZMQ7L_KJFKk7DPB6-gJrOtITKhi_g5fRwVgI`, tabs Creators and Email log): how many in each Status, emails sent this week, follow-ups due (contacted 5 to 7 days ago with no reply), creators with a live code.
4. **Videos** (`marketing/video/LOG.md`, and Buffer once connected): posts this week by format, the current posting stage from `docs/prompts/DAILY-SHORTS.md`, and per-format medians when the Sunday numbers exist.
5. **App health** (Supabase `public.client_errors`): error reports in the last 7 days, top 3 messages by count.
6. **Next actions**: up to 5 plain lines worked out from the panels above, such as "3 follow-ups due", "No posts for 2 days", "Business mailing address still missing". Amber only if something is overdue.

### How the data gets in
Start with a snapshot page: I (Claude) pull the numbers with the connectors, write them into the page as data, and publish. No live calls from the page in version 1. Show "Last updated <date, time>" at the top. If a live version is wanted later, check `describe_capabilities` first and keep every call read-only.

### When it's built
- Show me the link. Keep it owner-only.
- Add a step to the Sunday routine in `docs/marketing/TEAM.md`: "Refresh the dashboard artifact with this week's numbers (read-only pulls), then send the report." Change the Dashboard row in its Tools table to "Private Claude artifact, refreshed every Sunday".
- Add the artifact link to `docs/marketing/TEAM.md`. It's private, so the link alone gives nobody else access.
- Commit the doc changes only after I say so.
