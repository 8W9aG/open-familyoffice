# Long Treasuries for a session after an hour of falling stocks

## In brief

- **Claim:** After an hour of an unusually large fall in the S&P 500, long-term Treasuries keep rising over the next session.
- **Rule:** Hold TLT for the 7 hourly bars after an hourly SPY return below −2 standard deviations, else bills.
- **Result:** −1.6% a year against bills' +1.8% from 2002 to 2026, Sharpe −0.52, with a drawdown of 48%; rejected.

## The claim

After an hour in which the S&P 500 falls far more than usual, long-term Treasuries keep rising over the next session. So hold TLT for the 7 hourly bars (one regular session) after an hourly SPY return below −2 standard deviations, and hold bills otherwise. This rule earns more than bills a unit of risk, after costs.

## The mechanism

When stocks fall hard, investors move money from stocks to safe government bonds, a "flight to quality". The move is not instant. Balanced funds and pension funds that rebalance by mandate, investors who decide after the close, and traders in Asia and Europe who see the fall only when their own session opens all buy Treasuries after the first hour. Dealers who must hold more risk after a fall also hedge with duration. So a part of the flight can come after the hour of the shock, and a rule that buys at the end of that hour can earn it. The traders who lose to it are those who sell duration to the late buyers at a price that does not yet show the flight.

The repository already tests related ideas:

