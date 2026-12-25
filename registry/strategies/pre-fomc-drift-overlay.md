# Pre-FOMC drift as an overlay on SPY

A revision of `pre-fomc-drift` (draw-1203213305), in its family. It is the family's fourth trial.

## In brief

- **Claim:** Holding a second unit of the S&P 500 on each FOMC eve adds the pre-FOMC drift to SPY's return, not in place of it.
- **Rule:** Hold SPY always, and add IVV at one more unit of capital from the close before each scheduled FOMC statement to the close on its day.
- **Result:** Sharpe +0.55 against SPY's +0.53 from 1994 to 2026, with a drawdown of 54% against 55%, and a DSR of 0.905; rejected.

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

## The result

The test: `scripts/backtest.py pre-fomc-drift-overlay`, on Yahoo's daily SPY from 1993 and IVV from 2000-05-19, with the macro calendar's FOMC dates, idle cash at the three-month bill rate, margin at the bill rate plus IBKR's 1.5% spread, and UK tax. The record runs from 1994-02-07 to 2026-12-03 (8,261 periods).

**Verdict label: paper trade.** The deflated Sharpe ratio is 0.988 against the level 0.95, over the family's 4 trials. StepM rejects a zero alpha. The mean excess over SPY bought and held after costs and tax is +0.000073 a period.

| Metric | This revision, net | SPY bought and held |
| --- | --- | --- |
| A year | +11.4% | +9.5% |
| Volatility | 19.5% | 16.7% |
| Sharpe ratio | +0.52 | +0.48 |
| Max drawdown | −52.4% | −49.4% |

Costs take 9% of the Sharpe ratio before costs. Financing the extra unit cost 8.7% of starting capital over the whole run.

**After the source.** Before Lucca and Moench's sample end, 2011-03-31, the Sharpe ratio is 0.52 against SPY's 0.50, with a mean excess of +0.000066 a period. After it, 0.82 against 0.82, with a mean excess of +0.000113 a period.

### Where the excess comes from

The excess over the benchmark has two parts, and only one of them is the drift.

- **The drift.** I measured the book's return less SPY's price return on each eve and on the day after, when IVV is sold. Over June 2000 to March 2011, the 74 eves added +2.7% a year, and SPY's mean return on an eve was 46 bp. Over April 2011 to December 2026, the 112 eves added +0.9% a year, and SPY's mean eve return was 14 bp. So the drift is still positive after the paper, but at about a third of its size before.
- **Full exposure against a drifting buy and hold.** The book is set back to a share of 1 in SPY each day, so it reinvests SPY's dividends. The harness's buy and hold keeps its first shares and leaves their dividends in cash, so its exposure to SPY falls slowly, and its daily return is about 0.87 times SPY's by 2026. The book's beta to the benchmark is 1.15. This is the larger part of the excess after 2011: the excess is +2.9% a year then, and the eves add only 0.9% of it. Before IVV starts, in 1994 to May 2000, the book holds SPY alone and the excess is 0.0% a year.

So the verdict label overstates the drift itself after 2011. The thesis held on its own test: the mean excess after costs and tax is above 0, and the DSR is above the level. But the part of the excess that the drift earns after the source's date is small.

### Two corrections during the test

The rule changed twice after the thesis, and neither change is in the thesis's claim or parameters. Both runs before the fix are reported here.

1. **The test for SPY.** The thesis tells SPY from IVV by `ratio(price, ticker(SPY)) = 1`. Yahoo's IVV close equals SPY's to the cent on 53 of 6,674 days. On those days IVV passed as SPY, so the book doubled on days that weren't eves. That run was rejected: +7.7% a year, Sharpe +0.35, drawdown −68.0%. The rule now asks for `volatility(ratio(price, ticker(SPY)), 20) <= 0`. On SPY the ratio is exactly 1 on every bar, so that volatility is exactly 0. On IVV it is 0 only if IVV's close equals SPY's on 21 days in a row, and no two days in a row are equal in the data.
2. **IVV's spread.** IVV's registry file had no `spread`, so the harness estimated one from daily ranges. That estimate is mostly the day's volatility (`registry/README.md`), and here it cost about 17 bp on each trade, or 35 bp for each eve: more than the drift after 2011. With that estimate, the run was rejected: +8.6% a year, Sharpe +0.39, a DSR of 0.949 and a mean excess of −0.000032 a period. iShares' page gives IVV's 30-day median bid/ask spread as 0.01% on 2026-12-02. So IVV now has a quoted spread of 1 bp from 2001-04-09, the same start as SPY's. Before that date the estimate stays.

