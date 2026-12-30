# Fade a wide heating oil crack spread only when distillate stocks do not back it, daily

Draw `draw-1215230808`: a revise draw for a daily strategy in the futures market. It revises `crack-spread-fade-ho-cl-daily`, a rejected unit, as a new trial in the same family. This thesis was written before any test.

## In brief

- **Claim:** a stretch in the HO–CL crack spread falls back when distillate stocks do not explain it, so fading only those stretches earns money.
- **Rule:** Each day, fade the spread past ±1.5 z-scores, but only while US distillate stocks do not back the stretch; else bills.
- **Result:** Return -3.9% a year against bills' +1.8% from 2003 to 2026, Sharpe -0.76, with a drawdown of 69%; rejected.

## The claim

A stretch in the heating oil crack spread (the price of `HO` in dollars a barrel less the price of `CL`) falls back only when US distillate stocks do not explain it. So fade a wide margin only while distillate stocks are at or above their five-year same-week mean. Fade a narrow margin only while stocks are at or below it. In the other cases, hold bills.

## What failed in the parent

`crack-spread-fade-ho-cl-daily` faded every stretch past ±1.5 standard deviations of the margin's one-year mean. It lost money in each span from 2002 to 2026, and before costs too. Its write-up gives this reason: a wide spot margin comes with low stocks and a backwardated distillate curve. Then the margin stays wide for months, as in 2022 and 2026, and a short `HO` position pays the roll. The parent had no way to tell a stretch from scarcity from a stretch with no scarcity behind it. This revision adds that test, and changes nothing else.

## The mechanism

The theory of storage links a commodity's stocks to the shape of its futures curve: low stocks come with a backwardated curve and a high convenience yield, and high stocks come with contango (`docs/literature/commodity-futures-facts.md`, `docs/literature/carry.md`). So:

- **A wide margin with normal or high stocks** has no scarcity behind it. Refiners that see it can run more, and stocks can absorb a shock, so the margin should fall back. The distillate curve should be flat or in contango, so a short `HO` position does not pay a large roll.
- **A narrow margin with normal or low stocks** has no glut behind it. Refiners cut runs, and the margin should rise back. A long `HO` position then holds a curve that is flat or backwardated, so the roll does not work against it.
- **A stretch that stocks explain** (a wide margin with low stocks, or a narrow one with high stocks) can last, so the rule stays out.

The side that loses is the one that pays a stretched margin that fundamentals do not support: a buyer that chases a squeeze that stocks can meet, or a seller at a glut that is not there.

## The sources

- **The parent and its write-up**, `registry/strategies/crack-spread-fade-ho-cl-daily.md`. The parent's idea came from the research report on `HO` (`docs/tickers/HO.md`, `data_through: 2026-12-07`), which read the whole history. So this revision carries that hindsight too, and its spec sets `source` with `sample_end: 2026-12-07`. The parent's result is also known before this test: the revision was made after a look at its failure, and it counts as a trial in the family.
- **The second idea in the same report**, which links low distillate stocks to high margins (section 5, from the EIA). Its test, `distillate-stocks-low-ho-cl-weekly`, held `HO` against `CL` in low-stock weeks and lost money from 2016 to 2026 (rejected). So low stocks alone did not pay a holder of the margin. This revision uses stocks only as a filter on the fade.
- **Suenaga and Smith (2011)**, issue #2274, not reviewed yet: long-horizon shocks to the margin are much smaller than short-horizon ones.
- **Gorton and Rouwenhorst (2006)**, `docs/literature/commodity-futures-facts.md`, and **Koijen, Moskowitz, Pedersen and Vrugt's "Carry"**, `docs/literature/carry.md`, for the link between stocks, the curve's slope and the roll.

No source gives this rule, so the spec gives no source publication date. The after-the-source check uses the report's `data_through`.

## What the dependency graph says

Section 4 of `docs/tickers/HO.md` says that the latest build has no usable edge into `HO`. The draw suggests no edge. The thesis uses no edge.

## The exact rule

