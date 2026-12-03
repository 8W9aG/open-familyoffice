# Three hourly futures rules that hold at different hours, under hierarchical risk parity

Draw `draw-1203074115`: an explore draw for an hourly portfolio in the futures market. This thesis was written before any test.

The draw suggested `commodities-in-inflation`, `crypto-m2-liquidity-3m`, `football-flb-calibration-by-division`, `sp100-momentum-12-1` and `treasury-value-5y`, with `hrp` weighting. None of the five acts hourly, and only `treasury-value-5y` trades futures. So this portfolio keeps the suggested weighting and holds the registry's hourly futures rules. There are three families of them, and the portfolio holds one member of each:

- `euro-futures-us-hours` (6E), which is alone in its family.
- `index-futures-overnight` (ES and NQ), which is alone in its family.
- `metals-pre-window-gold` (GC), the latest revision in the `metals-macro-announcement` family. As in `commodities-hourly-minvar`, the member is the family's latest revision, not the one with the best result. Choosing a member by its result would be a selection that the trial count doesn't see.

## In brief

- **Claim:** Three hourly futures rules that hold at different hours give one book a higher Sharpe ratio over cash than its best member.
- **Rule:** Hold `euro-futures-us-hours`, `index-futures-overnight` and `metals-pre-window-gold`, weighted by hierarchical risk parity over 460 hourly bars.
- **Result:** Sharpe -1.90 against buy and hold's +0.54 from 2024 to 2026, with a drawdown of 41% against 18%; rejected.

## The claim

Three hourly futures rules that hold at different hours of the day give one book whose Sharpe ratio over cash is higher than the best member's alone.

## The mechanism

Each rule holds futures for only part of the day or the week, and holds bills for the rest:

- `euro-futures-us-hours` holds 6E from 12:00 to 20:00 London time, which is 07:00 to 15:00 New York time.
- `index-futures-overnight` holds ES and NQ from 16:00 to 09:00 New York time.
- `metals-pre-window-gold` holds GC in the 24 hours before each FOMC, CPI and payroll release.

So the three rules seldom hold at the same time. Their only regular overlap is 07:00 to 09:00 New York time, and the gold rule's windows.

The portfolio harness reads each sleeve's spread from its holdings now, applied to the trailing window of closes (`portfolios.weights`). A sleeve that holds only bills now has spread 0, so it gets weight 0. `commodities-hourly-minvar` found that this makes a windowed weighting act as a clock: the sleeve that holds now gets all of the book, or nearly all. Here, that puts the whole book on 6E in the London afternoon and on ES and NQ overnight. When two sleeves hold together, HRP splits the book between them by the inverse of each cluster's variance.

Who loses: the counterparties of each member's edge, if it has one. Order flow in the euro's own hours, the overnight premium in equity index futures, and the premium before scheduled news each come from their own source. This portfolio adds no edge. It holds each edge for more of the book's capital: the book is invested for more hours, but at each hour it holds one rule.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: "Building Diversified Portfolios that Outperform Out-of-Sample", *The Journal of Portfolio Management* 42(4). Its tests are on simulated returns, so it states no sample end. It was published in 2016, before the data starts. The spec has no `source`.
- The members' sources, as their write-ups give them: Breedon and Ranaldo (2013) for the euro in US hours, Lou, Polk and Skouras (2019) for the overnight premium, and Savor and Wilson (2013) for the premium before scheduled news.
- `commodities-hourly-minvar`, for the clock effect of a windowed weighting.
- The three members' own runs, all rejected alone, on Yahoo's hourly bars from July 2024 to December 2026:
  - `euro-futures-us-hours`: Sharpe ratio −2.31, against buy and hold's −0.58.
  - `index-futures-overnight`: Sharpe ratio −0.83, against buy and hold's +0.47.
  - `metals-pre-window-gold`: Sharpe ratio −0.85, and −1.2% a year against bills' +4.2%.

## The exact rule

- Strategies: `euro-futures-us-hours`, `index-futures-overnight` and `metals-pre-window-gold`, each run with its own parameters and tickers.
- Weighting: `hrp`, with `window: 460`. 460 hourly bars are about 20 trading days of CME futures, which trade about 23 hours a day. HRP reads each sleeve's book returns over the last 460 bars from its holdings now, from closes before now only.
- A sleeve that holds only bills now has weight 0. When no sleeve holds, the weights are equal, and each sleeve holds bills.
- Rebalance: at each hourly bar, by the portfolio harness. Overlapping orders are netted before costs.
- Costs: Interactive Brokers' fees per futures contract and spreads estimated from the bars' ranges, as for each member. Idle cash earns the three-month bill rate (`DTB3`).
- Benchmark: the harness's default for a portfolio, 1/N of the members' tickers bought and held.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash below 0. Every member's own excess over cash is below 0 after costs, and the clock puts the whole book on one losing member at a time. So it multiplies each member's cost and loss by the book's larger exposure, not only its gain. Most likely, the portfolio is rejected, with a Sharpe ratio close to the members' mean.

Refuted if the portfolio's Sharpe ratio over cash is at or below its best member's Sharpe ratio over cash on the same bars. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over the benchmark after costs is above 0.

## The result

The test: `portfolios.evaluate_portfolio` on `futures-hourly-clock-hrp`, one run, through the same code path as `scripts/backtest_portfolios.py`, with Interactive Brokers' costs (`ibkr-us-stocks`, the run's default) and the UK tax regime. The data is Yahoo's hourly continuous futures bars for 6E, ES, NQ and GC, the macro calendar's FOMC, CPI and payroll dates, and FRED's `DTB3` for idle cash. The run has 13,823 hourly bars from 2024-07-12 to 2026-12-03, about 2.4 years.

