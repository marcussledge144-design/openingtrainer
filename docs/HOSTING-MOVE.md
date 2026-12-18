# Moving ChessSplits from GitHub Pages to Cloudflare Pages

> **DONE Dec 18, 2026.** What actually happened (differs from the plan below in places):
> - Cloudflare made it a **Worker with static assets** named `chesssplits` (not a Pages project). Test address: `chesssplits.marcussledge144.workers.dev`. It deploys from `main` on every push. `_headers` works there (checked).
> - The domain was already on Cloudflare (DNS + Email Routing for marcus@chesssplits.com; MX/SPF untouched). Custom domains `chesssplits.com` and `www.chesssplits.com` are attached to the Worker (Worker > Domains). There is no www-to-root redirect; both serve the site.
> - Supabase Auth: Site URL `https://chesssplits.com/`; redirect allow-list has `https://chesssplits.com/**`, `https://www.chesssplits.com/**` and the old github.io address (remove that one in a few weeks).
> - Google (EasyChess Cloud project, client "ChessSplits web"): JS origins now include chesssplits.com and www; redirect URI is the Supabase callback (unchanged). Branding home page and privacy links point at chesssplits.com. The app has no "Sign in with Google" button yet. Google warns the client has two secrets; Marcus to delete the old one.
> - Stripe test Payment Links (4): after-payment redirect is now `https://chesssplits.com/?paid=1&plan=...&session={CHECKOUT_SESSION_ID}`.
> - `chesscom` edge function redeployed (v4) with the new User-Agent.
> - GitHub Pages now serves the `gh-pages-redirect` branch (index.html + 404.html that forward path, query and hash to chesssplits.com). Checked live.
> - Not done: "sign in before we move" notice (skipped; few members), TikTok bio / Search Console (Marcus).

Why: GitHub's terms say Pages isn't for paid apps. Pages also has a 100 GB a month soft limit and a fixed 10-minute cache. Cloudflare Pages is free, has no bandwidth limit, and reads our `_headers` file for proper caching.

Your domain is written as **YOURDOMAIN** below (for example `chesssplits.com`). Swap in the real name.

Who does what:
- **[Marcus]** = only you can do it (logins, dashboards, secrets, payment settings).
- **[Claude]** = Claude can do it (code and doc edits), then you approve the deploy.

Do the steps in order. Nothing changes for members until step 5.

---

## Step 1. Get ready (a few days before)

1. **[Claude]** Add a small notice inside the app on the old address: "ChessSplits is moving to YOURDOMAIN. Sign in now so your progress comes with you." Show it only to people who are not signed in. (Why: see "About saved progress" at the bottom.)
2. **[Claude]** Edit the hard-coded old address in the code (the list in step 4). Keep it on a branch until step 5.

## Step 2. Create the Cloudflare Pages site

