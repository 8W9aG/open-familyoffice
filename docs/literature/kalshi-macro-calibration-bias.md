# Calibration Bias in Kalshi Macroeconomic Prediction Markets

**Citation.** Seyedeh Fatemeh Hosseininasab and M.J. Shayegan (University of Science and Culture, Tehran). "Calibration Bias in Kalshi Macroeconomic Prediction Markets: A Cross-Market Study of Non-Persistence". SSRN [7771381](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7771381), 2026. The issue gives 11 December 2026 as the posting date, which I could not check. Preprint, no venue given. The code and some results are in the first author's repository, [fatemeh231/kalshi-cpi-ml-thesis](https://github.com/fatemeh231/kalshi-cpi-ml-thesis), under the MIT licence. The README states no specific grant and no competing interests. The authors used an AI assistant (Z.ai) for method discussion, debugging, interpretation and drafting.

**Status.** **Planned.** #3626 tests the question that the paper leaves open: a constant bias by price range, with errors clustered by release. #2144 would add that clustering to the harness.

**Read.** Read on 2026-12-19 by a model (Claude), from the repository at commit `728e10c`. **I did not read the paper itself**, because SSRN refuses automated fetches. I read the README in full, and the result files. I also read the scripts for the panel, the corrections, the walk-forward test, the backtest, the AR(1) model and the leakage simulation. I did not run the authors' code. The repository lacks the final price panels, the per-market bias tables and the manuscript that its README lists. So the paper may answer some of the points below.

## Summary

**Claim.** Kalshi's CPI and GDP prices show calibration bias in sample. The bias doesn't persist from release to release, so no correction learned from past releases improves later prices.

**Method.**

- **The contracts.** Four Kalshi series: CPI year over year (KXCPIYOY), CPI month over month (KXCPI), core CPI (KXCPICORE) and GDP (KXGDP). They give 181 releases from January 2022 to August 2026.
- **The prices.** The close of the daily candle nearest to 30, 14, 7, 3 and 1 days, and 1 hour, before the close. The search widens to 3 days when no candle is near. That gives 6,980 prices.
- **The bias.** In each 10c price bucket, the share of contracts that paid yes less the mean price.
- **The split.** Releases to 2024 train, and releases from 2025 test.
- **The corrections.** Each one adds a bucket's past bias to the price:
  - *Static:* the training bias, set to zero when it is under 6 points or has fewer than 20 prices.
  - *Empirical Bayes:* the training bias, shrunk towards zero.
  - *Walk-forward:* the bias from all releases before the one tested.
  - *AR(1):* a regression of each bucket's bias on its bias at the release before.
- **The measures.** The Brier score, with a bootstrap over releases. A backtest trades when the correction moves the price by more than an edge of 3 to 10 points. It charges a flat 1c to 3c.

**Findings, as the source reports them.** The numbers come from the result files. Those marked † are only in the README.

| Market | Releases, train and test | Market's Brier score | Static correction | Empirical Bayes | Mean AR(1) coefficient |
| --- | --- | --- | --- | --- | --- |
| CPI year over year | 26 and 20 | 0.0639 | −0.8% | −1.5% | +0.094 |
| CPI month over month | 43 and 20 | 0.0689 | −1.5% | −3.1% | −0.038 |
| Core CPI | 31 and 20 | 0.0994 | −14.2% | −16.0% | +0.054 |
| GDP | 14 and 7 | 0.1154 | −11.2% | −12.4% | +0.020 |

A negative change means that the correction made the score worse. More results:

| Result | Value |
| --- | --- |
| Largest bucket bias in sample † | 0.27 |
| Buckets with a significant AR(1) coefficient | 1 of 40 |
| Walk-forward: share of releases that the correction helped † | 25% to 65% |
| Correlation of training and test bias, by market † | −0.045, −0.428, −0.651, −0.253 |
| Backtest at a 5-point edge and 2c of cost, CPI year over year | +11.62 a contract unit, 164 trades in 20 releases |
| The same, CPI month over month, core CPI and GDP | −4.42, −17.40, −9.87 |

## Where the claims go beyond the evidence

**The AR(1) test can't see a constant bias.** The README calls the test "formal proof" of non-persistence. But the regression has an intercept, and a bias that never changes goes there. Its coefficient is then zero. The test shows only that a release's deviation from the mean doesn't predict the next one.

**The authors' own file suggests that some bias is constant.** The file gives each bucket's mean bias, its deviation and its count. I worked out the t-statistics of the means from those:

| Yes price 20c to 30c | Releases | Mean bias | t |
| --- | --- | --- | --- |
| CPI year over year | 30 | −0.158 | −4.1 |
| CPI month over month | 28 | −0.080 | −1.2 |
| Core CPI | 28 | −0.125 | −2.1 |
| GDP | 13 | −0.136 | −2.3 |

The mean is negative in 32 of the 40 buckets, so yes contracts tended to cost too much. Five buckets have a t below −1.96, and none has one above 1.96. This is a weak result, not a finding:

- I chose the range after seeing the data.
- The three CPI series share their months.
- The errors are skewed, because cheap contracts seldom win. The largest t, −5.4 for core CPI under 10c, comes from a bucket where yes almost never won.

**The test has little power.** One release's bias in a middle bucket has a deviation of 0.39 to 0.53, because a contract pays 0 or 1. The coefficients' standard errors are 0.14 to 0.32. Suppose that the true bias moved with a deviation of 0.10 and persisted perfectly. The measured coefficient would still be only about 0.05.

