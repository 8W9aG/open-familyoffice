# Four monthly Kalshi rules under hierarchical risk parity

Draw `draw-1203153853`: an explore draw for a monthly portfolio in the prediction markets market, with `hrp` weighting and `kalshi-momentum` among the suggested strategies. This thesis is committed before any test.

## In brief

- **Claim:** Four Kalshi rules that take four different mispricings give a higher Sharpe ratio over cash together than the best of them alone.
- **Rule:** Hold the four monthly Kalshi strategies, weighted by hierarchical risk parity over 250 days, with monthly rebalancing.
- **Result:** Sharpe −0.33 and +3.0% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 2.9%; rejected.

## The claim

A portfolio of the four monthly Kalshi strategies in the registry, weighted by hierarchical risk parity, has a higher Sharpe ratio over cash than each of the four alone on the same days:

- `kalshi-momentum`: after a week's move of 15c or more in a Fed, CPI or payrolls market that closes within 30 days, it buys the side that rose.
- `kalshi-taker-flow-fade`: after a week in which 85% or more of the takers' contracts bought one side of such a market, it buys the other side.
- `kalshi-macro-favourites`: in a CPI or payrolls market that closes within 7 days, it buys the side priced from 85c to 97c.
- `kalshi-strike-ladder-arbitrage`: when a higher "above" strike of one event trades 5c or more dearer than a lower one, it buys yes on the lower strike and no on the higher one.

Each strategy stakes 2% of its sleeve on each order, as a taker who pays Kalshi's fee, and holds each contract to its payout. Its idle cash earns the bill rate.

## The mechanism

- **Four different mispricings.** The rules rest on four different errors: underreaction to news (Ottaviani and Sørensen 2015), a premium that takers pay (Bürgi, Deng and Whelan 2025), the favourite–longshot bias (the same paper), and broken no-arbitrage bounds across strikes (Saguillo et al. 2025). Each error comes from a different group of traders, so the sleeves' excess returns should have low correlations.
- **Two rules take opposite sides of one move.** After a one-sided week, the momentum rule often buys the side that the takers bought, and the fade rule buys the other side. Where the move was news, momentum wins and the fade loses; where it was a crowd that paid too much, the fade wins. So these two sleeves should have a negative correlation, and a mix of them should lose less in each kind of week than one of them alone.
- **The sleeves are mostly cash.** Each order stakes 2%, and most days have no order. So most of each sleeve's spread comes from a few settled positions. Hierarchical risk parity (López de Prado 2016) puts the two sleeves with a negative correlation into different clusters, and gives each cluster capital in inverse proportion to its variance, without the inverse of a covariance matrix that four sparse series estimate badly.

Who loses: the traders whose errors each rule takes: those who bet against news, takers who crowd one side, longshot buyers, and those who price one strike of a ladder without the others.

## The sources

- López de Prado, M. (2016). Building diversified portfolios that outperform out of sample. *Journal of Portfolio Management* 42(4), 59–69 (`docs/literature/hierarchical-risk-parity.md`). The weighting.
- Bürgi, C., Deng, W. and Whelan, K. (2025). Makers and Takers: The Economics of the Kalshi Prediction Market. UCD WP25/19 (`docs/literature/kalshi-makers-takers.md`). The fade and the favourites sleeves.
- Ottaviani, M. and Sørensen, P. N. (2015). Price reaction to information with heterogeneous beliefs and wealth effects. *American Economic Review* 105(1), 1–34. The momentum sleeve.
- Saguillo, O., Ghafouri, V., Kiffer, L. and Suarez-Tangil, G. (2025). Unravelling the probabilistic forest: arbitrage in prediction markets. arXiv:2508.03474 (`docs/literature/prediction-market-arbitrage.md`). The ladder sleeve.

None of these sources gives a rule for this mix of four rules, so the spec has no `source`, and the backtest has no split at a source's date.

**A selection to declare.** The registry has eight Kalshi strategies. Four are monthly, and I take all four, so the choice of members does not depend on their results. I know each member's result alone, from its write-up: all four are `rejected`, with Sharpe ratios of +0.07 (momentum), +0.40 (fade), −0.63 (favourites) and +0.00 (ladder), from 2021 to 2026. I did not compute their correlations before this thesis. This test is not out of sample.

## The exact rule

- Holdings: `kalshi-momentum`, `kalshi-taker-flow-fade`, `kalshi-macro-favourites` and `kalshi-strike-ladder-arbitrage`, each with the parameters of its registered spec. Each runs alone through the contract replay, into its sleeve's daily returns.
- Weighting: `hrp`, over each sleeve's last 250 daily returns less the bill rate (`window: 250`, about one year). A sleeve with no spread in the window gets weight 0; with no spread anywhere, the weights are equal.
- Horizon: `monthly`, the horizon of the four holdings, so the weights are set at the first day of each month and drift between.
- Benchmark: cash (`DTB3`), and each sleeve alone on the portfolio's calendar.

## The result expected, and what refutes it

Expected: a correlation of the momentum and fade sleeves' daily excess returns below 0; correlations of the other pairs between −0.2 and +0.2; a Sharpe ratio over cash for the portfolio between +0.2 and +0.5, above that of each sleeve alone on the same days; and a maximum drawdown smaller than that of `kalshi-momentum` alone (20.5%). Because the members are rejected alone, I expect the portfolio's verdict to be `rejected` too.

Refuted if the portfolio's Sharpe ratio over cash is not higher than that of the best sleeve alone on the same days. The mechanism is also refuted if the momentum and fade sleeves' excess returns have a correlation of 0 or more.

## The result

