# Silver for the week after an extreme trade by the hedgers

## In brief

- **Claim:** Silver earns more in the week after the commercial hedgers' net purchase of silver futures is far above its usual size, and less after a net sale far above it.
- **Rule:** Hold SLV long for one report week when the z-score of the hedgers' weekly trade over 156 reports is above 1.5, short when below -1.5, and cash otherwise.
- **Result:** Sharpe -0.34 against SLV's +0.28 from 2006 to 2026, with a drawdown of 64% against 76%; rejected.

## The claim

In the week after the commercial hedgers in COMEX silver futures make an unusually large net purchase, silver earns more than usual, and in the week after an unusually large net sale, it earns less. So hold SLV long for one report week only when the hedgers' latest weekly trade is far above its usual size, short only when it is far below, and hold cash in all other weeks. Net of costs, this book earns more per unit of risk than SLV held long.

This is a revision of silver-hedgers-weekly-trades, trial 3 of its family. Trial 1 read silver by the sign of the hedgers' trade, so it traded every week whatever the trade's size. It changed side about 21 times a year, and its costs took about 12% a year. Its write-up named this as the first thing it did without: "this rule reads one market, by the sign of Q only, so it trades every week whatever Q's size". Trial 2 (commodity-hedgers-weekly-trades) sorted eight futures instead. It found no spread before costs, and the futures' roll jumps and range-estimated spreads dominated it. This trial goes back to SLV, which has no roll, and keeps only the weeks that most resemble the paper's extreme quintiles.

## The mechanism

This is the short-term premium of Kang, Rouwenhorst and Tang (2020). Over a week, most position changes come from impatient speculators who want to trade now, and the commercial hedgers take the other side. The speculators pay for immediacy, so the price overshoots in the direction of their trade and reverts in the weeks after. A buyer on the hedgers' side earns the reversion, and the speculators who push the price lose to it. The paper's spread is between the extreme quintiles of the net trade. A large trade is a large demand for liquidity, so the overshoot, and the reversion, should be largest in the weeks of extreme trades. A small trade is mostly noise, and trading it pays the spread for nothing.

## The sources

- Kang, Rouwenhorst and Tang (2020), "A Tale of Two Premiums: The Role of Hedgers and Speculators in Commodity Futures Markets", *Journal of Finance* 75(1), pp. 377–417. As for trial 1, the working paper of 4 December 2016 is the version read. Its data runs "from 1994/01/02 to 2014/11/01", so the sample end is 2014-11-01, and the publication is the year 2020. The signal is the paper's Q: the change in the commercials' net long position from one report to the next, over the open interest at the start of the week. The paper's spread is between the quintiles of Q, so between its extremes. Issue #1107 is the open literature issue.
- No new source. This run is unattended, so no web source was read.

## What the dependency graph says

No ticker report (`docs/tickers/SLV.md`) exists. SLV is a member of the graph (build of 2026-12-08), but the COT series is not. The thesis uses no edge of the graph, and the spec names none.

## The exact rule

- Ticker: SLV, the iShares Silver Trust.
- Signal series: `cftc-cot` symbol `legacy.SI`: `comm_net` and `open_interest`. Each report is read only from its release.
- Q: the change of `comm_net` from the report before to the latest report, over the open interest of the report before, as in trial 1.
- Score: the z-score of the latest Q over the last 156 reports (`window: 156`, three years), so the size of a trade is judged against its recent usual size.
- Side: `band(z, open, close, 1)`, with `open: 1.5` and a window of 1 report. Long while the latest z is above 1.5, short while it is below −1.5, else cash. With a window of one report, the side is decided by the latest report only, so each position lasts one report week. `close: 0` has no effect at that window.
- Sizing: `side: sign`, all of the book in SLV when a side is open.
- Horizon: weekly, as trial 1, so the rule acts on the prices after each Friday release.
- Benchmark: the default, SLV held long.
- The parameters are set before the test: 156 reports, as three years is a usual z-score window for weekly data, and 1.5, about the outer 7% of each tail of a normal law, so near the paper's extreme quintiles but tighter. No other values are tried.

