# Gold after a stock shock, and stocks and Treasuries before the Fed, under hierarchical risk parity

Draw `draw-1209121928`: an explore draw for an hourly portfolio in the commodities market. This thesis was written before any test.

The draw suggested `crude-overnight-uso`, `crypto-faber-10m`, `index-futures-vix-spike`, `pead-sp100-next-announcement`, `spy-intraday-momentum-confirm` and `usdjpy-gotobi-tokyo-fix`, with `hrp` weighting. The portfolio keeps the suggested weighting. It doesn't hold the suggested strategies:

- `crude-overnight-uso` is the only suggestion in commodities at the hourly horizon. Its own run lost 98.6% a year from 2006 to 2026, with a drawdown of 100%. A clock weighting (below) gives it the whole book in each hour that it holds, so it would decide the book's result alone.
- `crypto-faber-10m` is monthly, `index-futures-vix-spike` weekly and `pead-sp100-next-announcement` daily. They hold for days or weeks, so they would not share the book by the hour.
- `spy-intraday-momentum-confirm` and `usdjpy-gotobi-tokyo-fix` are hourly, but neither holds around an event that the other sleeves hold around.

The two earlier hourly commodities portfolios, `commodities-hourly-minvar` and `commodities-hourly-pair-overnight-equal`, hold only gold and silver rules. On the long history (2004 to 2026) the second lost 13% a year. This portfolio is the first hourly commodities portfolio with sleeves in other markets.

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
