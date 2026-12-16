# Long-term Treasuries in the daytime of the month's second-to-last session

Draw `draw-1215203356`: a revise draw of `tlt-month-end-last-session` for an hourly strategy in the bonds market. This thesis was written before any test.

## In brief

- **Claim:** Since 2020 the month-end demand for long Treasuries comes one session earlier, on the month's second-to-last session.
- **Rule:** Hold TLT from 10:30 to 16:00 New York time on the month's second-to-last session, else bills.
- **Result:** Sharpe +0.32 and +2.3% a year, against bills' +1.8% a year, from 2002 to 2026, with a drawdown of 8%; rejected.

## The claim

Since 2020 the month-end demand for duration comes one session earlier than the index's rebalance. So long-term Treasuries rise in the daytime of each month's second-to-last session. Hold TLT from 10:30 to 16:00 New York time on that session, and hold bills at all other hours. The book earns more than bills after costs, and it does so also after 2019.

This is a new trial in the `treasury-month-end` family, and a revision of `tlt-month-end-last-session`.

## What failed in `tlt-month-end-last-session`

It held TLT from 10:30 to 16:00 on the last session of each month and was rejected: a DSR of 0.265 over 3 trials, and its excess after costs and tax was below zero. Costs were not the problem: they took only 10% of the Sharpe ratio before costs. The problem was time. Its held sessions earned about +0.11% over bills each to 2019 (t +2.4 to 2014, +2.2 from 2015 to 2019), and −0.09% each from 2020 (t −1.5). Its write-up gave a possible cause and did not test it: dealers and other traders now buy before the last session, so the pressure comes earlier and the last session gives back a part of it.

This trial tests that cause, with one change: it holds the same hours one session earlier. If the cause is true, the second-to-last session earns more than bills, and most of all after 2019.

## The mechanism

Treasury indices rebalance at the end of each month and add the bonds issued in the month, which makes their duration longer. Funds that track an index buy duration to match it, near the month-end close. That demand is known in advance and is not sensitive to price. When a predictable flow is published in research (Hartley and Schwarz, 2019) and is large, other traders buy before it and sell to the funds at the close. Then the price rise moves to the sessions before the rebalance, and the last session can fall as those traders sell. The funds that buy at the month-end price lose to the rule, and so do the holders who sell on the second-to-last session.

If the traders buy two or more sessions before the rebalance, or over many days, this window catches only a part of the rise, and the rule fails.

## The sources

- Hartley, J. S. and Schwarz, K. (2019). Predictable end-of-month Treasury returns. Working paper, Rodney L. White Center, Wharton. The family's write-up (`treasury-month-end.md`) read only summaries: about 20 basis points a month of excess return at the 10-year maturity, from buying in the days just before month end, tied to benchmark index rebalancing. Its sample end was not read, so none is given. Its publication year is 2019.
- Federal Reserve Bank of New York, Liberty Street Economics (2024). End-of-month liquidity in the Treasury market. As summarised in `treasury-month-end.md`: the effect has grown over time and was essentially absent in the daily data before 2015.
- `tlt-month-end-last-session.md`: the reversal of the last session's daytime after 2019, which this trial explains.
- `docs/tickers/MARKET-AHEAD.md` (data_through 2026-12-10), sections 3 and 4: `month_end` counts sessions to the last session of the month, and is known in advance, except at the end of December 1999.

No new source was read: this run is unattended, so it builds from the repo only. Issue #1207 covers Hartley and Schwarz (2019).

## What the dependency graph says

No ticker report covers `TLT`. The report on `MARKET-AHEAD` describes a countdown with no price, so it gives no edges. The thesis uses no edge from the graph.

## The exact rule

- Ticker: `TLT`, on Alpha Vantage's hourly bars from July 2002, with a quoted spread of about 1 bp.
- Horizon: hourly.
- Signal: hold `TLT` while `market.ahead`'s `month_end` is 1 (the bar is in the second-to-last session of the month) and the New York clock is at or after 09:30 and before 15:30. With bars stamped at their start, this holds from the 09:30 bar's close (10:30) to the 15:30 bar's close (16:00), as `tlt-month-end-last-session` does.
- Parameters: `open_hour: 9.5`, `close_hour: 15.5`, `session: 1`. The hours are the revised unit's. The session is the one that its write-up's cause names, and is not tuned.
- Sizing: the whole book in `TLT` while the signal holds, and bills otherwise.
- Benchmark: cash (three-month bills).
- Family: `treasury-month-end`, so the deflated Sharpe ratio counts all four trials.