**The harness was fixed first (#1606).** The first run found that the portfolio harness didn't price futures by the contract: `evaluate_portfolio` never called `futures.priced`, which the strategy harness calls. So each futures sleeve paid a fee for each unit, as a stock, and paid no rolls. Inside the portfolio, `euro-futures-us-hours` lost 69% alone, against 17% in its own backtest, and the book lost 83%. That run is not the result. #1606 adds the call, with a test, and this result is from the run after it. Each sleeve alone now matches its own backtest within the difference of calendars: −17.0% against −16.7% for the euro rule, −10.1% against −15.0% for the overnight rule, and −2.9% against −2.9% for the gold rule. The overnight rule's gap is from the portfolio's calendar, which adds GC's and 6E's bar times to ES's and NQ's.

**Verdict label: rejected.** The look-ahead oracle was caught. The deflated Sharpe ratio is 0.008 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.000052 a period. The position check passed: the mean gross exposure is 94.5%. Warnings: costs take 310% of the Sharpe ratio before costs (trading speed, #391), Yahoo's survivorship (#231), unadjusted futures rolls (#464), no crisis windows (#557), and a lower tail exponent of 2.23 ± 0.08 (#455).

| Portfolio, sleeve or benchmark (net, 2024-07-12 to 2026-12-03) | Return in all | A year | Volatility | Sharpe ratio over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- |
| **`futures-hourly-clock-hrp`** | **−37.4%** | **−17.8%** | **12.1%** | **−1.90** | **−40.7%** |
| `euro-futures-us-hours` alone | −17.0% | −7.5% | 5.0% | −2.33 | −19.0% |
| `index-futures-overnight` alone | −10.1% | −4.3% | 12.5% | −0.62 | −20.5% |
| `metals-pre-window-gold` alone | −2.9% | −1.2% | 6.1% | −0.84 | −13.5% |
| Buy and hold, 1/N of 6E, ES, GC and NQ | +28.5% | +11.0% | 13.5% | +0.54 | −17.6% |
| Cash (`DTB3`) | | +4.2% | | | |

Each sleeve's row is the sleeve alone on the portfolio's bars. By calendar year, the book made −4.1% in 2024 (from July), −14.0% in 2025 and −24.1% in 2026, against buy and hold's +3.4%, +28.5% and −3.3%, and bills' +2.3%, +4.2% and +3.6%.

**The thesis did not hold.** It named a Sharpe ratio over cash at or below the best member's as a refutation. The book's is −1.90, and `index-futures-overnight`'s is −0.62. The book is also below the members' mean of −1.26. The result expected, a Sharpe ratio below 0 and a rejection, did hold.

**The clock worked as the mechanism said.** The sleeves' hourly excess returns are close to uncorrelated, with correlations from +0.016 to +0.066. The book held something on 96.5% of bars, against 39% for the euro rule, 74% for the overnight rule and 12% for the gold rule alone. On 76.5% of bars one sleeve held, on 22.3% two, and on 1.2% all three. The mean weights over the run were 60% for `index-futures-overnight`, 34% for `euro-futures-us-hours` and 6% for `metals-pre-window-gold`.

**That is why it lost more than any member.** The clock puts the whole book on whichever sleeve holds. So the book takes each member's full loss and full costs in that member's hours, and the losses add up across the day. Costs were 67% of the starting capital over the run, against 18% for the euro rule alone, and they took 310% of the Sharpe ratio before costs. The euro rule, the worst member, had 34% of the book on average, and its contribution to the mean return was the largest and below 0 (−0.0000120 a bar, against +0.0000095 for the overnight rule and +0.0000011 for the gold rule). Diversification across hours can only make a book better than its members when the members earn more than cash. Here, none of them did after costs.

There is no `source` with a sample end, so there is no `after the source` check. López de Prado (2016) was published before the data starts.

## What it did without

- **Long hourly history.** Yahoo keeps about two years of hourly bars, so the run has 2.4 years and no crisis window. A run of three rules that each trade many times a day still has a short span for a Sharpe ratio.
- **Contract-level futures data.** The series are Yahoo's continuous front months, with an unstated roll and no adjustment (#464). The harness charges a roll on estimated roll days, not on the days that Yahoo rolled.
- **Quoted futures spreads.** The spreads are estimated from the hourly bars' ranges (#1175), which mostly measures each bar's volatility. Costs dominate this result, so the estimate matters.
- **A weighting that reads edge, or a cap on a single sleeve.** HRP reads only variance and correlation, and the harness gives a sleeve in bills weight 0, so the open sleeve takes the whole book. A weighting with a fixed share for each sleeve, such as equal weights over all three at all times, would hold each rule at a third of its size and pay a third of its costs. It is a different trial.
- **Its family's trials.** Portfolios aren't in #1217's families, so the deflated Sharpe ratio counts 1 trial. The run before #1606 is a trial in the ledger too.

## Literature issues opened

None. López de Prado (2016) is reviewed in `docs/literature/hierarchical-risk-parity.md`, and Lou, Polk and Skouras (2019) in `docs/literature/overnight-intraday-tug-of-war.md`. Breedon and Ranaldo (2013) has #1176, and Savor and Wilson (2013) has #1111. PR #1606, not literature: the portfolio harness now prices futures by the contract.
