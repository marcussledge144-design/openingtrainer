# Getting ChessSplits onto the App Store

Written Dec 18, 2026. App Store rules on payments are changing because of court cases, so check the "Payments" section against Apple's current guidelines before you submit.

## Re-checked Dec 23, 2026 (before building the iPhone app)

### Payments: where things stand
- **US link-outs to Stripe are still 0% Apple fee today**, because no court has set a replacement fee yet. But Apple has asked the district court for a link-out fee (it proposed 5% for small developers, 15% for others), and the Supreme Court hears Apple's appeal of the contempt finding on Jan 11, 2027, with a decision expected in 2027. A US link-out could get a fee, or new rules on how the link may look, with little warning.
- **Recommendation: launch the iPhone app with Apple In-App Purchase only** ($4/month, $35/year, 7-day free trial), through RevenueCat, which writes `profiles.pro` in Supabase the same way Stripe does. That is the path Apple's reviewers never push back on. The web keeps Stripe. A member who already pays on the web just signs in on the iPhone and is Pro there too (Apple allows this "account already paid elsewhere" case as long as the app doesn't tell iPhone users to go pay on the web).
- Add a US "pay on the web" link later, once the fee is settled, if the numbers are worth it.
- At 15% (Small Business Program) Apple keeps $0.60 of each $4 month and $5.25 of each $35 year.
- **Creator codes on iPhone:** Stripe promo codes don't work inside IAP. Apple "offer codes" can give the 14-day trial and 20% off the first payment; one custom code per creator. Payouts then also need Apple's sales report each month. Until that is set up, creators' viewers can sign up on the web with the code and then use the iPhone app.

