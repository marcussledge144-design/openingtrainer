# The iPhone app: how it's built and what Marcus sets up

The iPhone app is the same web app wrapped in **Capacitor 9** (a native shell around a web view). There's one code base:
`src/template.html` still holds everything, and the app-only parts switch on only inside the app
(`window.Capacitor.isNativePlatform()`), so the website doesn't change. Why it's built this way, and the
payment and engine-licence decisions, are in `docs/APP-STORE.md`.

## What's in the repo

| Path | What it is |
|---|---|
| `package.json`, `package-lock.json` | Capacitor and plugin versions, pinned exactly. Install with `npm ci --ignore-scripts`. |
| `capacitor.config.json` | App id `com.chesssplits.app`, name ChessSplits, web files from `www/`, launch screen colour. |
| `src/build_app.py` | Copies the built site into `www/` (16.8 MB). Leaves out `puzzles/r2` (269 MB); the app loads those from chesssplits.com. |
| `ios/` | The Xcode project (Swift Package Manager, no CocoaPods). Icon, launch screen, Info.plist, Sign in with Apple entitlement, privacy manifest (`PrivacyInfo.xcprivacy`, matches the App Privacy answers). |
| `codemagic.yaml` | Cloud build on Codemagic's Macs, uploads to TestFlight. Marcus doesn't need a Mac. |
| `supabase/functions/revenuecat-webhook/` | Turns `profiles.pro` on and off for App Store subscriptions (Stripe's webhook does it for the web). Deployed Dec 24, account moves added Dec 30 (version 5; verify_jwt off; it checks the `REVENUECAT_WEBHOOK_AUTH` header itself). |
| `tests/native.py` | Runs the app-only code in a normal browser with fake iPhone plugins. Runs in CI. |

## What the app does differently from the website

- **Payments.** Apple In-App Purchase through RevenueCat, not Stripe. The paywall shows the App Store price, Apple's renewal
  wording and **Restore purchases**, and hides the creator-code box (those are Stripe codes). "Manage plan" opens Apple's
  subscriptions page; anyone who subscribed on the web is told to manage it on the web. `planWhere()` decides which,
  for every Manage plan button, and the app never shows Stripe's page or name for an App Store plan.
  Before a purchase, `trialLine()` and `noTrial()` keep the welcome screen, the skills-test result and More on the App Store's own
  price, and promise a free week only to an Apple ID that can still have one.
  The free week is promised only when Apple will give it: the app asks RevenueCat whether the product has a free
  introductory offer and whether this Apple ID can still get it (`iapTrial`). If not (the Apple ID already had a trial, or no
  offer is set up), the paywall says "Subscribe for $35.00 a year" and "charged when you confirm" instead of a trial. For
  someone without Pro, anything short of "free week on both plans" is reported once per device to `client_errors` as
  `iap check: trial check: ...` (status 0 unknown, 1 already had a trial, 2 gets it, 3 no offer).
- **Sign-in.** Apple uses the native Apple sheet. Google opens in an in-app browser and comes back through `chesssplits://auth`.
  Email codes work the same as on the web.
- **Links.** Outside links and the legal pages open in an in-app browser.
- **On this iPhone** (in More): daily Today's 10 reminder at a chosen time (scheduled on the phone, no push server),
  vibration on/off, Restore purchases, Open-source licences.
- **Haptics** on moves, captures, right and wrong answers.
- **Progress backup.** All `ot_*` keys are copied to native storage. If iOS clears the web view's storage, they come back on
  the next launch. Signing in as someone else clears the copy too.
- **Account deletion** tells App Store subscribers that the subscription keeps running until they cancel it in Settings
  (App Store rule 5.1.1(v)).

## Build it yourself (any computer, for checking)

```
npm ci --ignore-scripts
npm run www          # python src/build.py && python src/build_app.py
npx cap sync ios     # copies www/ into ios/App/App/public
```
The Xcode build itself needs a Mac, which is what Codemagic is for.

## Marcus's setup, in order

None of these can be done for you: they need your Apple ID, your card or bank details, or they create accounts.

### 1. Apple Developer and App Store Connect
1. In App Store Connect, **Business**: accept the **Paid Apps** agreement and add your bank and tax details. Without it,
   subscriptions can't be sold or even tested in TestFlight.
2. Join the **App Store Small Business Program** (developer.apple.com/app-store/small-business-program). Apple's cut drops from 30% to 15%.
3. **Certificates, Identifiers & Profiles > Identifiers**: add the App ID `com.chesssplits.app` and tick **Sign in with Apple**.
   (Codemagic can create it too, but ticking Sign in with Apple is a manual step.)
4. **App Store Connect > Apps > +**: new iOS app named **ChessSplits**, bundle ID `com.chesssplits.app`, SKU `chesssplits-ios`.
   Write down the app's **Apple ID** (a number shown in App Information) and put it in `codemagic.yaml` as `APP_STORE_APPLE_ID`.
   Done Dec 23, 2026: the app record exists and its Apple ID is `6851418059` (store page once live: https://apps.apple.com/app/id6851418059).
5. **Subscriptions**: make a group called **ChessSplits Pro** with two auto-renewing subscriptions:
   - `chesssplits_month`: 1 month. `chesssplits_year`: 1 year.
   - Price: your call. The site charges $4 and $35. Check whether Apple's price list has $4.00 and $35.00; if not, pick the
     nearest. At $4 and $35, after Apple's 15% you get about $3.40 and $29.75.
   - **Introductory offer** on both: free, 1 week (matches the web's 7-day trial).
   - Add the review screenshot Apple asks for on each: `brand/appstore/review-paywall.png` (the app's paywall at $4.00 and $35.00;
     Claude can re-render it if you pick other prices).
6. **Users and Access > Integrations > App Store Connect API**: make a key with the **App Manager** role for Codemagic.
   Download the `.p8` once and keep it safe. Make a separate **In-App Purchase** key for RevenueCat.

### 2. RevenueCat (free until $2,500 a month in app revenue)
1. Make an account and a project called ChessSplits. Add an **App Store** app with bundle ID `com.chesssplits.app`.
2. Upload the In-App Purchase key from step 1.6 when it asks.
3. **Entitlements**: `chesssplits_pro` (RevenueCat made it; the app and the webhook use that name). **Products**: add `chesssplits_month` and `chesssplits_year` and attach both to `chesssplits_pro`.
4. **Offerings**: the `default` offering with a **Monthly** package (chesssplits_month) and an **Annual** package (chesssplits_year).
5. **API keys**: copy the **public Apple key** (starts `appl_`) and paste it into `RC_KEY` in `src/template.html`
   (search for `var RC_KEY`). It's public by design: it ships inside every app. Until it's filled in, the app says
   "Subscriptions aren't open in the app yet". Done Dec 24: the key is in `RC_KEY`.
6. **Integrations > Webhooks**: URL `https://yjrdzbxigktpqspdiqzm.supabase.co/functions/v1/revenuecat-webhook`.
   For the Authorization header, make up a long random value. Type the same value into Supabase as the secret
   `REVENUECAT_WEBHOOK_AUTH` (Edge Functions > Secrets). Then tell Claude, who'll deploy the function with JWT checks off
   (RevenueCat can't send a Supabase token) and send RevenueCat's test event.

### 3. Supabase sign-in settings
1. **Authentication > Sign In / Providers > Apple**: turn it on and add `com.chesssplits.app` to **Client IDs**. That's all the
   app's native Apple sign-in needs. The website keeps its Apple button hidden until `APPLE_WEB` in `src/template.html` is set
   to `true`; do that only after adding a Services ID and secret key from Apple to the same Supabase page (optional).
2. **Authentication > URL Configuration > Redirect URLs**: add `chesssplits://auth` (Google sign-in inside the app comes back there).

### 4. Codemagic (free plan: 250 Mac mini M2 build minutes a month, checked Dec 24, 2026; a build takes about 5)
1. Make an account with GitHub and add the `openingtrainer` repo.
2. **Teams > your account > Integrations > Developer Portal > Manage keys > Add key**: the App Manager API key from
   step 1.6 (its .p8 file, Key ID, Issuer ID), named exactly `ChessSplits ASC key` (the name `codemagic.yaml` uses).
3. **codemagic.yaml settings > Code signing identities > iOS certificates > Generate certificate**: Apple Distribution.
4. Apple's portal, **Profiles > +** (https://developer.apple.com/account/resources/profiles/add): Distribution >
   App Store Connect, App ID `com.chesssplits.app`, the certificate Codemagic just made. Codemagic can only fetch
   profiles that exist, it doesn't make them.
5. **Code signing identities > iOS provisioning profiles > Fetch profiles**: tick that profile, Download selected.
   The Certificate column should show a green tick.
6. First build: **Start new build**, branch `app-store` (until it is merged), workflow "iPhone app to TestFlight".
   Later builds: set `MARKETING_VERSION` in `ios/App/App.xcodeproj/project.pbxproj` (two places), push the commit and a tag
   (`git tag ios-v1.0.1 && git push origin ios-v1.0.1`), then **Start new build > Build tag** and pick the tag. Pushing the tag
   alone doesn't start anything (tried Dec 28, 2026). TestFlight shows the build about 20 minutes after it ends, once Apple
   has processed it. The build number goes up by itself.

**Version numbers.** Once Apple approves a version, it takes no more builds with that number, so every build after 1.0 gets a new one.

| Build | Version | Commit | What's in it |
|---|---|---|---|
| 4 | 1.0 | c1715be | Submitted for review Dec 27, 2026; sent back Dec 28 for more information (`docs/APP-REVIEW-REPLY.md`). The old look |
| 5 | 1.0.1 | 774882e (tag `ios-v1.0.1`) | The new look, simple opening lessons, 127 openings, bug fixes |
| 6 | 1.0.1 | ee3abfe (tag `ios-v1.0.1-6`) | 175 openings, the ?v=49 sign-up screens with Apple's own price, Manage plan goes to Apple instead of Stripe. Don't resubmit: importing games freezes it for 20 seconds or more (fixed after this build), and Continue with Apple has no visible edge on the light theme |
| 7 | 1.0.1 | 4c8060c (tag `ios-v1.0.1-7`) | Importing and opening games no longer freezes the app, Continue with Apple stands out on the light theme. Tapping the username box on the review screen zooms the app in and it stays that way (fixed after this build, 11f7895) |
| 8 | 1.0.1 | 11f7895 (tag `ios-v1.0.1-8`) | Only the zoom fix on top of build 7. The daily plan isn't in it |
| 9 | 1.0.1 | 5c37eb9 (tag `ios-v1.0.1-9`) | Everything on the website at ?v=56: passwords, Today's plan, one account on two devices without losing progress, games and rating that update by themselves, the puzzle fix. Also saves when you leave the app and checks for news when you come back, and the "[object Object]" line under some puzzle mistakes is gone. The one to resubmit |

### 5. Before you submit for review
- Test on your iPhone through TestFlight: buy (sandbox, free), Restore purchases, Apple sign-in, Google sign-in, the reminder.
- Fill in the listing from `docs/APP-STORE-LISTING.md`: text, screenshots, privacy answers, age rating and review notes.
- Make a reviewer account with Pro switched on (Claude can set `pro` on it once you OK the account).

## Known gaps
- **Revoking Apple sign-in on account deletion.** Apple asks apps that use Sign in with Apple to revoke the user's Apple token
  when they delete their account. That needs Apple's secret key on the server, so it waits until you've made the key.
  Deleting the account already deletes all their data.
- **The Apple sign-in plugin** (`@capacitor-community/apple-sign-in` 7.1.0) was made for Capacitor 7. It uses the same native
  interface, so it should work, but the first TestFlight build is the real check. If the plugin is missing, the button falls back to Apple
  sign-in in the in-app browser, which needs the website's Apple setup (Services ID and key).
- **Offline.** Lessons, Learn, openings and the engine work offline. The rated-puzzle archive and game import need a connection.
