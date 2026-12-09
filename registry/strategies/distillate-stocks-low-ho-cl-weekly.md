# Heating oil against crude while US distillate stocks are low

Draw `draw-1209210313`: an explore draw for a weekly strategy in the futures market. It tests the second idea in the research report on `HO` (`docs/tickers/HO.md`, `data_through: 2026-12-07`). This thesis was written before any test.

## The claim

The NY Harbor ULSD future (`HO`) earns more than the WTI crude future (`CL`) in the weeks when US distillate stocks are well below their usual level for the time of year.

## The mechanism

Distillate stocks absorb shocks to the supply and demand of diesel and heating oil. When they are low, a refinery outage, a cold spell or a rise in exports must be met from a small buffer, so the price of distillate against crude (the refining margin) must rise to call up more runs or to cut demand. The Theory of Storage says the same of a single commodity: a future pays a larger premium when inventories are low (Gorton, Hayashi and Rouwenhorst 2013, #1486). If the futures curve does not fully price this risk, a holder of `HO` against `CL` earns it. The loser is the side that hedges the margin in these weeks: a refiner that sells forward its distillate output, or a distillate consumer that is short the buffer.

The report on `HO` also found the opposite risk: the EIA said that it expected US distillate stocks about 11% below their five-year average in late 2026, and margins were already high. A known low stock may already be in the price.

## The sources

- **The research report on `HO`** (`docs/tickers/HO.md`, section 7, the second idea), which read the whole history up to `data_through: 2026-12-07`. The idea carries that hindsight, so the spec sets `source` with `sample_end: 2026-12-07`. No span after the source exists yet, so the after-the-source check can't judge it.
- **The EIA's link between low distillate stocks and high margins**, cited in section 4 of the report. It states no sample end and no publication date of a fixed study, so it gets neither.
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
