# Gold for a session after an hour of falling stocks

## The claim

After an hour in which the S&P 500 falls far more than usual, gold keeps rising over the next session. So hold GLD for the 7 hourly bars (one regular session) after an hourly SPY return below −2 standard deviations, and hold bills otherwise. This rule earns more than bills a unit of risk, after costs.

## The mechanism

When stocks fall hard, some investors move money from stocks to gold, a "flight to gold". The move is not instant. Funds that rebalance by mandate, investors who decide after the close, and traders in Asia and Europe who see the fall only when their own session opens all buy gold after the first hour. Baur and Kuck (2020) find that gold continues to rise after US stock trading hours on days of extreme stock falls. So a part of the flight comes after the hour of the shock, and a rule that buys at the end of that hour can earn it. The traders who lose to it are those who sell gold to the late buyers at a price that does not yet show the flight: liquidity providers and slow investors.

The repository already tests related ideas. `commodity-etf-hourly-shock-reversal` fades GLD's own large hourly moves and was rejected: most of its shocks were overnight gaps, which continued. `hyg-equity-lead-hourly` buys HYG after an hour of rising stocks and was rejected on costs, because it trades every hour. `precious-metals-overnight-gld` holds gold overnight on every day. No unit buys gold on a large hourly fall in stocks. This rule trades seldom, and GLD's quoted spread is 1 bp, so its cost is small.

## The sources

- Baur, D. G. and Kuck, K. (2020). The timing of the flight to gold: An intra-day analysis of gold and the S&P500. *Finance Research Letters* 33. <https://doi.org/10.1016/j.frl.2019.05.005>. Its abstract states that it uses "high-frequency intra-day gold and S&P500 data covering the period from 2007 to 2018". It finds that "extreme negative 5-min S&P500 returns lead to a positive reaction of the gold price", and that "on days with extreme price declines in the stock market, gold continues to increase post US stock trading hours". Its sample end is 2018, the year that it states, and it was published in 2020 (volume 33). Crossref lists no retraction or correction. Only the abstract was read: the publisher's page refused the fetch. So the paper's thresholds and lags are not known here, and this unit does not copy them.

The source measures 5-minute bars and gold futures, and it tests no trading rule. This unit tests whether the part of the flight that comes after the hour of the shock is large enough to trade, on GLD's hourly bars, before and after the source's sample.

## The exact rule

- Tickers: `GLD`, which the rule holds, and `SPY`, which it only reads. Both have hourly bars from Alpha Vantage (`alpha-vantage-intraday`). The regular session has 7 bars on that grid, from 09:30 to 16:00 ET. The first bar's return runs from the close before, so it holds the overnight gap.
- Horizon: hourly. The rule acts on each bar.
- Signal: `z = return(SPY, 1) / volatility(SPY, 140)`, SPY's return over the last bar over the standard deviation of its last 140 one-bar returns (20 sessions of 7 bars).
- Shock: a bar with `z < −2`. The source's threshold was not read from its text, so the threshold is this unit's own, chosen before the test. It is the same as in `commodity-etf-hourly-shock-reversal`.
- Hold: GLD is held long while any of SPY's last 7 bars was a shock: `sum(lt(z, −2), 7) > 0`. So the hold is the 7 bars after each shock, one session, and it runs over the night when the shock comes late in the session, which is when the source finds gold still rising.
- SPY stays out of the book: a when-clause that is true only on GLD (its price over GLD's is exactly 1), as in `hyg-equity-lead-hourly` (#1411).
- Sizing: the whole book in GLD when the rule holds it, and bills otherwise.
- Benchmark: `cash`, the bill rate. The rule holds bills most of the time.
- Parameters: `one: 1`, `zero: 0`, `window: 140`, `low: −2`, `hold: 7`. None were tuned.
- Source: `Baur and Kuck (2020)`, sample end 2018, published 2020.

## The result expected, and what refutes it

Expected: a positive mean return after costs in the bars that the rule holds GLD, above GLD's mean bar return, and a Sharpe ratio after costs above bills, both before and after the end of 2018.

Refuted if the mean excess return over bills after costs is at or below 0, or if the deflated Sharpe ratio is below the harness's level. If GLD's return in the held bars is positive but no larger than its mean return in all bars, the rule only earns gold's drift, and the flight claim is refuted even when the Sharpe ratio is above bills.

The main risk is that the flight comes all within the hour of the shock, which this rule cannot buy, as the source's fast reaction to 5-minute falls suggests. Another risk is that most SPY shocks are overnight gaps at the open, as GLD's were in `commodity-etf-hourly-shock-reversal`. Then the rule tests a gap down in stocks, not a fall within the session.
