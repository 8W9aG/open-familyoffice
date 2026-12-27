# REITs out only after a real-yield shock, until it has passed

Draw `draw-1227223924`: a revise draw for a daily strategy in the real estate market. It revises `vnq-real-yield`, and it is trial 2 in that family. This thesis was written before any test.

## What failed in `vnq-real-yield`

`vnq-real-yield` held `VNQ` each day when the 10-year TIPS yield (`DFII10`) was below its level 20 daily bars before, and bills otherwise. Its verdict is `rejected`. Two things failed:

- **It left REITs after any rise, however small.** It held `VNQ` on about half of the days, so it gave up about half of the premium of REITs. The days that it chose were not better than the others.
- **It switched too often.** The 20-bar change is often near zero, and each change of sign pays the spread on `VNQ`. In its first record, costs took 126% of its Sharpe ratio before costs.

## The claim

Hold `VNQ` by default. Move to bills when the 10-year TIPS yield is more than 0.5 percentage points above its level 126 daily bars before (about six months). Stay in bills until the yield is no longer above its level 126 bars before. This rule keeps most of the premium of REITs, trades a few times in a year at most, and is out of REITs in the large rises of the real yield. So its Sharpe ratio after costs and tax is above that of `VNQ`, and its drawdown is smaller.

## The mechanism

A property is valued at its rent divided by a capitalisation rate. A small rise in the real yield often comes with a stronger economy, which also raises rents, so the two effects offset each other. That fits Nareit's count, which `vnq-real-yield` cites: REITs gained about as often while yields rose as while they fell. A rise of more than half a point in six months is different. It is too large and too fast for rents under lease to follow.

The effect can also be slow. Appraisers and lenders set values from past sales, and a REIT refinances its debt over years. So the higher yield reaches earnings, dividends and property values some quarters after it reaches the bond market. If holders of REITs price that late, `VNQ` earns less than usual until the rise is over. The ones who lose are the holders who keep REITs for their dividend while the cost of debt goes up.

The two lines have one reason each. The open line at 0.5 points separates a shock from noise. The close line at 0 says that the shock has passed. The gap between them stops the daily rule from trading each time that the yield crosses one line.

## The sources

- **Main source:** the report on `DFII10` in this repository (`docs/tickers/DFII10.md`, `data_through: 2026-12-22`), section 8. It proposes a monthly rule on `VNQ` with the same 126 values and 0.5 points, for this family. It took both numbers from `crypto-real-yield-shock`, a unit on crypto. The report read the whole history of the yield and of `VNQ`, so this idea carries hindsight. The spec sets `sample_end: 2026-12-22`, so almost no period is out of sample.
- **The gold result:** `gold-real-yield-shock-exit` holds gold except after a rise of 0.5 points in 20 bars, and it did better than gold held always. So the form of the rule is known to have worked on another asset.
- **Banati, van Hofwegen, Wander and Tremblay (2015),** issue #1635, and **Pierzak (2025),** issue #1636, as `vnq-real-yield` describes them. This run was unattended and read no new source.

**What was known before the test.** The author knew that the real yield rose sharply in 2008, 2013 and 2022, and that REITs fell in 2008 and 2022. The deflated Sharpe ratio counts two trials, and it doesn't count that knowledge.

## What the dependency graph says

`VNQ` has no report in `docs/tickers/`. The report on `DFII10` says that the latest build finds no usable edge into or out of the series, and that the build as of 2020-01-01 suggests none. So the thesis uses no edge, and the graph gives it no support. The same report gives the correlation of the yield's 21-value change with the return of `VNQ` over the same days: 0.11 in 2003 to 2007, and −0.65 in 2022 to 2026. That is a link in the same period, not a forecast.

## The exact rule

- **Ticker:** `VNQ`, from Yahoo Finance's daily bars.
- **Series:** FRED's `DFII10`, as known at each time (ALFRED's vintages).
- **Horizon:** daily, from the draw.
- **Signal:** the change is `DFII10 − lag(DFII10, lookback)`, with `lookback: 126`.
- **Out:** hold bills from the day that the change is above `shock: 0.5`, until it is at or below `passed: 0`. The rule also goes back to `VNQ` when the last day above 0.5 is `memory: 126` bars ago.
- **In:** hold `VNQ` with the whole book on every other day.
- **Benchmark:** `VNQ` bought and held.
- The report's rule is monthly and has one line. The daily horizon is the draw's, and the second line is this thesis's own. No other value was tried.

## The result expected, and what refutes it

Expected: `VNQ` is held on 70% to 85% of the days, with fewer than 40 switches in the whole test. The Sharpe ratio after costs is a little above that of `VNQ`. The drawdown is smaller, if the rule leaves before the worst of 2008.

Refuted if the Sharpe ratio after costs and tax is at or below that of `VNQ`. Also refuted if the gain disappears without 2022, which is the test that the report on `DFII10` set. A gain that comes from one episode only is weak evidence, so the write-up reports each spell in bills.
