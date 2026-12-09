# Gold after a stock shock, and stocks and Treasuries before the Fed, under hierarchical risk parity

Draw `draw-1209121928`: an explore draw for an hourly portfolio in the commodities market. This thesis was written before any test.

The draw suggested `crude-overnight-uso`, `crypto-faber-10m`, `index-futures-vix-spike`, `pead-sp100-next-announcement`, `spy-intraday-momentum-confirm` and `usdjpy-gotobi-tokyo-fix`, with `hrp` weighting. The portfolio keeps the suggested weighting. It doesn't hold the suggested strategies:

- `crude-overnight-uso` is the only suggestion in commodities at the hourly horizon. Its own run lost 98.6% a year from 2006 to 2026, with a drawdown of 100%. A clock weighting (below) gives it the whole book in each hour that it holds, so it would decide the book's result alone.
- `crypto-faber-10m` is monthly, `index-futures-vix-spike` weekly and `pead-sp100-next-announcement` daily. They hold for days or weeks, so they would not share the book by the hour.
- `spy-intraday-momentum-confirm` and `usdjpy-gotobi-tokyo-fix` are hourly, but neither holds around an event that the other sleeves hold around.

The two earlier hourly commodities portfolios, `commodities-hourly-minvar` and `commodities-hourly-pair-overnight-equal`, hold only gold and silver rules. On the long history (2004 to 2026) the second lost 13% a year. This portfolio is the first hourly commodities portfolio with sleeves in other markets.

## In brief

- **Claim:** Gold after a stock shock, and stocks and Treasuries before the Fed, held by the hour under HRP, beat the best of the three alone.
- **Rule:** Hold `gld-flight-after-spy-shock-hourly`, `pre-fomc-drift-hourly` and `fomc-window-tlt`, weighted by hierarchical risk parity over 140 hourly bars.
- **Result:** Sharpe -0.16 against buy and hold's +0.40 from 2000 to 2026, with a drawdown of 38% against 56%; rejected.

## The claim

Three hourly rules that each hold one asset around one kind of event, gold after a large hourly fall in stocks, stocks before each FOMC statement and long-term Treasuries around it, give one book whose Sharpe ratio over bills is higher than the best member's alone.

## The mechanism

Each rule holds bills most of the time, and an asset only around its event:

- `gld-flight-after-spy-shock-hourly` holds GLD for the 7 hourly bars after an hourly SPY return below −2 standard deviations of its last 140 bars. It is in the market about 18% of the hours.
- `pre-fomc-drift-hourly` holds SPY from about 24 hours before each scheduled FOMC statement to the close of the 12:30 New York bar on its day. It is in the market about 2% of the hours.
- `fomc-window-tlt` holds TLT from 24 hours before each scheduled FOMC statement to 24 hours after it. It is in the market about 6% of the hours.

The portfolio harness reads each sleeve's spread from its holdings now, applied to the trailing window of closes (`portfolio_weights.book_returns`). A sleeve that holds only bills now has spread 0, so it gets weight 0. So the weighting acts as a clock: the sleeve that holds now gets the whole book (`commodities-hourly-minvar`, `futures-hourly-clock-hrp`). On the day before a statement, SPY and TLT are held together, and HRP splits the book between them by the inverse of each one's variance. Stocks and long Treasuries have had a low or negative correlation for most of the sample, so the split is a diversified pair, not one bet. When a stock shock comes in an FOMC window, GLD joins them.

