# Long Treasuries for a session after an hour of falling stocks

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
