# The yen and the franc in the hours after a fall in S&P 500 futures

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
