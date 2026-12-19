## In brief

- **Claim:** In the hour after a large hourly move in Nasdaq-100 futures, 30-year Treasury bond futures move the other way.
- **Rule:** Hold ZB for one hour against the sign of an NQ hourly return beyond two standard deviations of its last 120 bars, else bills.
- **Result:** −11.6% a year against bills' +4.2% from 2024 to 2026, Sharpe −5.71, with a drawdown of 27.0%; rejected.

## The claim

In the hour after a large hourly move in E-mini Nasdaq-100 futures (`NQ`), 30-year Treasury bond futures (`ZB`) move the other way. After a large fall in stocks, money goes to the long bond (a flight to quality). After a large rise, it leaves the long bond. The rule holds `ZB` for one hour against the direction of the `NQ` shock.

## The mechanism

A large hourly fall in the Nasdaq-100 is news about risk. Investors who sell stocks and buy Treasuries do not all act in the same hour. Some act through slower channels: risk-parity and volatility-target funds rebalance on a schedule, and dealers hedge with a lag. The futures of the long bond then keep moving after the stock shock, against its sign. The traders who lose to the rule are those who sell `ZB` late into a stock fall, or buy it late into a stock rally.

This is a cross-asset lead-lag, as in Lo and MacKinlay (1990, [Contrarian profits and overreaction](../../docs/literature/contrarian-profits-overreaction.md)): one asset's return predicts another's at the next lag. That paper found it among US stock portfolios, with large stocks leading small stocks, and it warns that stale prices can make such a lead. Both `NQ` and `ZB` trade nearly all day on CME Globex, so stale prices explain less here.

The sign is not sure. Campbell, Sunderam and Viceira (2017, [Inflation bets or deflation hedges?](../../docs/literature/campbell-sunderam-viceira-bonds.md)) show that the covariance of Treasury and stock returns changes sign over decades. It was negative in the 2000s (bonds as deflation hedges) and positive in the early 1980s (bonds as inflation bets). The repo's note on that paper records a positive spell from 2022 to 2025. The sample of this test, from about 2024 to 2026, may fall in a spell when bonds and stocks fell together. Then the rule's sign is wrong, and the test will show it.

## The sources

- Lo and MacKinlay (1990), "When are contrarian profits due to stock market overreaction?", *Review of Financial Studies* 3(2). Its sample ends with 1987 (weekly returns, 1962 to 1987). It was published in 1990. The spec gives `sample_end: 1987-12-31` and `published: 1990`, as `gold-follows-euro-shock-hourly` does. The whole test is after the source.
- Campbell, Sunderam and Viceira (2017), for the risk to the sign. Sample end 2014-12-31, published 2017-09-05. The rule does not come from it.

## What the dependency graph says

`docs/tickers/ZB.md` (data_through 2026-12-11), section 4: the latest build has no usable edge for `ZB`. The daily correlation of `ZB` with `SPY` is −0.264, with a beta of −0.14, and `ZB` did best in the turbulent market conditions 3 and 4. Those numbers read the full history, so they carry hindsight, and the rule does not rest on them. The thesis uses no graph edge. The draw's suggested edges (`6E`, `MGC`, `HE`) do not touch `NQ` or `ZB`.

## The rule

- Hourly bars from Yahoo, about 730 days (#1360).
- Each hour, compute `NQ`'s return over the last bar over the standard deviation of its last 120 one-bar returns (about five sessions).
- When that ratio is above 2, hold `ZB` short for the next bar. When it is below −2, hold `ZB` long for the next bar. Otherwise hold bills.
- `NQ` is read, not traded.
- The window of 120 bars and the threshold of 2 are those of `haven-fx-after-es-shock-hourly` and `gold-follows-euro-shock-hourly`. They are not tuned.
- The benchmark is cash (DTB3). The costs are the harness's range-estimated futures spreads.

## The result expected, and what refutes it

Expected: the rule's mean return in the hours it holds `ZB` is above zero after costs, and its net Sharpe ratio is above that of bills.

Refuted if the net return is not above bills', if the in-market excess over random timing is not significant, or if the rule fails the deflated Sharpe ratio. A negative result with the opposite sign would agree with a positive stock–bond covariance in the sample (Campbell, Sunderam and Viceira).

## The test

`uv run python scripts/backtest.py bonds-against-nasdaq-shock-hourly`, on Yahoo's hourly bars from 2024-07-22 to 2026-12-18 (13,835 bars). It was one trial, with the parameters of the thesis.

## The result

**Rejected.** The rule lost 11.6% a year against bills' +4.2% (`backtests/bonds-against-nasdaq-shock-hourly.json`). Its net Sharpe ratio was −5.71 and its largest drawdown 27.0%. It held `ZB` in 796 of the 13,835 hours (5.8%), over 612 trades. The deflated Sharpe ratio was 0.000 against the level of 0.95. The in-market return was −0.029% an hour, at the 0th percentile of random timing with the same exposure (p = 1.00).

**Before costs the sign held, but weakly.** A check outside the harness, on the same stored bars, took `ZB`'s close-to-close return in each hour after a shock, signed against `NQ`. Over 795 such hours, the mean was +0.82 basis points an hour, with a standard error of 0.59 (t = 1.39), and 47% of the hours gained. That check ignores the roll adjustment and costs, so it is only a guide. The harness charged about 0.31 of return in costs over the test, about 3.9 basis points for each hour held, because each trade enters and leaves within one hour. The trading-speed check says the costs took 513% of the Sharpe ratio before costs. So the costs, not the sign, made the large loss. A lead of under one basis point an hour can't pay a range-estimated spread on a round trip each hour.

**The thesis did not hold** in a form that can be traded. The flight-to-quality lead may exist, but in this sample it is too small to tell from zero, and much smaller than the cost to trade it. The result does not show the sign reversal that a positive stock–bond covariance (Campbell, Sunderam and Viceira) would give.

**After the source.** The whole test falls after the sample end of Lo and MacKinlay (1990), 1987-12-31. The after-the-source check fails: Sharpe −4.27 after the split, against the benchmark's +23.66 (bills, which barely vary).

## What it had to do without

- Yahoo keeps about 730 days of hourly bars, so the test saw about 800 shock hours in one regime of the stock–bond covariance (#1360). Fifteen years of minute bars would cover spells of both signs.
- The futures' spreads are estimated from each bar's range (#1175), not read from quotes. One tick of `ZB` is 1/32 of a point, about 3 basis points of a price near 107. So even a spread of one tick costs more than the lead of 0.82 basis points an hour, and quotes would not change the verdict.
- The series is Yahoo's continuous front month, back-adjusted at each roll (#464).

`wanted` in the YAML records Databento's CME data, which adds minute bars and quotes of single contracts from 2010.

## Literature issues

None opened. Both sources the thesis cites have pages in `docs/literature/`: [Contrarian profits and overreaction](../../docs/literature/contrarian-profits-overreaction.md) and [Inflation bets or deflation hedges?](../../docs/literature/campbell-sunderam-viceira-bonds.md).
