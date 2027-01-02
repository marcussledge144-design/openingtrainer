# Reply to App Review (rejection of Dec 28, 2026)

Apple rejected 1.0 (build 4) under Guideline 2.1, "Information Needed". It found no fault in the app. It wants seven answers and a
screen recording from a real iPhone, sent as a reply in App Store Connect and also pasted into the App Review notes.

**Order:** the recording is done (Jan 1, on build 7) and build 1.0.1 (8) is on Apple's page. Next: the reply. Don't record or resubmit build 6: importing games
in it freezes the app for 20 seconds or more (found Dec 31 while making the practice video; fixed after build 6 was made). Build 4 sent
people to Stripe's page to manage their plan, which App Store rule 3.1.1 doesn't allow.

## The recording (about 4 minutes, Marcus)

**Watch the practice video first:** `marketing/private/app-review/practice-walkthrough.mp4` (3 minutes, on Marcus's computer only). It shows
every tap below. It was made on a computer, so never send it to Apple.

**Before you start**
1. Settings > General > Software Update: install any update. Apple asks for the latest iOS. Note the version number for the reply.
2. Delete ChessSplits from the phone, then install the newest build, **1.0.1 (7)**, from TestFlight, so it opens like it does for a new
   person. Your progress is saved in your account.
3. Turn on Do Not Disturb, so no messages show up in the video.
4. Pick an email address that has **never** been used on ChessSplits. With Gmail, you can add `+review` before the `@` in your own
   address. Open that inbox on your computer, so you can read the code there and your inbox stays out of the video.

**Important: use only that new email in the recording.** Don't tap Continue with Apple or Continue with Google. Those open your
real account, and the last step deletes the account you're signed in to.

**Record** (Control Center > Screen Recording)
1. Start on the home screen and open ChessSplits.
2. On the welcome screen, tap the **second** button, "See the plans" (it may say "Start my free week"). Then: Not yet > I know
   the rules > Skip to the plans > Stop blundering > Start lesson 1.
3. On the trial screen, leave Yearly picked and tap the big button. It says "Subscribe for $35.00 a year", because your Apple
   Account already had its free week.
4. Type the new email, tap Email me a code, type the code, and tap Sign in.
5. Apple's window opens. If it doesn't, tap the big button again. Confirm it. TestFlight purchases are free.
6. Tap Start: The rook > Start. Tap the rook, then a star. Do that twice, then tap All lessons at the top.
7. Puzzles > Start rated puzzles. Solve one, scroll to the top and tap Puzzles.
8. Practice > London System. Tap Next three times, then the back arrow at the top.
9. More > scroll down > Review my games. Leave Lichess picked, type `maia1`, tap Import my games and open one game. Step through a
   few moves with the arrow under the board, then tap Home at the top.
10. More > scroll down > Manage plan. It should open Apple's page, not Stripe's. Close it.
11. Person icon (top right) > check that it shows the new email > Delete my account > Tap again to delete everything. Wait for "Your
    account is deleted."
12. Stop the recording.

If anything looks wrong on the way, stop and tell Claude. Don't send that recording.

## The reply (paste into App Store Connect; also into the App Review notes)

Change `[iOS version]` first.

```text
Hello, and thank you for reviewing ChessSplits. Our answers are below and in the App Review notes. We've also uploaded a new build, 1.0.1 (8). The recording shows the build before it, 1.0.1 (7). From about 3:20 in the recording, the page stays zoomed in after the username box is tapped. We found that while recording, and build 8 fixes it. Nothing else changed between the two builds.

1. SCREEN RECORDING
Attached, recorded on an iPhone running iOS [iOS version]. It starts with opening the app and shows first-time setup, creating an account, buying a subscription, a lesson, a puzzle, an opening lesson, game review, the account window with the plan, and deleting the account. The Apple Account in the recording had already used its free trial, so the button shows the price. New subscribers see "Start 7-day free trial". Members can't see or contact each other in the app, so there is no user-generated content to report or block.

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
- Supabase: accounts and saved progress
- Sign in with Apple
- Google: Google sign-in, and sending the sign-in code emails
- Apple In-App Purchase, with RevenueCat to check subscription status
- Lichess and Chess.com: public games, only when someone enters a username
- chesssplits.com, hosted by Cloudflare: extra puzzle files, legal pages and help
- Stockfish, an open-source chess engine that runs on the device
The app uses no AI services, ads or tracking. People who subscribed on our website can sign in to the app; Stripe handles those payments, and Resend emails their trial reminders, on the website only.

5. REGIONS
The app works the same in every region where it's offered. It is in English, and prices appear in the local currency. It isn't offered in China mainland.

6. REGULATED INDUSTRIES AND THIRD-PARTY MATERIAL
The app isn't in a regulated industry. Its third-party material is openly licensed: Lichess puzzles and opening names (CC0), Stockfish (GPLv3), chess.js (BSD) and the Rubik font (OFL). Stockfish's source and license are linked under More > Open-source licences.

7. IN-APP PURCHASE
One auto-renewing subscription, ChessSplits Pro, monthly ($4 in the US) or yearly ($35 in the US). Both unlock the same things: all lessons, puzzles, opening courses, drills and game review. New subscribers get 7 days free. There are no other purchases.
```

## In App Store Connect, before resubmitting
- Done Dec 31 on Apple's version page, saved, nothing sent: version 1.0.1, build 6 attached, the six new screenshots, and these answers in
  the review notes. Both subscriptions are still in the submission.
- Done Jan 1, saved, nothing sent: build 7 swapped in for build 6, and the first line of the review notes says "1.0.1 (7)".
- Jan 1: Marcus has filmed the recording on build 7. Watched in full: 4 min 20 s, 399 MB, in Marcus's Downloads folder. It has every step except opening Manage plan. From 3:20 the page is stuck zoomed in and its right edge is cut off; build 8 fixes that and the reply says so.
- Done Jan 1 about 9:35 PM, saved, checked after a reload, nothing sent: build 8 swapped in for build 7. The review notes now say "1.0.1 (8)", that the recording shows build 7, why the page looks zoomed in from 3:20, and "the account window with the plan" instead of "managing the plan".
- Jan 1: Marcus tried build 8 on an iPhone. The page stays the same size when you tap the username box, so the zoom fix works.
- "The app has no passwords" is true for build 8. Passwords come with the next app build; change answer 3 then.
- Still to do, each with Marcus's yes: add the iOS version, attach the recording, send the reply.
- Then attach the recording and send the reply. Marcus says when. Buttons seen on Apple's pages (Dec 31, none pressed): "Update Review" on
  the version page; "Reply to App Review" and "Resubmit to App Review" (gray until something changes) under App Review > the submission.
