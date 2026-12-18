# Coffee, sugar and cocoa when each is cheap against five years ago and its trend has turned up

Draw `draw-1218002339`: revise, futures, quarterly. It revises `perennial-softs-five-year-value`, and is the second trial in that family.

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
