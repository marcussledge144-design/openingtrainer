# App Store listing (first draft, Dec 23, 2026)

**Entered in App Store Connect on Dec 24** (version 1.0): promotional text, description, keywords, support and
marketing URLs, copyright, screenshots 1–5, and (App Information) subtitle and category Games > Board, second Education. Apple's iPhone slot is now "iPhone with Dynamic Island (medium display)",
which takes 1206 × 2622, so `shot-1.png` to `shot-5.png` were scaled to that size for the upload (same picture). Both
subscriptions have the review screenshot (`review-paywall.png`), and Pro Monthly got its display name and description.
**Entered Dec 27:** App Privacy (published), content rights (yes, with the rights), the review notes with "Sign-in required"
off, and the subscription group's display name, now "ChessSplits Pro" (back in the draft submission). Age rating was done Dec 24.
Also Dec 27: review contact saved, download price $0.00, 174 countries (all but China mainland, Marcus's choice: China needs a
Security Assessment and an AI-content declaration), and build 4 attached to version 1.0.

**Submitted for review Dec 27, 2026** (late evening Pacific): version 1.0 with build 4, the subscription group, Pro Monthly and Pro
Yearly. Marcus set the EU status to trader (contact details shown in the EU once verified) and confirmed the free week shows on
yearly too. It's set to release automatically once approved. Apple emails the result, usually within 48 hours.

