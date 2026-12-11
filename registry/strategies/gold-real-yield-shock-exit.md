# Gold out only after a real-yield shock

Draw `draw-1211060659`: a revise draw for a weekly strategy in the commodities market, on `gold-real-yield`. This unit is trial 3 in the `gold-real-yield` family, after `gold-real-yield` (20 bars) and `gold-real-yield-12m` (252 bars). This thesis was written before any test.

## What failed in the family

- **`gold-real-yield`** held `GLD` only when the 10-year TIPS yield (`DFII10`) was below its level 20 bars before. It was out of gold for about half the weeks. Its Sharpe ratio was +0.58 against GLD's +0.59, and costs took 39% of its Sharpe ratio before costs.
- **`gold-real-yield-12m`** used 252 bars. Its costs fell, but its Sharpe ratio fell to +0.34. In its own table, GLD earned more in the weeks after a 12-month rise in the real yield than after a fall.

Both rules made the same mistake. They left gold in every week that the real yield went up by any amount, so they gave up about half of gold's risk premium. A small rise in the real yield doesn't forecast gold's next week. The family has not tested whether a large rise does.

## The claim

Hold `GLD` in every week, except after a sharp rise in the real yield. When `DFII10` is more than 0.5 percentage point above its level 20 daily bars before, hold bills. This rule keeps almost all of gold's premium, and it is out of gold for the weeks after a real-rate shock, such as the 2013 taper tantrum and the 2022 rate rises. So its Sharpe ratio is above GLD's, and its drawdown is smaller.

## The mechanism

Gold pays no coupon, so the real yield is what a holder of gold gives up (Barsky, Epstein, Lafont-Mueller and Yoo, 2021). A small change in the real yield comes from one data print and often reverses, so it doesn't move the cost of holding gold for long. A rise of half a point in four weeks is different. It usually comes from a change in the Federal Reserve's path, and the market takes weeks to price it into positions in gold. Funds and ETF holders that sell gold late, after a shock, are the traders who lose to the rule.

## The sources

- Barsky, R., Epstein, C., Lafont-Mueller, A. and Yoo, Y. (2021). What drives gold prices? *Chicago Fed Letter* No. 464. <https://doi.org/10.21033/cfl-2021-464>. Their daily regression of gold's change on the TIPS yield's change covers 2003–2021, and the letter was published in 2021. The letter does not give an exact last day of its data, so this thesis gives none. Their relation is in the same period. The claim that a large shock forecasts the next weeks is this thesis's own, and the letter does not make it.
- `gold-real-yield.md` and `gold-real-yield-12m.md`, the family's earlier trials.
- The 0.5-point level and the 20-bar window are this thesis's own choices. They were not tuned. The 20 bars are the same as in `gold-real-yield`, so the only change is the level and the side of the test. Half a point is a round number, about two standard deviations of a 20-day change in `DFII10`.

## What the dependency graph says

No research report exists for `GLD` or `DFII10` in `docs/tickers/`, and `registry/graphs/all.json` lists the graph's members, not its edges. So this thesis uses no edge from the graph.

## The exact rule

- Ticker: `GLD`, from Yahoo Finance.
- Series: `DFII10` from FRED, as known at each time (ALFRED's vintages), in percent.
- Horizon: weekly. The rule acts once each week.
- Signal: hold GLD when `DFII10 − lag(DFII10, lookback) < shock`, with `lookback: 20` and `shock: 0.5`. Otherwise hold bills.
- Sizing: GLD has the whole book when held.
- Family: `gold-real-yield`.
- Benchmark: GLD bought and held.

## The result expected, and what refutes it

Expected: GLD is held in about 90% of the weeks or more. Turnover and costs are much lower than in `gold-real-yield`. The Sharpe ratio after costs is above GLD's, and the max drawdown is smaller than GLD's.

Refuted if the mean excess return over GLD after costs and tax is at or below zero, or if the deflated Sharpe ratio, over the family's three trials, is below the harness's level. If the rule is in gold almost all the time and its returns are near GLD's, that refutes the claim that a shock forecasts gold. It does not refute the same-period relation in the letter.
