# Decomposing Crowd Wisdom: Calibration in Prediction Markets

**Citation.** Nam Anh Le (National Economics University, Vietnam). "Decomposing Crowd Wisdom: Domain-Specific Calibration Dynamics in Prediction Markets." Preprint, [arXiv:2602.19520](https://arxiv.org/abs/2602.19520), v2, 4 August 2026, stat.AP, "Revised manuscript". The first version appeared on 23 February 2026. No venue given, though the text answers reviewers. Code, the domain rules and the 216-cell calibration matrix are at [github.com/namanhzz/prediction-market-calibration](https://github.com/namanhzz/prediction-market-calibration). The data come from Becker's (2026) public collection, with checksums for the Polymarket snapshot. The paper states no funding.

**Status.** **Planned.** #8 lists the metrics that a strategy reports, and this paper gives a calibration measure for prediction-market prices by domain, horizon and trade size. The repo lists prediction markets as a market. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-27 from the arXiv v2 PDF, 33 pages, extracted with `pdftotext`. I read the main text, the limitations, the conclusion and the data statement in the author's own words, with Tables 1 to 9. I skimmed the appendix tables, and saw the figures only as captions. I didn't run the replication package. I checked Tables 2 and 7, the adjusted R², the recalibration example and the cross-platform ratios.

## Summary

**Claim.** A prediction-market price is a calibrated probability only in some settings. Calibration varies by domain, by time to resolution and by trade size. Political markets are the case that holds best: prices sit too close to 50%, on both Kalshi and Polymarket.

**Method.**

- **The data.** 64.7 million Kalshi trades on 210,608 binary contracts, July 2021 to December 2025. 288.7 million Polymarket trades on 218,000 resolved contracts from March 2023. Polymarket timestamps carry about 3 hours of noise, so the paper drops its two shortest horizons.
- **The measure.** A logistic recalibration of each trade's outcome on the logit of its price: logit P(y = 1) = a + b·logit(p). A slope b > 1 means underconfidence, with prices compressed toward 50%. b < 1 means prices too extreme. The fit weights trades by contracts. The paper keeps prices from 5c to 95c.
- **The grid.** Six domains, nine horizon bins from under 1 hour to over 1 month, and four trade-size bins. That makes 216 cells on Kalshi, each with at least 200 trades.
- **The decomposition.** An additive model of the 216 slopes, with a horizon term, a domain term, a size term and two interactions. That is 72 parameters. The paper checks it with a permutation null and cross-validation.
- **Uncertainty.** Event-clustered standard errors for each cell's slope, and cluster bootstraps for the trade-size effect. A Bayesian measurement-error model carries each cell's error into the decomposition.
- **Checks.** Isotonic and binned reliability curves, ECE and the Brier score's decomposition, all by domain.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Kalshi, 216 cells | decomposition R², in sample and leave-one-cell-out | 0.873 and 0.715 |
| The same | permutation null R², mean and 95th percentile | 0.329 and 0.406 |
| Bayesian model | share of slope variance that is structure, not noise | 45.6% [31%, 62%] |
| Horizon effect, mean across cells | slope from under 1 hour to over 1 month | 0.99 to 1.32 |
| Politics, Kalshi | slope range across horizons | 0.93 to 1.83 |
| Politics, Polymarket | mean slope over reliable horizons | 1.45 |
| Weather, Kalshi, within 48 hours | slope range | 0.69 to 0.97 |
| Politics, Kalshi: large against single-contract trades | slope gap and 95% intervals (trade, market, event) | +0.53: [0.29, 0.75], [0.14, 1.32], [0.12, 1.80] |
| Politics, Polymarket: the same | gap, cell level and market-clustered | +0.28 [0.03, 0.54] and +0.21 [−0.31, 1.12] |
| Politics, Kalshi | ECE | 0.117 |
| Other domains, Kalshi | ECE | 0.007 to 0.022 |
| Event-clustered against naive standard errors | ratio | about 50 |

I checked the arithmetic I could. Table 2's markets sum to 210,608. Table 7's components sum to 0.873, and the 72 parameters give an adjusted R² of 0.810, as stated. A 70c political price at slope 1.83 recalibrates to 0.825, the paper's "≈ 0.83".

## Where the claims go beyond the evidence

**The effective sample is events, not trades.** 353 million trades sound decisive, but trades of one contract share one outcome. The event-clustered errors are about 50 times the naive ones. Kalshi politics has only 850 event clusters. Once the Bayesian model accounts for this, about half the slope variation is estimation noise. The author states all of this, and it makes the 87.3% far less precise than it sounds.

**The decomposition fits the grid it explains.** A 72-parameter model on 216 cells explains 33% by chance, as the permutation null shows. Leave-one-cell-out R² is 0.715, but leave-one-domain and leave-one-size checks "perform poorly", in the author's words. So the model describes these cells and doesn't predict new ones.

**The price filter drops the tails.** Keeping 5c to 95c removes the contracts where Bürgi, Deng and Whelan (`kalshi-makers-takers.md`) find the largest favourite–longshot losses.

**No trading test.** The paper recalibrates prices, but never tests whether betting on the recalibrated probability makes money after fees and spreads. Calibration error and profit aren't the same thing.

**Inconsistencies in the text.**

- Section 6.4 says the Politics reliability term (0.024) is "five to fifteen times any other domain". The other domains are 0.001 or 0.000, so it is 24 times or more. The five-to-fifteen range fits the ECE ratios (5.3 to 16.7).
- Section 3.3 compares Polymarket "across the three comparable domains" with Kalshi: "3.4× more trades … from only 0.6× as many markets". Those ratios use all six Kalshi domains. Against Kalshi's same three domains, they are 4.0 and 0.9.
- Table 8's "Freq." column cites "Table 7", which has no domain intercepts.
- Section 3.2, "Definitions", is an empty heading. The definitions are in Table 1.
- For the Sports scale effect, the market-clustered interval [−0.03, 0.05] is narrower than the trade-level one [−0.07, 0.26]. Clustering usually widens an interval, and the paper doesn't explain this.

**Credit.** The revision adds what reviewers asked for: clustered errors, a measurement-error model, a permutation null and model-free checks. The author states that the results are descriptive, and that the cross-event covariance is not propagated. The code and data are public, and the paper pins the Polymarket snapshot by checksum.

## Use in this repo

**#8 can report calibration as slope and intercept.** For a strategy or model that outputs probabilities, the logistic recalibration a + b·logit(p) is a compact measure, with ECE and the Brier decomposition beside it. It complements the regression in Angelini and De Angelis (`football-betting-efficiency.md`) and the scoring rules in `proper-scoring-rules.md`.

**Cluster by event.** Any calibration statistic on market prices or on a strategy's forecasts must cluster by event, or its error will be about 50 times too small. The same holds for a betting strategy's returns: many bets on one event are one observation.

**Calibration depends on the horizon.** The same price means different things a day and a month before resolution. Page and Clemen (`prediction-market-calibration.md`) found the same pattern on Intrade. A prediction-market backtest must record when it observed each price, and compare like with like. That bears on RQ6 (#33), which needs prices at bet time and at close.

**Political prices are a candidate signal, not a result.** Prices compressed toward 50% suggest buying favourites in political markets. Before that becomes a strategy, it needs Kalshi's fees and taker fills (`kalshi-makers-takers.md`), event-level errors and an out-of-sample period. The paper's 850 political event clusters already show how few independent events there are.

**Nothing on paper trading.** The paper describes calibration over 2021 to 2025, and runs no forward test.

**A question for the maintainer.** Should #8 make the calibration slope with an event-clustered interval the standard calibration metric for probability-forecasting strategies, beside the Brier score?