The second correction changed the verdict. A 1 bp spread is a quoted median. A trade at the close, as the harness fills, can cost more, so the cost here is a lower bound. At 17 bp a trade, the eves no longer pay for themselves after 2011.

## What it did without

- **The paper's window.** It holds from close to close, so each held day includes the statement's own move, as `pre-fomc-drift` does. Intraday index futures would hold from 14:00 to 14:00 (under `wanted`).
- **A cheaper extra unit.** One E-mini future would carry the extra unit without the margin spread. Yahoo's continuous ES series jumps at each roll (#464), and the rolls fall in the months of four of the eight meetings, so this test uses IVV.
- **An operator that names the ticker.** The grammar has no node that says which ticker a rule reads, so the rule uses the volatility of the ratio to SPY. An `is` operator would say the same thing directly.

## Literature issues opened

None. Lucca and Moench (2015) is reviewed already (`docs/literature/pre-fomc-drift.md`).

## Note, 2026-12-04: the family has a fifth trial

`pre-fomc-drift-hourly` (draw `draw-1204232817`) is a fifth trial in the `pre-fomc-drift` family. When the family was rerun with five trials, this unit's DSR fell from 0.988 to 0.955. StepM no longer rejects a zero alpha at a family-wise error of 10%. So the verdict is now candidate, not paper trade. Its numbers did not change: Sharpe +0.52 against SPY's +0.48, and a mean excess of +0.0073% a period. Its paper, `papers/pre-fomc-drift-overlay/`, was written while the verdict was paper trade.

## Note, 2026-12-12: protocol version 9

With seven trials in the family, the record before protocol version 9 was rejected, with a DSR of 0.944. From 2026-12-12 (#2745), the PSR and the DSR allow for the lag-1 autocorrelation of the excess over bills (the 2026 form of López de Prado, Lipton and Zoonekynd). The overlay's $\hat\rho_1$ is −0.087, and the Ljung–Box p-value at 10 lags is below $10^{-14}$. A negative $\hat\rho_1$ makes the Sharpe ratio more certain, so the DSR over 7 trials rises to 0.958, above the level of 0.95. The old formula on the same returns gives 0.944. StepM does not reject a zero alpha, and the mean excess over SPY after costs and tax is below 0, so the verdict is candidate, not paper trade.

**Note, 2026-12-23 (#3492): the verdict is now "rejected", not "candidate".** Protocol version 15 charges square-root price impact on each price fill, with `Y = 0.5`. The Sharpe ratio over the bills goes from +0.56 to +0.54, and the deflated Sharpe ratio goes from 0.957 to 0.945, under the level of 0.95. The text above gives the record before price impact.

**Note, 2026-12-25: the verdict is now "candidate", not "rejected".** Adding `buy-write-pre-fomc-high-vix` (`draw-1225011341`) as the family's ninth trial and refreshing `SPY` and `IVV` through 2026-12-24 moved the net Sharpe ratio from +0.54 to +0.55 and the deflated Sharpe ratio over 9 trials from 0.945 to 0.954 (above 0.95). StepM and excess after costs and tax still fail, so the verdict is `candidate`.

**Note, 2026-12-26: the verdict is now "rejected", not "candidate".** `buy-write-fomc-week-high-vix` (`draw-1225172533`) is the family's eleventh trial, and its Sharpe ratio is close to 0. So the trials' Sharpe ratios spread more, and this unit's deflated Sharpe ratio goes from 0.957 over 10 trials to 0.905 over 11, under the level of 0.95. Its returns are the same.