1. **[Marcus]** Make a free account at cloudflare.com.
2. **[Marcus]** Go to **Workers & Pages**, then **Create**, then the **Pages** tab, then **Connect to Git**.
3. **[Marcus]** Allow Cloudflare to see your GitHub account. Pick the `openingtrainer` repo. (This is a permission grant, so it's yours to click.)
4. **[Marcus]** Settings for the build:
   - Production branch: `main`
   - Framework preset: **None**
   - Build command: **leave empty**. `index.html` is already built and committed.
   - Build output directory: `/` (the repo root)
5. **[Marcus]** Click **Save and Deploy**. You get a test address like `openingtrainer.pages.dev`.
6. **[Marcus + Claude]** Open that address and run the test list at the bottom. Claude can check the headers for you.

Good to know: every push to `main` now deploys to both GitHub Pages and Cloudflare. That's fine until the switch.

## Step 3. Point your domain at it

1. **[Marcus]** In the Pages project, open **Custom domains**, then **Set up a custom domain**. Type `YOURDOMAIN`. Do it again for `www.YOURDOMAIN`.
2. **[Marcus]** DNS, the easy way: move the domain's DNS to Cloudflare. **Add a domain** in Cloudflare, then change the two "nameservers" at the shop you bought the domain from to the two Cloudflare shows you. Cloudflare then makes the records itself.
3. **[Marcus]** DNS, the other way (keep DNS where it is): at your domain shop add a CNAME record from `www` to `openingtrainer.pages.dev`. Bare domains often can't use CNAME, which is why moving DNS to Cloudflare is easier.
4. **[Marcus]** If the domain already has email records (MX, TXT), make sure Cloudflare copied them. Don't delete them.
5. Wait until Cloudflare says **Active** and the padlock works (minutes to a few hours).
6. **[Marcus]** Pick one main address (we suggest `YOURDOMAIN` without www). Add a redirect from `www` to it in Cloudflare (**Rules**, then **Redirect Rules**).

## Step 4. Update every place that has the old address

Old address: `https://marcussledge144-design.github.io/openingtrainer/`
New address: `https://YOURDOMAIN/`

### In the code [Claude]

| File and line | What it is | Change |
|---|---|---|
| `src/template.html:19` | `og:image` (link preview picture) | `https://YOURDOMAIN/og-image.png` |
| `src/template.html:20` | `og:url` | `https://YOURDOMAIN/` |
| `src/template.html:22` | `twitter:image` | `https://YOURDOMAIN/og-image.png` |
| `src/template.html:3258` | Privacy policy link in the sign-in box | `https://YOURDOMAIN/privacy.html` (or just `privacy.html`) |
| `supabase/functions/chesscom/index.ts:10` | Contact address sent to Chess.com | new address, then redeploy the function (needs your OK) |
| `CLAUDE.md:4` | "Live site" | new address, new cache-buster note |
| `PRODUCT.md:11` | "Hosted free on GitHub Pages" | "Cloudflare Pages at YOURDOMAIN" |
| `docs/TESTING.md:34` | Where to check after a push | new address |
| `docs/COSTS.md:40-52` | Hosting problem write-up | mark as done |

Then rebuild (`python3 src/build.py`) and run the tests. `index.html` changes with it.

Already fine, no change needed:
- Sign-in and Google sign-in send people back to "wherever the page is" (`location.origin`, `src/template.html:3225` and `:3270`). They adapt by themselves.
- Error reports only count errors from the page's own address (`src/template.html:1059`). Adapts by itself.
- Fonts, engine, puzzles, icons and the app manifest all use short relative paths. They work on any address.
- Edge functions `chesscom` and `delete-account` allow any website (`Access-Control-Allow-Origin: *`, line 5 and line 7). They keep working. Later, Claude can narrow `delete-account` to only YOURDOMAIN (it still checks the user's own login either way).
- `stripe-webhook` is called by Stripe, not by the page. Its address is on Supabase and doesn't change.
- The tests run on `localhost:8765`. No change.

### In dashboards [Marcus]

1. **Supabase**, Authentication, URL Configuration:
   - **Site URL**: change to `https://YOURDOMAIN/`.
   - **Redirect URLs**: add `https://YOURDOMAIN/` and `https://YOURDOMAIN/**`. Keep the old github.io one for a month, then remove it.
   - If a redirect URL is missing, Supabase sends people to the Site URL instead, which would be the old site. That's why both matter.
   - Authentication, Emails: if any email template has the old address typed in, change it. Templates that use `{{ .SiteURL }}` update by themselves.
2. **Google Cloud Console** (the Google sign-in app):
   - Credentials, your OAuth client, **Authorized JavaScript origins**: add `https://YOURDOMAIN`.
   - **Authorized redirect URIs**: leave alone. It points at Supabase (`https://yjrdzbxigktpqspdiqzm.supabase.co/auth/v1/callback`), which doesn't change.
   - OAuth consent screen (Branding): update **App home page**, **Privacy policy link** and **Authorized domains** to YOURDOMAIN. Google may ask you to prove you own the domain (Search Console). Do this before you ask Google to verify the app.
3. **Stripe** (do it in test mode now, and again when you make live links):
   - Each Payment Link (monthly, yearly, creator monthly, creator yearly): **After payment**, then "Don't show confirmation page", then the redirect address. Change `github.io/openingtrainer/?paid=1...` to `https://YOURDOMAIN/?paid=1...`. Keep the rest of the address (like `&plan=year`) exactly as it is.
   - Settings, **Customer portal**: change the default return link, if one is set.
   - Settings, **Business details**: change the website.
4. **Everywhere people find you**: TikTok bio link, any link-in-bio page, creator outreach templates, Google Search Console (add YOURDOMAIN as a new property).

## Step 5. The switch

1. **[Claude]** Merge the step 4 code edits. Run the tests. **[Marcus]** approves the push.
2. **[Marcus]** Turn the old address into a redirect (see the next section).
3. **[Marcus + Claude]** Run the test list below on `https://YOURDOMAIN/`.

## Keep the old address working (redirect)

TikTok videos and bookmarks will point at the old address for a long time. Keep it alive as a signpost.

The cleanest way:
1. **[Claude]** Make a separate branch called `gh-pages-redirect` with only two small files: `index.html` and `404.html`. Both send the visitor to the same page on YOURDOMAIN and keep everything after the address (`?paid=1`, `?code=...`, and the `#...` part Supabase uses for sign-in links). Uses a short script, with a plain "We've moved, tap here" link as a backup.
2. **[Marcus]** In GitHub, repo **Settings**, **Pages**, change the source branch from `main` to `gh-pages-redirect`.

Why a separate branch: GitHub Pages can't send real server redirects, and `main` must keep the real app for Cloudflare. The `404.html` copy catches old deep links like `/openingtrainer/privacy.html`.

Keep the redirect up for at least a year. It costs nothing.

## About saved progress (read this one)

Browsers keep saved data per website address. The new address starts with an empty box. That means:
- **Everyone will be signed out once.** Their login is saved per address too.
- **Signed-in members lose nothing.** Their progress is saved in Supabase. When they sign in on YOURDOMAIN, it comes back.
- **People who never signed in** (they started the intro but never made an account) would start over. Checkout needs an account, so every paying or trialing member has one. The risk is small, but not zero.

What we do about it:
1. The notice from step 1 asks signed-out people to sign in before the switch.
2. The redirect page says "Sign in with the same email and your progress comes back."
3. Optional, **[Claude]**: on the old address, the redirect page can offer a "Bring my progress" button for people with local progress. It packs their saved data into the part of the link after `#` (that part never goes to any server) and the new site unpacks it once. Only worth building if many signed-out users have real progress.

## Test list after the move

Do these on `https://YOURDOMAIN/` (and once on the `.pages.dev` address before the switch). Use a private window so nothing old is cached.

- [ ] Page loads. The padlock shows. No errors in the browser console.
- [ ] **[Marcus]** Sign in with an email code. The code arrives and works.
- [ ] **[Marcus]** Sign in with Google. You land back on YOURDOMAIN, not github.io.
- [ ] Progress comes back after signing in on the new address.
- [ ] **[Marcus]** Checkout with the Stripe test card (`4242 4242 4242 4242`, any future date, any CVC). You land on `YOURDOMAIN/?paid=1...`, and Pro switches on within about 30 seconds.
- [ ] Open `YOURDOMAIN/?paid=1` while signed out. It must ask you to sign in, not give Pro.
- [ ] Customer portal link opens and its "back" link returns to YOURDOMAIN.
- [ ] Rated puzzles load (that's the `puzzles/r2/...` files). A Learn lesson loads.
- [ ] Game review: the engine starts and shows an evaluation (Stockfish, `engine/` files).
- [ ] Import games by username: Lichess and Chess.com both work.
- [ ] Privacy policy link opens.
- [ ] **[Marcus]** Delete account (use a throwaway test account). It finishes and signs you out.
- [ ] **[Claude]** Check headers: the app page says `no-cache`; `fonts/` and `engine/` say `immutable`; `puzzles/` say `max-age=86400`.
- [ ] Old address `marcussledge144-design.github.io/openingtrainer/?paid=1&plan=year` lands on `YOURDOMAIN/?paid=1&plan=year`.
- [ ] Share the new link in a chat app. The preview picture shows.

## Notes on `_headers`

- Fonts and the engine are cached for a year. If one ever changes, it must get a new file name (and the code must point to it). Otherwise members keep the old one.
- Puzzles and opening data are cached for a day, then refreshed in the background. They have been rewritten in place before, so a year would be too long.
- The app page and privacy page are always re-checked, so a deploy reaches everyone on their next visit. The old `?v=N` trick is no longer needed.
- No Content-Security-Policy yet. It needs script hashes from the build. It's a later job.
- The whole repo root is published (as it is today on GitHub Pages). `docs/`, `src/` and `supabase/` hold no secrets, but they are public. If you'd rather not, Claude can add a build step that copies only the app files into a `dist/` folder. Then set the build output to `dist`.
