# Gold out only after a real-yield shock

Draw `draw-1211060659`: a revise draw for a weekly strategy in the commodities market, on `gold-real-yield`. This unit is trial 3 in the `gold-real-yield` family, after `gold-real-yield` (20 bars) and `gold-real-yield-12m` (252 bars). This thesis was written before any test.

## In brief

- **Claim:** Gold falls in the weeks after a sharp rise in the real yield, so a rule that leaves gold only then beats holding it.
- **Rule:** Each week, hold GLD unless the 10-year TIPS yield rose over 0.5 point in 20 days, else bills.
- **Result:** Sharpe +0.58 against GLD's +0.49 from 2004 to 2026, with a drawdown of 38% against 46%; paper trade.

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

## The result

The test: `scripts/backtest.py gold-real-yield-shock-exit`, on Yahoo Finance's daily bars of GLD from 2004-11-23 to 2026-12-10 (5,547 periods), trading once each week. FRED's `DFII10` was read as known at each time. Idle cash earned FRED's three-month bill rate (`DTB3`), and UK tax applied. The family was then rerun with `scripts/backtest.py gold-real-yield --family`, so each member counts 3 trials.

**Update 2026-12-12 (#2746): `candidate`.** UK tax now treats a gain on a fund that was not an HMRC reporting fund for the whole holding as income. GLD has been a reporting fund only since 1 October 2011. On the rerun, the mean excess after costs and tax is -0.000000 a period, not above 0, so the verdict is `candidate`. The paragraph below is the earlier record.

**Verdict label: paper trade.** The deflated Sharpe ratio is 0.977 against the level 0.95, over 3 trials. StepM rejects a zero alpha at a family-wise error of 10%. The mean excess over GLD after costs and tax is +0.000012 a period.

| Metric | Strategy, net | GLD bought and held |
| --- | --- | --- |
| Total | +915.7% | +652.2% |
| A year | +11.1% | +9.6% |
| Volatility | 17.9% | 18.4% |
| Sharpe ratio | +0.58 | +0.49 |
| Max drawdown | −37.8% | −45.6% |

Mean gross exposure was 97.8%. Turnover was 0.34% a rebalance. Costs, summed over the run as a share of capital, were 13.8%, and they take 2% of the Sharpe ratio before costs, against 39% in `gold-real-yield`. In the weeks that it held gold, its return was the same as GLD's, as it must be. The exposure null, which holds GLD at random for the same share of time, puts the rule at its 98.9th percentile (p = 0.012).

**The exits.** The rule was out of gold for about 131 trading days, in nine spells. GLD's return over each spell:

| Spell | Days | GLD over the spell |
| --- | --- | --- |
| 2008-10-07 to 2008-11-11 | 26 | −14.5% |
| 2010-12-14 to 2010-12-21 | 6 | −0.5% |
| 2013-06-04 to 2013-06-11 | 6 | −2.4% |
| 2013-06-18 to 2013-07-16 | 20 | −6.6% |
| 2013-09-10 to 2013-09-17 | 6 | −5.5% |
| 2020-03-24 to 2020-03-31 | 6 | +1.2% |
| 2022-04-12 to 2022-05-03 | 15 | −4.5% |
| 2022-09-07 to 2022-11-01 | 40 | −3.1% |
| 2026-09-29 to 2026-10-06 | 6 | +1.2% |

These are the days on which the rule's return differed from GLD's, so they include the days of each switch.

**After the source.** In the 1,240 periods after 2021-12-31, the end of the year that Barsky et al. (2021) was published, the Sharpe ratio was +0.90 against GLD's +0.80, with a mean excess of +0.007% a period. The edge held after the source's date.

**The thesis held,** on its stated tests: the excess after costs and tax is above zero, the DSR over the family's three trials is above the level, and the Sharpe ratio and drawdown both beat GLD's. GLD was held in 97.8% of the periods, above the 90% expected. But the gain is small, +0.000012 a period, and it rests on nine spells. One of them, October 2008, gives a large part of it. The rule isn't a timing model for gold. It is GLD with an exit after a real-rate shock.

## What it did without

- **Hindsight in the level.** The thesis names the 2013 taper tantrum and the 2022 rate rises as the shocks that it expected to avoid. Those episodes were known before the test, and the family's earlier results were known too. The 0.5-point level wasn't tuned, but it was chosen by someone who knew of those episodes. The DSR counts the three trials, not that knowledge.
- **Few episodes.** `DFII10` starts in 2003 and GLD in November 2004, so the test has nine exits. Spot gold from before 2004 would add earlier shocks. This is recorded under `wanted`.
- **Gold itself.** GLD is a fund that holds bullion, with a fee of 0.40% a year, not spot gold.
- **A heavy tail.** The lower tail exponent of the returns is 2.82, under 4, so the errors that rest on kurtosis may not hold.

## Literature issues opened

- None. Barsky, Epstein, Lafont-Mueller & Yoo (2021) is covered by #1066. This unit reads no other source.

## Note, 2026-12-14: protocol version 11

From 2026-12-14 (#2948), the check "excess after costs and tax" reads the Sharpe ratio over the bills, after costs and tax, less the benchmark's. It read the mean excess return before. On the rerun, the rule's Sharpe ratio beats its benchmark's by 0.0000 a period, and its mean excess is -0.000000 a period. The returns are the same as before, apart from new data at the end. The verdict moves from "candidate" to "paper trade".
