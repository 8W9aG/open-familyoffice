# Pre-FOMC drift on SPY, sized to SPY's risk

Draw `draw-1202053645`: a revise draw for `pre-fomc-drift` (daily, equities). It is a new trial in that family, and `pre-fomc-drift` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** SPY's drift before FOMC statements is real, but a book in SPY on 3% of days cannot match SPY held always, so size it up.
- **Rule:** Hold SPY at five times capital from the close before each scheduled FOMC statement to the close on its day, else bills.
- **Result:** Sharpe +0.31 against SPY's +0.48 from 1994 to 2026, with a drawdown of 44% against 49%; rejected.

## What failed in `pre-fomc-drift`

It holds SPY from the close on the eve of each scheduled FOMC statement to the close on its day, and bills otherwise. It is a candidate: a net Sharpe ratio of 1.09 and a DSR of 1.000 over 1 trial. Its one failed check is the excess over SPY bought and held, −0.000267 a period. A book in SPY on 3% of days, at 3.3% volatility a year, can't match the mean return of a book that is always in, at 16.5% volatility, whatever the drift.

## The claim

The drift's Sharpe ratio is high enough to compete with SPY at the same risk. So hold SPY at a gross of 5 on FOMC eves, about the factor between SPY's volatility and the rule's, and the book's mean return comes close to SPY's, with a higher Sharpe ratio and a far smaller drawdown.

## The mechanism

As in `pre-fomc-drift`: Lucca and Moench find that US stocks rise in the 24 hours before scheduled FOMC statements, by 49 bp on average from 1994 to 2011. The risk on those days is a single day's market risk, so scaling the position scales return and risk together, and the Sharpe ratio stays about the same, less the cost of borrowing. Borrowed cash pays the bill rate plus the venue's margin spread.

## The sources

- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance*. The volume and pages weren't checked. As `pre-fomc-drift` cites it: stocks rose 49 bp in the 24 hours before scheduled FOMC statements, 1994 to 2011. The same note says a rough check found SPY's FOMC-day return near zero since 2016.
- `pre-fomc-drift`'s run.

## The exact rule

`pre-fomc-drift`'s rule with the book scaled: `leverage: 5` and `gross: 5`, so on each FOMC eve the book holds SPY at five times its capital, and bills otherwise. Everything else is the same: the eve from the macro calendar's `fomc.ahead`, with no look-ahead, and close-to-close holding. Benchmark: SPY bought and held.

The factor 5 is the ratio of SPY's volatility to the rule's, 16.5% over 3.3%, rounded, chosen from `pre-fomc-drift`'s record before this test. It wasn't tuned to beat SPY.

**A family.** `gross` sits in the rule's sizing as a parameter name, so this may hash to a new family. Either way the DSR counts 1 trial (#1217).

## The result expected, and what refutes it

Expected: a net Sharpe ratio near `pre-fomc-drift`'s 1.09, a mean return a year a little below SPY's 9.5%, and a drawdown much smaller than SPY's −49.4%.

Refuted if the net Sharpe ratio falls below SPY's 0.63, or the deflated Sharpe ratio is below the harness's level. If the drift faded after 2016, as the earlier note suggests, five times the exposure magnifies those losing years.

## The result

The test: `scripts/backtest.py pre-fomc-drift-levered`, on Yahoo's daily SPY from 1993-02-01 to 2026-12-01 (8,517 periods), with the macro calendar's FOMC dates, idle cash at the three-month bill rate, margin at the bill rate plus the venue's spread, and UK tax.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.998 against the level 0.95, over 1 trial (#1217). StepM rejects a zero alpha. The mean excess over SPY after costs and tax is −0.000186 a period, so it isn't a paper trade.

| Metric | This revision, net | `pre-fomc-drift`, net | SPY bought and held |
| --- | --- | --- | --- |
| A year | +6.4% | +3.6% | +10.4% |
| Volatility | 16.3% | 3.3% | 18.5% |
| Sharpe ratio | +0.46 | +1.09 | +0.62 |
| Max drawdown | −43.6% | −6.4% | −55.4% |

The book was in SPY on 3.1% of days, at a mean gross exposure of 15.3%. Costs came to 205.2% of capital, 45% of the Sharpe ratio before costs, against 23% for the unlevered rule.

**The thesis did not hold.** It named a net Sharpe ratio below SPY's as a refutation, and 0.46 is below 0.62. Scaling the eve position by 5 brought the volatility up to SPY's, as planned, but it didn't keep the Sharpe ratio: the costs scale with the position, and the borrowed four-fifths pay the margin rate. So the Sharpe ratio fell from 1.09 to 0.46. The drawdown, −43.6%, was smaller than SPY's, but not far smaller, as expected. It ran from 1996-05-20 to 2001-08-22, through a string of losing FOMC days: 31 held days lost more than 5% at five times the exposure, the worst −14.9% on 2001-03-20. The unlevered rule's high Sharpe ratio came in part from being in bills 97% of the time, and that part doesn't scale.

## What it did without

- **The family's trial count.** The DSR counts 1 trial (#1217).
- **The paper's window.** Close-to-close holding includes the reaction after the 14:00 statement, as in `pre-fomc-drift`.
- **A cheaper way to lever.** A futures position would carry the leverage without the margin spread on borrowed cash.

## Literature issues opened

None. Lucca and Moench (2015) is reviewed already (`docs/literature/pre-fomc-drift.md`).

## Update, 2026-12-02: the family's trials

The backtest now counts the trials of the whole family, `pre-fomc-drift` and this revision (#1217). The DSR fell from 0.998 over 1 trial to 0.921 over 2, under the level 0.95. **The verdict changed from candidate to rejected.** The returns did not change: the Sharpe ratio is 0.0291 a period, as before. The excess after costs and tax failed before this change too.
