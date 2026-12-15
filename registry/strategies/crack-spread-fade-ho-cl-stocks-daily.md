# Fade a wide heating oil crack spread only when distillate stocks do not back it, daily

Draw `draw-1215230808`: a revise draw for a daily strategy in the futures market. It revises `crack-spread-fade-ho-cl-daily`, a rejected unit, as a new trial in the same family. This thesis was written before any test.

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
