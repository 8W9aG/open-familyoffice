# Principles

**Citation.** Ray Dalio (Bridgewater Associates). *Principles*. Self-published, 2011, © Ray Dalio, 123 pages, in three parts: the importance of principles, life principles, and management principles at Bridgewater. Dalio released this version free before the book. The issue names the later book, *Principles: Life and Work* (Simon & Schuster, 2017). That book adds a Part I on his history, including the 1982 call that nearly ended the firm. This page read the 2011 version, not the 2017 book.

**Status.** **Not applicable.** The 2011 document is a management manual. It has no investment rules, no data and no tests. Two of its ideas carry over, and the repo already has each in a measurable form. Believability, "the probability that a person's view will be right", is what a proper scoring rule measures (`scoring.py`, #109). The issues log is a record of every mistake, which the repo keeps as evaluations and issues.

**Read.** Read on 2026-11-28 from a PDF that the maintainer supplied, with a text layer. I read the introduction and Part 1, and Part 2's principle "Pain + Reflection = Progress". In Part 3 I read principles 19 (the issues log), 29–31 (believability), 143–144 (the tools that catch problems) and 193–199 (decision-making). For the issue's other topics I searched the whole text: "uncorrelated", "1982", "believab", "issues log" and "backtest". Not read in full: the rest of Parts 2 and 3. The 2017 book's history, its "Holy Grail" figures and its account of testing rules weren't read.

## Summary

**Claim.** Good results come from principles that are written down and always applied the same way. They also come from facing mistakes openly, and from weighting each person's view by how believable they are.

**Method.** A manual of numbered principles, from Dalio's experience running Bridgewater, with examples and no data.

**The principles that bear on this repo.**

| Principle | Dalio's statement | Where |
| --- | --- | --- |
| Learning from mistakes | "Pain + Reflection = Progress" | Part 2 |
| The issues log | "anything that went wrong" is logged, and it can "measure the numbers and types of problems" | Principle 144 |
| Believability | "By believability, I mean the probability that a person's view will be right". It is judged by "the quality of a person's reasoning and their track record" | Principle 31 |
| Weighting views | "Don't treat all opinions as equally valuable." | Principle 30 |
| Ruin | "make sure that the probability of the unacceptable (i.e., the risk of ruin) is nil" | Principle 197 |
| Diversification | "Don't bet too much on anything. Make 15 or more good, uncorrelated bets." | Principle 197d |

## Where the claims go beyond the evidence

**No evidence is offered.** The document is a list of rules, justified by Bridgewater's success. It shows no record of which principles helped, or how the firm would have done without them. A firm that succeeded and wrote down its habits is a survivor's account, with no control.

**Believability has no measure.** It is defined as a probability, but assessed roughly, from "the quality of a person's reasoning and their track record". The document gives no scoring rule, no calibration and no way to combine views. It says only that a view should not count equally, and that "at least three believable people" should be asked.

**The bets line has no numbers.** "15 or more good, uncorrelated bets" appears once, with no correlation level, no calculation, and nothing on what happens when correlations rise in a crisis. The 2017 book's "Holy Grail" chart may give more, but this page didn't read it.

**Credit.** The document is consistent with its own advice. It insists that mistakes be recorded, not hidden: "Probably the worst mistake anyone can make at Bridgewater is not facing up to mistakes". It warns that "any single metric can mislead", and that metrics can be gamed.

## Use in this repo

**Believability is a proper score.** Dalio defines believability as the probability that a person's view will be right, judged by their record. A proper scoring rule estimates exactly that. The repo scores probabilistic forecasts by the Brier and log scores, and compares two forecasters with a Diebold–Mariano test (`scoring.py`, #109). Weighting forecasters by such a score is Mellers et al.'s approach (#86). Dalio's version stops at "roughly", so the repo's is the measurable form.

**The issues log is already the repo's habit.** Each evaluation is kept with its checks and reasons (`store.evaluate`). Each failure in CI or a deploy opens an issue. Each paper trade's ledger is kept whole. What the repo doesn't have is a written diagnosis when a strategy that passed the verdict then fails its paper trade. A post-mortem in the strategy's issue, naming the check that should have caught it, is the issues log in this repo's terms. It needs no new code.

**Ruin and uncorrelated bets have measurable forms here.** "The risk of ruin is nil" is a claim the harness can test: #445 would report the share of resampled paths that end in ruin. "15 or more uncorrelated bets" is a claim about a portfolio of strategies. Its measurable form is the correlation of their returns, which the dependency graph (#187) and 1/N's comparison (`optimal-versus-naive-diversification.md`) address.

**The 2017 book could be reviewed separately.** Its history of the 1982 mistake bears on ruin (`skin-in-the-game.md`), and its "Holy Grail" chart bears on combining strategies. A review would need a copy of that book.
