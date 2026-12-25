# S&P 500 and Nasdaq-100 futures at a 12% volatility target, measured around the clock

Draw `draw-1225065904`: an explore draw for an hourly strategy in the futures market. This thesis was written before any test.

## The claim

A book of E-mini S&P 500 (ES) and Nasdaq-100 (NQ) futures, held in equal shares and scaled each hour to a constant volatility measured on its last week of round-the-clock hourly bars, earns a higher Sharpe ratio than the same two futures bought and held. It also has a smaller drawdown.

## Why this test

The hourly units on futures in the registry time the market by a signal: a clock, a weekday, an event, a gap, a trend, or a shock in another market. All of them are rejected, and costs decide many of them. None sizes a book by its own volatility, which trades little. The same rule on SPY (`spy-vol-target-hourly`), on SMH and on IWM with EEM is a candidate, but those funds trade only in the day session. `es-vol-target` scales ES on 60 daily bars, and is a candidate. So this unit applies the hourly rule to the market that trades through the night. It is not a revision of those units, because it holds other tickers, so it has no `family`.

## The mechanism

The leverage effect. Equity volatility rises after losses and stays high for days, and the expected return does not rise with it. A position scaled by the inverse of recent volatility is small in the turbulent spells after a fall, when each unit of risk pays least, and large in calm spells.

Why futures: a selloff that starts in Asian or European hours raises the volatility of ES and NQ before New York opens. A rule on SPY sees that night as one jump in its first bar. A rule on futures sees each hour of it, and can sell before the cash market opens.

Who loses to it: the holders who keep a constant exposure through a volatility spike, and the buyers that the scaled book sells to as volatility rises.

## The sources

- **Main source:** Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The Impact of Volatility Targeting", *The Journal of Portfolio Management* 45(1). Reviewed in [`docs/literature/impact-of-volatility-targeting.md`](../../docs/literature/impact-of-volatility-targeting.md). S&P 500 futures from 1988 to 2017 go from a Sharpe ratio of 0.50 unscaled to 0.59 scaled (Exhibit 8). Its data end in 2017 and it was published in 2018, so our whole sample is after it.
- **Against it:** Cederburg, O'Doherty, Wang and Yan (2020), reviewed in [`docs/literature/volatility-managed-portfolios-reply.md`](../../docs/literature/volatility-managed-portfolios-reply.md). It finds that the gain from volatility management mostly fails in real time.
- **The repo's own results:** `spy-vol-target-hourly`, which gives the target and the buffer, and whose write-up finds that most of its gain came from holding less, not from when it held less.

## What the dependency graph says

[`docs/tickers/NQ.md`](../../docs/tickers/NQ.md) (section 4, `data_through` 2026-12-10) says that the latest build has no usable edge into NQ. ES has no report. This rule uses no edge. The report also gives the autocorrelation of NQ's absolute daily returns, 0.277 at lag 1 and 0.315 at lag 5, so its volatility clusters strongly, as the rule needs. The rule does not come from the report's ideas.

## The exact rule

- Tickers: ES and NQ, Yahoo's continuous front-month futures, hourly bars, back-adjusted by the harness.
- Each hour, weight the two equally. Measure the book's volatility on its last 115 hourly bars, as a figure a year.
- Scale the book to a 12% volatility a year, never above a gross exposure of 1. Hold three-month Treasury bills with the rest.
- Keep a held position while its target is within 25% of it (`buffer: 0.25`).
- Parameters: `window: 115`, `target: 0.12`, `buffer: 0.25`. The target and the buffer are those of `spy-vol-target-hourly`. The window is the same five sessions, of 23 bars each. A whole number of sessions matters here: night hours are calmer than day hours, so another length would make the estimate move with the time of day. None is fitted, and no other value will be tried.
- Benchmark: the default, ES and NQ bought and held in equal shares.

Yahoo keeps about 730 days of hourly bars, so the test starts in 2024.

## The result expected, and what refutes it

Expected: a Sharpe ratio about 0.1 above the benchmark's, a clearly smaller drawdown, and a lower mean return, because the mean exposure is below 1. The sample holds the selloff of April 2025, which should show the mechanism. About 2.4 years cannot tell a gain of 0.1 from zero, so a verdict of rejected is likely even if the claim is true.

Refuted if the Sharpe ratio after costs is at or below the benchmark's. The timing part of the claim is refuted if the return in the market is no better than that of random exposures with the same profile.