Sources: [appcoding.com on the link-out fee](https://appcoding.com/apples-us-link-out-fee-is-zero-until-a-judge-sets-it-and-apple-is-asking-for-up-to-15/), [Fenwick on the Ninth Circuit ruling](https://www.fenwick.com/insights/publications/ninth-circuit-largely-upholds-ruling-in-epic-v-apple), [Supreme Court brief coverage](https://claypier.com/en/apple-epic-supreme-court-reply-27-percent-commission/). Secondary sources: re-check the court docket the week you submit.

### Chess engine licence (Stockfish, GPLv3)
- The worry: the GPL says anyone who gets the app may copy and share it, while Apple's App Store terms limit copying. In 2011 a VLC developer had VLC pulled over this. The objection has to come from a copyright holder of the GPL code (here, the Stockfish authors).
- What others do: **the official Lichess app is GPLv3, bundles Stockfish, and is on the App Store** ([Lichess announcement](https://lichess.org/@/Lichess/blog/mobile-app-official-release/wiwu6goO), [App Store page](https://apps.apple.com/app/id1662361230)). Other Stockfish-based apps have been listed for years. No public takedown of a Stockfish app is known.
- What we already do right: the repo is public, the engine files ship with `engine/STOCKFISH-LICENSE.txt`, and we don't change the engine.
- **Recommendation:** keep Stockfish in the iPhone app, and make the licence easy to find: an "Open-source licences" line in the app's About section linking to the engine's licence and source, and the GPL notice in the App Store description's last line. If you want certainty, a short paid opinion from a lawyer who knows open-source licences is the next step. The fallback, if a takedown ever came, is to ship the iPhone app without the engine (Learn, puzzles and openings don't need it; play-vs-engine, review and endgames do).

### What goes inside the app download
- Bundled (works offline): the app page, fonts, the engine, all lesson and theme puzzle sets, the curated rated puzzles (`puzzles/rated`, 3.6 MB), openings. About 12 MB.
- Fetched from chesssplits.com when needed: the big rated-puzzle archive `puzzles/r2` (269 MB, too big to ship). `_headers` lets the app's origin read it (CORS).

## Short version

The web app itself is close. The blockers are about **how it gets paid** and **how it gets built**, not about features. In order:

1. Finish Prompt 14 Phases 1–3: code cleanup, security fixes, and Stripe live mode.
2. Decide how the iPhone app takes payment (see "Payments"). This is the biggest decision.
3. Add Sign in with Apple.
4. Wrap the app as a native iOS app (Capacitor) and give it enough native features to pass Apple's "more than a website" rule.
5. Build it on a cloud Mac (no Mac needed), test it on your iPhone with TestFlight.
6. Fill in the App Store Connect listing, then submit.

## Checklist

### A. Before anything iOS (do these first, they matter on the web too)
- [ ] Prompt 14 Phase 2–3: cleanup and security pass; fix every Critical and High finding.
- [ ] Stripe live mode: you make live Payment Links and a live webhook in the Stripe dashboard; Claude swaps the URLs into `STRIPE`.
- [ ] Creator codes moved out of the page source (they're visible to anyone now).
- [ ] A site email address (support contact; Apple requires a support URL and contact).
- [ ] GitHub Action that runs the tests on every push (Prompt 14 Phase 5).

### B. Payments: the big decision
Apple rule 3.1.1: digital subscriptions sold inside an iOS app must be offered through Apple's In-App Purchase (IAP). Apple takes 15% (Small Business Program, under $1M a year) or 30%.
Since the April 2025 Epic v. Apple ruling, US apps may also show a link out to pay on the web, and Apple currently can't take a cut of those link-out sales. Apple asked a court in Aug 2026 to allow a fee on them (proposed 5% for small businesses). No fee is set yet, so this could change.

Options:
- **IAP only on iPhone, Stripe on the web (safest for review).** Add Apple subscriptions ($4/mo, $35/yr, 7-day free trial) via a plugin such as RevenueCat. The webhook pattern stays the same: Apple/RevenueCat tells Supabase, Supabase sets `profiles.pro`. At 15% you keep about $3.40 of each $4.
- **IAP plus a US-only "pay on the web" link.** Same as above, plus a button to the Stripe checkout for US users. More money per sale, more rules to follow, fee may change.
- **No payment in the app at all ("reader" style).** Not allowed for this kind of app; Apple's reader exception covers magazines, music and video, not training tools. Don't plan on this.

Other payment items:
- [ ] A "Restore purchases" button (required with IAP).
- [ ] The paywall must show the real price, length and renewal terms, plus links to Terms of Use and the privacy page (Apple checks this closely; it matches your "show the real charge big" rule).
- [ ] Creator codes: Stripe promo codes don't work in IAP. Apple has its own "offer codes" (up to 1M/quarter) — one per creator could replace them on iPhone. Creator payouts would then need Apple's sales reports too.

### C. Accounts and privacy
- [ ] **Sign in with Apple.** Apple requires it (or an equally private login) when an app offers Google sign-in. Needs your Apple developer account to create a Service ID and key — you type the key into Supabase yourself.
- [ ] Delete account inside the app — already done (`delete-account` function). Apple requires it.
- [ ] Privacy policy URL — `privacy.html` exists; update it for Apple sign-in and IAP.
- [ ] App Privacy "nutrition label" in App Store Connect: email, user id, purchase history, game usernames you import. No tracking.
- [ ] Terms of Use (EULA) link — Apple's standard EULA is fine if you don't write your own.

### D. Turning the website into an iPhone app
- [ ] **Capacitor** (free, from Ionic): wraps the existing `index.html` in a native iOS shell. All the app code stays the same.
- [ ] **Pass rule 4.2 "Minimum functionality."** Apple rejects apps that feel like a website in a frame. Ship the app's files inside the build (not loading the live site), and add real native features, for example: daily-training push notifications (Today's 10 reminder), haptics on moves, offline puzzles, Apple sign-in, IAP. Those together are a fair argument for "more than a website."
- [ ] **Stockfish license (GPLv3).** The engine's license and Apple's terms are known to clash (this has caused takedowns of other GPL apps). Options: keep the engine but publish the app's engine source and get a lawyer's view; or swap in a permissively licensed engine for the iOS build. Decide before submitting.
- [ ] Storage: iOS can clear a web view's `localStorage`. Accounts and sync already back up progress; make sure sync runs often in the iOS build, or move storage to Capacitor Preferences.
- [ ] Outside links (Lichess/Chess.com "play a game") should open in Safari, not inside the app.
- [ ] Dark mode, safe areas (notch, home bar), and the iPhone keyboard all checked at 390px.

### E. Building without a Mac
- [ ] Pick a cloud Mac build: **GitHub Actions macOS runners** (free minutes on public repos, paid on private), **Codemagic** (free tier for small apps) or **Ionic Appflow** (paid). Codemagic is the easiest to start with.
- [ ] Signing: an iOS Distribution certificate and provisioning profile from your Apple developer account. Codemagic can create them automatically from an App Store Connect API key (you make the key and paste it into Codemagic yourself).
- [ ] TestFlight: install builds on your own iPhone and test before submitting.

### F. App Store Connect listing
- [ ] App name (ChessSplits), subtitle, keywords, description (Prompt 14 Phase 6 drafts these with the `aso` skill).
- [ ] App icon 1024×1024 (Split Pawn; no transparency).
- [ ] Screenshots: 6.9" iPhone (1320×2868) is required; iPad too if you ship for iPad.
- [ ] Age rating questionnaire (should come out 4+).
- [ ] Support URL, marketing URL, privacy URL.
- [ ] Export compliance: the app only uses standard HTTPS, which counts as exempt.
- [ ] **A demo account for Apple's reviewer**, with Pro already on. The app is a hard paywall, so without one the reviewer can't see anything and will reject it.
- [ ] Review notes explaining the trial, where to find Restore Purchases, and how to delete an account.

## What it will cost
- Apple Developer Program: $99/year (you have it).
- Apple's cut: 15% of iPhone subscriptions while under $1M/year (join the Small Business Program — it's free, but you must apply).
- Cloud build: $0 to start on Codemagic's free tier or GitHub's free minutes.
- RevenueCat (if used): free until $2,500/month in revenue.

## Suggested order of work (as prompts)
1. Prompt 14 Phases 1–3 (now), then Stripe live mode.
2. Prompt 15: Capacitor wrapper, Sign in with Apple, IAP via RevenueCat with Supabase sync, Restore Purchases, push reminders, haptics, engine licence decision.
3. Prompt 16: Codemagic build, TestFlight, listing and screenshots, demo account, submit.
