# Gold futures held only before scheduled FOMC statements

Draw `draw-1203204232`: a revise draw for `metals-pre-window-gold` (hourly, futures). It is the fifth trial in the family `metals-macro-announcement`, and the earlier units stay published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Gold futures earn a premium in the hours before scheduled FOMC statements.
- **Rule:** Hold GC from 24 hours to 2 hours before each scheduled FOMC statement, else bills.
- **Result:** Sharpe +0.44 and +5.7% a year, against bills' +4.2% a year, from 2024 to 2026, with a drawdown of 4%; rejected.

## What failed in `metals-pre-window-gold`

It held COMEX gold (`GC`) from 24 hours to 2 hours before each scheduled FOMC statement, CPI release and payroll release. It was rejected: its return before costs in the held hours was negative, and costs took 139% of its Sharpe ratio before costs. It made about 74 round trips in 2.4 years. Its slice table split the held hours by release:

- Before CPI releases, gold fell: −36 bp a release, `t = −1.83`, 28 releases.
- Before payroll releases, gold was flat: +4 bp a release, `t = +0.33`, 27 releases.
- Before FOMC statements, gold rose: +32 bp a meeting, `t = +1.01`, 19 meetings.

The family's fourth trial, `metals-pre-fomc`, kept the FOMC windows only, but it held gold, silver (`SI`) and copper (`HG`) in equal shares. Its costs passed the trading-speed check (28% of the Sharpe ratio before costs), but its excess over cash after costs and tax was zero. So that trial did not test gold by itself. Silver and copper carry wider spreads, and copper follows industrial demand more than US real rates.

## The claim

Gold earns a premium in the hours before scheduled FOMC statements. Hold `GC` alone from 24 hours to 2 hours before each scheduled FOMC statement, and bills at all other times. Then the mean excess over cash after costs and UK tax is above zero.

## The mechanism

Lucca and Moench find that US stocks rise in the 24 hours before scheduled FOMC announcements, and that no such drift comes before other macroeconomic news. Investors are paid to hold monetary-policy risk until it resolves. The investors who pay are those who cut exposure before the decision. Gold is a long-duration asset with no yield, priced off US real rates and the dollar, which the FOMC decision moves most directly of the three metals. So, if the drift is a premium for monetary-policy risk, gold is the metal most likely to share it. Elder, Miao and Ramchander find that gold futures react to US monetary and macroeconomic news within minutes.

## The sources

- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371. `docs/literature/pre-fomc-drift.md` holds its review. Its intraday sample ends on 2011-03-31, and it was published in 2015. It tests stocks, Treasuries and money-market futures. It does not test metals.
- Elder, J., Miao, H. and Ramchander, S. (2012). Impact of macroeconomic news on metal futures. *Journal of Banking & Finance* 36(1), 51–65 (#1112).
- The family's four runs, and `metals-pre-window-gold`'s slice table.

**A warning on selection.** I read `metals-pre-window-gold`'s slice table and `metals-pre-fomc`'s result before this thesis. The slice table already shows gold's return before costs in these 19 windows (+6.1% in total). So this trial is chosen in part from the family's own data, and its return before costs is mostly known. The open questions are the costs of `GC` alone, and the excess after costs, tax and the bills given up. The deflated Sharpe ratio counts this unit as the family's fifth trial for this reason.

## The exact rule

- **Hold:** `GC`, long, 100% of capital.
- **When:** from 24 hours before each scheduled FOMC statement (`macro-calendar`, `fomc.statement`, field `scheduled`) to 2 hours before it, as `before(24) and not before(2)`.
- **Else:** three-month bills (`DTB3`).
- **Parameters:** `lead_hours: 24`, `exit_hours: 2`. These are the values of `metals-pre-window-gold` and `metals-pre-fomc`, not tuned.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: about 19 windows in Yahoo's 2.4 years of hourly bars; a return before costs near the slice table's +6%; costs near a quarter of `metals-pre-window-gold`'s 9.1% of capital; and a mean excess over cash after costs and tax above zero.

Refuted if the mean excess over cash after costs and tax is at or below zero, or if costs take more than a third of the Sharpe ratio before costs. With 19 events and five trials in the family, a deflated Sharpe ratio at the level of 0.95 is unlikely even if the edge is real. So a positive excess with a low DSR is weak support, not proof.

## The result

The test: `scripts/backtest.py metals-pre-fomc-gold --family`, on Yahoo's hourly continuous `GC` bars from 2024-07-12 to 2026-12-03 (13,758 periods), with idle cash at the three-month bill rate (`DTB3`), IBKR futures costs on the range estimate of the spread (#1175), and UK tax. The family's other four units were run again with it, so that each record counts 5 trials. All four stay rejected.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.343 against the level 0.95, over 5 trials. StepM does not reject a zero alpha at a family-wise error of 10%. The look-ahead oracle, the position check (2.9% mean gross exposure), the excess after costs and tax (+0.000003 a period), and the tax check pass. Costs take 15% of the Sharpe ratio before costs, within Carver's limit of a third.

| Metric | This unit, net (trial 5) | `metals-pre-fomc`, net (trial 4) | `metals-pre-window-gold`, net (trial 3) | Cash (`DTB3`) |
| --- | --- | --- | --- | --- |
| Total | +14.3% | +10.4% | −2.9% | +10.4% |
| A year | +5.7% | +4.2% | −1.2% | +4.2% |
| Volatility | 3.4% | 3.3% | 6.1% | 0.2% |
| Sharpe ratio | +0.44 | +0.02 | −0.84 | |
| Max drawdown | −3.8% | −4.2% | −13.5% | 0.0% |
| Mean gross exposure | 2.9% | 2.9% | 11.1% | |
| Costs, a share of capital | 2.4% | 3.9% | 9.1% | |
| DSR (over 5 family trials) | 0.343 | 0.146 | 0.009 | |

**The thesis held in part.** Both parts of its refutation test pass: the mean excess over cash after costs and tax is above zero, and costs take less than a third of the Sharpe ratio before costs. Costs fell to 2.4% of capital, about a quarter of `metals-pre-window-gold`'s 9.1%, as expected. But the deflated Sharpe ratio is far below the level and StepM does not reject a zero alpha. So the result is weak support, as the thesis said it would be, not proof.

**The selection warning applies.** The return before costs in these windows was already visible in `metals-pre-window-gold`'s slice table. This run adds that `GC` alone pays low enough costs to keep most of that return. It does not add independent evidence of a pre-FOMC drift in gold. Only a new sample can do that.

**After the source.** Lucca and Moench's sample ends on 2011-03-31, so the whole run is after the source. Over it the harness reports a Sharpe ratio of +1.65 and a mean excess of +0.0003% a period. The source did not test metals, so this is not a test of its own claim.

## What it did without

- **A long intraday record.** About 2.4 years of hourly bars and about 19 FOMC statements. Lucca and Moench used 131.
- **Quoted spreads for futures.** `GC` is on the range estimate (#1175).
- **Adjusted futures.** The returns include roll jumps (#464), and the data-quality check flags many suspect hourly moves (#441, #439).
- **Crisis windows (#557).** The sample covers none.

The dataset that would help most is multi-year hourly COMEX bars with quoted spreads (`databento-cme-globex`), under `wanted` in the YAML. With about 100 FOMC windows, a new test of this unit would be out of the family's selection sample.

## Literature issues opened

None new. `docs/literature/pre-fomc-drift.md` reviews Lucca and Moench (2015), and #1112 holds Elder, Miao and Ramchander (2012).
