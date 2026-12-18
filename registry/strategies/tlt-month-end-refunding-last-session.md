# Long-term Treasuries in the daytime of the last session of a refunding month

Draw `draw-1218205238`: a revise draw of `tlt-month-end-last-session` for an hourly strategy in the bonds market. This thesis was written before any test.

## In brief

- **Claim:** Long Treasuries rise in the daytime of the last session of February, May, August and November, when new long bonds extend the index most.
- **Rule:** Hold TLT from 10:30 to 16:00 New York time on the last session of a refunding month, else bills.
- **Result:** Sharpe +0.38 and +2.2% a year, against bills' +1.8% a year, from 2002 to 2026, with a drawdown of 2%; rejected.

## The claim

The month-end demand for duration is largest in the months when the Treasury issues new long bonds: February, May, August and November, the quarterly refunding months. In those months the index adds new 10-, 20- and 30-year issues, and its duration extends most. So long-term Treasuries rise in the daytime of the last session of those four months. Hold TLT from 10:30 to 16:00 New York time on the last session of a refunding month, and hold bills at all other hours. The book earns more than bills after costs, and it does so also after 2019.

This is a new trial in the `treasury-month-end` family, and a revision of `tlt-month-end-last-session`.

## What failed in `tlt-month-end-last-session`

It held TLT from 10:30 to 16:00 on the last session of every month and was rejected: a DSR of 0.265 over 3 trials, and its excess after costs and tax was below zero. Costs were not the problem: they took only 10% of the Sharpe ratio before costs. Its held sessions earned about +0.11% over bills each to 2019, and −0.09% each from 2020 (t −1.5). `tlt-month-end-penultimate-session` then tested one cause, that the demand moved one session earlier. It did not show that: the second-to-last session did not grow after 2019.

That unit held every month the same. But the demand that the mechanism gives is not the same each month. It is in proportion to the index's extension, and the extension is large in four months and small in eight. A rule that holds all twelve months mixes a few months with a large demand and many months with a small one. In the small months, traders that buy early in anticipation of the rebalance can push the price above what the funds' small demand supports, and the last session then gives back. This trial tests whether the edge is still there where the mechanism says it is largest. It does not tune the window: the hours and the session are the parent's.

## The mechanism

Treasury indices, such as the Bloomberg US Treasury index, rebalance at the end of each month. They add the bonds that were issued and settled in the month, which makes the index's duration longer. A fund that tracks the index must buy duration to match it, at or near the month-end close, because its tracking error is measured against the close. That demand is known in advance and is not sensitive to price. Dealers that sell the duration ask a higher price as the close comes near. The funds that buy at the month-end price, and the holders that sell to them, lose to the rule.

The size of the extension depends on what was issued. A reopening adds to an issue that the index already holds, at a maturity that is a little shorter than a new issue's. A new 10-, 20- or 30-year issue adds a new bond at the longest maturity of its point on the curve. The registered auction data (`macro-calendar`, `auction.<key>`, #1395) show where the new issues come. From 2002 to 2026, every new issue of the 10-year note (99), the 20-year bond (27) and the 30-year bond (75) was auctioned in February, May, August or November. The other eight months had only reopenings, or no auction at all. The offerings of the three keys are also largest in those four months. For example, the 10-year's offerings total USD 629 to 696 billion in each refunding month, against 472 to 556 billion in the others. The new issues settle in the middle of the month, so they enter the index at that month's end.

## The sources

