# SPY in the even weeks of the FOMC cycle

Draw `draw-1202095527`: a revise draw for `pre-fomc-drift` (daily, equities), in its family. `pre-fomc-drift` and `pre-fomc-drift-levered` stay published unchanged. This thesis was written before any test.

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