**The Fed market is missing from the README.** The scripts also ran the Fed series, and the summary file holds its result. The correction improved its Brier score by 42.6%. That market's raw score was 0.440, worse than the 0.25 that a constant 50% earns. So the panel probably has an error in its prices or its outcomes. The README says that all corrections failed, and doesn't mention this run.

**The leakage warning isn't supported by its simulation.** The README says that a split by observation date inflates the improvement by 4% to 5%. The authors' simulation of 50 panels gives −2.41% for the clean split and −2.30% for the leaky one. The difference is 0.11 points. The advice to split by release is still right.

**The shrinkage hardly shrinks.** The empirical Bayes script sets the prior variance to 0.5, a deviation of 71 points for a bias. So it applies nearly the full training bias. It is not a separate test of shrinkage.

**One market's backtest made money.** CPI year over year was positive in all 12 settings of edge and cost. The other three lost in all 36. The README says only that there is no consistent profit.

**The trades are not independent, and the costs are not Kalshi's.** One contract can enter up to six times, once for each horizon. The fill is a candle's close, with no check that anyone would trade there. The cost is flat, not Kalshi's 0.07·p(1 − p).

**The "1 hour" price is often the "1 day" price.** The candles are daily. In an earlier panel in the repository, the two horizons used the same candle for 225 of 519 contracts.

**The code as published doesn't produce the data.** The download script computes a price but never stores it in the variable that it saves. So it writes no rows. The README also gives −1.2% to −14.4% for empirical Bayes, where the file gives −1.5% to −16.0%.

**Strong-form efficiency doesn't follow.** The README concludes it from failed bucket corrections. Strong form means that prices hold private information too, which the study doesn't test.

**Credit.** The authors publish a null result with their result files. They split by release, bootstrap over releases, and warn others about a split that they first got wrong.

## Use in this repo

**The contracts overlap in part.** The repo's `KALSHI-CPI` is KXCPI and `KALSHI-GDP` is KXGDP. It doesn't hold the year-over-year or core CPI series. The paper's study has no payrolls result, and its Fed result is suspect. The repo reads each trade, not a daily candle, and fills an order only at a later trade.

| Rules | Price range and side | Days to the close | Paper's horizons inside the window |
| --- | --- | --- | --- |
| `kalshi-macro-favourites` | yes at 85c to 97c, or no when yes is 3c to 15c | 0 to 7 | 7, 3, 1 day, 1 hour |
| `kalshi-gdp-favourites` and its maker | the same | 0 to 21 | 14, 7, 3, 1 day, 1 hour |
| `kalshi-gdp-far-favourites` | yes at 80c to 95c, or no when yes is 5c to 20c | 21 to 100 | 30 days |
| `kalshi-macro-yes-optimism-fade` and its maker | no when yes is 30c to 70c | 0 to 30 | all six |
| `kalshi-macro-yes-optimism-early-maker` | the same | 7 to 30 | 30, 14, 7 days |
| `kalshi-cpi-base-rate` | either side at 15c to 85c, from past CPI | 0 to 30 | all six |

**The non-persistence result doesn't reach these rules.** A rule that always buys the favourite bets on a constant bias, with a range fixed before the test. It learns nothing from the last release. The AR(1) result says nothing about it, as the first point above explains. The failed static correction is closer evidence, because it carries a bias from one period to the next. `kalshi-cpi-base-rate` doesn't trade a price bias at all. It compares the price with past changes of the CPI.

**The harness had already rejected all eight.** The records run from July 2021 to December 2026, after fees and tax:

| Rule | DSR, against 0.95 | Orders filled |
| --- | --- | --- |
| `kalshi-macro-favourites` | 0.068 | 413 of 2,475 |
| `kalshi-cpi-base-rate` | 0.208 | 204 of 2,847 |
| `kalshi-gdp-favourites` | 0.349 | 117 of 1,742 |
| `kalshi-gdp-far-favourites` | 0.155 | 151 of 5,036 |
| `kalshi-gdp-favourites-maker` | 0.281 | 98 of 1,742 |
| `kalshi-macro-yes-optimism-fade` | 0.746 | 416 of 7,081 |
| `kalshi-macro-yes-optimism-maker` | 0.472 | 420 of 7,074 |
| `kalshi-macro-yes-optimism-early-maker` | 0.793 | 389 of 5,525 |

StepM rejected none of them against zero. So the repo agrees with the paper on the practical point: no tested price range pays after costs. The optimism rules come closest. They sell yes, which is the side that the paper's negative means favour.

**Would our checks catch the paper's failure?** Yes for these rules, and by a different route. Their ranges come from earlier papers, so there is no training bias to overfit. The DSR counts each family's trials, and the fees and the fills are real. Two gaps remain:

- **Clustering.** The harness doesn't group contracts by release, so it can overstate the evidence from one CPI print. #2144 holds this, and I added the paper's case there.
- **A rule that learns a bias.** If a rule ever fits its correction to past contracts, the split must be by release. `kalshi-contract-efficiency.md` shows the same error with market-level folds.

**A range that no rule covers.** No rule sells yes on price alone from 20c to 30c in these markets. The favourites rules stop at 15c or 20c, and the optimism rules start at 30c. #3626 tests this range with clustered errors. Only releases after the paper's sample count as out of sample.

**The open reviews.** #2236 finds that grouping contracts by event changes the sign of the longshot result on Polymarket. #2237 finds no significant gain from recalibration in weather markets. This paper's static result agrees with the second.

**How to make it testable.** The method is already a formula. The repo's form of it is a bias by price range and days to the close, with errors clustered by release and Kalshi's own fee.
