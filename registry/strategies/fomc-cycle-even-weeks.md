# SPY in the even weeks of the FOMC cycle

Draw `draw-1202095527`: a revise draw for `pre-fomc-drift` (daily, equities), in its family. `pre-fomc-drift` and `pre-fomc-drift-levered` stay published unchanged. This thesis was written before any test.

## In brief

- **Claim:** The US equity premium is earned in the even weeks of the FOMC cycle, so holding SPY then beats holding it always.
- **Rule:** Hold SPY in weeks 0, 2, 4 and 6 from the day before each scheduled FOMC meeting, else bills.
- **Result:** Sharpe +0.53 against SPY's +0.52 from 1994 to 2026, with a drawdown of 33% against 55%, and a DSR of 0.947 with price impact (#3492); rejected.

## What failed so far

`pre-fomc-drift` holds SPY only on the eve of each scheduled FOMC statement. It is a candidate (net Sharpe ratio 1.09, DSR 1.000 over 2 trials), but its one failed check is the excess over SPY: a book in SPY on 3% of days can't match SPY's mean return. `pre-fomc-drift-levered` tried to fix that by holding the eve at five times the capital. It failed: costs and margin scaled with it, and its Sharpe ratio fell to 0.46.

## The claim

The FOMC's effect on stocks isn't one day long. Cieslak, Morse and Vissing-Jorgensen find that since 1994 the whole US equity premium has been earned in the even weeks of the FOMC cycle: weeks 0, 2, 4 and 6, counted from the day before each scheduled meeting. So hold SPY in those weeks and bills in the odd ones. The book is in SPY about half the time, earns most of SPY's return, and so has a higher Sharpe ratio than SPY held throughout.

## The mechanism

The authors trace the cycle to the Fed's internal schedule: board meetings and information flows every other week, and news about the Fed's reaction to falling stock prices (the "Fed put") that comes out in those weeks. Investors earn the premium when the Fed's policy news arrives, and little in the weeks between. The ones who pay it are those who hold stocks through the odd weeks, earning nothing extra for it.

## The sources

- Cieslak, A., Morse, A. and Vissing-Jorgensen, A. (2019). Stock returns over the FOMC cycle. *Journal of Finance* 74(5), 2201–2248. <https://doi.org/10.1111/jofi.12818>. Only summaries were read: week 0 is trading days −1 to 3 around the scheduled meeting, week 2 days 9 to 13, week 4 days 19 to 23 and week 6 days 29 to 33, and since 1994 the whole equity premium was earned in the even weeks. Week 0's average excess return was 0.57%.
- Lucca and Moench (2015), reviewed in `docs/literature/pre-fomc-drift.md`, for the eve itself.

## The exact rule

- Ticker: SPY. Horizon: daily. Calendar: the macro calendar's `fomc.statement` (scheduled meetings) and `fomc.ahead` (weekdays to the next scheduled statement).
- A decision at day t's close holds day t+1, so each week of days is held from the decision the day before. The grammar counts calendar hours from the statement, not trading days, so each window is approximated in calendar days and may be a day off around weekends:
  - **Week 0** (days −1 to 3): decide while `fomc.ahead` is at most 2 weekdays, or within 120 hours after the statement.
  - **Week 2** (days 9 to 13): decide between 264 and 408 hours after the statement (calendar days 11 to 17).
  - **Week 4** (days 19 to 23): between 600 and 744 hours after (days 25 to 31).
  - **Week 6** (days 29 to 33): between 936 and 1080 hours after (days 39 to 45).
- Sizing: the whole book in SPY in those windows, else bills. Benchmark: SPY bought and held. `family: pre-fomc-drift`.

## The result expected, and what refutes it

Expected: SPY held about half the time, a mean return a year close to SPY's, and a net Sharpe ratio above SPY's.

Refuted if the net Sharpe ratio is at or below SPY's, or the deflated Sharpe ratio, over its family's trials, is below the harness's level. The paper's sample ends in 2016. The cycle may have faded since it was published, as `pre-fomc-drift`'s source note suggests for the eve.

## The result

**2026-12-11 (draw-1211003415):** `pre-fomc-drift-hourly-overlay` makes 7 trials in the family. On the family's rerun, with SPY's bars to 2026-12-10, two days more than the run before, the deflated Sharpe ratio went from 0.949 to 0.951, against the level of 0.95. So the verdict changed from rejected to candidate. The rule is unchanged, and the change is within the noise of two days of data: the Sharpe ratio is +0.53 against SPY's +0.48, and StepM still does not reject a zero alpha. The verdict stays at the level's edge, and the split after the paper below still says that the cycle hasn't paid since it was published. The summary above gives the current record.

The test: `scripts/backtest.py fomc-cycle-even-weeks`, on Yahoo's daily SPY from 1993-02-01 to 2026-12-01 (8,517 periods), with the macro calendar's FOMC dates, SPY's quoted spread, idle cash at the three-month bill rate and UK tax.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.994 against the level 0.95, over its family's 3 trials (#1217). StepM rejects a zero alpha at a family-wise error of 10%. The mean excess over SPY after costs and tax is −0.000104 a period, so it isn't a paper trade.

| Metric | Strategy, net | SPY bought and held |
| --- | --- | --- |
| Total | +1,831% | +2,709% |
| A year | +9.1% | +10.4% |
| Volatility | 13.6% | 18.5% |
| Sharpe ratio | +0.71 | +0.63 |
| Max drawdown | −32.0% | −55.4% |

The book held SPY on 54.0% of days. Costs came to 204% of capital over 34 years, 38% of the Sharpe ratio before costs, just over the limit of a third. The family's reruns leave `pre-fomc-drift` a candidate (DSR 1.000) and `pre-fomc-drift-levered` rejected (0.880).

**The thesis held over the whole sample.** It named a net Sharpe ratio at or below SPY's, or a DSR under the level, as refutations, and neither applies. Holding SPY about half the time, in the even weeks, earned most of its return with three-quarters of its volatility and half its drawdown.

**But it didn't hold after the paper.** The paper's sample ends in 2016. Splitting the run there, on raw daily returns without bills:

| Span | Rule's Sharpe ratio | SPY's Sharpe ratio |
| --- | --- | --- |
| 1993 to 2016, the paper's years | 0.81 | 0.54 |
| 2017 to 2026, after it | 0.47 | 0.83 |

Out of sample, the rule trailed SPY by a wide margin. So the full-sample pass rests on the years the paper studied, and the cycle hasn't paid since it was published. `pre-fomc-drift`'s source note found the same for the eve itself. The verdict label counts the whole sample. This split is the part a reader should weigh most.

## What it did without

- **Trading-day weeks.** The windows are calendar hours from the statement, so a week may be off by a day near weekends.
- **The paper.** Only summaries were read. Its review is the literature issue below, opened for this draw.
- **A test of the split.** The split above is descriptive: no harness check tests it.

## Literature issues opened

- Issue #1298: Cieslak, Morse & Vissing-Jorgensen (2019), *Journal of Finance*.

**Note, 2026-12-23 (#3492): the verdict is now "rejected", not "candidate".** Protocol version 15 charges square-root price impact on each price fill, with `Y = 0.5`. The Sharpe ratio over the bills goes from +0.55 to +0.53, and the deflated Sharpe ratio goes from 0.958 to 0.947, under the level of 0.95. The text above gives the record before price impact.