The test: `scripts/backtest_portfolios.py --betting kalshi-monthly-four-rules-hrp`, which runs `betting_portfolios.evaluate_contracts`. Each strategy runs alone through the contract replay on Kalshi's Fed, CPI and payrolls contracts, and the four runs are sleeves of one bankroll. The run is from 2021-07-02 to 2026-12-03: 1,981 daily periods, 5.4 years. Idle cash earns `DTB3`. Each fill pays Kalshi's taker fee. Before this test, the harness could not evaluate a portfolio of contract strategies. #1721 added that, with tests of each new path, and merged first.

**Verdict label: rejected.** The look-ahead oracle passed. The **deflated Sharpe ratio** failed (**DSR 0.215** against 0.95, over 1 trial). **StepM** did not reject zero alpha. **Excess over cash** failed: the mean excess is **−0.000019** a period. **Position** failed: the mean gross exposure is **0.44%**, under the least of 1%, so the returns are mostly the bill rate. The sleeves filled 1,141 orders.

| Net, 2021-07-02 to 2026-12-03 | Total | A year | Sharpe over cash | Max drawdown | Mean HRP weight |
| --- | --- | --- | --- | --- | --- |
| **`kalshi-monthly-four-rules-hrp`** | **+17.4%** | **+3.0%** | **−0.33** | **−2.9%** | |
| `kalshi-taker-flow-fade` alone | +32.8% | +5.4% | +0.40 | −3.6% | 0.15 |
| `kalshi-momentum` alone | +23.4% | +4.0% | +0.07 | −20.5% | 0.09 |
| `kalshi-strike-ladder-arbitrage` alone | +21.8% | +3.7% | +0.00 | −3.3% | 0.48 |
| `kalshi-macro-favourites` alone | +8.8% | +1.6% | −0.63 | −9.1% | 0.29 |
| Equal weights, rebalanced each day (a reference, not a trial) | +22.1% | +3.8% | +0.02 | −5.2% | 0.25 each |
| Cash (`DTB3`) | +22.0% | +3.7% | — | 0.0% | |

I computed the rows from the record's daily series: the portfolio's net returns, each sleeve's returns alone on the same days, and the bill rate. The Sharpe ratios are of the returns less the bill rate, annualised with the square root of 365.4 periods a year, because the replay has a period for each calendar day. The equal-weight row is a check that I computed from the same series. It is not a trial, and it is not in the ledger.

Correlations of the sleeves' daily returns less the bill rate:

| | momentum | fade | favourites | ladder |
| --- | --- | --- | --- | --- |
| momentum | 1 | −0.13 | +0.30 | +0.17 |
| fade | | 1 | −0.20 | −0.07 |
| favourites | | | 1 | +0.01 |

**The thesis is refuted.** The portfolio's Sharpe ratio over cash, −0.33, is lower than that of each sleeve but the favourites sleeve. It is far below the fade sleeve's +0.40. The portfolio also earned less than cash (+3.0% a year against +3.7%). The favourites sleeve did too, and the ladder sleeve earned about the bill rate. The mechanism held in part. The momentum and fade sleeves have a correlation of −0.13, below 0, as the thesis expected. But the momentum and favourites sleeves have a correlation of +0.30, outside the band from −0.2 to +0.2 that the thesis expected. Both rules can buy the side whose price rose in a CPI or payrolls market near its close. That may cause the correlation, but I did not test it.

**Why the mix lost: hierarchical risk parity on sleeves that are mostly cash.** HRP weighs each cluster by the inverse of its variance. A sleeve that placed no order in the 250-day window has a variance of 0, so it gets weight 0. A sleeve that placed only a few small orders has a very small variance, so it gets almost all of the capital. The ladder sleeve shows both. It had weight 0 from January to May 2023, because it filled no order in the window. Then, from June 2023, after a few fills, it had 83% to 100% of the capital. In those months the ladder sleeve earned about the bill rate, and the capital that HRP moved away from the other sleeves missed their gains. In 2023 the other three sleeves earned +3.4% to +12.1%, and the portfolio earned +4.5%, against bills' +5.3%. In January 2023, HRP had 45% in the fade sleeve, which lost 2.45% that month. So the weights follow the sparse sleeves' recent quiet, not their risk. The equal-weight reference, which reads no variance, earned about the bill rate (+0.02). As DeMiguel, Garlappi and Uppal (2009) find for estimated weights, it did better than the estimated weights here.

## What it did without

- **No order book.** Each sleeve fills only at later trades in which a taker bought the same side, as in each strategy's own write-up. Many orders find no fill, and that keeps each sleeve's exposure small.
- **A short sample.** Kalshi's Fed, CPI and payrolls markets start in 2021, so the run has 5.4 years. The 250-day window means the first year's weights read less than a full window.
- **No `source` split.** No source gives a rule for this mix, so the run has no span after a source's date.
- **The weighting.** A variance window over sleeves that are mostly cash is not a measure of their risk. A weighting by each sleeve's money at risk, such as its open positions' cost, could use the same idea without this flaw. That would be a new trial in a new family, so I did not test it here.

The datasets that would make each sleeve better are under `wanted` in each strategy's spec (Kalshi's historical order book, the Cleveland Fed's inflation nowcast, and the economists' consensus forecasts). This portfolio needs no dataset of its own, so its spec has no `wanted`.

## Literature issues opened

None. The thesis cites López de Prado (2016), Bürgi, Deng and Whelan (2025), and Saguillo et al. (2025), which `docs/literature/` reviews. It cites Ottaviani and Sørensen (2015), which the open issue #1682 covers. It also cites DeMiguel, Garlappi and Uppal (2009), which `docs/literature/optimal-versus-naive-diversification.md` reviews.
