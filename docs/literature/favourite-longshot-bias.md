# Explaining the Favorite–Long Shot Bias

**Citation.** Erik Snowberg (California Institute of Technology) and Justin Wolfers (University of Pennsylvania, CEPR, IZA and NBER). "Explaining the Favorite–Long Shot Bias: Is it Risk-Love or Misperceptions?" *Journal of Political Economy* 118(4), 2010, pp. 723–746. [doi.org/10.1086/655844](https://doi.org/10.1086/655844). Working paper: NBER w15923, whose appendix holds the quinella and trifecta formulas. The data are the Jockey Club's records of all North American races, 1992–2001, which aren't free, and no code is released. Fellowships at Stanford and Wharton, research centres at Wharton, and Microsoft Research supported the authors.

**Status.** **Planned.** #109 compares a betting strategy's probabilities with the market's, and #11 tests what drives a strategy's edge. This paper explains why odds misstate probabilities, and shows how to turn odds into probabilities. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from the published PDF in Caltech's repository ([CaltechAUTHORS](https://resolver.caltech.edu/CaltechAUTHORS:20120530-094648307)), 24 pages. A subagent extracted the text with `pdftotext` and read all of it, and read Figures 1 to 5 and Tables 1 to 3 as page images. I checked two quotes and two numbers. Nobody read the working paper's appendix.

## Summary

**Claim.** Horse-race odds overprice longshots and underprice favourites. Two classes of theory can explain this from win bets alone: bettors who love risk, and bettors who misjudge probabilities. Prices of combination bets, such as exactas, tell them apart. The misperceptions class predicts those prices much better.

**Method.**

- **The data.** 6,403,712 starts in 865,934 U.S. races, 1992–2001, cleaned to 5,606,336 win observations. Of these, 206,808 races also have the payoff of the winning exacta, quinella or trifecta.
- **Two models from win bets.** Each is a representative bettor, fitted exactly from the win odds and the win rate at each odds level. Risk-love: the bettor knows the probabilities, and has a convex utility U with U(O) = 1/p. Misperceptions: the bettor is risk-neutral, but weights each probability by π(p) = 1/(O + 1).
- **The test.** Use each fitted model to predict the price of an exacta (a bet on the first two horses in order). Under misperceptions, the exacta's odds are (O_A + 1)(O_B|A + 1) − 1. Under risk-love, they come from U. Then compare each prediction with the actual payoff of the winning combination.
- **A second test.** Take two horses that both finish in the top two. Predict the chance that the favourite of the pair finishes ahead, from the exacta and quinella prices together.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Win bets, all horses at 100/1 or longer | rate of return | about −61% |
| Win bets, the favourite in every race | rate of return | −5.5% |
| Win bets, at random | rate of return | −23% |
| Fitted probability weighting (Prelec) | parameter a | 0.928 |
| Fitted utility (constant absolute risk aversion) | coefficient | −0.017 (risk-loving) |
| Exactas, 197,551 races | absolute % error of predicted price: risk-love, misperceptions | 34.3%, 28.0% |
| The same | share of races where misperceptions is closer | 57.9% |
| Trifectas, 137,756 races | absolute % error: risk-love, misperceptions | 100%, 57.4% |
| Relative favourite beats the other, 60,288 cases | coefficient on prediction: misperceptions, risk-love | 0.63, −0.59 |

The misperceptions class is closer for exactas by 6.3 of 34.3 points, 18.4%. The fitted weighting means a bettor treats a 1% chance as about 1.6% and a 5% chance as about 6.3%. A 50% chance stays at about 49%.

## Where the claims go beyond the evidence

**"Strongly dominates" rests on error comparisons, not tests.** The two classes are not nested, and the paper compares their errors. It reports standard errors only for those differences, and doesn't say how it computed them. The first-stage fits of U and π add uncertainty that the errors ignore.

**The trifecta result may be mechanical.** The risk-love class's absolute error on trifectas is 100%. The utility can't be estimated above 200/1, and trifectas often pay more, so the risk-love model may fail by extrapolation.

**The fits use the same data.** The calibration curve that defines U and π comes from all the win bets, smoothed in sample. The exotic bets are a separate test, but come from the same races.

**Neither model fits long odds.** The authors say "there are clear patterns in the data that are not well explained by either class".

**Errors in the text.**

- The conclusion says win prices fit "a representative bettor with either a concave utility function or" weighted probabilities. The risk-love class needs a convex (risk-loving) utility, as Figure 3A shows.
- The sample sizes don't reconcile: 5,610,580 starts in Figure 1 and 5,606,336 in the appendix. Table 2's race counts are below the 206,808 races with exotic payoffs, without explanation.
- The text says U.S. races in one place and North American in another. It credits the data to Equibase in one place and Axcis Inc. in another.
- Two footnotes point to "n. 8" for the track take, which is in footnote 9.

**Credit.** The authors state that each class covers many theories, so rejecting risk-love rules out a broad set. They test a second way, with fixed effects that drop the assumptions about the race for second. They report that no simple strategy profits in their data.

## Use in this repo

**Odds overstate longshots.** A strategy that turns odds into probabilities should invert the weighting, not just divide out the margin. The Prelec form with a ≈ 0.93 is a starting point to test on the repo's own markets. Prediction markets show the same pattern far from resolution (`docs/literature/prediction-market-calibration.md`).

**The bias is not an edge by itself.** Even favourites lose 5.5% after the track's take, and no simple rule profits. A strategy that bets favourites must show that it beats the take and fees, not that favourites are underpriced. The cost model (#9) holds the take.

**Compare on the market's adjusted probabilities.** #109 compares a strategy's probabilities with the market's. The market's raw odds are a weak benchmark. The fair test is against the market's odds after the take and this adjustment.

**Use compound bets as a check.** The paper's method, which fits on simple bets and tests on combination bets, is a good out-of-sample check for any betting model the repo builds.

**A question for the maintainer.** Should the repo convert betting odds to probabilities with a fitted weighting function such as Prelec's, or only remove the bookmaker's margin?