- `gld-flight-after-spy-shock-hourly` is the same rule on gold, and it was rejected: gold fell with stocks in the hour of the shock, and did not rise more than its drift after it. Treasuries are the classic haven in the US, and gold is not, so the bond test is a separate question.
- `tlt-vix-flight-to-quality` holds TLT for a month when the VIX is above its one-year mean, and it was rejected (Sharpe +0.12 against TLT's +0.14). That is a slow signal. This unit reads the hour of the fall.
- `hyg-equity-lead-hourly` trades every hour on SPY's last bar and was rejected on costs. This rule trades seldom.

## The sources

- Connolly, Stivers and Sun (2005), "Stock Market Uncertainty and the Stock-Bond Return Relation", *Journal of Financial and Quantitative Analysis* 40(1), 161–194, as `tlt-vix-flight-to-quality` cites it from RePEc. Its abstract states that "bond returns tend to be high (low) relative to stock returns during days when implied volatility increases (decreases) substantially". The full text was not read, so its sample end is not stated here, and `published` is the year 2005 only. Its finding is on the same day's returns. A hold for the session after an hourly fall is this unit's extension of it, and it is what the test checks.
- Baur and Kuck (2020), the source of `gld-flight-after-spy-shock-hourly`, finds the flight to gold continuing after US stock hours on days of extreme stock falls. This unit takes its timing idea, not its asset.

This is an unattended run, so no new source was read (#1528).

## What the dependency graph says

There is no research report `docs/tickers/TLT.md`. The edges that the draw suggests from the 2020-01-01 build (`registry/graphs/suggested-edges.json`) name none into TLT or IEF. So the rule uses no graph edge, and it sets no `edges`.

## The exact rule

- Tickers: `TLT`, which the rule holds, and `SPY`, which it only reads. Both have hourly bars from Alpha Vantage (`alpha-vantage-intraday`). The regular session has 7 bars on that grid, from 09:30 to 16:00 ET. The first bar's return runs from the close before, so it holds the overnight gap.
- Horizon: hourly. The rule acts on each bar.
- Signal: `z = return(SPY, 1) / volatility(SPY, 140)`, SPY's return over the last bar over the standard deviation of its last 140 one-bar returns (20 sessions of 7 bars).
- Shock: a bar with `z < −2`. This is the threshold of `gld-flight-after-spy-shock-hourly`, unchanged and chosen before the test.
- Hold: TLT is held long while any of SPY's last 7 bars was a shock: `sum(lt(z, −2), 7) > 0`.
- SPY stays out of the book: a when-clause that is true only on TLT (its price over TLT's is exactly 1), as in `gld-flight-after-spy-shock-hourly` (#1411).
- Sizing: the whole book in TLT when the rule holds it, and bills otherwise.
- Benchmark: `cash`, the bill rate. The rule holds bills most of the time.
- Parameters: `one: 1`, `zero: 0`, `window: 140`, `low: −2`, `hold: 7`. None were tuned.
- Source: `Connolly, Stivers and Sun (2005)`, published 2005, with no sample end.

## The result expected, and what refutes it

Expected: a positive mean return after costs in the bars where the rule holds TLT, above TLT's mean bar return, and a Sharpe ratio after costs above bills.

Refuted if the mean excess return over bills after costs is at or below 0, or if the deflated Sharpe ratio is below the harness's level. If TLT's return in the held bars is positive but no larger than its mean return in all bars, the rule only earns the bond's drift, and the flight claim is refuted even when the Sharpe ratio is above bills.

The main risks: the flight comes all within the hour of the shock, which this rule cannot buy. And since 2022 the stock-bond correlation has been positive, as inflation and rate news move both, so a large fall in stocks can come with a fall in bonds.

## The result

The test: `scripts/backtest.py tlt-flight-after-spy-shock-hourly`, on Alpha Vantage's hourly bars of TLT and SPY from 2002-07-30 to 2026-12-15 (42,915 bars), with idle cash at FRED's three-month bill rate. The result is after costs and before UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.015 against the level 0.95, over 1 trial. The mean excess over bills is −0.00001 a bar.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | −23.4% | +54.0% |
| A year | −1.1% | +1.8% |
| Volatility | 6.4% | 0.2% |
| Sharpe ratio | −0.44 | — |
| Max drawdown | −45.2% | 0.0% |

The rule holds TLT in 18% of bars (7,859 bars). In those bars its mean return is −0.72 bp a bar against bills, and its Sharpe ratio there is −0.020. Its in-market return is at the 0th percentile of random holds with the same exposure.

**After the source.** The source gives no sample end, so the harness splits the record at its publication, 2005-12-31. Before it, the Sharpe ratio is +0.63 over 6,025 bars. After it, the Sharpe ratio is −0.23 over 36,890 bars, and the mean excess over bills is −0.00002 a bar. So the edge did not hold after the source's date.

**The thesis did not hold, and the opposite is true.** A check outside the harness, on the same bars and before costs, reads TLT's return in each bar (1,266 SPY shocks):

- The flight to Treasuries is real, but it is all in the hour of the shock. In the bar of the SPY shock, TLT rose 26.4 bp on average, against +0.05 bp in all bars.
- After that hour, TLT gives part of it back. Over the 7 bars after a shock, TLT fell 6.4 bp (t = −2.4), against a mean of +0.4 bp over any 7 bars. So the rule buys at the end of the flight, and holds the reversal.
- 59% of the shocks are on the first bar of the session, overnight gaps down in SPY. After them, TLT fell 5.0 bp over 7 bars (741 shocks, t = −1.5). After shocks within the session, it fell 8.4 bp (525 shocks, t = −2.1).
- From 2002 to 2005, TLT rose 4.5 bp over the 7 bars after a shock (147 shocks), which is the profit before the source's date. From 2006 to 2021, it fell 7.7 bp (860 shocks, t = −2.4). From 2022 to 2026, the flight itself was gone: TLT fell 6.5 bp in the bar of the shock and 8.1 bp after it (259 shocks), as the stock-bond correlation turned positive.

Costs are not the cause: the turnover is 4% of the book a bar, and TLT's return in the held bars is below its drift before costs too. The partial reversal after the hour of the shock suggests a separate trial: short TLT, or hold bills against TLT, for the session after a shock. It is a new idea found in this test, so it would count as a trial in the same family.

## What the unit had to do without

- **Futures, and the hours when the ETFs are closed.** TLT trades only in the regular session, so the rule holds the night as one gap to the next open. Treasury futures (ZN) and E-mini futures (ES) trade almost all day, and `databento-cme` registers both. A revision could read ES shocks and hold ZN in the hours after US stock trading.
- **The source's own text.** Only the abstract of Connolly, Stivers and Sun (2005) was read, so its sample end is not known, and the split is at its publication.

## Wanted

No new dataset is needed: hourly ZN and ES bars are already registered in `databento-cme`.

## Literature

- Issue #1508: a review of Connolly, Stivers and Sun (2005).
- Issue #2370: a review of Baur and Kuck (2020).
