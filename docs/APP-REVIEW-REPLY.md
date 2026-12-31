# Reply to App Review (rejection of Dec 28, 2026)

Apple rejected 1.0 (build 4) under Guideline 2.1, "Information Needed". It found no fault in the app. It wants seven answers and a
screen recording from a real iPhone, sent as a reply in App Store Connect and also pasted into the App Review notes.

**Order:** new build 1.0.1 (6) on TestFlight, then the recording, then the reply. Don't resubmit build 4: after a purchase it told
people to manage their plan on Stripe's page, which App Store rule 3.1.1 doesn't allow. Build 6 fixes that.

## The recording (about 4 minutes, Marcus)

**Before you start**
1. Settings > General > Software Update: install any update. Apple asks for the latest iOS. Note the version number for the reply.
2. In TestFlight, install ChessSplits **1.0.1 (6)**.
3. Delete ChessSplits from the phone, then install it again from TestFlight, so it opens like it does for a new person. Your
   progress is saved in your account.
4. Turn on Do Not Disturb, so no messages show up in the video.
5. Pick an email address that has **never** been used on ChessSplits and that you can open on the phone. With Gmail, you can add
   `+review` before the `@` in your own address.

**Important: use only that new email in the recording.** Don't tap Continue with Apple or Continue with Google. Those open your
real account, and the last step deletes the account you're signed in to.

**Record** (Control Center > Screen Recording)
1. Start on the home screen and open ChessSplits.
2. On the welcome screen, tap the **second** button, "See the plans" (it may say "Start my free week"). Then: Not yet > I know
   the rules > Skip to the plans > Stop blundering > Start lesson 1.
3. On the trial screen, leave Yearly picked and tap the big button. It says "Subscribe for $35.00 a year", because your Apple
   Account already had its free week.
4. Type the new email, tap Email me a code, type the code, and tap Sign in.
5. Tap the big button again if Apple's sheet doesn't open by itself. Confirm on Apple's sheet. TestFlight purchases are free.
6. Play a few moves of the first lesson.
7. Puzzles tab: solve one puzzle.
8. Practice tab: open any opening and play a few moves.
9. More > Review my games: pick Lichess, type `maia1`, tap Import my games, and open one game.
10. More > Manage plan: it should open Apple's page, not Stripe's. Close it.
11. Account icon (top right) > Delete my account > Tap again to delete everything. Wait for "Your account is deleted."
12. Stop the recording.

If anything looks wrong on the way, stop and tell Claude. Don't send that recording.

## The reply (paste into App Store Connect; also into the App Review notes)

Change `[iOS version]` first.

```text
Hello, and thank you for reviewing ChessSplits. Our answers are below and in the App Review notes. We've also uploaded a new build, 1.0.1 (6), and the recording shows that build.

1. SCREEN RECORDING
Attached, recorded on an iPhone running iOS [iOS version]. It starts with opening the app and shows first-time setup, creating an account, buying a subscription, a lesson, a puzzle, an opening lesson, game review, managing the plan and deleting the account. The Apple Account in the recording had already used its free trial, so the button shows the price. New subscribers see "Start 7-day free trial". Members can't see or contact each other in the app, so there is no user-generated content to report or block.

2. PURPOSE AND AUDIENCE
ChessSplits teaches chess to beginners and improving players. Many beginners keep losing to the same few mistakes and don't know what to practice. The app gives them short lessons in order, starting with how the pieces move, then puzzles for their level, opening lessons that explain each move, and a review of their own games.

3. SETUP AND ACCESS
- On the first screen, tap "Start my free week" (or "See the plans" if the Apple Account has already used its trial) and answer the setup questions. Choose "Not yet" when asked if you play online.
- "Take the free skills test" on the same screen works without an account or a subscription.
- On the trial screen, pick a plan and tap the button. The app asks for an account first, because the subscription and saved progress also work on our website, chesssplits.com.
- No demo login is needed. Please use Continue with Apple. The app has no passwords; email sign-in sends a one-time code.
- Buy with your sandbox account. Everything unlocks.
- Lessons are under Learn, puzzles under Puzzles, openings under Practice, and everything else under More.
- To test game review, open More > Review my games, choose Lichess and enter the sample username maia1, a public chess bot.
- Restore purchases is on the trial screen and under More > On this iPhone.
- To delete an account, tap the account icon at the top right, then Delete my account, then tap again to confirm.

4. EXTERNAL SERVICES
- Supabase: accounts, saved progress and sign-in codes
- Sign in with Apple and Google sign-in
- Apple In-App Purchase, with RevenueCat to check subscription status
- Lichess and Chess.com: public games, only when someone enters a username
- chesssplits.com, hosted by Cloudflare: extra puzzle files, legal pages and help
- Stockfish, an open-source chess engine that runs on the device
The app uses no AI services, ads or tracking. People who subscribed on our website can sign in to the app; Stripe handles those payments on the website only.

5. REGIONS
The app works the same in every region where it's offered. It is in English, and prices appear in the local currency. It isn't offered in China mainland.

6. REGULATED INDUSTRIES AND THIRD-PARTY MATERIAL
The app isn't in a regulated industry. Its third-party material is openly licensed: Lichess puzzles and opening names (CC0), Stockfish (GPLv3), chess.js (BSD) and the Rubik font (OFL). Stockfish's source and license are linked under More > Open-source licences.

7. IN-APP PURCHASE
One auto-renewing subscription, ChessSplits Pro, monthly ($4 in the US) or yearly ($35 in the US). Both unlock the same things: all lessons, puzzles, opening courses, drills and game review. New subscribers get 7 days free. There are no other purchases.
```

## In App Store Connect, before resubmitting
- Change the version from 1.0 to 1.0.1 and attach build 6. (Not tried yet. If the version number is locked, make the build as 1.0 instead.)
- Replace the screenshots with the new ones in `brand/appstore/`, scaled to 1206 × 2622. The ones there show the old design.
- Paste the reply into the App Review notes, attach the recording, and send the reply. Marcus says when to send it.