Who loses: the counterparties of each member's edge, if it has one. Lucca and Moench (2015) find that stocks rise before the statement, which they read as a premium that investors pay to hold risk into the news. Hillenbrand (2025) finds that long-term yields fall in the days around FOMC meetings. Baur and Kuck (2020) find that gold keeps rising after an extreme fall in stocks, as investors move money to it with a lag. This portfolio adds no edge of its own. It uses the capital that each sleeve leaves in bills for the other sleeves' events.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: "Building Diversified Portfolios that Outperform Out-of-Sample", *The Journal of Portfolio Management* 42(4). Its tests are on simulated returns, so it states no sample end. It was published in 2016. The members' data start before it, so this is not an out-of-sample split for the weighting, and the spec has no `source`.
- The members' sources, as their specs give them:
  - Lucca and Moench (2015) for `pre-fomc-drift-hourly`: sample end 2011-03-31, published 2015.
  - Hillenbrand (2025) for `fomc-window-tlt`: sample end 2021, published 2025.
  - Baur and Kuck (2020) for `gld-flight-after-spy-shock-hourly`: sample end 2018, published 2020.
- `commodities-hourly-minvar` and `futures-hourly-clock-hrp`, for the clock effect of a windowed weighting.
- The three members' own recorded runs, on Alpha Vantage's hourly bars (`backtests/<id>.json`). I read them before I wrote this thesis, so the choice of members is not blind to their results:
  - `gld-flight-after-spy-shock-hourly`, 2004 to 2026: −1.5% a year, Sharpe ratio over bills −0.36, drawdown 48%; rejected.
  - `pre-fomc-drift-hourly`, 2000 to 2026: +3.8% a year, Sharpe ratio over bills +0.76, drawdown 4.9%; paper trade.
  - `fomc-window-tlt`, 2002 to 2026: +3.0% a year, Sharpe ratio over bills +0.31, drawdown 15%; rejected.

## The exact rule

- Strategies: `gld-flight-after-spy-shock-hourly`, `pre-fomc-drift-hourly` and `fomc-window-tlt`, each run with its own parameters and tickers. `fomc-window-tlt` is the first unit of its family, not the revision with the best result.
- Weighting: `hrp`, with `window: 140`. 140 hourly bars are 20 sessions of 7 bars on the US ETF grid, the same window as `commodities-hourly-minvar`. HRP reads each sleeve's book returns over the last 140 bars from its holdings now, from closes before now only.
- A sleeve that holds only bills now has weight 0. When no sleeve holds, the weights are equal, and each sleeve holds bills.
- Rebalance: at each hourly bar, by the portfolio harness. Overlapping orders are netted before costs.
- Costs: Interactive Brokers' US stock commission and half of each ETF's spread, the quoted spread from its `since` date and the range estimate before it. Idle cash earns the three-month bill rate (`DTB3`). UK tax applies.
- Benchmark: the harness's default for a portfolio, 1/N of the members' traded tickers (GLD, SPY and TLT) bought and held.

## The result expected, and what refutes it

Expected: a Sharpe ratio over bills below that of `pre-fomc-drift-hourly` (+0.76). The gold sleeve holds about 18% of the hours and loses after costs, and the clock puts the whole book on it in those hours. The two FOMC sleeves hold together for only about 6% of the hours. So the book's risk comes mostly from the gold sleeve, and its gain mostly from the FOMC sleeves. Most likely, the portfolio is rejected.

Refuted if the portfolio's Sharpe ratio over bills is at or below the best member's Sharpe ratio over bills on the same bars. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over the benchmark after costs is above 0.

## The result

The test: `scripts/backtest_portfolios.py --only gold-shock-fomc-hourly-hrp`, which runs `portfolios.evaluate_portfolio` once, on Alpha Vantage's hourly bars for GLD, SPY and TLT, the macro calendar's FOMC statement dates, and FRED's `DTB3` for idle cash. The run has 47,350 hourly bars from 2000-01-03 to 2026-12-03, about 27 years. Fills pay Interactive Brokers' US stock commission and half of each ETF's spread. UK tax applies. The benchmark is 1/N of GLD, SPY and TLT, bought and held.

The first run stopped in the inverse-volatility stress report, because the local portfolio store had no hourly TLT bars ("'TLT' has no closes in the market"). I copied `fomc-window-tlt`'s cached TLT and AGG hourly files into the store, and ran it again. The record is from the second run.

