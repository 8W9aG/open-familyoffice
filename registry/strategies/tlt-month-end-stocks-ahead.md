# Long-term Treasuries in the daytime of the month's last session, after stocks beat bonds

Draw `draw-1223045058`: a revise draw of `tlt-month-end-refunding-last-session` for an hourly strategy in the bonds market. This thesis was written before any test.

## In brief

- **Claim:** Long Treasuries rise in the daytime of the month's last session after stocks beat bonds, because balanced funds must then buy bonds.
- **Rule:** Hold TLT from 10:30 to 16:00 New York time on the month's last session while SPY is ahead of TLT for the month, else bills.
- **Result:** Sharpe +0.23 and +2.1% a year, against bills' +1.8% a year, from 2002 to 2026, with a drawdown of 4%; rejected.

## The claim

Funds that hold fixed weights in stocks and bonds must buy bonds at the end of a month in which stocks beat bonds. So long-term Treasuries rise in the daytime of that month's last session. Hold TLT from 10:30 to 16:00 New York time on the last session of a month in which SPY is ahead of TLT, and hold bills at all other hours. The book earns more than bills after costs, and it does so also after 2019.

This is a new trial in the `treasury-month-end` family, and a revision of `tlt-month-end-refunding-last-session`.

## What failed in `tlt-month-end-refunding-last-session`

It held TLT on the last session of February, May, August and November, and was rejected with a deflated Sharpe ratio of 0.341. Its sessions earned +0.087% each over bills, with a t of +1.49. Two things failed:

- **It had too few sessions.** Four a year gave 98 in 24 years, so an edge of a few basis points cannot be told from luck.
- **Its condition was a proxy that never changes.** The calendar says when the Treasury issues new bonds. It does not say whether investors must buy bonds in this month. The condition failed from 2015 to 2019, when its sessions lost 0.03% each.

This trial replaces the calendar's four months with a measured condition, which can be true in any month. It keeps the parent's session and hours. It should hold more sessions, because stocks beat bonds in more than half of months.

## The mechanism

A pension fund or a balanced fund with a target such as 60% stocks and 40% bonds drifts from it as prices move. After a month in which stocks beat bonds, it holds too much in stocks and too little in bonds. Many such funds rebalance at the end of the month, so they sell stocks and buy bonds. They trade to a policy and not to a view, so their demand is not sensitive to price. A dealer that sells them duration asks a higher price for it.

The funds that buy at the month-end price lose to the rule. In a month when stocks trail bonds, the same funds sell bonds. That sale opposes the purchases of the index funds that the family's other units rest on, so the rule stays in bills.

The index funds' purchases come in each month, whichever asset is ahead. So the two demands add in the rule's months and offset in the others.

## The sources

- Hartley, J. S. and Schwarz, K. (2019). Predictable end-of-month Treasury returns. Working paper, Rodney L. White Center, Wharton. The month-end window rests on it. The family read only summaries, and its sample end was not read, so none is given. Its publication year is 2019, as the family's units give.
- Harvey, C. R., Mazzoleni, M. G. and Melone, A. (2025). The Unintended Consequences of Rebalancing. NBER working paper, as issue #1379 cites it from memory. The issue says that funds which rebalance to fixed weights at the end of each month or quarter trade on known dates. The paper was not read, so this thesis gives no number from it, and it does not say that the paper tests this rule.

No new source was read: this run is unattended, so it builds from the repo only. Issues #1207 and #1379 cover the two sources.

Two units tested a similar flow in currencies, and both were rejected: `gbp-uk-equity-rebalancing` and `fx-month-end-equity-hedge`. They are evidence against month-end flow rules in general. They do not test bonds.

## What the dependency graph says

Section 4 of `docs/tickers/TLT.md` (data_through 2026-12-16) says that the latest build has no usable edge into `TLT`. So no series in the graph predicts it, and `SPY` is not an exception. The thesis uses no edge from the graph.

## The exact rule

- Ticker: `TLT`, the iShares 20+ Year Treasury Bond ETF, on Alpha Vantage's hourly bars from July 2002. It reads `SPY` on the same source and never holds it.
- Horizon: hourly.
- Signal: hold `TLT` while all of these are true:
  - `market.ahead`'s `month_end` is 0: the bar is in the last session of the month.
  - The ratio of SPY's price to TLT's is above its value at the month's start, which is the last close of the month before. So SPY is ahead of TLT for the month to date. The rule reads this at each hour, so it can sell in the session if TLT overtakes SPY.
  - The New York clock is at or after 09:30 and before 15:30. This holds from the 09:30 bar's close (10:30) to the 15:30 bar's close (16:00), as the parent does.
- Parameters: `open_hour: 9.5`, `close_hour: 15.5` and `last: 0` from the parent. `month: 1` is the length of the block in months, and `even: 1` is the level at which the two funds are level. None is tuned, and no other value was tried.
- Sizing: the whole book in `TLT` while the signal holds, and bills otherwise.
- Benchmark: cash (three-month bills), because the book holds `TLT` for about 5.5 hours in some months.
- Family: `treasury-month-end`, so the deflated Sharpe ratio counts all six trials.

The prices leave out distributions. TLT pays about 0.2% to 0.4% a month and SPY less, so the ratio is a little too high, and the rule can hold in a month when the two are almost level.

## The result expected, and what refutes it

Expected: about 160 to 190 held sessions, which earn 8 to 15 bp each over bills, and which also earn more than bills from 2020. The last sessions of the other months earn less than the held ones.

