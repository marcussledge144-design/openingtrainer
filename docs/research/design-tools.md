# Design tools to avoid the "AI slop" look (research, 2026-12-23)

Method: about 10 searches and fetches. Nothing installed or run. Star and install counts come from roundups and repo pages and conflict between sources, so treat them as rough. I did not find primary Reddit or HN threads, only blog, dev.to and LinkedIn write-ups of those discussions. Check anything before relying on it.

## Tools

**1. Anthropic frontend-design** (https://github.com/anthropics/skills/tree/main/skills/frontend-design)
- What: official skill. Plans colours, type and layout from the subject before coding, and tells the model to avoid generic AI aesthetics.
- Use: auto-loads on frontend tasks. The baseline almost every roundup starts from.
- Cost: Apache-2.0, free.
- Popularity: roundup (bitdoze, Nov 2026) lists 200k+ stars on the skills repo and over 1M installs.
- Verdict: probably already in play. Keep it as the base layer, but it alone still produces recognisable defaults.

**2. Impeccable** (https://github.com/pbakaus/impeccable) - installed
- What: 24 commands (critique, audit, polish, typeset, layout, animate, bolder, quieter and others) plus a deterministic detector with about 63 rules. Writes PRODUCT.md and DESIGN.md. Detects Inter everywhere, purple-blue gradients, nested cards, gray text on colour, icon tiles above headings.
- Use: `/impeccable init` once, then `/impeccable critique <target>`. `npx impeccable detect src/` runs without an LLM and works in CI.
- Cost: Apache-2.0, free.
- Popularity: repo page shows about 130k stars. Roundups call it best for automated QA.
- Verdict: best fit here. Run the detector on `src/template.html`, then `critique` on specific screens.

**3. Hallmark** (https://github.com/Nutlope/hallmark, from Together AI) - installed
- What: picks a whole-page structure, applies a rule set, runs a "slop test" before returning. Other modes audit, redesign while keeping content, and extract design DNA from a screenshot or URL.
- Cost: MIT, free. Forks with the same name exist, so check the source.
- Popularity: I found no reliable star count.
- Verdict: use audit mode on existing screens. Its page-structure picking is aimed at new pages, less at a trainer app.

**4. emil-design-eng** (https://github.com/emilkowalski/skills) - installed
- What: Emil Kowalski's motion and interaction rules: easing, duration tables, touch targets.
- Cost: MIT, free.
- Popularity: roundup lists about 61k stars and 490k installs. Called best for motion polish.
- Verdict: matches the owner's animation list (pulse, blur crossfade, rubber band, frequency of use). Use it for the micro-interaction pass.

**5. huashu-design** (https://github.com/alchaincyf/huashu-design) - installed
- What: Chinese-language skill for high-fidelity HTML prototypes, slides, animation and expert review. Always produces three directions first. Not meant for production web apps with backends.
- Cost: MIT, free.
- Popularity: about 28k stars (Star History, Nov 2026).
- Verdict: good for exploring three visual directions or social assets. Not for editing the live app.

**6. Dembrandt** (https://github.com/dembrandt/dembrandt) - installed
- What: Playwright CLI that extracts a live site's colours, type, borders and so on into design tokens (W3C DTCG output). A companion skills repo (dembrandt-skills) adds a Claude extract-design skill.
- Cost: MIT, free. Needs Node 18+. A Socket page flagged an Axios supply-chain note, so check the dependency tree before running it.
- Verdict: use it to pull tokens from sites we admire (for example Lichess or well-designed learning apps). Copy principles, not the look.

**7. Taste Skill** (https://github.com/Leonxlnx/taste-skill) - not installed
- What: `design-taste-frontend` reads the brief, then tunes variance, motion and density dials. Includes a copywriting skill and checks renders in headless Chrome at several widths.
- Cost: MIT, free. Needs Node 22+ and Chrome.
- Popularity: roundup claims about 120k stars and 840k installs, and calls it the most popular community option. The README shows no count.
- Verdict: worth a trial. The copywriting skill suits our "plain friendly coach" tone.

**8. ui-ux-pro-max** (https://github.com/nextLevelBuilder/ui-ux-pro-max-skill) - not installed
- What: big catalogue of styles, palettes, font pairings and UX rules. MIT with a paid premium tier. Roundup says it has a heavy context footprint.
- Verdict: skip. Large catalogues push toward trend styles, which is how slop spreads.

**9. better-* suite** (https://github.com/jakubkrehel/skills)
- What: 16 skills for reviewing, varying and improving an existing interface. MIT.
- Verdict: possible second opinion on existing screens. Lower priority than Impeccable.

**10. web-design-engineer** (https://github.com/ConardLi/garden-skills)
- What: five-dial design read and 25 style recipes that copy real products.
- Verdict: skip. We want our own identity, not a product clone.

**11. samber frontend-design-deslop** (https://www.skills.sh/samber/cc-skills/frontend-design-deslop)
- What: a skill that cleans up generic AI output after the fact. I did not read its content.
- Verdict: minor. Impeccable overlaps it.

**12. Vercel web-design-guidelines** (https://github.com/vercel-labs/agent-skills)
- What: reviews code against 100+ rules and reports file:line findings. Reviews only, does not design. No license is declared.
- Verdict: useful as an accessibility and polish checker. Check the license first.

**13. Figma MCP, shadcn MCP, Playwright MCP**
- Practitioners recommend these in blog posts. Figma MCP lets the agent read real components and variables, so it stops inventing tokens. Shadcn MCP queries the live component registry. Playwright MCP lets the agent screenshot its own output and compare.
- One practitioner advice: build the design system in Figma first. A half-finished system leaves the agent to invent the rest.
- Verdict: Figma MCP is not needed for a one-file app. Playwright screenshots fit our existing smoke tests and are the cheapest useful loop. Shadcn is React-oriented and does not fit our single HTML file.

**Setup advice that recurs:** one main design skill, one motion skill, one auditor, three at most (the roundup suggests frontend-design, emilkowalski/skills and Impeccable). We already have more than that installed. More skills means more context and more conflicting advice.

## Telltale signs of AI-made sites, and fixes

Sources: supercharge.design "60 signs", utsubo.com "12 signals", dev.to and uxdesign.cc posts, Impeccable's anti-pattern list. These are defaults, not proof. A human can do all of them.

| Tell | Fix |
|---|---|
| Blue-to-purple or indigo gradients (most-cited tell) | Use one real brand colour. Ours is green on light, which already avoids it. Use gradients rarely and with a reason. |
| Inter (or Instrument Sans) used for everything | Choose a deliberate pairing. Rubik is distinctive and rounded, but check headings, numerals and weights are chosen, not defaulted. |
| Centered hero: badge, headline, subtitle, two buttons | Build the first screen around the user's next action (resume the lesson). |
| Three identical feature cards, bento grids with thin content | Vary size by importance. Drop the grid where there is little content. |
| Everything in cards, cards inside cards, same radius and shadow | Group with spacing and type. Remove containers that do no work. |
| Thick coloured left border on a rounded card | Remove it. Use a different emphasis. |
| Rounded icon tile above every heading, sparkle icons, emoji as icons | Use one consistent custom icon set, or none. |
| Glassmorphism, glowing or gradient text, neon on dark | Keep surfaces flat and solid. Our light theme helps. |
| Eyebrow labels, pill badges, arrows on every button | Cut anything that carries no information. |
| Gray text on white or on colour, low contrast | Test contrast. Impeccable's detector flags it. |
| Scroll fade-ins on everything, bouncing buttons, cursor glows | Animate only for feedback or to direct attention. This matches the owner's "frequency of use" rule. |
| Stock or plastic AI imagery, floating shapes | Show real board positions and real product screens. |
| Generic copy ("Unlock your potential", "It's not X, it's Y", buzzwords) | Name the specific user and outcome in plain words. Cut em dashes. Keep our friendly-coach voice and concrete claims. |
| Fake testimonials and invented stats | Use only verifiable numbers. Leave proof out until it is real. |
| Boilerplate meta tags and alt text | Write unique ones and a custom share image. |

## Recommendation for the morning
1. Run `npx impeccable detect` on the built page and `critique` on the Today, Learn and paywall screens. This is the highest return for the least risk.
2. Use emil-design-eng for the animation list.
3. Trial Taste Skill's copywriting skill on copy. Skip catalogue-style skills.
4. Use Dembrandt and Hallmark's extract mode only to study reference sites.
5. Keep all changes inside the CLAUDE.md rules: friendly-coach tone, no gamer-neon, edit `src/template.html` only.
