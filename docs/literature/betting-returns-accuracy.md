# Are Betting Returns a Useful Measure of Accuracy in (Sports) Forecasting?

**Citation.** Fabian Wunderlich and Daniel Memmert (Institute of Training and Computer Science in Sport, German Sport University Cologne). `Are betting returns a useful measure of accuracy in (sports) forecasting?`. *International Journal of Forecasting* 36(2), April 2020, pp. 713–722. [doi.org/10.1016/j.ijforecast.2019.08.009](https://doi.org/10.1016/j.ijforecast.2019.08.009). Crossref gives the volume, issue and pages, which match the issue. The PDF reviewed here is the journal's article-in-press version of 2019, before it had page numbers. The authors declare no competing interests. The simulations ran in R 3.4.2. The authors say the code "will be made available on reasonable request", so it is not public.

**Status.** **Planned.** RQ6 (#33) asks whether closing line value predicts betting profit, and the betting strategies of #425 need a verdict. This paper sets how a betting return should be tested: against random bets, and apart from accuracy. No code in the repo uses it yet.

**Read.** Read on 2026-11-29 from the PDF that the maintainer attached to the issue, 10 pages, with a text layer. I read all of it, with the appendix's statements of its three theorems. The two-column layout came back interleaved, so I read it with care. I didn't see Figures 1 to 4, which hold the simulation's contour plots and the random-strategy curves. I took the numbers below from the text.

## Summary

**Claim.** A betting model can make money without being more accurate than the bookmaker. So betting returns measure profitability, not accuracy. Researchers should also test whether a return could come from random bets.

**Method.**

- **Theory.** The bookmaker sets odds first, and the bettor only chooses which to take ("asymmetry of the betting market"). The appendix shows that with a positive margin there is a region of true probabilities with no profitable bet. Outside it, any bookmaker error leaves one.
- **The profitability paradox.** A worked three-way example, in which bookmaker and bettor err by the same amount. Each can then bet profitably against the other.
- **Simulation.** Draw a true probability from U(0, 1). Add normal errors on the logit scale for the bookmaker and the bettor, with standard deviations $\sigma$ and $\tilde\sigma$ and correlation $\varrho$. Set the odds at $b = (1 - m)/\hat p$ with margin $m = 0.05$. The bettor bets when $\tilde p \cdot b - 1 > 0$. Record the true expected value of each bet, over $10^7$ draws for each setting.
- **A random-bets test.** For a strategy with $n$ bets, pick $n$ events at random from the dataset and one outcome of each at random. Repeat 100,000 times. $p_{bs}$ is the share of random strategies whose return equals or beats the strategy's.
- **Data.** Four European football leagues, 2007/08 to 2016/17, from football-data.co.uk: 14,458 matches, three-way odds, a mean margin of 6.0%. Also the 2018 WTA tour (2,378 matches) and 2017/18 NCAA college football (810 matches).

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Profit for both sides | The paradox: true probabilities all 1/3, bookmaker (0.2, 0.4, 0.4), bettor (0.4, 0.4, 0.2), margin 10% | Expected return +0.5 per unit for either side |
| No profitable bet | Two outcomes, bookmaker at 0.5 each, margin 10% (odds 1.8) | Only if the true probability is between 0.4 and 0.5 |
| Simulation | Bettor less accurate than the bookmaker, uncorrelated errors, $m = 0.05$ | Positive returns still possible |
| Simulation | Equal errors on both sides | Returns rise as the correlation of errors falls |
| Random bets can't be excluded at 5% | A return of 0.10 in 100 tennis bets | $p_{bs}$ above 5% |
| The same | 0.15 in 100 football bets | $p_{bs}$ above 5% |
| The same | 0.20 in 200 American football bets | $p_{bs}$ above 5% |
| Clear long shots | Odds above 10, in football, tennis and American football (Table 2) | 3.4%, 0.5%, 7.5% |

## Where the claims go beyond the evidence

**The simulation is a stylised market.** True probabilities are uniform, the errors are normal on the logit scale, and the margin is spread equally over outcomes. The authors say real odds also reflect risk management, marketing and competing bookmakers. They also note Štrumbelj's better ways to remove the margin (#530).

**Accuracy means forecast error, not a measured score.** The simulation's accuracy is the error's standard deviation, which no one can observe. The authors check that it tracks the mean squared error, but the main plots show $\sigma$ and $\tilde\sigma$.

**The random-bets null ignores what a strategy chooses.** The random strategy picks any event and any outcome at random. A real strategy that bets mostly on long shots has a wider spread of returns than this null assumes. One that bets on favourites has a narrower spread. So $p_{bs}$ is a rough test, matched only on the number of bets. The authors note that the long shots in American football make random profits more likely there.

**The simulation records expected values.** The simulation records each bet's true expected value, with no luck. The random-bets test is the paper's only measure of luck, and it uses real outcomes.

**Credit.** The paper separates two questions that are often confused, and gives a test anyone can run. It reports its datasets' margins and long shots, and says when its findings depend on them.

## Use in this repo

**Return alone as a score (point 1).** The project's verdict is about money, so a betting strategy should be judged on its return after the margin. The paper doesn't dispute that. It shows two things the verdict must allow for. First, a profitable strategy is not evidence of a better model. So a strategy's owner can't infer from its profit that its probabilities are right, or use them elsewhere. Second, returns over a few hundred bets are weak evidence. A return of 15% over 100 football bets can come from random bets more than 5% of the time. The harness already tests returns against nulls, such as the block bootstrap and the multiple-testing corrections (`docs/soundness.md`). A betting strategy also needs a random-bets null: the same number of bets, on the same events, with outcomes picked at random. It should be matched on the odds too, as the long-shot point above suggests. #744 adds this test. The test doesn't catch a wrong price, which made most of one published tennis profit ([review](not-feeling-the-buzz.md)). Davey's "monkey" tests (`davey-algorithmic-trading-systems.md`) are the same idea for futures.

**Return and proper scores together (point 2).** `open_familyoffice/evaluation/stats/scoring.py` (#109) scores the probabilities that a strategy states, with the Brier and log scores. `docs/soundness.md` asks for the scores beside the market's own probabilities, on the same events. The paper supports keeping the two apart: the return decides the verdict, and the scores describe the model. Combining them into one number would mix two questions. A useful report shows four cases. Profit and a better score than the market suggests a real edge. Profit and a worse score suggests an edge from decorrelated errors or luck, and the random-bets test decides which. A loss with a better score suggests the margin is too high for the edge. A loss with a worse score is a model with no edge. `scoring.py` already warns against passing or failing on a skill score, which is consistent with this.

**Closing line value (point 3).** The paper doesn't discuss closing line value (CLV). CLV compares the odds a bettor took with the closing odds, the market's last estimate. It is closer to accuracy than profit is, because it doesn't depend on the outcome, so it has less noise. It is also closer to profit than a proper score, because it uses the same odds the bettor took. RQ6 (#33) asks whether it predicts profit. This paper's random-bets test could set its null: the CLV of random bets on the same events. The football-data.co.uk files the paper used are now registered (`registry/datasets/football-data.yaml`, #726), with closing odds from 2012/13 for Pinnacle.

**Against Walsh & Joshi (point 4).** `calibration-sports-betting.md` (#71) finds that choosing an NBA model by calibration, not accuracy, gave higher returns. Its "accuracy" is the share of games called right, a classification score. This paper's "accuracy" is the probability error, which includes calibration. The two findings agree: a better hit rate doesn't mean more profit. But this paper goes further. Even a better probability model needn't make more money, because profit depends on where the model errs against the bookmaker. `decorrelated-sports-betting.md` reviews Hubáček et al., whose decorrelated model is this paper's example of that.

**For the maintainer.** None. The paper suggests no change to the decision rule.