- **Universe:** `HO` and `CL`, Yahoo's continuous front months, with no roll adjustment, as in the parent.
- **Margin and band:** as in the parent. The margin is 42 × the `HO` close less the `CL` close. Its z-score is over the last 252 daily bars. `band(z, open 1.5, close 0, window 126)` is +1 when the margin is wide, −1 when it is narrow, and 0 otherwise.
- **Stocks:** `D` = (5 × stocks − the sum of the stocks 52, 104, 156, 208 and 260 reports back) / stocks, from macro-calendar's `wpsr.distillate`, the last release visible at the bar. This is 5 × (stocks − the five-year same-week mean) / stocks, as in `distillate-stocks-low-ho-cl-weekly`. It is above 0 when stocks are above the mean.
- **Gate:** the fade is on as +1 when the band is +1 and `D` ≥ 0. It is on as −1 when the band is −1 and `D` ≤ 0. Else it is 0. The line at 0 is fixed before the test and is not searched.
- **Position:** when the gate is +1, hold `CL` long and `HO` short in equal dollar halves. When it is −1, hold `HO` long and `CL` short. When it is 0, hold bills. As in the parent, the score is (own price − `HO`'s price) / gate, with `side: long_short` and `top: 1`.
- **Rebalance:** daily.
- **Benchmark:** cash (the bill rate).

The report archive starts on 3 August 2011, so `D` has a value only from about August 2016. The test runs on about ten years, not the parent's 25.

## The result expected, and what refutes it

- **Expected:** a net Sharpe ratio above zero against bills, and a positive mean return on the days in the market.
- **Refuted** if the net Sharpe ratio is not above zero, or if the unit fails the deflated Sharpe ratio, which counts both trials of the family. The harness's verdict decides the label. Both legs still carry Yahoo's roll jumps, which move the margin's z-score on roll days, and the harness charges a range-estimate spread that is wider than the quoted one.

## The result

`scripts/backtest.py crack-spread-fade-ho-cl-stocks-daily` ran on daily bars from 2016-07-29, the first day with five years of stocks behind the gate, to 2026-12-14: 2,613 periods. The pair was held in 33% of them, against 71% for the parent over its whole run.

| | Net |
| --- | ---: |
| Return a year | +0.1% (bills +2.5%) |
| Sharpe ratio over bills | −0.39 |
| Largest loss | −22.3% |
| Costs, summed over the run | 46% of the book |
| Deflated Sharpe ratio | 0.041 (2 trials), against 0.95 |

**Verdict: rejected.** It failed the deflated Sharpe ratio, StepM and the excess after costs. The in-market return was −0.027% a period, and the exposure null put it at the 18th percentile (p = 0.82).

**Before costs.** The record keeps only net returns. Adding back the costs that it recorded, about 4.4% a year on average, leaves about +2% a year over bills (a Sharpe ratio of about +0.35). So the gated fade may have earned a small amount before costs, which the parent did not. The harness charges a range-estimate spread that is wider than a front-month quote (#1659), so part of this gap may be the cost model. This estimate is the same rough method as the parent's write-up. It is not a trial and is not in the ledger.

**By period.** The net excess over bills was −6.8% a year from 2016 to 2019 (Sharpe −1.42), +14.8% in 2020 (+1.38) and −2.4% from 2021 to 2026 (−0.49). One year, 2020, carries all of the gain.

**Against the parent.** Over the same span from 2016-07-29, the parent's net excess over bills was −11.3% a year (Sharpe −0.77). The stocks gate removed most of that loss: the stretches that stocks explained were the costly ones, as the parent's write-up said. But what was left did not earn more than bills after costs.

**Did the thesis hold?** No. The net Sharpe ratio is below zero and the unit fails the deflated Sharpe ratio, so the thesis is refuted by its own test. The part of the mechanism about persistence had support: a stretch backed by stocks lost the most for the parent. The part about a fade that earns money did not, after costs.

**After the source.** The source is the research report, read to 2026-12-07, so only 6 periods come after it: too short to judge. The whole span carries the report's hindsight and the parent's known result.

## What it did without

- **Tradable contracts.** Both legs are Yahoo's continuous front months with unadjusted rolls, as in the parent (#464). Each roll puts a jump in the returns and in the margin's z-score, and `HO` and `CL` roll on different days.
- **The curve.** The thesis uses stocks as a proxy for the slope of the distillate curve. The slope itself, from the first and second `HO` contracts, would test the storage link directly. No registered dataset gives it.
- **A long stocks history.** The `wpsr.distillate` archive in macro-calendar starts in August 2011, so the gate has a value only from 2016: ten years, not the parent's 25. EIA's weekly distillate stocks go back to 1982.
- **Quoted spreads.** The harness charges a futures trade the spread from its CHL range estimate, which is too high for a front-month `HO` or `CL` (#1659).

## Literature issues opened

None. The parent's source already has an open issue: #2274 (Suenaga and Smith 2011). Gorton and Rouwenhorst (2006) and Koijen, Moskowitz, Pedersen and Vrugt's "Carry" already have pages in `docs/literature/`.

## Rerun with the reports from before August 2011 (2026-12-27, #1501)

The series of EIA's petroleum report in `macro-calendar` now start in July 1998, not on 3 August 2011. So this test covers more years. The rule and its parameters are the same. The remarks above on where the archive starts, and the figures above, except *In brief*, are of the earlier run.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Test's span | 2016-07-29 to 2026-12-14 | 2003-07-18 to 2026-12-23 |
| Return a year, net | +0.04% | -3.87% |
| Sharpe ratio, net | -0.401 | -0.757 |
| Maximum drawdown | -22.4% | -69.0% |
| Benchmark's return a year | +2.49% | +1.81% |
| Time in market | 33.3% | 36.7% |
| Deflated Sharpe ratio | 0.039 | 0.000 |

The verdict does not change. The checks whose result changed: maximum drawdown (passed before, fails now).
