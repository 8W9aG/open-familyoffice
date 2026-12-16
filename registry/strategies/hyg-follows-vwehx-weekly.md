# High yield after a week in which the high-yield mutual fund mostly rose

## The claim

At the start of each week, hold HYG (the iShares iBoxx $ High Yield Corporate Bond ETF) when VWEHX (the Vanguard High-Yield Corporate Fund) rose on most of the last five trading days. Hold bills otherwise. From 2007 to now, this earns a higher Sharpe ratio than HYG bought and held, with a smaller largest loss, and the edge stays after 2020.

## The mechanism

High-yield bonds trade seldom, and dealers and funds adjust their prices slowly to news. So the returns of a high-yield portfolio are positively autocorrelated over days and weeks: a week of rising prices tends to be followed by more of the same. VWEHX's net asset value is struck once a day from evaluated prices of the fund's bonds, so it is a smooth, low-noise read of where the cash bond market is going. HYG's price also carries the ETF's premium or discount to its own net asset value, which swings with equity-market flows and then reverts. So VWEHX's recent direction may tell more about HYG's next week than HYG's own price does. The holders of HYG who stay in through a week in which the cash bond market turned down lose to the rule, as do the sellers who leave after the slow repricing has started up.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `yahoo-finance/VWEHX -> yahoo-finance/HYG`: lag 5, sign +1, Granger, daily, q 5.6e-04. VWEHX's returns over the last days predict HYG's with a positive sign, with lags up to five days. The draw suggested this edge. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- `vwehx-stale-nav-equity-lead` tested the opposite direction (stocks lead the mutual fund) at a daily horizon, and `hyg-equity-lead` tested stocks leading HYG. `hyg-small-cap-calm` read IWM's volatility, weekly. No unit reads VWEHX to trade HYG, so this is a new family, not a revision.
- No ticker report covers HYG or VWEHX. No paper is the source: the step from the edge to a rule is this thesis's own. This run is unattended, so no paper was searched for it.

## What the dependency graph says

The thesis rests on one edge, from the build of 2020-01-01: VWEHX predicts HYG at lags up to five days with a positive sign. The thesis agrees with the sign, and the draw's horizon (weekly) matches the edge's lag of five days. The draw also suggested edges from US CPI and from SPY and IVV to VWEHX, and from the euro area's three-month rate to HYG. The rule does not use them, and `vwehx-cpi-easing`, `vwehx-stale-nav-equity-lead` and `hyg-euro-rate-easing` tested them before.

## The exact rule

- Ticker: HYG, with distributions reinvested. VWEHX is only read (`reads`), never held. Benchmark: HYG bought and held.
- Rebalance: weekly, on daily bars.
- Signal: `median(return(ticker(VWEHX), one), days) > $zero`, with `one: 1`, `days: 5` and `zero: 0`. That is, VWEHX's close rose on at least three of the last five days.
- When the signal holds, hold HYG with the whole book. Else hold bills.
- Why the median, not the five-day return: the `ticker` input reads VWEHX's close with no dividends added back. VWEHX pays a distribution each month, and its net asset value drops by it on the ex-date, which is larger than a usual day's move. A five-day return would then read a fall in each week with an ex-date. The median of the five daily returns ignores the one day of the drop. VWEHX's net asset value is quoted in cents at about five dollars, so many days show no change, and the median is above zero only when most days rose.
- No parameter was tuned. Five bars is one week, the draw's horizon and the edge's lag. The median was chosen for the reason above before any test.

## The result expected, and what refutes it

Expected: a Sharpe ratio above HYG's from 2007, with a smaller largest loss, because the rule is out of HYG in most weeks of the long falls of late 2008, 2011, late 2015 and 2022, when the cash bond market fell for weeks. It is in HYG for more than half the time, because high yield rises on most days. It can switch each week, so costs take part of the gain. `hyg-equity-lead` failed on its costs at a daily horizon, so a weekly rule has a better chance.

Refuted if the net Sharpe ratio is not above HYG's, or if the largest loss is not smaller, or if the edge does not hold after 2020-01-01 (the Sharpe ratio after the source is not above HYG's).
