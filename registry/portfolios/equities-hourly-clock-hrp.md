# Three hourly equity ETF rules, under hierarchical risk parity

Draw `draw-1203094911`: an explore draw for an hourly portfolio in the equities market. This thesis was written before any test.

The draw suggested `eurusd-carry`, `football-goal-difference-table` and `spy-intraday-momentum-timed`, with `hrp` weighting. Only `spy-intraday-momentum-timed` trades equities at the hourly horizon. So this portfolio keeps the suggested weighting and holds the registry's hourly equities rules. There are three families of them, and the portfolio holds one member of each:

- `equity-etf-overnight` (IWM and EEM), which is alone in its family.
- `etf-rod-intraday-momentum-timed` (VNQ, SMH and SPYD), the latest revision in the `etf-rod-intraday-momentum` family.
- `spy-intraday-momentum-timed` (SPY), the member that the draw suggested. It is also the latest member added to the `spy-intraday-momentum` family (#1277).

As in `futures-hourly-clock-hrp`, each member is the family's latest revision, not the one with the best result. Choosing a member by its result would be a selection that the trial count doesn't see.

## In brief

- **Claim:** Three hourly equity ETF rules give one book a higher Sharpe ratio over cash than its best member.
- **Rule:** Hold `equity-etf-overnight`, `etf-rod-intraday-momentum-timed` and `spy-intraday-momentum-timed`, weighted by hierarchical risk parity over 140 hourly bars.
- **Result:** Sharpe -14.47 against buy and hold's +0.38 from 2000 to 2026, with a drawdown of 100% against 61%; rejected.

## The claim

Three hourly equity ETF rules give one book whose Sharpe ratio over cash is higher than the best member's alone.

## The mechanism

Each rule holds ETFs for only part of the day, and holds bills for the rest:

- `equity-etf-overnight` decides on the 15:30 New York bar and holds IWM and EEM from the 16:00 close to the end of the 09:30 bar (10:30).
- `etf-rod-intraday-momentum-timed` decides on the 14:30 bar and holds VNQ, SMH and SPYD, long or short, over the 15:30 bar (15:30 to 16:00).
- `spy-intraday-momentum-timed` decides on the 14:30 bar and holds SPY, long or short, over the 15:30 bar.

So the two momentum rules hold together in the last half hour of the day, and the overnight rule holds alone from the close to 10:30. No rule holds from 10:30 to 15:30.

The portfolio harness reads each sleeve's spread from its holdings now, applied to the trailing window of closes (`portfolios.weights`). A sleeve that holds only bills now has spread 0, so it gets weight 0. `commodities-hourly-minvar` and `futures-hourly-clock-hrp` found that this makes a windowed weighting act as a clock. Here, the whole book goes to IWM and EEM overnight. In the last half hour, HRP splits the book between the SPY sleeve and the three-ETF sleeve by the inverse of each one's variance.

Who loses: the counterparties of each member's edge, if it has one. The overnight premium (Lou, Polk and Skouras, 2019) comes from investors who trade at the open and close at different prices. Intraday momentum (Gao, Han, Li and Zhou, 2018; Baltussen, Da, Lammers and Martens, 2021) comes from investors who rebalance late in the day (Gao and others) and from option dealers who hedge their gamma (Baltussen and others). This portfolio adds no edge. It holds each edge for more of the book's capital. In the last half hour, it gives each momentum rule about half of the book, not all of it, so each one pays about half of its own costs.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: "Building Diversified Portfolios that Outperform Out-of-Sample", *The Journal of Portfolio Management* 42(4). Its tests are on simulated returns, so it states no sample end. It was published in 2016, before the data starts. The spec has no `source`.
- The members' sources, as their write-ups give them: Lou, Polk and Skouras (2019) for the overnight premium, Gao, Han, Li and Zhou (2018) for SPY's intraday momentum, and Baltussen, Da, Lammers and Martens (2021) for rest-of-day momentum in ETFs.
- `commodities-hourly-minvar` and `futures-hourly-clock-hrp`, for the clock effect of a windowed weighting.
- The three members' own runs, all rejected alone, on Yahoo's hourly bars from January 2024 to December 2026:
  - `equity-etf-overnight`: Sharpe ratio +0.11, and +4.9% a year against bills' +4.4%.
  - `etf-rod-intraday-momentum-timed`: Sharpe ratio −9.68, and −26.2% a year.
  - `spy-intraday-momentum-timed`: Sharpe ratio −1.53, and −1.0% a year, against SPY's +0.88.

## The exact rule

- Strategies: `equity-etf-overnight`, `etf-rod-intraday-momentum-timed` and `spy-intraday-momentum-timed`, each run with its own parameters and tickers.
- Weighting: `hrp`, with `window: 140`. 140 hourly bars are about 20 trading days of US ETFs, which have 7 hourly bars a day on Yahoo's feed. HRP reads each sleeve's book returns over the last 140 bars from its holdings now, from closes before now only.
- A sleeve that holds only bills now has weight 0. When no sleeve holds, the weights are equal, and each sleeve holds bills.
- Rebalance: at each hourly bar, by the portfolio harness. Overlapping orders are netted before costs. The six tickers are all different, so no orders net.
- Costs: Interactive Brokers' US stock fees and spreads (`ibkr-us-stocks`), as for each member. Idle cash earns the three-month bill rate (`DTB3`).
- Benchmark: the harness's default for a portfolio, 1/N of the members' tickers bought and held.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash below 0. The overnight rule holds the whole book overnight and is barely above bills. In the last half hour, half of the book goes to a rule that loses 26% a year from costs. Halving that rule's weight halves its costs, but doesn't make them small. Most likely, the portfolio is rejected, with a Sharpe ratio between the overnight rule's and the SPY rule's.

Refuted if the portfolio's Sharpe ratio over cash is at or below its best member's Sharpe ratio over cash on the same bars. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over the benchmark after costs is above 0.

## The result

The test: `portfolios.evaluate_portfolio` on `equities-hourly-clock-hrp`, one run, through `open-familyoffice evaluate-portfolio` and the record of `scripts/backtest_portfolios.py`, with Interactive Brokers' costs (`ibkr-us-stocks`) and the UK tax regime. The data is Yahoo's hourly bars for IWM, EEM, VNQ, SMH, SPYD and SPY, and FRED's `DTB3` for idle cash. The run has 5,079 hourly bars from 2024-01-04 to 2026-12-02, about 2.9 years.

**Verdict label: rejected.** The look-ahead oracle was caught. The deflated Sharpe ratio is 0.033 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.000193 a period. The position check passed: the mean gross exposure is 28.0%, because the book holds ETFs in only 2 of each day's 7 bars. Warnings: costs take 256% of the Sharpe ratio before costs (trading speed, #391), the momentum sleeves' shorts are before tax and pay a default borrow fee (#554), Yahoo's survivorship (#231), no crisis windows (#557), and a lower tail exponent of 1.25 ± 0.08 (#455).

| Portfolio, sleeve or benchmark (net, 2024-01-04 to 2026-12-02) | Return in all | A year | Volatility | Sharpe ratio over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- |
| **`equities-hourly-clock-hrp`** | **−33.3%** | **−13.0%** | **15.9%** | **−1.07** | **−37.7%** |
| `equity-etf-overnight` alone | +15.0% | +4.9% | 15.8% | +0.11 | −19.1% |
| `etf-rod-intraday-momentum-timed` alone | −58.7% | −26.2% | 3.5% | −9.68 | −59.3% |
| `spy-intraday-momentum-timed` alone | −2.8% | −1.0% | 3.5% | −1.53 | −5.6% |
| Buy and hold, 1/N of EEM, IWM, SMH, SPY, SPYD and VNQ | +74.4% | +21.1% | 19.8% | +0.84 | −21.4% |
| Cash (`DTB3`) | | +4.4% | | | |

Each sleeve's row is the sleeve alone on the portfolio's bars. By calendar year, the book made −8.2% in 2024, −12.4% in 2025 and −17.1% in 2026 (to December), against buy and hold's +23.2%, +20.6% and +17.4%, and bills' +5.1%, +4.2% and +3.6%.

The clock worked as the thesis described. The book's volatility, 15.9%, is the overnight sleeve's, 15.8%: the overnight sleeve held the whole book from the close to 10:30. The mean weights over the run were 0.38 for the overnight sleeve, 0.30 for the three-ETF sleeve and 0.32 for the SPY sleeve. Each sleeve's mean contribution a period, its weight in force times its own return alone, was +0.0000494 for the overnight sleeve, −0.0000449 for the three-ETF sleeve and −0.0000111 for the SPY sleeve. These sum to −0.0000066 a period, but the book's mean return is −0.0000725 a period. The contributions don't see the book's own trading, netting and the weights' changes between bars (#1519). The book turns over 56% of its value a bar on mean, and its costs sum to 60% of its capital over the run. So most of the book's loss comes at the book's level, from its trading as the clock moves it between the sleeves, not from the sleeves' own returns.

**The thesis did not hold.** It named a Sharpe ratio over cash at or below the best member's as a refutation. The book's is −1.07, and `equity-etf-overnight`'s is +0.11. The result expected, a Sharpe ratio below 0 and between the overnight rule's and the SPY rule's, did hold. The spec has no `source`, so there is no check after a source's date.

## What it had to do without

- **A long sample.** Yahoo keeps about two years of hourly bars, and the store holds bars from January 2024. So the run has no crisis and one rate regime, and the deflated Sharpe ratio and StepM have little power.
- **The official open.** Yahoo's first hourly bar ends at 10:30, so the overnight sleeve holds the first hour of trading too.
- **Quoted spreads.** Costs come from the venue's model, not from each ETF's quoted spread. SPYD's and VNQ's spreads decide much of the three-ETF sleeve's loss, which is mostly cost.

The dataset that would make the unit better, Polygon.io's intraday ETF bars, is under `wanted` in the spec.

## Literature

No new literature issues. Each source is reviewed or has an open issue: `docs/literature/hierarchical-risk-parity.md`, `docs/literature/overnight-intraday-tug-of-war.md` (Lou, Polk and Skouras), `docs/literature/market-intraday-momentum.md` (Gao, Han, Li and Zhou), and #1070 (Baltussen, Da, Lammers and Martens).

## Rerun with a registered spread (2026-12-30, #4951)

This portfolio holds a strategy that trades `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -99.93% | -99.92% |
| Sharpe ratio, net | -14.714 | -14.465 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 111.8% | 112.2% |

The verdict does not change.
