# Long-term Treasuries in the daytime of the month's last session, after stocks beat bonds

Draw `draw-1223045058`: a revise draw of `tlt-month-end-refunding-last-session` for an hourly strategy in the bonds market. This thesis was written before any test.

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
