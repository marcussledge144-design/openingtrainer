# The daily plan: what the research says and what we built (Jan 1, 2027)

Marcus asked for "daily plans in mind based on yesterdays games, some puzzles, and common mistakes", built on the best learning methods. This page says what each choice rests on, and how strong that evidence is. Most of it comes from schools and colleges. Very little has been tested on chess players.

## What we built, and why

| In the app | The idea | How strong is the evidence |
|---|---|---|
| You find the better move yourself before anything is explained | Practice testing beats rereading | Strong. Dunlosky's review rates it among the most useful methods; a [2021 analysis of 242 studies](https://www.doi.org/10.3389/feduc.2021.581216) agrees |
| Your mistakes come back the next day, then after 3, 7, 14 and 30 days | Spaced practice, with gaps that grow | Strong. [Cepeda et al. 2008](https://pubmed.ncbi.nlm.nih.gov/19076480/), over 1,350 people: the best gap is about 20 to 40% of a one-week delay, but 5 to 10% of a year |
| A missed position comes back in the same set, then again on later days | Get it right, then get it right again later (successive relearning) | Promising. About a letter grade in a 2013 college course, but [classroom studies are few](https://journals.sagepub.com/doi/full/10.1177/09637214221100484) and extra exposure may explain part of it |
| Games, mistakes and puzzles are mixed, and the idea isn't named until you've solved it | Mixed practice (interleaving) | Good in maths: [54 seventh-grade classes](https://ies.ed.gov/ncee/wwc/Study/88770), 61% against 38% on a later test. Thinner elsewhere |
| Puzzles start about 150 points under your rating. Tomorrow's get harder after 90% right, easier under 65% | Practice should be mostly solvable | A sensible target only. The ["85% rule"](https://pmc.ncbi.nlm.nih.gov/articles/PMC6831579) is theory for simple two-choice tasks, not a finding about people learning chess |
| "In your next game: If ..., then I ..." | If-then plans | Good for reaching goals in general ([94 tests, d = .65](https://kops.uni-konstanz.de/server/api/core/bitstreams/199a897e-9725-40af-8082-316f02722757/content)). Not tested in chess |
| Missing a day costs nothing but the streak, and the plan never scolds | Habits survive a missed day | [Lally et al. 2010](https://api.crossref.org/works/10.1002/ejsp.674): one missed day made little difference; a habit took 18 to 254 days |
| Your own games come first | Serious study alone predicts rating best | A link, not proof, and from remembered hours ([2019 reanalysis](https://englelab.gatech.edu/articles/2019/Burgoyne_et_al_2019_AJP.pdf)) |
| "Common mistakes" are what players at your rating miss most | Our own puzzle data | `puzzles/r2/missed-by-band.json` and `puzzles/mistakes/`, from Lichess results. Better evidence than any blog's list |

## How a day is put together
Always 10 positions:
1. **Yesterday's games**, up to 3. With no games yesterday, the latest day with new ones. Up to 5 games are checked, losses and slower games first. A moment counts when the move cost at least 12 points of winning chances and a deeper look agrees.
2. **Common mistakes**, 3. Your own older ones that are due (the ones you repeat come first), topped up with what players at your rating miss most.
3. **Puzzles**, the rest, including up to 2 finished lessons that are due for review.

Without a linked username, or when the site can't be reached, the other two parts fill the set and the card says what happened.

## Don't
- Don't name the idea before the position is solved, anywhere on the screen.
- Don't count a second try as a first try. The score sets tomorrow's difficulty.
- Don't claim in marketing that the plan is "proven" for chess. The methods are well tested. This plan isn't.
