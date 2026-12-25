# SPY at an hourly volatility target, filled up before the Fed, in one shared pool

Draw `draw-1225075336`: an explore draw for an hourly portfolio in the equities market. This thesis was written before any test of this unit.

## In brief

- **Claim:** The pre-FOMC rule can use the capital that SPY's hourly volatility target leaves idle, and so raise its Sharpe ratio.
- **Rule:** Hold SPY at a 12% volatility target, and the whole book in SPY in the day before each scheduled FOMC statement.
- **Result:** Sharpe +0.51 against SPY's +0.40 from 2000 to 2026, with a drawdown of 41% against 56%; candidate.

## Why these members

The draw suggested six strategies and the weighting `shrunk_min_variance`. None of the six is an hourly equities rule: they hold commodity funds, coins, S&P 100 stocks each day, gold, and Kalshi contracts. So this unit uses none of them.

It does not use `shrunk_min_variance` either. That rule gives a sleeve with no spread in its window the weight 0, and it gives the whole book to the sleeve with the lowest variance. A rule that is in bills on 97% of the bars would then take or lose the book by its clock, which is what failed in `equities-hourly-clock-hrp` and `commodities-hourly-minvar`.

The four earlier hourly equities portfolios are one family, and all four are rejected. Each held overnight and last-half-hour rules that earn less than bills after costs. This unit holds none of those rules. Its two members are hourly equities rules that no hourly equities portfolio has held: `spy-vol-target-hourly` and `pre-fomc-drift-hourly`.

**Hindsight.** I read both members' records before this thesis. Each is a candidate with a positive Sharpe ratio over bills, and I chose them with that known. So the result is in sample. I had not computed SPY's idle share in the windows before the Fed, nor any return of the two together.

## The claim

`spy-vol-target-hourly` leaves part of the book in bills when stocks are turbulent. `pre-fomc-drift-hourly` needs the book for less than a day, eight times a year. In a shared pool, the second rule uses the capital that the first one leaves idle. The claim is that the pool's Sharpe ratio over bills, after costs, is higher than `spy-vol-target-hourly`'s alone on the same bars, and that its maximum drawdown is at most 2 percentage points deeper.

## The mechanism

