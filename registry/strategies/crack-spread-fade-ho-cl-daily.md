# Fade a wide heating oil crack spread, daily

Draw `draw-1211190034`: an explore draw for a daily strategy in the futures market. It tests the first idea in the research report on `HO` (`docs/tickers/HO.md`, `data_through: 2026-12-07`), at the draw's daily horizon. This thesis was written before any test.

## In brief

- **Claim:** the HO–CL crack spread falls back after a stretch far from its one-year mean, so fading the stretch earns money.
- **Rule:** Each day, hold CL long and HO short when the spread's one-year z-score passes +1.5, the reverse past −1.5, until it returns to 0; else bills.
- **Result:** Return -9.9% a year against bills' +1.8% from 2001 to 2026, Sharpe -0.93, with a drawdown of 94%; rejected.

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

## The result

`scripts/backtest.py crack-spread-fade-ho-cl-daily` ran on daily bars from 2002-01-30, the first day with a year of margin behind the z-score, to 2026-12-10: 6,253 periods. The pair was held in 63% of them.

| | Net |
| --- | ---: |
| Return a year | −7.7% (bills +1.8%) |
| Sharpe ratio | −0.73 |
| Largest loss | −87.6% |
| Costs, summed over the run | 130% of the book |
| Deflated Sharpe ratio | 0.000 (1 trial), against 0.95 |

**Verdict: rejected.** It failed the deflated Sharpe ratio, StepM and the excess after costs. The in-market return was −0.053% a period, below every draw of the exposure null (p = 1.00). The harness warns that costs take 315% of the Sharpe ratio before costs.

**Before costs.** The record keeps only net returns. Adding back the costs that it recorded, about 5.2% a year on average, leaves about −3.8% a year over bills (Sharpe about −0.31). So the fade lost money before costs too. This estimate is not a trial and is not in the ledger.

**By period.** The net excess over bills was below zero in each span: −7.2% a year from 2002 to 2006 (Sharpe −0.76), −5.7% from 2007 to 2014 (−0.72), −6.6% from 2015 to 2019 (−0.71), −15.0% in 2020 (−0.43) and −16.0% from 2021 to 2026 (−1.11). So it failed after the paper's 2006 sample end too, which was the report's own test.

**Did the thesis hold?** No. A stretch in the front-month margin did not fall back in a way that a holder of the two front contracts could earn. The counter-argument in the thesis fits the result: a wide spot margin comes with a backwardated distillate curve, and continuous front-month series put the curve's roll into the margin. A short `HO` position pays that roll, and the stretch can last for months, as in 2022 and 2026. Also, a large part of a z-score's stretch can come from a roll jump in one leg, which is not a shock to the margin at all.

**After the source.** The source is the research report, read to 2026-12-07, so only 3 periods come after it: too short to judge. The whole span carries the report's hindsight.

## What it did without

- **Tradable contracts.** Both legs are Yahoo's continuous front months with unadjusted rolls, so each roll puts a jump in the returns and in the margin that no one could trade (#464). `HO` and `CL` roll on different days, so the jumps don't cancel in the pair. A back-adjusted series with a stated roll, as the report's idea asked, could not be built from the registered data.
- **Quoted spreads.** The harness charges a futures trade the spread from its CHL range estimate, which is mostly the bar's volatility. A front-month `HO` or `CL` spread is about one tick, so the costs here are too high (#1659). Before costs the result was still below zero.
- **The crack-spread ratio.** The pair holds equal dollars of each leg, not the barrel ratio of a crack spread, so it keeps some exposure to the price of oil.
- **The curve.** A margin between later contracts, or the spread between months of `HO`, would tell a fade that the curve already prices from one that it does not. No registered dataset gives it.

## Literature issues opened

None. The paper that the thesis rests on already has an open issue: #2274 (Suenaga and Smith 2011).

## Rerun with a third trial in the family (2027-01-01, draw-0101032518)

`crack-spread-shock-fade-ho-cl-daily` joined the family, so this record now counts three trials. It was rerun as of its own run time. The return moved from −9.8% to −9.9% a year, and the largest loss from 93% to 94%. The likely cause is the change of 27 December 2026 that moves each daily roll to the near session with the jump (#4029). The verdict is still rejected.
