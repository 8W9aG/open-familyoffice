# Heating oil against crude while US distillate stocks are low

Draw `draw-1209210313`: an explore draw for a weekly strategy in the futures market. It tests the second idea in the research report on `HO` (`docs/tickers/HO.md`, `data_through: 2026-12-07`). This thesis was written before any test.

## In brief

- **Claim:** HO earns more than CL in the weeks when US distillate stocks are well below their five-year same-week mean.
- **Rule:** Each week, hold HO long and CL short in equal halves while EIA distillate stocks are over 5% below that mean, else bills.
- **Result:** Return -1.3% a year against bills' +1.8% from 2003 to 2026, Sharpe -0.28, with a drawdown of 43%; rejected.

## The claim

The NY Harbor ULSD future (`HO`) earns more than the WTI crude future (`CL`) in the weeks when US distillate stocks are well below their usual level for the time of year.

## The mechanism

Distillate stocks absorb shocks to the supply and demand of diesel and heating oil. When they are low, a refinery outage, a cold spell or a rise in exports must be met from a small buffer, so the price of distillate against crude (the refining margin) must rise to call up more runs or to cut demand. The Theory of Storage says the same of a single commodity: a future pays a larger premium when inventories are low (Gorton, Hayashi and Rouwenhorst 2013, #1486). If the futures curve does not fully price this risk, a holder of `HO` against `CL` earns it. The loser is the side that hedges the margin in these weeks: a refiner that sells forward its distillate output, or a distillate consumer that is short the buffer.

The report on `HO` also found the opposite risk: the EIA said that it expected US distillate stocks about 11% below their five-year average in late 2026, and margins were already high. A known low stock may already be in the price.

## The sources

- **The research report on `HO`** (`docs/tickers/HO.md`, section 8, the second idea), which read the whole history up to `data_through: 2026-12-07`. The idea carries that hindsight, so the spec sets `source` with `sample_end: 2026-12-07`. No span after the source exists yet, so the after-the-source check can't judge it.
- **The EIA's link between low distillate stocks and high margins**, cited in section 5 of the report. It states no sample end and no publication date of a fixed study, so it gets neither.
- **Gorton, Hayashi and Rouwenhorst (2013)**, issue #1486, not reviewed yet. This thesis rests on the Theory of Storage that the paper tests, not on its numbers.

## The exact rule

- **Universe:** `HO` and `CL`, Yahoo's continuous front months, with no roll adjustment.
- **Signal:** `wpsr.distillate`'s `stocks` field in `macro-calendar` (EIA's Weekly Petroleum Status Report, thousand barrels), the last release visible when the rule acts. Its five-year same-week mean is the mean of its values 52, 104, 156, 208 and 260 reports back. 52 reports are 364 days, so the five weeks drift up to five days from the same calendar week.
- **Gate:** the stocks are low when they are more than 5% below that mean: when the mean of (stocks − each lagged value) / stocks is below −0.05, which is the same as stocks < mean / 1.05. The 5% is fixed before the test and is not searched.
- **Position:** while the gate is open, hold `HO` long and `CL` short in equal dollar halves of the book (`side: long_short`, `top: 1`, with a score that is higher for `HO`: the `CL` price less the ticker's own price). While it is closed, hold bills.
- **Rebalance:** weekly, at the harness's weekly bar.
- **Benchmark:** cash (the bill rate).
- The report's archive starts on 3 August 2011, so the gate has a value only from about August 2016.

The score `CL − own price` is about 70 at `HO` (a price in dollars a gallon) and 0 at `CL`. It would rank them the wrong way only in a week whose close had `CL` below `HO`'s dollars a gallon, which happened only near 20 April 2020.

## The result expected, and what refutes it

- **Expected:** a mean weekly return of the pair in low-stock weeks above zero and above that of the same pair in other weeks, with a positive net Sharpe ratio against bills.
- **Refuted** if the spread's mean return in low-stock weeks is not above its mean in other weeks after costs, or if the net Sharpe ratio is not above zero. The deflated Sharpe ratio and the harness's verdict decide the label. The equal-dollar halves are not the 1:1 barrel ratio of a crack spread, and both series carry Yahoo's untradable roll jumps.

## The result

`scripts/backtest.py distillate-stocks-low-ho-cl-weekly` ran on daily bars from 2016-08-02, the first day with five years of reports behind the gate, to 2026-12-09: 2,607 periods. The gate was open in 61% of them.

| | Net |
| --- | ---: |
| Return a year | −5.1% (bills +2.5%) |
| Sharpe ratio | −0.46 |
| Largest loss | −48.6% |
| Costs, summed over the run | 74% of the book |
| Deflated Sharpe ratio | 0.069 (1 trial), against 0.95 |

**Verdict: rejected.** It failed the deflated Sharpe ratio, StepM and the excess after costs. The in-market return was −0.04% a period, below the exposure null's 97% (p = 0.97). The harness warns that costs take 194% of the Sharpe ratio before costs.

**The thesis's own test.** Outside the harness, on the same cached closes, the pair's mean return (half `HO` less half `CL`, each day put with the last report visible) was +4.1% a year before costs in low-stock weeks (Sharpe +0.23) and −8.0% a year in the other weeks (Sharpe −0.55). The sign is the one the thesis expected, but Welch's t-test gives t = 1.19, p = 0.24. Most of the gap is 2020: in its high-stock weeks the pair lost 35%, as crude's front month fell below zero and distillate demand collapsed. With 2020 left out, the two are close: +2.6% a year in low-stock weeks against +1.0% in the others. This diagnostic is not a trial and is not in the ledger.

**Did the thesis hold?** No. The pair earned a little before costs in low-stock weeks, but not enough to pay the harness's costs, and the difference from the other weeks is not significant. The low stock level seems mostly priced by the time the EIA reports it, as the crude unit `crude-stocks-yoy-uso-weekly` also found for crude.

**After the source.** The source is the research report, read to 2026-12-07, so only 2 periods come after it: too short to judge. The whole span carries the report's hindsight.

## What it did without

- **Tradable contracts.** Both legs are Yahoo's continuous front months with unadjusted rolls, so each roll puts a jump in the returns that no one could trade (#464). `HO` and `CL` roll on different days, so the jumps don't cancel in the pair.
- **Quoted spreads.** The harness charges a futures trade the spread from its CHL range estimate, which is mostly the bar's volatility. A front-month `HO` or `CL` spread is about one tick, under 1 bp, so the costs here are much too high (#1659). Gross of costs the result was still not significant.
- **The crack-spread ratio.** The pair holds equal dollars of each leg, not the barrel ratio of a crack spread, so it keeps some exposure to the price of oil.
- **A short history.** The WPSR archive starts in August 2011, so the five-year mean leaves ten years to test, with about 500 weekly decisions and few separate low-stock spells.
- **The calendar.** 52 reports are 364 days, so the lags drift up to five days from the same calendar week.

## Literature issues opened

None. Both papers that the thesis rests on already have open issues: #1486 (Gorton, Hayashi and Rouwenhorst 2013) and #2274 (Suenaga and Smith 2011).

## Rerun with the reports from before August 2011 (2026-12-27, #1501)

The series of EIA's petroleum report in `macro-calendar` now start in July 1998, not on 3 August 2011. So this test covers more years. The rule and its parameters are the same. The remarks above on where the archive starts, and the figures above, except *In brief*, are of the earlier run.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Test's span | 2016-08-02 to 2026-12-14 | 2003-07-22 to 2026-12-23 |
| Return a year, net | -2.25% | -1.22% |
| Sharpe ratio, net | -0.294 | -0.270 |
| Maximum drawdown | -42.0% | -42.2% |
| Benchmark's return a year | +2.49% | +1.81% |
| Time in market | 61.4% | 42.6% |
| Deflated Sharpe ratio | 0.172 | 0.096 |

The verdict does not change.
