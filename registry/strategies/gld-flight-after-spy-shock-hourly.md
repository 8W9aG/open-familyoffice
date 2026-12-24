# Gold for a session after an hour of falling stocks

## In brief

- **Claim:** After an hour of an unusually large fall in the S&P 500, gold keeps rising over the next session.
- **Rule:** Hold GLD for the 7 hourly bars after an hourly SPY return below −2 standard deviations, else bills.
- **Result:** −1.5% a year against bills' +1.8% from 2004 to 2026, Sharpe −0.36, with a drawdown of 48%; rejected.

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

## The result

The test: `scripts/backtest.py gld-flight-after-spy-shock-hourly`, on Alpha Vantage's hourly bars of GLD and SPY from 2004-11-18 to 2026-12-08 (38,821 bars), with idle cash at FRED's three-month bill rate. The result is after costs and before UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.044 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha at a family-wise error of 10%, and the mean excess over bills is −0.000017 a bar.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | −28.8% | +49.6% |
| A year | −1.5% | +1.8% |
| Volatility | 8.4% | 0.2% |
| Sharpe ratio | −0.36 | — |
| Max drawdown | −48.0% | 0.0% |

The rule holds GLD in 18% of bars (7,150 bars), more than the thesis expected. SPY has 1,164 shocks, 3.0% of its bars, against about 2.3% under a normal law. In the bars that it holds GLD, its mean return is −0.41 bp a bar against bills, and its Sharpe ratio there is −0.009.

**After the source.** The harness splits the record at the end of the source's sample, 2018-12-31. Before it, the Sharpe ratio is −0.31 over 24,856 bars. After it, the Sharpe ratio is +0.18 over 13,965 bars, but the mean excess over bills is still −0.000008 a bar. So the rule did not beat bills after the source's date either.

**The thesis did not hold.** A check outside the harness, on the same bars and before costs, reads GLD's return in each bar:

- In the bar of the SPY shock itself, GLD fell 7.8 bp on average, against +0.6 bp in all bars. So in the hour that stocks fall hard, gold falls with them, not against them, at this horizon and on these bars.
- Over the 7 bars after a shock, GLD rose 1.1 bp (t = 0.3, 1,164 shocks), less than its mean of 4.3 bp over any 7 bars. In the bars that the rule holds, GLD made 0.0 bp a bar, against 0.8 bp in the bars that it doesn't hold.
- 58% of the shocks are on the first bar of the session, so they are overnight gaps down in SPY. After them GLD rose 1.8 bp over 7 bars (673 shocks). After shocks within the session it rose 0.2 bp (491 shocks).
- Before 2019, GLD fell 3.1 bp over the 7 bars after a shock (756 shocks). From 2019 it rose 9.0 bp (408 shocks). Neither is far from gold's own drift over 7 bars.

So there is no flight to gold after the hour of an SPY shock that a rule can buy. Costs are small (GLD's quoted spread is 1 bp, and the turnover is 4% of the book a bar); the rule loses because it holds gold in the hours when gold earns less than its drift, and holds bills when gold earns more.

## What the unit had to do without

- **Futures, and the hours when the ETFs are closed.** The source finds gold still rising after US stock hours. GLD trades only in the regular session, so the rule can hold the night only as one gap to the next open. Gold futures trade almost all day.
- **5-minute bars.** The source's fast reaction is to 5-minute falls. The rule reads hourly bars, so it can only buy at the end of the hour of the shock.
- **The source's own threshold and lags,** which were not read: only the abstract was available.

## Wanted

- Hourly bars of gold futures (GC) and E-mini S&P 500 futures (ES) back to 2010, from Databento, to test the flight in the hours when the ETFs are closed (in the YAML).

## Literature

- Issue #2370: a review of Baur and Kuck (2020).
