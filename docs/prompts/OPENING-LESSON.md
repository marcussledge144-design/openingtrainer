# Brief: the simple opening lesson

Marcus, Dec 28: "the opening learning is also quite complicated, please reference chessigma and make it as simple as this."
And: every opening needs its theory moves, traps, common mistakes and middlegame plans.

The pattern is a **guided lesson with progressive disclosure**: one instruction and one button at a time, everything else one tap away.
We learned from how simple Chessigma's lesson is. Its words, art and code are not used.

## Goal
Someone from TikTok taps an opening and is moving pieces within five seconds. They never have to work out what to do next.

## What we had
"Watch: Giuoco Pianissimo 1/77", then 77 steps per opening, three clean runs in a row for every line, a timer, five buttons,
tags, two fold-outs, a line picker and a move list on one screen.

## Rules
1. One screen: lesson name with progress, board, one coach message, one row of buttons. One button is the main one.
2. You play from the first move. An arrow shows your move and the coach says why in a sentence. The other side answers by itself.
3. Then you play the same line once from memory. That is the lesson. No clean-run streaks, no timer.
4. A wrong move goes back by itself, with a short reason. Help is Hint first, then the move.
5. Lines you've learned come back on their own days later, one or two at the start of a visit.
6. Chapters: First lines (five at most), Traps, Common mistakes, Middlegame plans, More lines. They live in a list behind the lesson name.
   On a wide screen the list sits under the buttons. There is no separate introduction: the idea is the first sentence of the first message.
7. Strong players (1600+) skip the arrows and start from memory.
8. Keep everyone's progress: line ids and `ot_prog` stay, `ot_course[id].i` keeps meaning what the older app expects.
9. My repertoire keeps its own spaced review and works as before.

## Why this works
- A worked example first, then recall from memory, beats rereading: see "Retrieval Practice in Stepwise Worked Examples" (Uppsala, 2025).
- Reviews spread over days beat repeats in one sitting (Cepeda and others; about 0.7 of a standard deviation in one review).
- Neither was tested on chess openings, so watch what members do.

## Done means
- Every one of the courses opens, plays through every chapter and never shows a move that isn't legal or a side that isn't yours.
- Phone 390x844: board, message and buttons all fit without scrolling. Same at 375x667 with a two-sentence message
  (on short phones the notes are cut a little shorter so they fit).
- Old progress still shows. Tests updated, smoke at 0 / 0 / 0.
