# Silver for the week after an extreme trade by the hedgers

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
