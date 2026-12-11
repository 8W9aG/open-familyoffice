# Fade a wide heating oil crack spread, daily

Draw `draw-1211190034`: an explore draw for a daily strategy in the futures market. It tests the first idea in the research report on `HO` (`docs/tickers/HO.md`, `data_through: 2026-12-07`), at the draw's daily horizon. This thesis was written before any test.

## The claim

When the heating oil crack spread (the price of `HO` in dollars a barrel less the price of `CL`) is far above its mean of the past year, it falls back, so `HO` short against `CL` long earns money. When it is far below, the reverse holds.

## The mechanism

A refining margin is held to a long-run level by refinery capacity: a wide margin calls up more runs and more imports, and a narrow one cuts runs. So a shock to the margin should fade, as refiners and traders respond over weeks and months. Suenaga and Smith (2011, #2274) find that long-horizon shocks to the margin are much smaller than short-horizon ones, which says that part of a short-horizon shock fades. The side that loses is the one that pays a high margin in a squeeze, such as a distillate buyer that must cover a short supply, or the side that sells a low margin at a glut.

The counter-argument is strong. The futures curve already prices an expected fade: a wide spot margin comes with a backwardated distillate curve, so a holder of the front contract earns the roll, not the fade. And a margin can stay wide for months while stocks are low, as in 2022 and 2026.

## The sources

- **The research report on `HO`** (`docs/tickers/HO.md`, section 8, the first idea), which read the whole history up to `data_through: 2026-12-07`. The idea carries that hindsight, so the spec sets `source` with `sample_end: 2026-12-07`. No span after the source exists yet, so the after-the-source check can't judge it.
- **Suenaga and Smith (2011)**, issue #2274, not reviewed yet. The report read a draft whose data run from 1984-12-01 to 2006-12-31, and it gives the year 2011 for its publication. The thesis rests on the paper's qualitative finding, not on a rule from it. The paper gives no trading rule.

## What the dependency graph says

Section 4 of the report says that the latest build has no usable edge into `HO`. The draw suggests edges into `MGC`, `HE` and `6E`, none of which bears on this pair. The thesis uses no edge.

## The exact rule

- **Universe:** `HO` and `CL`, Yahoo's continuous front months, with no roll adjustment.
- **Margin:** 42 × the `HO` close (dollars a gallon, so 42 gallons a barrel) less the `CL` close, read at each ticker's bars with `ticker()`.
- **Stretch:** the z-score of the margin over its last 252 daily bars (about one year).
- **Band:** `band(stretch, open 1.5, close 0, window 126)`. The position opens when the stretch passes ±1.5 and closes when it comes back to 0, or 126 bars after the last bar past the open line. The lines are fixed before the test and are not searched.
- **Position:** when the band is +1 (the margin is wide), hold `CL` long and `HO` short in equal dollar halves. When it is −1 (narrow), hold `HO` long and `CL` short. When it is 0, hold bills. The score is (own price − `HO`'s price) / band: 0 at `HO`, and about ±70 at `CL`, so `side: long_short` with `top: 1` puts `CL` long when the band is +1 and short when it is −1. A band of 0 divides by 0, so neither ticker has a score and nothing is held.
- **Rebalance:** daily.
- **Benchmark:** cash (the bill rate).

The score would rank the pair the wrong way only on a day whose `CL` close is below the `HO` close in dollars a gallon, which happened only near 20 April 2020.

## The result expected, and what refutes it

- **Expected:** a positive net Sharpe ratio against bills, and a positive mean return on the days in the market.
- **Refuted** if the net Sharpe ratio is not above zero, or if the unit fails the deflated Sharpe ratio. The harness's verdict decides the label. The equal-dollar halves are not the 1:1 barrel ratio of a crack spread, and both series carry Yahoo's untradable roll jumps, which also move the margin's z-score on roll days.
