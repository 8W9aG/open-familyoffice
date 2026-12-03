# Pre-FOMC drift as an overlay on SPY

A revision of `pre-fomc-drift` (draw-1203213305), in its family. It is the family's fourth trial.

## What failed so far

- `pre-fomc-drift` holds SPY only from the close on the eve of each scheduled FOMC statement to the close on its day, and bills otherwise. It is rejected. Its one failing return check is the excess over SPY bought and held after costs and tax, −0.000269 a period. A book that holds SPY on 3% of days can't match the mean return of a book that always holds it. The family's DSR is now 0.896 over 3 trials.
- `pre-fomc-drift-levered` holds SPY at five times capital on the eves. The costs and the margin on the borrowed four-fifths took the Sharpe ratio down to 0.31. It is rejected, with the same failing excess.
- `fomc-cycle-even-weeks` holds SPY in the even weeks of the FOMC cycle. It is a candidate.

So the drift's problem in this family isn't its sign. The problem is that a book in bills on 97% of days gives up SPY's premium on the other 97%.

## The claim

Hold SPY always, and add a second unit of the S&P 500 on each FOMC eve. Then the book earns SPY's return every day, plus the eve's drift on one more unit, less the cost of borrowing that unit for one day. Its mean excess over SPY bought and held, after costs and tax, is above 0.

## The mechanism

Lucca and Moench find that US stocks rise in the 24 hours before scheduled FOMC statements, by 49 bp on average from 1994 to 2011, and that the rise isn't compensation for higher risk on those days. Their account is that investors hold more risk ahead of a statement, and that the uncertainty resolves in their favour on average. The extra unit is held for about 8 days a year. On those days the book pays the bill rate plus the venue's margin spread on the borrowed unit, about 5 to 7% a year, or 2 to 3 bp a day. A drift of tens of basis points a day pays for that many times over, if it persists. Who loses: the sellers of index exposure in the hours before the statement.

## The sources

- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371. Reviewed in `docs/literature/pre-fomc-drift.md`. Its sample ends on 2011-03-31, and it was published in 2015. These are the dates that `pre-fomc-drift`'s spec gives.
- The family's records: `backtests/pre-fomc-drift.json`, `backtests/pre-fomc-drift-levered.json` and `backtests/fomc-cycle-even-weeks.json`.

## The exact rule

- Tickers: SPY and IVV, two funds that track the S&P 500. The benchmark is SPY bought and held.
- `leverage: 2`, `gross: 2`, equal weights, long only, `cap: 1` on each share.
- SPY is held on every day. IVV is held only when the macro calendar's `fomc.ahead` is 1: the close on the eve of a scheduled statement, to the close on its day. This is the same eve as in `pre-fomc-drift`, with no look-ahead.
- So on an eve the book holds SPY at 1 and IVV at 1, a gross of 2. On every other day it holds SPY alone: the gross of 2 gives SPY a share of 2, and the cap brings it down to 1. The cash borrowed for IVV pays the bill rate plus the margin spread.
- The grammar has no node that names the ticker that a rule reads. So the rule says "this is SPY" as `ratio(price, ticker(SPY)) = 1`, with `ge` and `le` against a parameter `one: 1`. On SPY the ratio is SPY's close over itself, exactly 1. On IVV it is IVV's close over SPY's close, which isn't exactly 1 unless the two closes match to the cent. The test checks how often that happens.
- Before IVV's first close, in May 2000, IVV has no value, so the book holds only SPY, as the benchmark does.
- The extra unit is IVV and not more SPY because one ticker can have only one share. IVV and SPY differ by fees and dividend timing only.

## The result expected, and what refutes it

Expected: a mean excess over SPY of about 2 to 3% a year before 2011-03-31, smaller after. The Sharpe ratio is a little above SPY's. The drawdown is about SPY's, since the book is in SPY at all times.

Refuted if the mean excess over SPY after costs and tax isn't above 0 (the harness's excess check), or if the DSR over the family's 4 trials is below the level 0.95. If the excess is above 0 before the source's sample end but not after, the drift has faded since publication. The test reports that as the `after the source` check.