**Verdict label: rejected.** The thesis did not hold: the book's Sharpe ratio over bills is below each FOMC member's, as expected.

| | Portfolio (net) | Buy and hold (1/N) | Bills (`DTB3`) |
| --- | --- | --- | --- |
| A year | +0.4% | +7.8% | +2.0% |
| Sharpe ratio | −0.16 | +0.40 | |
| Max drawdown | −38% | −56% | 0% |

The members alone, on the same 47,350 bars (`members` in the record), after costs:

| Member | A year | Sharpe ratio over bills | Max drawdown |
| --- | --- | --- | --- |
| `gld-flight-after-spy-shock-hourly` | −0.8% | −0.33 | −48% |
| `pre-fomc-drift-hourly` | +3.8% | +0.76 | −5% |
| `fomc-window-tlt` | +3.1% | +0.30 | −15% |

- **Checks failed:** deflated Sharpe ratio (DSR 0.209 against 0.95, over 1 trial), StepM, excess after costs and tax (−0.000045 a period), and the pool candidate (in-market PSR 0.54). Warnings: trading speed (costs take 81% of the Sharpe ratio before costs) and tail exponent (1.07 ± 0.02).
- **Passed:** the look-ahead oracle, position (20.0% mean gross exposure), regulated venues, and the crisis windows of 2008 and 2020.
- **Weights:** the mean weights over all bars were 0.41 on the gold sleeve, 0.28 on `pre-fomc-drift-hourly` and 0.31 on `fomc-window-tlt`. In the about 80% of the bars when no sleeve holds, each weight is 1/3 and the book holds bills. So the gold sleeve's mean above 1/3 comes from its own hours. The gold sleeve is in the market about 18% of the hours, and the two FOMC sleeves about 2% and 6%. So in most of the book's hours in the market, the clock gave the whole book to the gold sleeve.
- **Contributions a period:** −0.0000045 from the gold sleeve, +0.0000070 from `pre-fomc-drift-hourly` and +0.0000084 from `fomc-window-tlt`.
- **Correlations of the members' hourly excess returns:** +0.016 between gold and the SPY sleeve, +0.014 between gold and the TLT sleeve, and −0.062 between the SPY and TLT sleeves. The sleeves are almost uncorrelated, as the thesis said. That did not help, because they seldom hold at the same time: diversification between sleeves needs them to share the book, and the clock gives the book to one sleeve at a time.

### Whether the thesis held

No. The claim was that the book's Sharpe ratio over bills is above the best member's. It is −0.16 against +0.76 for `pre-fomc-drift-hourly`. The reason is the one that the thesis gave for its expected result. The weighting can't tell a sleeve with an edge from one without, because HRP reads only variance. The gold sleeve holds most often, so it took most of the book's exposure, and it lost after costs. The two FOMC sleeves earned, but in too few hours to carry the book. A windowed weighting that reads each sleeve's holdings now acts as a clock, as `commodities-hourly-minvar` and `futures-hourly-clock-hrp` found. Here too, the clock multiplies the losses of the sleeve that holds most.

The book is not out of sample for its members. I read their recorded runs before I chose them, and two of the three members' sources were published within the run's span.

### What it had to do without

- **Quoted spreads before 2024 for GLD.** GLD's quoted spread starts on 2024-01-01, so earlier fills pay the range estimate. Costs took 81% of the Sharpe ratio before costs, so a real spread history would change the level of the result. It would not change the order of the members.
- **A weighting that reads the sleeves' returns, not only their variance.** No registered weighting does. The registry decided not to estimate mean returns for weights (`commodities-hourly-minvar`), so this is a design limit, not a missing operator.

### Literature

No new literature issue. López de Prado (2016) is in `docs/literature/hierarchical-risk-parity.md`, and Lucca and Moench (2015) in `docs/literature/pre-fomc-drift.md`. Hillenbrand (2025) is #1084, and Baur and Kuck (2020) is #2370.
