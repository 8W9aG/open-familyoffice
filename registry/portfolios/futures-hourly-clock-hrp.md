# Three hourly futures rules that hold at different hours, under hierarchical risk parity

Draw `draw-1203074115`: an explore draw for an hourly portfolio in the futures market. This thesis was written before any test.

The draw suggested `commodities-in-inflation`, `crypto-m2-liquidity-3m`, `football-flb-calibration-by-division`, `sp100-momentum-12-1` and `treasury-value-5y`, with `hrp` weighting. None of the five acts hourly, and only `treasury-value-5y` trades futures. So this portfolio keeps the suggested weighting and holds the registry's hourly futures rules. There are three families of them, and the portfolio holds one member of each:

- `euro-futures-us-hours` (6E), which is alone in its family.
- `index-futures-overnight` (ES and NQ), which is alone in its family.
- `metals-pre-window-gold` (GC), the latest revision in the `metals-macro-announcement` family. As in `commodities-hourly-minvar`, the member is the family's latest revision, not the one with the best result. Choosing a member by its result would be a selection that the trial count doesn't see.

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
