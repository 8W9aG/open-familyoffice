# Three hourly equity ETF rules, under hierarchical risk parity

Draw `draw-1203094911`: an explore draw for an hourly portfolio in the equities market. This thesis was written before any test.

The draw suggested `eurusd-carry`, `football-goal-difference-table` and `spy-intraday-momentum-timed`, with `hrp` weighting. Only `spy-intraday-momentum-timed` trades equities at the hourly horizon. So this portfolio keeps the suggested weighting and holds the registry's hourly equities rules. There are three families of them, and the portfolio holds one member of each:

- `equity-etf-overnight` (IWM and EEM), which is alone in its family.
- `etf-rod-intraday-momentum-timed` (VNQ, SMH and SPYD), the latest revision in the `etf-rod-intraday-momentum` family.
- `spy-intraday-momentum-timed` (SPY), the member that the draw suggested. It is also the latest member added to the `spy-intraday-momentum` family (#1277).

As in `futures-hourly-clock-hrp`, each member is the family's latest revision, not the one with the best result. Choosing a member by its result would be a selection that the trial count doesn't see.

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
