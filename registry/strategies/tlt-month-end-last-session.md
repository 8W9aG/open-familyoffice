# Long-term Treasuries in the daytime of the month's last session

Draw `draw-1214060223`: an explore draw for an hourly strategy in the bonds market. This thesis was written before any test.

## In brief

- **Claim:** Long Treasuries rise in the daytime of each month's last session, when index funds buy duration.
- **Rule:** Hold TLT from 10:30 to 16:00 New York time on the month's last session, else bills.
- **Result:** Sharpe +0.23 and +2.2% a year, against bills' +1.8% a year, from 2002 to 2026, with a drawdown of 5%; rejected.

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

## The result

The test: `scripts/backtest.py tlt-month-end-last-session --family`, on Alpha Vantage's hourly TLT bars from 2002-07-30 to 2026-12-11 (42,827 bars), with idle cash at the three-month bill rate and UK tax. The rule held TLT in 293 sessions, 1,760 bars.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.265 against the level 0.95, over 3 trials in the family. StepM does not reject a zero alpha. The harness's check of the excess after costs and tax fails: the mean excess over the benchmark (bills) is −0.000007 a period.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | +70.5% | +53.9% |
| A year | +2.2% | +1.8% |
| Volatility | 2.0% | 0.2% |
| Sharpe ratio | +0.23 | — |
| Max drawdown | −5.1% | −0.0% |

Time in the market was 4.1%. Costs came to 7.7% of capital, 10% of the Sharpe ratio before costs. The held bars earned +0.008% each after costs, with an in-market PSR of 0.921, and a null of random entries with the same exposure puts that at its 73rd percentile (p = 0.27).

Each held session, from these records, earned this much more than bills over the same bars, after costs:

| Span | Sessions | Mean a session | Share above bills | t |
| --- | --- | --- | --- | --- |
| 2002 to 2014 | 150 | +0.110% | 67% | +2.43 |
| 2015 to 2019 | 60 | +0.106% | 65% | +2.19 |
| 2020 to 2026 | 83 | −0.088% | 43% | −1.51 |
| All | 293 | +0.053% | 60% | +1.75 |

**The thesis did not hold.** Its refutation was a return a year after costs not above bills', or a deflated Sharpe ratio below the level. The return a year is above bills', but the deflated Sharpe ratio fails, and so does the harness's excess check after tax.

**The after the source check fails.** The source's date is its publication, 2019, so the split is at 2019-12-31. Before it, the mean excess over bills is +0.0000058 a bar. After it, the mean excess is −0.0000058 a bar. The sessions earned about 11 bp each over bills to 2019, more than the family's daily units did, which agrees with the mechanism. From 2020 the sign is reversed, with a t of −1.5. The New York Fed found that the daily effect grew after 2015. In these hours it did not grow after 2015, and it went away after the paper was published. A possible cause is that dealers and other traders now buy before the last session, so the pressure comes earlier and the last session gives back a part of it. This is not tested here.

Before 2020 this unit did better than `treasury-month-end-tlt` (Sharpe +0.05) with much less risk: its drawdown is 5% against 21%. A window of a few hours paid for its one round trip a month, as the thesis expected. The problem is not cost. It is that the edge is not there after 2019.

## What it did without

- **The index's pricing time.** Bloomberg's Treasury indices price bonds at about 15:00 New York time, but the hourly bars show only the 15:30 bar's close at 16:00. So the window includes an hour after the index's price, which can give back a part of the pressure. Minute bars would let the rule sell at 15:00.
- **The opening hour.** Alpha Vantage's first bar closes at 10:30, so the rule misses 09:30 to 10:30 of the last session.
- **Early closes.** On an early close with no 15:30 bar, the rule holds TLT to 10:30 of the next session. That happens in few months, because the last session of a month is seldom an early close.
- **The source.** Only summaries of Hartley and Schwarz (2019) were read, and no new source was read in this unattended run.

## Wanted

`polygon-us-etf-intraday` (Polygon.io, paid, $29/month) is recorded under `wanted` in the spec: minute bars of TLT, to end the window at the index's 15:00 pricing and to start it at 09:30.

## Literature issues opened

None. Issue #1207 (Hartley & Schwarz, 2019, with the New York Fed's 2024 post) is open and covers both sources.
