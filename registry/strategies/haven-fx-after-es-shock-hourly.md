# The yen and the franc in the hours after a fall in S&P 500 futures

## In brief

- **Claim:** After an hour of an unusually large fall in S&P 500 futures, the yen and the franc keep rising against the dollar for six hours.
- **Rule:** Hold JPYUSD and CHFUSD long for the 6 hourly bars after an ES return below −2 standard deviations of its last 120 bars, else bills.
- **Result:** −3.5% a year against bills' +4.2% from 2024 to 2026, Sharpe −2.21, with a drawdown of 10.3%; rejected.

## The claim

After an hour in which E-mini S&P 500 futures fall unusually far, the Japanese yen and the Swiss franc keep rising against the US dollar over the next six hours.

## The mechanism

The yen and the franc are funding currencies of the carry trade: their short rates are low. Menkhoff, Sarno, Schmeling and Schrimpf (2012, [review](../../docs/literature/carry-fx-volatility.md)) find that low-interest currencies gain when global FX volatility rises unexpectedly, and that this risk explains most of the carry premium. A sharp fall in stocks is such a shock. Investors who borrowed in yen or francs to hold higher-yielding assets must close part of those positions, and they buy back the funding currency. This test asks whether that buying is slow. Leveraged funds check their risk limits and margins at intervals, real-money investors decide over hours, and Tokyo or Zurich may be closed when the shock comes. If the unwind takes hours, the currency still rises after the hour of the shock. The carry traders who unwind late lose to the trader who buys the funding currency at once.

## The sources

- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Carry trades and global foreign exchange volatility", *Journal of Finance* 67(2). Their sample ends in August 2009, and the paper was published in 2012. Their data are monthly. The step from their monthly risk factor to an hourly lagged response is this test's own, so their result does not imply this rule. All of this test's hourly sample is after their publication.
- No web search was made: this run is unattended (#1528).

## What the dependency graph says

Section 4 of the reports on `JPYUSD` and `CHFUSD` and the explore draw's suggested edges name gold futures, Altria, the FRED yen rate and USDCHF as series that predict these pairs at daily lags. None of them is the S&P 500, and none is hourly. This rule uses none of the graph's edges.

## The rule

- Tickers: `JPYUSD` and `CHFUSD`, held, and `ES` (E-mini S&P 500 futures, Yahoo `ES=F`), read only as the signal and never held.
- Each hourly bar, read ES's one-bar return over the standard deviation of its last 120 one-bar returns (about five trading days). A value below −2 is a shock.
- After a shock, hold `JPYUSD` and `CHFUSD` long in equal shares for the next 6 bars. Hold three-month bills otherwise.
- Each pair earns or pays its short-rate gap as carry. The threshold, the window and the hold are chosen before the test and are not tuned.
- The benchmark is bills (cash). The hourly bars come from Yahoo, which keeps about 730 days of them (#1360).

## The result expected, and what refutes it

Expected: a small positive return in the held hours, a few basis points per shock, so the unit beats bills with a Sharpe ratio above zero after spreads and carry.

Refuted if the unit's return a year is not above bills' after spreads and carry, or if its Sharpe ratio is not above zero. About 730 days of hourly bars hold only a few hundred shocks, so even a positive result would be a candidate at most, to be checked on a longer hourly source.

## The test

`uv run python scripts/backtest.py haven-fx-after-es-shock-hourly` ran the spec on Yahoo's hourly bars from 2024-07-19 to 2026-12-16, 14,975 bars. The rule was in the market for 2,527 of them, 17% of the time, so the shocks came often enough: a −2 threshold on five days of hourly ES returns fires on the fat left tail of every busy afternoon.

| Number | Value |
| --- | --- |
| Return a year, net | −3.5% |
| Bills' return a year | +4.2% |
| Sharpe ratio | −2.21 |
| Maximum drawdown | −10.3% |
| In-market return a bar | −0.58 basis points (standard error 0.21) |
| In-market Sharpe a bar | −0.056 |
| Exposure null p-value | 1.00 |
| Deflated Sharpe ratio | 0.0003 |
| Verdict | **rejected** |

## Did the thesis hold?

No. In the six hours after a fall in ES, the yen and the franc fell against the dollar on average, by about half a basis point a bar in the record's in-market return. That is about 2.7 standard errors below zero, the wrong sign for a slow unwind. The test does not read the hour of the shock itself. In the hours after it, the havens lost ground on average. This agrees with `fx-hourly-shock-reversal`, which found no gain from fading large hourly moves in the pairs themselves, and with `gld-flight-after-spy-shock-hourly`, where gold also did not keep rising after an hour of falling stocks.

The whole sample is after the source's publication in 2012, so the `after the source` check reads only the after span: a Sharpe ratio of −1.02, as the check reports it. There is no span before it to compare.

## What the unit did without

- About 730 days of hourly bars, the length Yahoo keeps. The sample holds no crisis like 2008 or the franc floor's removal in 2015, the shocks in which a slow carry unwind is most likely. A longer hourly source (Dukascopy, under `wanted`) would test those.
- ES from Yahoo's continuous front month, read only as a signal. Its daily halt, from 17:00 to 18:00 New York time, gives a zero return, which cannot be a shock.
- No source tests a lagged hourly response of the havens: the step from Menkhoff and others' monthly risk factor to this rule is this test's own.

## Literature

No new issue. Menkhoff, Sarno, Schmeling and Schrimpf (2012) already has a review in `docs/literature/carry-fx-volatility.md`. No web search was made in this unattended run, so no other source was read.