## The result expected, and what refutes it

Expected: a positive mean excess over bills in the held sessions after costs, of a few basis points a session, and positive also from 2020. The book is exposed less than 3% of the time, so its return a year will be close to bills'.

Refuted if the return a year after costs is not above bills', if the deflated Sharpe ratio is below the harness's level, or if the held sessions from 2020 earn less than bills. A pass before 2020 with a fail after it would show that the cause is wrong: the pressure did not move to this session.

## The result

The test: `scripts/backtest.py tlt-month-end-penultimate-session --family`, on Alpha Vantage's hourly TLT bars from 2002-07-30 to 2026-12-14 (42,834 bars), with idle cash at the three-month bill rate and UK tax. The rule held TLT in 280 sessions, 1,686 bars.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.291 against the level 0.95, over 4 trials in the family. StepM does not reject a zero alpha. The harness's check of the excess after costs and tax fails: the mean excess over the benchmark (bills) is −0.000006 a period.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | +73.2% | +54.0% |
| A year | +2.3% | +1.8% |
| Volatility | 1.6% | 0.2% |
| Sharpe ratio | +0.32 | — |
| Max drawdown | −7.6% | −0.0% |

Time in the market was 3.9%. Costs came to 7.2% of capital. The held bars earned +0.009% each after costs, with an in-market PSR of 0.972, and a null of random entries with the same exposure puts that at its 79th percentile (p = 0.21).

Each held session earned this much more than bills over the same bars, after costs. The numbers come from the records of both units in this PR, by the same count, so the last session's numbers differ a little from its own write-up's:

| Span | Sessions | Mean a session | Share above bills | t | Last session, mean | Last session, t |
| --- | --- | --- | --- | --- | --- | --- |
| 2002 to 2014 | 142 | +0.062% | 60% | +1.58 | +0.110% | +2.08 |
| 2015 to 2019 | 58 | +0.054% | 55% | +1.00 | +0.058% | +1.08 |
| 2020 to 2026 | 80 | +0.035% | 59% | +0.66 | −0.076% | −1.12 |
| All | 280 | +0.053% | 59% | +1.92 | +0.046% | +1.32 |

**The thesis did not hold.** Two of its three tests pass: the return a year is above bills', and the sessions from 2020 earn more than bills. The third fails: the deflated Sharpe ratio is 0.291, far below the level.

**The after the source check passes, but weakly.** The split is at the source's publication, 2019-12-31. Before it, the mean excess over bills is +0.0000033 a bar. After it, it is +0.0000017 a bar, still positive but half the size.

The cause that the revised unit's write-up gave is not shown. From 2020 the second-to-last session earned +0.035% a session over bills and the last session −0.076%, which is the order that the cause predicts. But the second-to-last session did not grow after 2019, as it must if the pressure moved to it: it earned less than before, and its t of +0.66 is far from significance. A more likely reading is that the second-to-last session has a small, steady drift and the last session lost its own. Over the whole sample the two sessions earn about the same, and neither passes the deflated Sharpe ratio.

This unit has a higher Sharpe ratio than any other member of the family (+0.32, against +0.23, +0.05 and −0.56). Four trials cost the family's deflated Sharpe ratio, and a fifth trial of another session would need a much larger edge to pass.

## What it did without

- **The opening hour.** Alpha Vantage's first bar closes at 10:30, so the rule misses 09:30 to 10:30 of the session.
- **A missing last bar.** When the session has no 15:30 bar, from an early close or a gap in the data, the rule holds TLT to 10:30 of the next session, which is the month's last session. This happens in few months.
- **The source.** Only summaries of Hartley and Schwarz (2019) were read, and no new source was read in this unattended run.

## Wanted

`polygon-us-etf-intraday` (Polygon.io, paid, $29/month) is recorded under `wanted` in the spec: minute bars of TLT, to hold the whole session from 09:30.

## Literature issues opened

None. Issue #1207 (Hartley and Schwarz, 2019, with the New York Fed's 2024 post) is open and covers both sources.
