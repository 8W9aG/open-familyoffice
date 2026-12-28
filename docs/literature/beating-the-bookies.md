# Beating the Bookies with Their Own Numbers

**Citation.** Lisandro Kaunitz (University of Tokyo, and Progress Technologies Inc.), Shenjun Zhong (Monash University) and Javier Kreiner (CargoX). "Beating the bookies with their own numbers — and how the online sports betting market is rigged." Preprint, [arXiv 1710.02824](https://arxiv.org/abs/1710.02824), v1 October 2017, v2 November 2017. No venue given, and Crossref lists no journal version. Code, data and models are on [GitHub](https://github.com/Lisandro79/BeatTheBookie). A JSPS fellowship (P15048) supported Kaunitz. No conflicts are stated, though Kaunitz also works for a company.

**Status.** **Planned.** RQ5 (#32) asks how long to paper trade, and RQ6 (#33) asks whether closing line value predicts profit. This paper runs one betting strategy through a backtest, paper trading and real money. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from arXiv v2, 30 pages. A subagent extracted the whole text with `pdftotext` and read it. It checked Figures 1 to 4 and Eq. 8 against page images. I recomputed every return from its profit and bet count, and the significance of the live result. Nobody opened the GitHub repository.

## Summary

**Claim.** The average of many bookmakers' odds is an accurate estimate of a football match's true probability, after a small margin. Betting where one bookmaker's odds beat that average by enough makes money. It did, in a backtest, in paper trading and with real money, until bookmakers limited the accounts.

**Method.**

- **The consensus.** For each result, p_cons = 1 / mean(odds) over 3 to 32 bookmakers. Across 479,440 historical matches, the real frequency fits p_cons − α, with α = 0.034, 0.057 and 0.037 for home, draw and away (R² ≥ 0.995).
- **The rule.** Bet a flat $50 when the best odds on offer exceed 1 / (p_cons − 0.05). The authors chose α = 0.05 by trying 0.01 to 0.1 on the same data.
- **Four phases.** Closing odds, 2005 to 2015. Odds collected 5 hours to 1 hour before kick-off, September 2015 to February 2016. Paper trading, March to April 2016. Real money, April to September 2016, placed by hand.
- **The benchmark.** A random bettor, 2,000 times, with the same number of bets and the same mix of results, at the best odds.

**Findings, as the source reports them.**

| Phase | Bets | Accuracy | Profit at $50 a bet | Return |
| --- | --- | --- | --- | --- |
| Closing odds, 2005–2015 | 56,435 | 44.4% | $98,865 | 3.5% |
| Odds before kick-off, 2015–2016 | 6,994 | 47.6% | $34,932 | 9.9% |
| Paper trading, 2016 | 407 | 44.5% | $1,128.50 | 5.5% |
| Real money, 2016 | 265 | 47.2% | $957.50 | 8.5% |
| Paper and real, together | 672 | 45.5% | $2,086 | 6.2% |

| Setting | Number | Value |
| --- | --- | --- |
| Closing odds, random bettor | mean return | −3.32% |
| The same | strategy's distance from the random mean | 10.82 SD |
| Paper and real money, random bettor | mean return | −0.7% |
| The same | strategy's distance from the random mean, p-value | 1.34 SD, 0.089 |
| Paper trading | odds already changed when checked | about 30% |

Bookmakers then limited stakes, for example to $1.25, $10.45 and $11.11, and one closed with 90 euro of the authors' money.

My recomputation agrees for four of the five returns. For real money, $957.50 over 265 bets of $50 is 7.2%, not 8.5%. The distances from the random mean follow from the reported means and standard deviations, and p = 0.089 is the one-sided normal tail at 1.35.

## Where the claims go beyond the evidence

**The live result isn't significant.** Paper and real money together give p = 0.089 against a random bettor. At these odds, one bet's return has a standard deviation of about 1.15. So 672 bets give a standard error of 4.4 percentage points on a 6.2% return. Detecting the backtest's 3.5% edge at two standard errors would take about 4,300 bets.

**The rule was tuned on the test data.** α and the calibration both come from the same 2005–2015 data as the backtest. The authors picked α = 0.05 as "optimal" from ten values in that sample.

**The tail probabilities come from a normal fit.** "Less than 1 in a billion" can't come from 2,000 simulations. The paper doesn't say it fitted a normal.

**The random bettor is a weak null.** It bets at the best price across bookmakers, so its mean return changes from −3.32% to +0.2% between data sets. A test against zero edge, or against the closing line, would say more.

**"Rigged" rests on anecdotes.** The paper shows four screenshots of limits. It doesn't count the accounts limited, give dates, or compare with losing bettors. The edge may also belong to soft bookmakers, not the market, and the paper gives no results by bookmaker.

**Inconsistencies.**

- The real-money return is 7.2% from the paper's own profit and bets, not 8.5%.
- Paper trading lasted "three months" in the text, and 6 weeks in Table 1 (6 March to 19 April 2016).
- The live benchmark uses "games from April 2015 to July 2015", but the trading took place in 2016.
- Limits started "a few weeks after" in one place and "a few months after" in another.

**Credit.** The authors publish their code and data. They state that closing odds are not tradable. About 30% of odds moved before a person could check them, and their operator missed about nine bets in ten. They show their live result only at p = 0.089.

## Use in this repo

**Forward tests of betting edges need thousands of bets.** At odds near 2.3, the standard error of the return is about 1.15 / √n. A 3% edge needs over 4,000 bets to show at two standard errors. RQ5 (#32) should state the number of bets that a paper trade needs, not the months. That number follows from the edge it claims and the odds it bets.

**Score the probabilities too.** The strategy's probabilities are p_cons − α. A proper score of those against the market's (`docs/literature/proper-scoring-rules.md`, #109) uses every match, not only the bets. It could reach significance much sooner.

**Closing line value is visible here.** The edge falls from 9.9% hours before kick-off to 3.5% at the close. The strategy bets on prices that move toward the consensus. Measuring the gap between the bet price and the closing price, for each bet, is RQ6's (#33) question.

**Paper trading can't model the counterparty.** The bookmakers limited the accounts that won. Paper trading on such venues will overstate the capacity of an edge. The cost model (#9) should hold each venue's limits and its treatment of winning accounts.

**Check that the best price was real.** One wrong bet365 price made most of a published profit on women's tennis. Our own counts for men's tennis are in [the review of that correction](not-feeling-the-buzz.md).

**Hold out the parameters.** The repo shouldn't copy α = 0.05. Any threshold should come from data before the test period, and the trial ledger (#7) should record the values tried.

**A question for the maintainer.** Take a betting or prediction-market strategy. Should the verdict (#12) require a minimum number of settled bets before it passes, rather than a minimum time?
