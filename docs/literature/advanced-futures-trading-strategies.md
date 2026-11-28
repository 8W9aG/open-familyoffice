# Advanced Futures Trading Strategies

**Citation.** Robert Carver. *Advanced Futures Trading Strategies: 30 fully tested strategies for multiple trading styles and time frames*. Harriman House, 2023. Hardback ISBN 978-0-85719-968-3, ebook ISBN 978-0-85719-969-0. Carver worked at Barclays and at Man AHL, left the industry in 2013, and trades his own account by the book's methods. The book states no funding or conflict. Its code is on the book's website as spreadsheets and "snippets of Python code". The text read doesn't name pysystemtrade, his open-source system.

**Status.** **Planned.** The repo has no futures yet: `costs.py` has no futures venue, and #241 and #242 are the fetchers. When futures come, the book gives their cost model, roll rule and sizing, and a set of strategies that were tested with little fitting.

**Read.** Read on 2026-11-28 from an ebook PDF that the maintainer supplied, 703 pages with a text layer. Four subagents read the text in full, one quarter each. The equations are images, so the text has the prose around them but not the formulas. I checked the main quotes against the text. The figures weren't read.

## Summary

**Claim.** Thirty futures strategies, built up from buy-and-hold with risk scaling, through trend and carry, to relative value and fast mean reversion. Each is tested on about 100 instruments after costs. Diversification across instruments and rules does more than any single clever rule.

**Method.**

- **Data.** The "Jumbo" portfolio of 102 instruments in seven asset classes, some with over 50 years of daily closes. Prices are back-adjusted by the "Panama method", and the series are excess returns.
- **Costs.** Commission plus half the spread per contract, in units of Sharpe ratio per trade. Each roll is charged twice. An instrument or rule is dropped if its costs exceed a third of its likely Sharpe ratio before costs, the "trading speed limit".
- **Sizing.** A risk target, typically 20% a year, and a volatility estimate that blends a 32-day EWMA (weight 0.7) with a long-run average (0.3). Positions are scaled by forecast strength, with buffering to save costs.
- **Forecasts.** Each forecast is scaled to an average absolute value of 10 and capped at 20. Scalars are pooled across instruments. Weights are set by hand: equal within a style, then across rules, after the costly variants are dropped.
- **Benchmark.** Strategy 11, trend and carry at 60:40.

**Findings, as the source reports them.** The Jumbo portfolio, after costs, at a 20% risk target.

| Setting | Number | Value |
| --- | --- | --- |
| Strategy 1, buy and hold, S&P 500 micro, 41 years | Sharpe ratio, skew | 0.31, −1.37 |
| Strategy 4, risk-scaled buy and hold, all instruments | Sharpe ratio | 0.85 |
| Strategy 9, six trend speeds | Sharpe ratio, skew | 1.14, 0.98 |
| Strategy 10, carry | Sharpe ratio, skew | 0.94, 0.41 |
| Trend against carry | correlation | 0.36 |
| Strategy 11, trend and carry at 60:40 | Sharpe ratio, mean, average drawdown | 1.27, 26.5%, −8.9% |
| Strategy 24, skew, added at 20% to strategy 11 | Sharpe ratio | 1.38 |
| Strategy 25, dynamic optimisation, $500k, against the full portfolio | Sharpe ratio | 1.22, against 1.27 |
| Strategy 27, safer mean reversion, hourly data from 2013 | Sharpe ratio | 2.14 |
| Spreads, US bond curve, trend on 10 spreads | Sharpe ratio | −0.12 to 0.40, against 0.30 to 0.64 outright |

## Where the claims go beyond the evidence

**The additions are inside their own error.** Strategy 11's Sharpe ratio is 1.27. Over 40 years, the book's own formula, √((1 + SR²/2)/N), gives a standard error of about 0.21. Most later strategies change it by 0.02 to 0.11. The book notes that highly correlated returns make a small difference significant, and that holds for a paired test. But it gives no count of the variants tried. Each part adds rules to the same portfolio and keeps those that help, so the final mix is chosen in sample.

**Some fits are in sample, and the book says so.** The risk scaling of strategy 2 uses the full-sample volatility, "a forward looking in-sample estimate and hence cheating". The value weights are "in sample fitting, and this argument would be correct". The volatility multiplier of strategy 27 "was added later". The costs before recent years come from scaling today's costs by volatility, and the book warns to "be very distrustful of historical trading costs".

**Survivorship in the instruments.** The Jumbo set excludes delisted contracts and those that no longer meet the liquidity rules. The book concedes that "all my statistics are subject to … survivorship bias", and argues that it matters less for futures. Only 22 instruments have data in the early 1980s, so the early years test a much smaller portfolio.

**A Sharpe ratio over two from less than ten years.** Strategy 27's 2.14 rests on hourly data from 2013. The author says: "I do not trust a backtested Sharpe ratio over two."

**Small inconsistencies.** The liquidity rule is $1.25m a day in one place and $1.5m in another. One chapter numbers dynamic optimisation as strategy 24 or 26, against 25 elsewhere. Table 113's caption says "acceleration" for the skew strategy.

**Credit.** The book sets most parameters in advance and says when it doesn't. It pools scalars and correlations across instruments, and weights by diversification, not by backtested Sharpe ratios, because "correlations are more predictable than SRs". It tests the ratio of its moving averages on artificial data "to avoid potential in sample fitting". It reports the strategies that fail, such as value, the spreads and most calendar trades. It gives the standard error of a Sharpe ratio and draws its error bars.

## Use in this repo

**The Sharpe error is the same.** `metrics.sharpe` reports Lo's error, √((1 + SR²/2)/T), which is the book's formula. The book's differences between strategies should go through the repo's paired test (`sharpe_test.py`), which allows for their correlation.

**Costs in units of Sharpe ratio are a useful check.** The harness charges costs in currency (`costs.py`). The book's speed limit, costs at most a third of the Sharpe ratio before costs, would be a check in the verdict. It catches a strategy that trades too fast for its instrument before a backtest flatters it. #391 adds a futures venue with the book's cost per contract and its double charge for each roll.

**Pool parameters across instruments.** The book's main guard against overfitting is one parameter set for all instruments, with weights set by hand. The trial ledger (`trials.py`) counts each variant, and pooling keeps that count small. A futures strategy in the registry should take the book's preset parameters, not fit its own.

**The roll and back-adjustment for futures data.** The Panama method subtracts the gap at each roll from all earlier prices. That keeps returns intact but makes old price levels meaningless, and it can make them negative. A feature that uses price levels, such as a threshold in points, would break on such a series. The rolls are set in advance, before first notice and away from the front contract for some markets. The fetchers (#241, #242) should store each contract, and build the adjusted series from them.

**Trend is long skew, carry is short.** Trend's skew is positive at monthly horizons and carry's is negative for a single instrument. Across many instruments, carry's skew becomes positive, because "bad skew events are mostly uncorrelated across assets". The harness's skew and tail reports (#8) should be read at the strategy's holding horizon, not only daily.

**Kelly as a ceiling.** The book sets the risk target as the lowest of four limits, half Kelly among them. For the S&P 500 the empirical optimum was below the theoretical Kelly, because of negative skew. That agrees with the Kelly reviews and soundness check M8.
