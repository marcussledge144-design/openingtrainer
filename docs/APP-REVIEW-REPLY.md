# Reply to App Review (rejection of Dec 28, 2026)

**Sent Jan 2, 2027, 3:22 AM Pacific, with Marcus's yes.** The reply went out with the January 1 recording attached, and 1.0.1 (9) plus both
subscriptions were resubmitted right after. Status: Waiting for Review. Nothing below needs doing unless Apple asks for more.

Apple rejected 1.0 (build 4) under Guideline 2.1, "Information Needed". It found no fault in the app. It wants seven answers and a
screen recording from a real iPhone, sent as a reply in App Store Connect and also pasted into the App Review notes.

**Order:** build 1.0.1 (9) is the one to resubmit. It has everything on the website as of `?v=56`: passwords, Today's plan, two-device saving and
automatic importing. Marcus chose the Jan 1 recording (decided Jan 2, after the second take missed Apple's purchase window). It shows
build 7 on iOS 27.2.1, and Apple asked for the latest iOS, so Apple may ask for a newer one. The reply says both plainly. Then the reply. Don't record or resubmit build 6: importing games
in it freezes the app for 20 seconds or more (found Dec 31 while making the practice video; fixed after build 6 was made). Build 4 sent
people to Stripe's page to manage their plan, which App Store rule 3.1.1 doesn't allow.

## The recording (about 4 minutes, Marcus)

**Practice video:** `marketing/private/app-review/practice-build-9.mp4` (4 min 39 s, on Marcus's computer only) shows every tap below on build 9,
with the same step numbers. It was made on a computer, so never send it to Apple.

**Before you start**
1. Charge the phone and leave it plugged in, then Settings > General > Software Update: install the newest iOS (27.3 came out Dec 14).
   Apple asks for the latest one. Check Settings > General > About shows the new number before filming.
2. Delete ChessSplits from the phone, then install the newest build, **1.0.1 (9)**, from TestFlight, so it opens like it does for a new
   person. Your progress is saved in your account.
3. Turn on Do Not Disturb, so no messages show up in the video.
4. Pick an email address that has **never** been used on ChessSplits. With Gmail, you can add `+review` before the `@` in your own
   address. Open that inbox on your computer, so you can read the code there and your inbox stays out of the video.

**Important: use only that new email in the recording.** Don't tap Continue with Apple or Continue with Google. Those open your
real account, and the last step deletes the account you're signed in to.

**Record** (Control Center > Screen Recording)
1. Close ChessSplits. Start the recording first, go to the home screen, then tap the ChessSplits icon. Apple wants to see the app open.
2. On the welcome screen, tap the **second** button, "See the plans" (it may say "Start my free week"). Then: Not yet > I know
   the rules > Skip to the plans > Stop blundering > Start lesson 1.
3. On the trial screen, pick **Monthly** and tap the big button. It says "Subscribe for $4.00 a month", because your Apple Account already
   had its free week. Why Monthly: a Yearly test plan is still active from the last test, and Apple may answer "already subscribed" if you
   buy the same one again. If you need another take after buying, pick the other plan that time.
4. Type the new email and a made-up password (8 characters or more, not one you use anywhere), then tap Create account. Type the code from
   the email and tap Create account again. If the window says "Sign in" at the top, tap Create account at the bottom of it first.
5. Apple's window opens. If it doesn't, tap the big button again. Confirm it. TestFlight purchases are free. If the app goes to Home
   without Apple's window, that account already has Pro: stop, and start over with an email that has no account.
6. Tap Skip tour on the welcome card. Tap Start: The rook > Start. Tap the rook, then a star. Do that twice, then tap All lessons at the top.
7. Puzzles > Start rated puzzles. Solve one, scroll to the top and tap Puzzles.
8. Practice > London System. Tap Next three times, then the back arrow at the top.
9. More > scroll down > Review my games. Leave Lichess picked, type `maia1`, tap Import my games and open one game. Step through a
   few moves with the arrow under the board, then tap Home at the top. Home now shows Today's plan; stay on it for a few seconds.
10. More > scroll down > Manage plan. It should open Apple's page, not Stripe's. ChessSplits may not be in
    that list, because this is a test purchase. Close it.
11. Person icon (top right) > check that it shows the new email > Delete my account > Tap again to delete everything. Wait for "Your
    account is deleted."
12. Stop the recording.

If anything looks wrong on the way, stop and tell Claude. Don't send that recording.

**Take 2 (Jan 2, 2:58 AM, build 9, 4 min 23 s): not usable for Apple.** It starts with the app already open, it was signed up with an address
that already had Pro, so Apple's purchase window never opens, and the phone was still on iOS 27.2.1. Everything else worked on a real
iPhone: password sign-up, Today's plan, lesson, puzzle, opening, game review, Manage plan (Apple's page) and deleting the account.

Every step was walked through on build 9's code on Jan 2 (pretend plugins, on a computer), and all of them matched.

## The reply (paste into App Store Connect; also into the App Review notes)

The filled-in copy is `marketing/private/app-review/reply-final.txt` (on Marcus's computer only). The iPhone model and iOS version come from
TestFlight > All Testers.

```text
Hello, and thank you for reviewing ChessSplits. Our answers are below and in the App Review notes. We've also uploaded a new build, 1.0.1 (9). The recording shows an earlier build, 1.0.1 (7), so some things look different in build 9:
- Email accounts can have a password. In the recording, email sign-in uses only a code.
- Home has a new card, Today's plan, with ten practice positions.
- Once a Lichess or Chess.com username is saved, new games load when the app opens.
- From about 3:20 in the recording, the page stays zoomed in after the username box is tapped. That is fixed.

1. SCREEN RECORDING
Attached, recorded on an [iPhone model] running iOS [iOS version]. It starts with opening the app and shows first-time setup, creating an account, buying a subscription, a lesson, a puzzle, an opening lesson, game review, the account window with the plan, and deleting the account. The Apple Account in the recording had already used its free trial, so the button shows the price. New subscribers see "Start 7-day free trial". Members can't see or contact each other in the app, so there is no user-generated content to report or block.

2. PURPOSE AND AUDIENCE
ChessSplits teaches chess to beginners and improving players. Many beginners keep losing to the same few mistakes and don't know what to practice. The app gives them short lessons in order, starting with how the pieces move, then puzzles for their level, opening lessons that explain each move, and a review of their own games.

3. SETUP AND ACCESS
- On the first screen, tap "Start my free week" (or "See the plans" if the Apple Account has already used its trial) and answer the setup questions. Choose "Not yet" when asked if you play online.
- "Take the free skills test" on the same screen works without an account or a subscription.
- On the trial screen, pick a plan and tap the button. The app asks for an account first, because the subscription and saved progress also work on our website, chesssplits.com.
- No demo login is needed. Please use Continue with Apple. Creating an account by email needs a code we send to that address.
- Buy with your sandbox account. Everything unlocks.
- Lessons are under Learn, puzzles under Puzzles, openings under Practice, and everything else under More.
- To test game review, open More > Review my games, choose Lichess and enter the sample username maia1, a public chess bot.
- Restore purchases is on the trial screen and under More > On this iPhone.
- To delete an account, tap the account icon at the top right, then Delete my account, then tap again to confirm.

4. EXTERNAL SERVICES
- Supabase: accounts and saved progress
- Sign in with Apple
- Google: Google sign-in, and sending the emailed codes
- Apple In-App Purchase, with RevenueCat to check subscription status
- Lichess and Chess.com: public games and ratings, only after someone enters a username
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

**If Marcus records build 9**, the first paragraph becomes this, and the rest stays the same:

```text
Hello, and thank you for reviewing ChessSplits. Our answers are below and in the App Review notes. We've also uploaded a new build, 1.0.1 (9), and the recording shows that build.
```

In answer 1, "the account window with the plan" then becomes "managing the subscription", if the new recording opens Manage plan.

Answer 1 in Apple's review notes starts like this instead, and the list of differences goes:

```text
Attached to our reply in App Review. It was recorded on an iPhone and shows this build, 1.0.1 (9). It starts with opening the app and shows first-time setup, creating an account, buying a subscription, a lesson, a puzzle, an opening lesson, game review, managing the subscription, and deleting the account.
```

## In App Store Connect, before resubmitting
- Done Dec 31 on Apple's version page, saved, nothing sent: version 1.0.1, build 6 attached, the six new screenshots, and these answers in
  the review notes. Both subscriptions are still in the submission.
- Done Jan 1, saved, nothing sent: build 7 swapped in for build 6, and the first line of the review notes says "1.0.1 (7)".
- Jan 1: Marcus has filmed the recording on build 7. Watched in full: 4 min 20 s, 399 MB, in Marcus's Downloads folder. It has every step except opening Manage plan. From 3:20 the page is stuck zoomed in and its right edge is cut off; build 8 fixes that and the reply says so.
- Done Jan 1 about 9:35 PM, saved, checked after a reload, nothing sent: build 8 swapped in for build 7. The review notes now say "1.0.1 (8)", that the recording shows build 7, why the page looks zoomed in from 3:20, and "the account window with the plan" instead of "managing the plan".
- Jan 1: Marcus tried build 8 on an iPhone. The page stays the same size when you tap the username box, so the zoom fix works.
- Jan 2: Marcus asked for the two-device saving and automatic importing to go in too, so build 9 replaces build 8. The reply above is written for it.
- Done Jan 2 about 2:30 AM, saved, checked after a reload, nothing sent: build 9 (5c37eb9) swapped in for build 8, the review notes match it
  (no more "no passwords" or "nothing else changed"), the description mentions Today's plan and games that load by themselves, and the sixth
  screenshot is the new Home. Screenshots sit behind the "Header and Search Results" menu > App Previews and Screenshots.
- Jan 2: Marcus chose the existing recording. A 9 MB copy, just as clear, is `marketing/private/app-review/recording-for-apple.mp4`, small enough
  for Claude to attach. Apple's saved notes already fit this recording.
- Jan 2: the recording was made on iOS 27.2.1, but iOS 27.3 came out Dec 14 and Apple asked for "the latest operating system". Marcus decides
  whether to send it anyway or update the iPhone and film build 9.
- Jan 2, later: Marcus is filming a new one. Then Claude checks the whole video, makes a copy under 10 MB, fills in the iOS version, and changes
  the recording paragraph in Apple's saved notes to the one below.
- Done Jan 2: build 9 opened and used on Marcus's iPhone (the second take). Checked again: Apple's saved notes and `reply-final.txt` fit the
  Jan 1 recording, `recording-for-apple.mp4` (9.2 MB) plays to the end, and the version is set to release by itself once Apple approves.
- Done Jan 2, 3:22 AM: recording attached, reply sent, resubmitted. All four items say Waiting for Review, checked after a reload.
- How it works, for next time: App Review > the submission > "Reply to App Review" (4,000 characters, Attach File) > "Reply". Then the version
  page > "Update Review", which turns on "Resubmit to App Review" on the submission page.