## The result expected, and what refutes it

Expected: the rule is in the market in about one week in seven, so its costs are a fraction of trial 1's. If the paper's reversion is in silver's extreme weeks, the net Sharpe ratio is above SLV's.

Refuted if the net Sharpe ratio is at or below SLV's, or if the deflated Sharpe ratio is below the harness's level over the family's three trials. Trial 1 found a small continuation, not a reversion, in silver's weeks after the hedgers' trades. If that holds also in the extreme weeks, this rule loses before costs too, and the thesis is refuted for silver.

## The result

The harness ran the spec from 1 May 2006 to 9 December 2026, 5,186 daily bars, rebalanced once a week (`backtests/silver-hedgers-extreme-weeks.json`). It reran the family's other members, silver-hedgers-weekly-trades and commodity-hedgers-weekly-trades, whose verdicts stay rejected. Three trials in the family.

| | The rule, net | SLV held long |
| --- | --- | --- |
| Return a year | -3.3% | +5.6% |
| Sharpe ratio | -0.34 | +0.28 |
| Volatility | 12.4% | 33.5% |
| Max drawdown | -63.9% | -76.3% |

The verdict is **rejected**. The deflated Sharpe ratio is 0.000 against the level of 0.95, over three trials. StepM doesn't reject a zero alpha. The mean excess over SLV after costs is -0.054% a day. The book is in the market on 570 of 5,186 days, 11.0% of the time, as the thesis expected, and its turnover is 0.037 of capital a day, against 0.16 for trial 1.

**Before costs.** The harness's `trading speed` check says that costs take about 24 times the Sharpe ratio before costs. So before costs, the Sharpe ratio is about +0.01, which is zero for practical purposes. Fewer trades cut the costs from about 12% a year in trial 1 to about 3.5% a year here (the gap between a return of about +0.2% a year before costs, at 12.4% volatility, and -3.3% after), but there is no edge before costs for the lower costs to keep.

**In the market.** On its 570 days in the market, the book's mean return after costs is -0.107% a day, with a probabilistic Sharpe ratio of 0.12. The harness's exposure null puts it at the 1.3rd percentile of books that hold SLV, long or short, on the same number of random days (p = 0.987 against a better-than-chance book). So the weeks after the extreme trades were worse for this rule than random weeks, as trial 1 found for all weeks.

**After the source.** The `after the source` check splits at the sample end, 1 November 2014. Before it, over 2,143 bars, the net Sharpe ratio is -0.41 against SLV's +0.22. After it, over 3,043 bars, it is -0.07 against +0.43. So the edge didn't hold inside the paper's sample, and it didn't hold after it.

**Did the thesis hold?** No. Keeping only the extreme weeks did what it was meant to do to the costs, but it didn't find a reversion. In silver, the week after an extreme trade by the hedgers was no better on the hedgers' side than the week after a small one, and after costs it was worse. With trial 1, this is two readings of one market that put the next week on the side of the speculators, not the hedgers. A rule that takes the speculators' side would be a new thesis fitted to these two results. It would have to count as a trial of this family and carry their hindsight.

## What it did without

- A cross-section. As in trial 1, one market is read in time, not sorted across markets. Trial 2 tried the sort over eight futures and found no spread, so the paper's 26 markets stay untested here.
- The days before the release. The paper's largest spread is in days 1–4 after the Tuesday measurement, before the report is public.
- A future. SLV holds bullion, not the COMEX future that the report covers.
- A search over the thresholds. The window of 156 reports and the opening line of 1.5 were set before the test, and no other values were tried. Other values could give other results, but each would be a trial of the family.
- The published version. The working paper of 4 December 2016 was read in place of the 2020 article.

## Literature

- Issue #1107: Kang, Rouwenhorst and Tang (2020), already open. No new issue.