- **The volatility target.** Equity volatility rises after losses, and the expected return does not rise with it. So a holding scaled by the inverse of recent volatility takes less risk when each unit of it pays least.
- **The exception before the Fed.** The day before a scheduled FOMC statement is a time when the expected return is known to be higher than on other days, with about the same volatility (1.2% for each window in Lucca and Moench's sample). So a rule that cuts stocks because risk pays badly should not cut them in that window.
- **The pool.** When the window is shut, the pool holds the volatility target's share of SPY. When it is open, the FOMC rule asks for the whole book. The requests then sum to more than 1, and the pool scales them to 1. Both hold SPY, so the pool holds SPY with the whole book. It is never levered.
- **When it matters.** The FOMC rule adds only what the volatility target left idle. That is most in turbulent spells. My own hypothesis is that the premium before the statement is at least as large then, because investors have more to fear from the decision. Our review of the paper does not say this, so the test must show it.

Who loses: the investors who sell or stay out of stocks before a scheduled decision, and the holders who keep a constant exposure through a volatility spike.

## The sources

- Harvey et al. (2018), *The Impact of Volatility Targeting*, reviewed in `docs/literature/impact-of-volatility-targeting.md`. Its sample ends in 2017.
- Lucca and Moench (2015), *The Pre-FOMC Announcement Drift*, reviewed in `docs/literature/pre-fomc-drift.md`. Its intraday sample ends on 2011-03-31.
- The two members' own specs and write-ups, and the shared pool's rule (`registry/README.md`, *Portfolios*).

Each member's spec gives its `source` and dates. No source tests the two together, so the portfolio names none.

## What the dependency graph says

The rule rests on no edge from the graph, and there is no ticker report for `SPY` in `docs/tickers/`. Neither member reads a series that the graph links to SPY: one reads SPY's own volatility, and the other a calendar.

## The exact rule

- Strategies: `spy-vol-target-hourly` (SPY at the share that gives 12% volatility a year on its last 35 hourly bars, at most 1, with a 25% buffer) and `pre-fomc-drift-hourly` (SPY from 15:30 New York time on the day before each scheduled FOMC statement to 13:30 on its day). Their parameters do not change.
- Weighting: `shared_pool`, with no cap and no buffer of its own.
- Tickers: SPY alone, on Alpha Vantage's hourly bars. Orders net across the two members.
- Costs: Interactive Brokers' US stock fees and SPY's quoted spread. Idle cash earns the three-month bill rate (`DTB3`).
- Benchmark: the harness's default, 1/N of the members' tickers, which is SPY bought and held.

## The result expected, and what refutes it

From the members' records, the volatility target holds 79% of SPY on average, so about 21% is idle. The FOMC rule's windows earned about 20 bp each over bills. Eight windows a year on 21% of the book add about 0.3% a year. If more is idle in turbulent spells and the drift is larger then, the gain is a little more.

Expected: a Sharpe ratio over bills about 0.03 above `spy-vol-target-hourly`'s +0.44, with nearly the same drawdown. The verdict expected is candidate. A mean excess over SPY after costs and tax is not expected, because the pool holds less than the whole of SPY on most days.

Refuted if:

1. the pool's Sharpe ratio over bills is at or below `spy-vol-target-hourly`'s on the same bars, or
2. its maximum drawdown is more than 2 percentage points deeper.

The mechanism is refuted if the capital that the pool adds in the windows earned less for each unit than the FOMC rule's own mean window. Then the drift is not at least as large when the volatility target has cut its share.

## The result

The test: one run of `scripts/backtest_portfolios.py --only equities-hourly-vol-target-fomc-pool`, on Alpha Vantage's hourly SPY bars from 2000-01-03 to 2026-12-24 (47,451 periods). It has Interactive Brokers' costs, and idle cash at the three-month bill rate (`DTB3`).

**Verdict label: candidate.** The deflated Sharpe ratio is 0.996 against the level 0.95, over 1 trial. StepM rejects a zero alpha at a family-wise error of 10%. The one verdict check that fails is the excess after costs and tax: the pool's monthly Sharpe ratio after UK tax is 0.07 below SPY's. The tail exponent warning fails too (2.39 ± 0.05).

The record gives the pool a Sharpe ratio of +0.51 and SPY +0.40. The table below uses one simpler method for every row, from the record's own series on the same bars: the mean over the standard deviation of the excess over bills, annualised. By that method the pool has +0.52. All figures are net of costs and before UK tax.

| Pool, member or benchmark | A year | Volatility | Sharpe ratio over bills | Max drawdown |
| --- | ---: | ---: | ---: | ---: |
| **The pool** | **+7.5%** | **11.4%** | **+0.52** | **−41.0%** |
| `spy-vol-target-hourly` alone | +6.7% | 11.2% | +0.46 | −41.3% |
| `pre-fomc-drift-hourly` alone | +3.7% | 2.3% | +0.74 | −4.9% |
| SPY bought and held | +7.8% | 17.8% | +0.40 | −56.2% |

**The thesis held.** The pool's Sharpe ratio is 0.06 above the volatility member's, twice the 0.03 expected. Its drawdown is no deeper. A block bootstrap of the two series (5,000 draws, blocks of 147 bars, about a month) gives the gap a 5% to 95% range of 0.04 to 0.09. The pool does not beat `pre-fomc-drift-hourly` alone on the Sharpe ratio. The thesis did not claim that it would: that rule is in bills on 97% of the bars.

**The mechanism held too.** The run has 215 windows before a statement. The volatility target left 19% of the book idle in them on average. The FOMC rule alone made 21.2 bp over bills in a mean window (t = 4.3), and the pool added 9.8 bp to the book (t = 4.0). For each unit of idle capital, that is 51 bp, more than twice the mean window. The gain sits where the target had cut its share most:

| Idle share in the window | Windows | The FOMC rule's mean excess | Added to the book | t of the added part |
| --- | ---: | ---: | ---: | ---: |
| up to 5% | 47 | +5.7 bp | +0.2 bp | 1.8 |
| 5% to 35% | 125 | +10.4 bp | +2.5 bp | 2.5 |
| 35% to 60% | 36 | +46.6 bp | +23.9 bp | 3.2 |
| over 60% | 7 | +188.8 bp | +132.4 bp | 3.3 |

These bands were chosen after the test, so they describe the result and test nothing.

**A few windows carry it.** The seven windows with over 60% idle gave 44% of all that the pool added. The five windows that added most began on 2008-03-17, 2008-10-28, 2008-12-15, 2009-01-27 and 2020-11-04. Without those five, the gain in the Sharpe ratio falls from 0.061 to 0.032. Without the ten best, it is 0.018. So the gain rests mostly on the financial crisis, and one crisis is one draw.

**By period:**

| Period | Pool's Sharpe ratio | Volatility member's | Added a window |
| --- | ---: | ---: | ---: |
| to March 2011 (Lucca and Moench's sample) | +0.10 | −0.00 | +15.6 bp |
| from April 2011 | +0.83 | +0.80 | +5.6 bp |
| from 2018 (after Harvey et al.'s sample) | +0.76 | +0.71 | +8.3 bp |

The gain is still there after each source's sample, but after March 2011 it is a third of its earlier size. From 2011 to 2017 the pool added only 1.2 bp a window (t = 0.7).

**Is it the calendar, or only more SPY?** As a check after the test, I filled the same idle share in 215 random windows of six bars that start at the same hours. This was drawn 20,000 times, before costs. The windows before the Fed added 9.3 bp each, and random windows added 0.3 bp. Only 0.5% of the draws added as much. For each unit of idle capital, only 0.2% did. So the gain comes from the dates, and not from a higher mean share of SPY.

**The record's exposure null does not apply.** It gives p = 1.000, and that is also why the pool-candidate check fails. The pool is idle in one spell only, at the start, so that null has only two possible values (#4251). The random windows above take its place here.

**Note (2026-12-25, #4251):** The record now holds a null of circular shifts of the gross exposure, with p = 0.308. The pool-candidate check still fails. That null reads the gross exposure of the whole book, so the random windows above remain the test of the Fed's dates.

**Costs.** The mean turnover is 0.40% of the book a bar, against 0.23% for the volatility member. Costs take 2% of the Sharpe ratio before costs.

## What stands against it

- **It is in sample.** Both members were chosen with their good records known. The deflated Sharpe ratio counts 1 trial, because a portfolio spec has no `family` (#1554). It counts neither the members' own trials nor the four earlier hourly equities portfolios.
- **It is still mostly the volatility target.** That member uses 78% of the capital on average, and the FOMC rule 1.3%. The pool returns less than SPY (+7.5% a year against +7.8%).
- **Two related units that I read only after the thesis was committed.** `pre-fomc-drift-sized` sized a daily pre-FOMC holding by the VIX, and that lowered its Sharpe ratio. The paper [on the buy-write before statements](../../papers/buy-write-pre-fomc-high-vix/README.md) finds that a high VIX picked better statement days in its own sample, but could not confirm it on 66 earlier ones. So the project's evidence that the drift is larger in turbulent times is mixed. The table by idle share above is not independent of it, because most of the statements are the same.

## What it had to do without

- **The paper's window.** The hourly bars give 15:30 to 13:30, and not 14:00 to 13:45. `pre-fomc-drift-hourly` lists the minute bars that would fix this under its own `wanted`, so this spec does not repeat them.
- **The statements from 1994 to 1999.** The hourly bars start in 2000.

## Literature

No new literature issues. Both sources of the thesis are already reviewed in `docs/literature/`.
