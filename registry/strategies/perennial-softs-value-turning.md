# Coffee, sugar and cocoa when each is cheap against five years ago and its trend has turned up

Draw `draw-1218002339`: revise, futures, quarterly. It revises `perennial-softs-five-year-value`, and is the second trial in that family.

## In brief

- **Claim:** Coffee, sugar and cocoa futures earn more while each is cheap against five years ago and its twelve-month trend has turned up.
- **Rule:** Each quarter, hold each of KC, SB and CC while it is below its mean of 4.5 to 5.5 years ago and its 12-1 momentum is positive, else bills.
- **Result:** Sharpe +0.30 against buy-and-hold of KC, SB and CC's +0.22 from 2005 to 2026, with a drawdown of 44% against 75%; rejected.

## Thesis

**What failed before.** `perennial-softs-five-year-value` held each of `KC`, `SB` and `CC` while it was cheap against its mean price of 4.5 to 5.5 years ago. Its Sharpe ratio was +0.22 against buy-and-hold's +0.21, its largest loss was 50.7%, and it failed the deflated Sharpe ratio. Its write-up says that staying out of the expensive softs cut risk but did not earn more per unit of exposure. The rule bought a soft as soon as it was cheap, and a cheap soft can stay cheap for years: sugar fell for nine years after 2011 (`docs/tickers/SB.md`, section 4). The rule held it for much of that fall.

**Claim.** A soft that is cheap against five years ago earns more once its own trend has turned up than while it is still falling. So a rule that holds `KC`, `SB` and `CC` only while each is both cheap on the five-year measure and up over the past twelve months, skipping the last month, beats buy-and-hold of the three.

**Mechanism.** The supply cycle of the first unit stays: a low price cuts planting and the care of old trees, and supply falls years later. But the date when that fall reaches the market is not known in advance. The price shows it: when the cut in supply arrives, the price starts to rise. A rule that waits for a rising twelve-month trend buys after the supply turns, not during the years of the fall before it. It loses to the hedgers who sell forward at the low price, and to the speculators who still extrapolate the long fall. Asness, Moskowitz and Pedersen find that value and momentum are negatively correlated, and that their combination earns more than either alone. This rule uses momentum as a filter on value, not as a second score.

**Sources.**

- Main source: [Value and Momentum Everywhere](../../docs/literature/value-momentum-everywhere.md) (Asness, Moskowitz and Pedersen, *Journal of Finance*, 2013). It gives both measures: commodity value as the mean price 4.5 to 5.5 years ago over today's price, and momentum as the return over the past 12 months, skipping the most recent month. It ranks 27 commodities and combines the two ranks 50/50. The sample ends on 2011-07-31, and the paper was published in 2013, as the first unit and `commodity-futures-value-momentum` give. The harness splits the backtest at the sample end.
- This rule uses the two measures on each soft against its own past, as a time-series filter, not as a cross-sectional rank. That is a change from the source, and the source's result does not cover it.

**The dependency graph.** The latest build has no usable edge for `SB` (`docs/tickers/SB.md`, section 4). No report exists for `KC` or `CC`. The first unit lists daily edges from the build as of 2020-01-01 into `KC` and `CC` at lags of one to four days. A quarterly rule on one- and five-year prices uses none of them, so the thesis neither agrees nor disagrees with them.

**Rule.** At the start of each quarter, for each of `KC`, `SB` and `CC`:

- find the mean of its closes over 252 bars that end 1,134 bars ago (about 4.5 to 5.5 years ago), and require that mean to be above today's close (the value ratio is above 1), and
- require its return over the 231 bars that end 21 bars ago (12-1 momentum) to be above zero.

Hold each ticker that meets both conditions long, split the book equally between the tickers held, and hold bills when none is held. Parameters: `value_near: 1134`, `value_window: 252`, `mom_window: 231`, `skip: 21`, `one: 1` and `zero: 0`, all from the source and set before the test. The benchmark is buy-and-hold of the three, equally weighted, as in the first unit.

**Expected.** The rule holds a soft on fewer days than the first unit's 61%. Its Sharpe ratio over the full sample is above buy-and-hold's by more than the first unit's 0.01, and its largest loss is below the cap of 50%, because it leaves the long falls after a boom until they end.

**Refuted** if the Sharpe ratio over the full sample is not above buy-and-hold's, or if the span after 2011-07-31 shows no edge over buy-and-hold, or if the rule fails the deflated Sharpe ratio, which now counts two trials in the family.

## The test

`uv run python scripts/backtest.py perennial-softs-value-turning`, on Yahoo's continuous front months of `KC`, `SB` and `CC`. The value ratio needs 1,386 bars, so the first trade is on 2005-10-04, and the test runs to 2026-12-17 (5,331 bars). This is the second trial in the family. No parameter was changed after the test. `scripts/backtest.py perennial-softs-value-turning --family` then reran the first unit, so that its record counts two trials. Its verdict stays rejected.

## The result

The verdict is **rejected**. Numbers are from `backtests/perennial-softs-value-turning.json`.

| | Rule, net | Buy-and-hold of the three | First unit, net |
| --- | --- | --- | --- |
| Return a year | +5.7% | +4.4% | +4.4% |
| Volatility | 15.7% | 22.2% | 19.8% |
| Sharpe ratio | +0.30 | +0.22 | +0.22 |
| Largest loss | 44.1% | 74.6% | 50.7% |

The 1/N book, rebalanced, had a Sharpe ratio of +0.15. The rule held a soft on 38% of the days, against the first unit's 61%, and its beta to the benchmark was 0.29. Its in-market return was +0.054% a day against the benchmark's +0.020%, at the 88th percentile of random exposure (p = 0.12). The Carhart alpha was +4.5% a year ± 3.6%, with a momentum loading of +0.06 ± 0.02.

The checks that passed are the excess after costs and tax and the largest loss (44.1%, under the cap of 50%), which the first unit failed. The checks that failed are the deflated Sharpe ratio (0.894 against the level 0.95, over two trials), StepM on alpha, and the shared pool (p = 0.12 against 0.05, in-market PSR 0.926 against 0.95).

**After the source.** Before the sample end of 2011-07-31, the rule's Sharpe ratio was +0.43 against buy-and-hold's +0.61. After it, +0.41 against +0.17, with a mean excess of +0.011% a day. So the edge shows only after the source's sample end, in the long fall of sugar and coffee after 2011, and not in the boom before it.

**The thesis held in part.** The momentum filter did what the thesis said: it cut the days held from 61% to 38%, raised the Sharpe ratio from +0.22 to +0.30, and brought the largest loss under the cap. But the gain is not large enough to clear the deflated Sharpe ratio, which the thesis named as a refutation, and the source's own span shows no edge. Twenty years of three softs are a short sample for a five-year cycle, so a true edge of this size would be hard to prove here.

## What the unit had to do without

- Yahoo's continuous front months, which carry roll jumps (#464). These enter the five-year value ratio, the 12-1 momentum and the returns.
- Spot prices. The source measures value on spot prices from 1972. Here the front future stands in for spot, and the sample starts in 2000, so the rule sees only about four five-year cycles.
- A cross-section. The source ranks 27 commodities against each other. Three softs on their own past is a much thinner test.

## Datasets that would help

`norgate-futures` (in `wanted`): back-adjusted continuous coffee, sugar and cocoa from the 1970s, with a stated roll. It would remove the roll jumps and add about five supply cycles.

## Literature issues

None opened. The thesis cites only [Value and Momentum Everywhere](../../docs/literature/value-momentum-everywhere.md), which `docs/literature/` covers. The run read no other source, because it was unattended.