Apple's server notifications are on since Dec 27: Marcus pasted RevenueCat's address (it holds a private token, so don't print it)
into App Information > App Store Server Notifications, both Production and Sandbox.

**Rejected Dec 28, 2026** (Guideline 2.1, information needed; no fault found). The answers and the recording script are in
`docs/APP-REVIEW-REPLY.md`.

**If Apple rejects it:** the reason is on the App Review page in App Store Connect. Fix it, make a new build if the app itself
changes, and reply or resubmit there.

**Optional later:** a Vietnam game license on App Compliance (the app is listed under Games). China mainland is left out, so its two
"Missing Info" rows there can be ignored.

Everything to paste into App Store Connect for the first submission. Character counts were checked by script.
Apple searches the name, the subtitle, the keyword field and (since 2025) the screenshot captions. It doesn't search the
description, so the description is written to persuade, not to rank.

## Name, subtitle, keywords

| Field | Text | Length (limit) |
|---|---|---|
| Name | `ChessSplits: Learn Chess` | 24 (30) |
| Subtitle | `Beginner Lessons & Puzzles` | 26 (30) |
| Keywords | `tactics,openings,trainer,coach,endgame,checkmate,strategy,rating,tutor,blunder,analysis,elo,review` | 98 (100) |

- No word in the keywords repeats one from the name or subtitle. Apple counts each word once, so a repeat wastes space.
- No other apps' names (Lichess, Chess.com and others). Apple rejects listings whose keywords use them.
- Category: **Games > Board** as the main one, **Education** second. Board games get more chess searches; Education is where
  "learn chess" parents and adults browse. (Reasonable to swap them; Education has fewer, weaker chess apps.)

## Promotional text (170; can change any time without a new version)

> New: a step-by-step walkthrough for every tactic. Watch a fork, pin or skewer play out on the board, then find it yourself in short puzzles picked for your level.

(162 characters)

## Description

> Anyone can learn chess. ChessSplits is a coach in your pocket that starts where you are, even if you've never moved a piece.
>
> LEARN FROM YOUR FIRST MOVE
> 20 levels climb from how the pieces move to strong club play. Each lesson is short, and every lesson repeats until it sticks. Mini-games teach the board: name the squares, steer a knight across it, save a piece that's under attack.
>
> SEE EVERY TRICK, THEN FIND IT
> Forks, pins, skewers, discovered attacks, back-rank mates and more, each with a short walkthrough on a real board. Watch the idea play out, then find it yourself in puzzles.
>
> TEN POSITIONS A DAY
> Today's plan mixes mistakes from yesterday's games with what players at your rating miss most, plus a few puzzles. About ten minutes.
>
> STOP GIVING PIECES AWAY
> Blunder check trains the habit strong players have: before every move, ask "is it safe?" and "what do they threaten?"
>
> MORE WAYS TO TRAIN
> • Rated puzzles, and a Checkmate ladder with thousands of mates, easiest first
> • Openings with a reason for every move, and drills for the lines you play
> • Review your own Lichess or Chess.com games and drill the moves that cost you. Add your username once and new games load when you open the app
> • Play any position out against the engine
> • A daily reminder, if you want one
>
> YOUR PROGRESS, EVERYWHERE
> Sign in with Apple, Google or email and your progress follows you to chesssplits.com on any computer.
>
> PRICE
> New subscribers get 7 days free, then $4 a month or $35 a year. Cancel anytime in your App Store settings. No tricks: monthly means monthly.
>
> Payment is charged to your Apple ID when the free trial ends, or when you confirm your purchase if you've already had a free trial. The subscription renews automatically unless you turn it off at least 24 hours before the end of the current period. Manage or cancel it in your App Store account settings.
>
> Terms of Use: https://chesssplits.com/terms.html
> Privacy Policy: https://chesssplits.com/privacy.html
>
> The chess engine is Stockfish, free software under the GNU GPL v3. Its source code and licence are linked in the app under More > Open-source licences.

Check before submitting: the price lines must match the prices you set in App Store Connect. If Apple's list doesn't have
$4.00 and $35.00 and you pick other prices, change the "PRICE" paragraph to match.

## What's New in 1.0.1 (4,000; Apple asks for it from the second version on)

> Openings are much simpler to learn. The coach shows you one move at a time and says why, then you play the line from memory.
>
> There are 75 more openings, 175 in all, each with its traps and what to do next.
>
> The app has a cleaner look, with real boards and pieces that are easier to see. We also fixed a lot of small bugs, including one that sometimes named the wrong side to move.

## Screenshots (6.9" iPhone, 1320 × 2868)

**Remade Dec 28 with the new look.** The ones in App Store Connect for 1.0 still show the old design, so upload these with 1.0.1
(Apple's slot takes 1206 × 2622; scale them down first).


In `brand/appstore/shot-1.png` to `shot-6.png`, made from the real app by `src/tools/app_shots.py` (rerun it after design
changes). Apple scales them down for smaller iPhones. The first three show in search results, so they carry the pitch.

| # | Screen | Caption |
|---|---|---|
| 1 | Fork walkthrough, pawn fork with arrows | See the trick. / Then find it yourself. |
| 2 | Learn, the climb from Trailhead to Summit | Learn chess / from your very first move. |
| 3 | Today's 10 | Ten positions a day, / picked for your level. |
| 4 | Blunder check | Stop giving / pieces away. |
| 5 | Checkmate ladder | Checkmates, / easiest first. |
| 6 | Home with Today's plan (remade Jan 2 for build 9) | Today's plan starts / with yesterday's games. |

An App Preview video (15–30 s, silent-friendly) would help but isn't required. The fork walkthrough recorded on a phone is the
obvious one. No AI voice.

## App Privacy answers ("nutrition label"), published Dec 27

**Tracking: No.** Nothing is used to track people across other companies' apps or websites, and there are no ads.

| Data type | Collected? | Linked to the person? | Why |
|---|---|---|---|
| Contact Info > Email Address | Yes | Yes | App Functionality (account, sign-in codes) |
| Contact Info > Name | Yes (only with Apple or Google sign-in) | Yes | App Functionality |
| Identifiers > User ID | Yes | Yes | App Functionality (account; RevenueCat uses it for the subscription) |
| Purchases > Purchase History | Yes | Yes | App Functionality (is Pro on?) and Analytics (RevenueCat's charts; its guide says every app using it must pick both) |
| Location > Coarse Location | Yes (RevenueCat notes the country, from the internet address) | Yes | App Functionality and Analytics |
| User Content > Gameplay Content | Yes (saved progress, synced) | Yes | App Functionality |
| Usage Data > Product Interaction | Yes (lessons done and streaks, synced; Apple's form lists "saved place in a game" here) | Yes | App Functionality |
| User Content > Other User Content | Yes (Lichess/Chess.com usernames you type in) | Yes | App Functionality |
| Diagnostics > Other Diagnostic Data | Yes (error messages, anonymous, max 3 per visit) | No | App Functionality |
| Everything else (precise location, contacts, health, photos, browsing history, search history, advertising data) | No | | |

Checked against RevenueCat's App Privacy guide on Dec 25: it added the Analytics purpose and Coarse Location. Device ID is only
needed with an advertising-ID integration, and we have none. The anonymous visit counter doesn't run in the iPhone app
(it only sends from https pages); Product Interaction is there for the synced lesson progress. `ios/App/App/PrivacyInfo.xcprivacy` and `privacy.html` say the same.

**Content rights:** the app does contain third-party content, and we have the rights to all of it: Lichess puzzles and openings
(CC0), Stockfish (GPLv3), chess.js (BSD), the Rubik font (OFL), and the user's own public Lichess/Chess.com games. The pieces are
text characters, not artwork.

## Age rating

Answer **None** to every content question. "Unrestricted web access": **No** (links open single pages in an in-app browser,
there's no address bar). No user-generated content, chat or gambling. Expected rating: **4+**.

## Review notes (App Review Information)

> ChessSplits teaches chess to beginners.
>
> Sign in: please use Sign in with Apple (creating an account by email needs a code we send to that address). Start the 7-day free trial with your sandbox account to unlock everything.
>
> Subscriptions: auto-renewing, bought with In-App Purchase (ChessSplits Pro, monthly or yearly, 7-day free trial). "Restore purchases" is on the paywall and under More > On this iPhone.
>
> Account deletion: tap the account icon (top right) > Delete my account.
>
> The chess engine (Stockfish, GPLv3) runs on the device. Game review downloads the user's own public games from Lichess or Chess.com by username; no sign-in to those sites. The daily reminder is a local notification.

The notes on Apple's page are the longer answers in `APP-REVIEW-REPLY.md`; the text above is the first version, kept in step.

**Demo account (optional).** A new email account needs a 6-digit code that App Review can't receive. Options:
- (a) **Recommended:** no demo account. Tell App Review to use Sign in with Apple with their own Apple ID and start the free
  trial with their sandbox account (sandbox purchases are free). That's how they test In-App Purchase anyway.
- (b) You make an email account for them and watch that inbox during review to pass on codes (slow; review can take a day or two).
- (c) From build 9 on, email accounts can have a password, so Marcus can make a demo account and type its email and password into Apple's
  sign-in fields himself. Worth doing only if Apple asks for one.

Claude can switch Pro on for whichever account you choose.

## Still to make
- App icon is already in the project (1024 × 1024, no transparency).
- Support URL: `https://chesssplits.com/contact.html`. Marketing URL: `https://chesssplits.com/`.
- Copyright line: `2026 Marcus Sledge`.