- Hartley, J. S. and Schwarz, K. (2019). Predictable end-of-month Treasury returns. Working paper, Rodney L. White Center, Wharton. The family's write-up (`treasury-month-end.md`) read only summaries: about 20 basis points a month of excess return at the 10-year maturity, from buying in the days just before month end and selling on it, tied to benchmark index rebalancing. Its sample end was not read, so none is given. Its publication year is 2019, as the family's units give. Whether the paper splits its result by the size of the extension was not read, so this thesis does not say it does.
- Federal Reserve Bank of New York, Liberty Street Economics (2024). End-of-month liquidity in the Treasury market. As summarised in `treasury-month-end.md`: the effect has grown over time and was essentially absent in the daily data before 2015.
- `registry/datasets/macro-calendar.yaml`, the Treasury auctions (#1395): the months of the new issues above, counted in this run from the stored series.
- `docs/tickers/MARKET-AHEAD.md` (data_through 2026-12-10), sections 3 and 4: `month_end` is 0 on the last session of each month, and is known in advance, except at the end of December 1999. `quarter_end` counts the weekdays to the next quarter's last session in the same way.

No new source was read: this run is unattended, so it builds from the repo only. Issue #1207 covers Hartley and Schwarz (2019).

## What the dependency graph says

Section 4 of `docs/tickers/TLT.md` (data_through 2026-12-16) says that the latest build has no usable edge into `TLT`. `MARKET-AHEAD` is a countdown with no price, and gives no edges. The thesis uses no edge from the graph.

The same section gives August as TLT's month with the highest mean daily return, and calls it the extreme of 17 means, not evidence of a pattern. That is a fact about whole months, read with hindsight, and this rule does not rest on it. It is noted here because August is one of the rule's four months.

## The exact rule

- Ticker: `TLT`, the iShares 20+ Year Treasury Bond ETF, on Alpha Vantage's hourly bars from July 2002. TLT has a quoted spread of about 1 bp in the registry.
- Horizon: hourly.
- Signal: hold `TLT` while all of these are true:
  - `market.ahead`'s `month_end` is 0: the bar is in the last session of the month.
  - `market.ahead`'s `quarter_end` is from 10 to 30. On the last session of a month, it is 20 to 23 in February, May, August and November, 0 in a quarter's last month, and 40 to 45 in a quarter's first month, from 2002 to 2026. So the bounds 10 and 30 pick the refunding months with a wide margin on each side.
  - The New York clock is at or after 09:30 and before 15:30. With bars stamped at their start, this holds from the 09:30 bar's close (10:30) to the 15:30 bar's close (16:00), as the parent does.
- Parameters: `open_hour: 9.5`, `close_hour: 15.5`, `last: 0` from the parent. `quarter_low: 10` and `quarter_high: 30` sit between the counts of the three kinds of month. None is tuned.
- Sizing: the whole book in `TLT` while the signal holds, and bills otherwise.
- Benchmark: cash (three-month bills), because the book holds `TLT` for about 5.5 hours four times a year.
- Family: `treasury-month-end`, so the deflated Sharpe ratio counts all five trials.

## The result expected, and what refutes it

Expected: the held sessions earn more over bills than the parent's sessions did, about 15 to 25 bp a session, and they earn more than bills also from 2020. The rule holds about 98 sessions in 24 years, so its t will be small. The book is exposed less than 1% of the time, so its return a year will be close to bills'.

Refuted if the return a year after costs is not above bills', if the deflated Sharpe ratio is below the harness's level, or if the held sessions from 2020 earn less than bills. A mean a session that is not above the parent's mean would refute the mechanism's claim that the extension's size sets the demand, whatever the verdict.

## The result

The test: `scripts/backtest.py tlt-month-end-refunding-last-session --family`, on Alpha Vantage's hourly TLT bars from 2002-07-30 to 2026-12-17 (42,855 bars), with idle cash at the three-month bill rate and UK tax. The rule held TLT in 98 sessions, 484 bars, all of them the last sessions of February, May, August and November.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.341 against the level 0.95, over 5 trials in the family. StepM does not reject a zero alpha. The harness's check of the excess after costs and tax passes, but only just: the mean excess over bills rounds to 0.000000 a period.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | +71.0% | +54.0% |
| A year | +2.2% | +1.8% |
| Volatility | 1.2% | 0.2% |
| Sharpe ratio | +0.38 | — |
| Max drawdown | −2.1% | −0.0% |

Time in the market was 1.4%. Costs came to 2.5% of capital. The held bars earned +0.020% each, with an in-market PSR of 0.981. A null of random entries with the same exposure puts that at its 90th percentile (p = 0.11), so the shared pool's test at p = 0.05 fails.

Each held session earned this much more than bills over the same bars, after costs. The same count, on the refreshed record of `tlt-month-end-last-session`, gives its sessions in the other eight months:

| Span | Refunding sessions | Mean a session | Share above bills | t | Other months, sessions | Other months, mean | Other months, t |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2002 to 2014 | 50 | +0.095% | 64% | +1.13 | 100 | +0.079% | +1.49 |
| 2015 to 2019 | 20 | −0.034% | 70% | −0.33 | 40 | +0.079% | +1.68 |
| 2020 to 2026 | 28 | +0.159% | 64% | +1.36 | 55 | −0.177% | −2.97 |
| All | 98 | +0.087% | 65% | +1.49 | 195 | +0.007% | +0.19 |

By this count the parent's 293 sessions earned +0.033% each. That differs from its own write-up's +0.053%, because the two counts take the bars of a session differently, as the write-up of `tlt-month-end-penultimate-session` also found.

**The thesis did not hold.** Two of its three tests pass: the return a year is above bills', and the sessions from 2020 earn more than bills, +0.16% each. The third fails: the deflated Sharpe ratio is 0.341, far below the level. The mean a session is above the parent's, +0.087% against +0.033%, so the mechanism's claim is not refuted. But it is about half of the 15 to 25 bp that the thesis expected, and its t of +1.5 over 98 sessions is not significant.

**The after the source check passes.** The split is at the source's publication, 2019-12-31. Before it, the mean excess over bills is +0.0000020 a bar. After it, it is +0.0000037 a bar. This is the only member of the family whose excess is larger after the paper than before.

What the split shows: the parent's reversal after 2019 came from the eight months with small extensions. Those sessions earned −0.18% each from 2020, with a t of −3.0, and the refunding months' sessions earned +0.16%. That is the pattern that the mechanism predicts. But the refunding months did not show it from 2015 to 2019, when they earned less than the other months. With 28 sessions from 2020, the difference may be chance. A sixth trial in this family would also have to beat a DSR that counts six trials.

A caution on the order of work: the thesis and this rule were committed and pushed (in the claim commit) before the test. But the parent's existing record was then split by month before this unit's run finished. That could not change the rule, but it is reported here. The split of the other months from 2020 is now known, so a later trial that holds only those months short, or that changes the months, was fitted after the fact and must count as a trial here.

## What it did without

- **The extension itself.** The rule uses the month as a proxy for the size of the index's extension. The index's own month-end duration change is not free, and the auction data give new issues but not the index's weights. In a month with a small refunding or a large reopening, the proxy is wrong.
- **The opening hour and the index's pricing time.** Alpha Vantage's first bar closes at 10:30, and the window holds to 16:00, an hour after the index prices at about 15:00. Minute bars would let the rule start at 09:30 and sell at 15:00.
- **A short sample.** 98 sessions in 24 years, 28 of them from 2020. No test on this sample can separate an edge of a few basis points a session from zero.
- **The source.** Only summaries of Hartley and Schwarz (2019) were read, and no new source was read in this unattended run.

## Wanted

`polygon-us-etf-intraday` (Polygon.io, paid, $29/month) is recorded under `wanted` in the spec: minute bars of TLT, to end the window at the index's 15:00 pricing and to start it at 09:30.

## Literature issues opened

None. Issue #1207 (Hartley & Schwarz, 2019, with the New York Fed's 2024 post) is open and covers both sources.
