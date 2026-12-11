# The pre-FOMC drift as an hourly overlay on SPY

Draw `draw-1211003415`: a revise draw for an hourly strategy in the equities market, on `pre-fomc-drift-hourly`. This thesis was written before any test.

It is a new trial in the `pre-fomc-drift` family, the family of `pre-fomc-drift-hourly`.

## In brief

- **Claim:** A second unit of SPY held only in the hours before each FOMC statement adds the drift to SPY's return.
- **Rule:** Hold SPY always, and two units from 15:30 on the day before each scheduled statement to 13:30 on its day.
- **Result:** Sharpe +0.48 against SPY's +0.40 from 2000 to 2026, with a drawdown of 50% against 56% (DSR 0.927 over 7 family trials); rejected.

## The claim

Holding SPY always, and a second unit of SPY only in the hours before each scheduled FOMC statement, earns a higher Sharpe ratio than SPY bought and held. The extra unit takes the pre-statement drift and adds it to SPY's return, not in place of it.

## What failed before, and what this trial changes

- `pre-fomc-drift-hourly` found the drift in the window before the statement: +11.7 bp a window over bills after March 2011, with t = 2.24, and the label paper trade. But it holds SPY only 2.3% of the time. It earns 1.8% a year over bills, and SPY bought and held earns more (the competitor warning). It is not a use of capital on its own.
- `pre-fomc-drift-overlay` holds SPY always and adds a second unit on daily bars, from the close before the statement's day to its close. So its extra unit also takes the reaction to the statement, which adds variance and is not part of the claim. It was rejected, with a DSR of 0.940. Its `wanted` entry asks for intraday prices, so that the extra unit can be held before the statement only.

This trial is the overlay that the daily member asked for, on the hourly bars that the hourly member used. The extra unit is held in the hourly member's window only, and the base unit of SPY earns the equity premium at all other times.

## The mechanism

As in the family: Lucca and Moench find that the S&P 500 rises in the day before a scheduled FOMC statement. Their candidate explanations are a premium paid in the hours before a decision that can move the whole market, or an easing priced in before the release. The people who lose to the rule are those who sell or stay short into a scheduled statement. The extra unit is borrowed, so it pays the bill rate plus the margin spread for about 2.3% of the hours, which is small against a drift of about 12 bp a window.

## The sources

- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371. Reviewed in `docs/literature/pre-fomc-drift.md`. Its intraday sample ends on 2011-03-31, and it was published in 2015, as the family's specs give.

## What the dependency graph says

SPY has no ticker report in `docs/tickers/`. The rule reads only the macro calendar's scheduled statement times, and not a series that the graph links to SPY. So the thesis uses no graph edge, and agrees or disagrees with none.

## The exact rule

- Ticker: SPY, on Alpha Vantage's hourly bars of the regular session (#1360), from 2000. Benchmark: SPY bought and held. Leverage: 2.
- Window: `before(fomc.statement, lead_hours: 24) and not before(fomc.statement, cutoff_hours: 2)`, from `pre-fomc-drift-hourly`. The book adds the unit at the close of the 14:30 bar on the day before, at 15:30, and takes it off at the close of the 12:30 bar, at 13:30 on the statement's day, before the statement.
- Sizing: SPY long at a gross of 2, multiplied by a `scale` of (2 − not(window)) / 2. That is 1, two units, in the window, and 0.5, one unit, at all other times.
- The parameters come from `pre-fomc-drift-hourly` and were not tuned.

## The result expected, and what refutes it

Expected: a Sharpe ratio a little above SPY's. The extra unit adds about 1.8% a year at almost no extra volatility, against SPY's volatility of about 19%, so the Sharpe ratio rises by about 0.1. The DSR counts the family's seven trials. The excess over SPY is the extra unit's return less its financing, so its mean is smaller than the hourly member's excess over bills by the margin spread, and its t is similar.

Refuted if the mean excess over SPY after the source's date (2011-03-31) is at or below zero, or if the Sharpe ratio is not above SPY's over the whole test.

## The result

The test: `scripts/backtest.py pre-fomc-drift-hourly-overlay`, on Alpha Vantage's hourly SPY from 2000-01-03 to 2026-12-09 (47,376 periods), with SPY's quoted spread of 1 bp, IBKR's fees, the bill rate plus a 1.50% margin spread on the borrowed unit, and UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.927 against the level 0.95, over the 7 trials of the `pre-fomc-drift` family. StepM rejects a zero alpha at a family-wise error of 10%, and the mean excess over SPY after costs and tax is above 0, but the DSR fails.

| Metric | Strategy, net | SPY bought and held |
| --- | --- | --- |
| A year | +9.5% | +7.8% |
| Volatility | 18.2% | 17.8% |
| Sharpe ratio | +0.48 | +0.40 |
| Max drawdown | −49.5% | −56.2% |

The book's mean gross exposure is 102.3%. The borrowed unit's financing cost 2.66% of the starting capital over the 27 years, and costs take 2% of the Sharpe ratio before costs. The verdict reads its excess against SPY rebalanced each hour (+647.5% in total), not bought and held (+478.9%), as the benchmark check says (#1903).

**The thesis held, but the label is rejected.** The thesis named a mean excess over SPY after the source at or below zero, or a Sharpe ratio not above SPY's, as refutations, and neither happened. The Sharpe ratio is above SPY's by 0.08, close to the 0.1 that the thesis expected. But a gain of 0.08 on a book whose risk is SPY's is too small for the DSR over the family's 7 trials.

**After the source.** The split is at the source's sample end, 2011-03-31. After it, the Sharpe ratio is +0.87 against SPY's +0.83, and the mean excess over SPY is +0.0005% a period. Before it, +0.27 against +0.14, with a mean excess of +0.0016% a period. So the edge held after the source's date, at a third of its earlier size, as in `pre-fomc-drift-hourly`. The thesis's refutation, a mean excess after the source at or below zero, did not happen.

**Against the daily overlay.** `pre-fomc-drift-overlay` holds its extra unit from close to close, through the statement, and has a Sharpe ratio of +0.51 against SPY's +0.48 from 1994. This trial holds its extra unit only before the statement, and adds +0.08 to SPY's Sharpe ratio over 2000 to 2026, against the daily overlay's +0.03 over its longer sample. Leaving out the statement's reaction helped, as the daily member's `wanted` entry expected, but it is still a small change to a book whose risk is SPY's.

**The family.** This trial makes seven in the `pre-fomc-drift` family, and the other six were rerun on the same data. `fomc-cycle-even-weeks` changed from rejected to candidate: with two more days of SPY's bars, its DSR went from 0.949 to 0.951, at the level's edge. Its write-up has a dated note. The other five keep their verdicts: `pre-fomc-drift-hourly` is still a paper trade, and `pre-fomc-drift`, `pre-fomc-drift-levered`, `pre-fomc-drift-overlay` and `pre-fomc-drift-sized` are still rejected.

## What it did without

- **The paper's window.** As in `pre-fomc-drift-hourly`, the hourly grid starts at 09:30, so the window is 15:30 to 13:30, not 14:00 to 13:45.
- **The years from 1994 to 1999.** Alpha Vantage's hourly SPY starts in 2000, so the 45 statements before then are not in the test. The family's `wanted` entries already ask for minute bars or intraday E-mini futures from 1994, which would add them.

## Literature issues opened

None. Lucca and Moench (2015), the one source, is reviewed in `docs/literature/pre-fomc-drift.md`.