Refuted if any of these is true:

- The return a year after costs is not above bills'.
- The deflated Sharpe ratio is below the harness's level.
- The held sessions from 2020 earn less than bills.
- The held sessions earn no more each than the last sessions that the rule leaves out. That would refute the mechanism, whatever the verdict.

What was known before the test: the parents' write-ups give the mean of all last sessions (+0.03% to +0.05% each), and the loss from 2020 in the months without a refunding (−0.18% each). No split of these sessions by the month's return on stocks and bonds was seen.

## The result

The test: `scripts/backtest.py tlt-month-end-stocks-ahead --family`, on Alpha Vantage's hourly bars from 2002-07-30 to 2026-12-22 (42,876 bars), with idle cash at the three-month bill rate and UK tax. The rule held TLT in 193 of the 293 last sessions, 1,062 bars.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.164 against the level 0.95, over 6 trials in the family. StepM does not reject a zero alpha. The harness's check of the excess after costs and tax fails: the mean excess over bills is −0.000003 a period.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | +67.2% | +54.1% |
| A year | +2.1% | +1.8% |
| Volatility | 1.4% | 0.2% |
| Sharpe ratio | +0.23 | — |
| Max drawdown | −3.8% | −0.0% |

Time in the market was 2.5%. Costs came to 5.2% of capital. The held bars earned +0.010% each, with an in-market PSR of 0.914. A null of random entries with the same exposure puts that at its 75th percentile (p = 0.25), so the shared pool's test at p = 0.05 fails.

Each held session earned this much more than bills, after costs, by the unit's own record:

| Span | Sessions | Mean a session | Share above bills | t |
| --- | --- | --- | --- | --- |
| 2002 to 2014 | 95 | +0.124% | 68% | +2.13 |
| 2015 to 2019 | 42 | +0.082% | 60% | +1.34 |
| 2020 to 2026 | 56 | −0.122% | 38% | −1.52 |
| All | 193 | +0.044% | 58% | +1.09 |

The next table splits the record of `tlt-month-end-last-session`, which holds every last session. So both groups pay the same costs and hold the same hours:

| Span | Stocks ahead (held here) | t | Stocks not ahead (left out here) | t |
| --- | --- | --- | --- | --- |
| 2002 to 2014 | +0.155% (95) | +2.59 | +0.003% (55) | +0.03 |
| 2015 to 2019 | +0.060% (42) | +0.92 | +0.024% (18) | +0.25 |
| 2020 to 2026 | −0.121% (56) | −1.45 | −0.014% (27) | −0.11 |
| All | +0.054% (193) | +1.32 | +0.002% (100) | +0.03 |

These counts include the cost of each sale, so they differ a little from the tables in the family's earlier write-ups. The 193 sessions' excess adds up to the record's whole excess over bills.

**The thesis did not hold.** The four tests that it set:

- The return a year is above bills': passed, +2.1% against +1.8%, before tax.
- The deflated Sharpe ratio: failed, 0.164 against 0.95.
- The held sessions from 2020 earn more than bills: failed, −0.12% each.
- The held sessions earn more than those left out: passed over the whole sample, +0.054% against +0.002%. But the difference has a t of only +0.68, and it has the opposite sign from 2020. So it is not evidence for the mechanism.

The mean of +0.044% a session is also below the 0.08% to 0.15% that the thesis expected.

**The after the source check fails.** The split is at the source's publication, 2019-12-31. Before it, the mean excess over bills is +0.0000050 a bar. After it, it is −0.0000056 a bar.

**As a revision, it did not improve.** Its Sharpe ratio is +0.23 against +0.38 for `tlt-month-end-refunding-last-session`. It fixed the parent's small sample, with 193 sessions against 98, but the edge a session fell by more than half. The new condition did not find the months in which the edge survived 2019. It did the opposite: the loss from 2020 is in the months when stocks were ahead.

A split made after the test: from 2020, the held sessions outside the refunding months lost 0.26% each (35 sessions, t −2.90), and those in the refunding months earned +0.10% (21 sessions, t +0.70). Before 2020, the held sessions outside the refunding months earned more than those in them. So neither condition is steady across the spans. A unit that joins the two conditions, or that sells TLT short in the losing months, would be fitted to this table. It would count as a trial here.

## What it did without

- **The flow itself.** SPY's lead over TLT is a proxy for what balanced funds must trade. The rule does not know their weights, their dates, or how many rebalance each quarter or inside a band.
- **The size of the lead.** The rule asks only whether SPY is ahead. A small lead and a large one count the same, although the demand should grow with the lead. No threshold was tried.
- **Distributions.** The ratio uses prices without distributions, so it favours SPY a little.
- **The index's pricing time.** The window holds to 16:00, an hour after Treasury indices price at about 15:00, and it starts at 10:30, not 09:30.
- **The sources.** Hartley and Schwarz (2019) was read only in summaries, and Harvey, Mazzoleni and Melone (2025) was not read.

## Wanted

`polygon-us-etf-intraday` (Polygon.io, paid, $29/month) is recorded under `wanted` in the spec: minute bars of TLT and SPY, to start the window at 09:30 and end it at 15:00. It is unlikely to change the verdict, because the edge reversed after 2019.

## Literature issues opened

None. Issue #1207 (Hartley and Schwarz, 2019) and issue #1379 (Harvey, Mazzoleni and Melone, 2025) are open and cover both sources.
