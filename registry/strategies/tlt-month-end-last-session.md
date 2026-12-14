# Long-term Treasuries in the daytime of the month's last session

Draw `draw-1214060223`: an explore draw for an hourly strategy in the bonds market. This thesis was written before any test.

## The claim

Long-term Treasuries rise in the daytime hours of each month's last session, when bond index funds buy duration for the index's month-end extension. So hold TLT from 10:30 to 16:00 New York time on the last session of each month, and hold bills at all other hours. The book earns more than bills after costs.

This is a new trial in the `treasury-month-end` family. `treasury-month-end` held IEF and `treasury-month-end-tlt` held TLT, each over the last three trading days of the month on daily bars. Both were rejected. Before costs, the IEF unit's held days earned more than bills, and costs took 88% of its Sharpe ratio. This trial makes two changes to address that:

- It holds only the hours that are nearest to the rebalance, so each month pays one round trip for about 5.5 hours of exposure, not for three days and nights.
- It finds the last session from `market.ahead`'s `month_end` field, which counts sessions. The `month_end` operator counts weekdays, and so it is one day off in the months whose last weekday is a holiday (`docs/tickers/MARKET-AHEAD.md`, section 4).

## The mechanism

Treasury indices, such as the Bloomberg US Treasury index, rebalance at the end of each month. They add the bonds issued in the month, which makes the index's duration longer. A fund that tracks the index must buy duration to match it. It buys at the month-end close or near it, because its tracking error is measured against the close. That demand is known in advance and is not sensitive to price. Dealers that sell the duration to the funds ask a higher price as the close comes near. The funds that buy at the month-end price, and the holders that sell to them, lose to the rule.

The daily units held three days and also the nights. If the pressure is largest in the last hours before the rebalance, a window of those hours keeps most of the gain and pays less in exposure to the rest of the market. If the pressure comes earlier, as dealers buy in advance, this window misses it and the rule fails.

## The sources

- Hartley, J. S. and Schwarz, K. (2019). Predictable end-of-month Treasury returns. Working paper, Rodney L. White Center, Wharton. The family's write-up (`treasury-month-end.md`) read only summaries: about 20 basis points a month of excess return at the 10-year maturity, from buying in the days just before month end and selling on it, tied to benchmark index rebalancing. Its sample end was not read, so none is given. Its publication year is 2019.
- Federal Reserve Bank of New York, Liberty Street Economics (2024). End-of-month liquidity in the Treasury market. As summarised in `treasury-month-end.md`: the effect has grown over time and was essentially absent in the daily data before 2015.
- `docs/tickers/MARKET-AHEAD.md` (data_through 2026-12-10), sections 3 and 4: `month_end` is 0 on the last session of each month, 562 times from 1980, and is known in advance, except at the end of December 1999.

No new source was read: this run is unattended, so it builds from the repo only. Issue #1207 covers Hartley and Schwarz (2019).

## What the dependency graph says

No ticker report covers `TLT`, and the draw's suggested edges lead to `VWEHX` and `HYG`, not to `TLT`. The report on `MARKET-AHEAD` describes a countdown with no price, so it gives no edges. The thesis uses no edge from the graph.

## The exact rule

- Ticker: `TLT`, the iShares 20+ Year Treasury Bond ETF, on Alpha Vantage's hourly bars from July 2002. TLT has a quoted spread of about 1 bp in the registry.
- Horizon: hourly.
- Signal: hold `TLT` while `market.ahead`'s `month_end` is 0 (the bar is in the last session of the month) and the New York clock is at or after 09:30 and before 15:30. With bars stamped at their start, this holds from the 09:30 bar's close (10:30) to the 15:30 bar's close (16:00), as `tlt-daytime-session` does.
- Parameters: `open_hour: 9.5`, `close_hour: 15.5`, `last: 0`. They are taken from `tlt-daytime-session` and the field's definition, and are not tuned.
- Sizing: the whole book in `TLT` while the signal holds, and bills otherwise.
- Benchmark: cash (three-month bills), because the book holds `TLT` for about 5.5 hours a month.
- Family: `treasury-month-end`, so the deflated Sharpe ratio counts all three trials.

## The result expected, and what refutes it

Expected: a positive mean return over bills in the held hours, after costs, of a few basis points a month. It should be larger after 2015, as the New York Fed finds for the daily effect. The book is exposed less than 3% of the time, so its return a year will be close to bills'.

Refuted if the return a year after costs is not above bills', or if the deflated Sharpe ratio is below the harness's level. A positive return that the deflated Sharpe ratio does not pass shows only that the hours can be good, not that they pay.
