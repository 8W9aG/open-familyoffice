# Long-term Treasuries over the month's last three sessions

Draw `draw-1227100231`: a revise draw of `treasury-month-end` for a daily strategy in the bonds market. This thesis was written before any test.

## The claim

Long-term Treasuries rise over the last three sessions of each month, when bond index funds buy duration for the index's month-end extension. Hold TLT for the returns of those three sessions, sell at the month's last close, and hold bills otherwise. The book earns more than bills after costs, and it does so also after 2019.

This is a new trial in the `treasury-month-end` family, and a revision of `treasury-month-end`.

## What failed in `treasury-month-end`

It was rejected. Its Sharpe ratio over bills is −0.63, and costs take 96% of its Sharpe ratio before costs. This revision addresses two faults.

- **It held the wrong days.** Its thesis is to hold the last three trading days "through the month's last close". Its rule is `month_end(weekdays) <= 3`. But a daily rule reads the bars closed by the start of day d, fills at d's close, and earns the return of day d + 1 (`registry/README.md`, *When a rule acts*). So the count that the rule reads is two sessions older than the return that it earns. The exposures in the unit's record show the effect. Of its 851 held sessions, 266 are the last session of a month, 291 are the first session of the next month, and 292 are the second. For example, it held 30 August, 3 September and 4 September 2002. Two of each three held sessions came after the demand that the thesis names had passed.
- **It paid an estimated spread.** IEF has no quoted spread in the registry, so its costs come from the range estimate. TLT has a quoted spread of 1 basis point.

`treasury-month-end-tlt` made the change of ticker, but it kept the rule. Its record holds the same 851 sessions. So neither daily unit tested the claim. The family's three hourly units that hold the last session, and the one that holds the second-to-last session, did hold the days that they name, but only from 10:30 to 16:00. No unit has held the nights before the month's last close, or the third-to-last session.

## The mechanism

Treasury indices rebalance at the last close of each month. They add the bonds issued in the month and drop those with less than a year left, so the index's duration gets longer. A fund that tracks the index must buy duration to match it, near that close. The demand is known in advance, and it does not depend on the price. Dealers and other traders who supply the bonds raise the price in the days before. The index funds, which buy at the month-end price, lose to the rule.

The pressure is temporary, so the price should stop rising, or fall back, when the month ends. That is why the exit must be at the last close, and why a window that starts two sessions late can lose the edge.

## The sources

- Hartley, J. S. and Schwarz, K. (2019). Predictable end-of-month Treasury returns. Working paper, Rodney L. White Center, Wharton. The family's write-up (`treasury-month-end.md`) read only summaries: about 20 basis points a month of excess return at the 10-year maturity, from buying in the days just before month end and selling on it. Its sample end was not read, so none is given. Its publication year is 2019.
- Federal Reserve Bank of New York, Liberty Street Economics (2024). End-of-month liquidity in the Treasury market. As summarised in `treasury-month-end.md`: the effect has grown over time, and was essentially absent in the daily data before 2015.
- `docs/tickers/MARKET-AHEAD.md` (data_through 2026-12-10), sections 3 and 4: the `month_end` field counts the weekdays to the month's last session, and is known in advance.

No new source was read: this run is unattended, so it builds from the repository only. Issue #1207 covers the first two sources.

## What the dependency graph says

Section 4 of `docs/tickers/TLT.md` (data_through 2026-12-16) says that the latest build has no usable edge into `TLT`. `MARKET-AHEAD` is a countdown with no price, and has no edges. The thesis uses no edge.

## The exact rule

- Ticker: `TLT`, on Yahoo's daily bars from July 2002, with its quoted spread of 1 basis point.
- Horizon: daily. The rule acts on day d, fills at d's close, and earns the return of the next session.
- Signal: hold `TLT` when `market.ahead`'s `month_end` on day d is from `near: 1` to `far: 3`. The field is 0 on the month's last session. So the rule buys at the close three weekdays before the last session, and sells at the last session's close. It earns the returns of the last three sessions of the month. When a holiday falls in those weekdays, it earns two.
- The field counts to the last session, so a holiday on the month's last weekday does not move the window, as it does for the `month_end` operator.
- Parameters: the window of three sessions is the parent's own and is not tuned. No other window was tried.
- Sizing: the whole book in `TLT` while the signal holds, and bills otherwise.
- Benchmark: `TLT` bought and held, as for the family's two daily units.
- Family: `treasury-month-end`, so the deflated Sharpe ratio counts all seven trials.

## The result expected, and what refutes it

Expected: a mean excess over bills of 20 to 40 basis points a month after costs. TLT's duration is about twice that of the source's 10-year note, but its maturity is not the one that the source's figure is for.

Refuted if any of these is true:

- The return a year after costs is not above bills'.
- The deflated Sharpe ratio is below the harness's level.
- The held sessions from 2020 earn less than bills.
- The held sessions earn no more each than TLT's other sessions. That would refute the mechanism, whatever the verdict.

What was known before the test: the results of the family's six units. The daytime of the last session earned about +0.11% over bills to 2019 and lost 0.09% from 2020. The daytime of the second-to-last session gave a Sharpe ratio of +0.18. The daily TLT unit, on the last session and the next two, gave +0.02. The fault in the days was found from the dates in the parent's record, not from any return on the days that this rule adds.
