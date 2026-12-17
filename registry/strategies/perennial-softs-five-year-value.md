# Coffee, sugar and cocoa when each is cheap against five years ago

Draw `draw-1217110132`: explore, futures, quarterly. The draw suggested `KC` and `SB` among its tickers.

## Thesis

**Claim.** A soft commodity future whose price is below its average price of five years ago earns more over the next quarter than one whose price is above it. So a long-only rule that holds coffee (`KC`), sugar (`SB`) and cocoa (`CC`) only while each is cheap on this measure beats holding all three all the time.

**Mechanism.** These three crops come from plants that take years to answer a price. A new coffee tree bears its first full crop after three to four years. A cocoa tree takes three to five years. Sugar cane is cut for five or six years from one planting. So a high price brings planting that adds supply years later, after the price that caused it. A low price brings less planting and less care of old trees, and supply falls years later. This is the cobweb of the hog cycle (`hog-corn-ratio-low`), with a longer lag. A rule that buys after a long fall buys before the supply falls. It loses to the growers and buyers who hedge at the low price, and to speculators who extrapolate the long trend. Cotton is left out, because it is an annual crop and the mechanism does not hold for it. This choice was made on the mechanism, before any test.

**Sources.**

- Main source: [Value and Momentum Everywhere](../../docs/literature/value-momentum-everywhere.md) (Asness, Moskowitz and Pedersen, *Journal of Finance*, 2013). Its commodity value measure is the log of the average spot price 4.5 to 5.5 years ago over today's price. Its commodity value factor has a Sharpe ratio of 0.31 (Table I). The sample ends on 2011-07-31, and the paper was published in 2013. These are the dates that `commodity-futures-value-momentum` gives for the same paper. The harness splits the backtest at the sample end.
- The paper uses the measure across 27 commodities and ranks them against each other. This rule uses it on each soft against its own past, as a time-series rule. That is a change from the source, and the source's result does not cover it.

**The dependency graph.** The latest build has no usable edge for `SB` (`docs/tickers/SB.md`, section 4). No report exists for `KC` or `CC`. The build as of 2020-01-01 suggests daily edges into them at a lag of one to four days: `EZA`, `EEM` and `EWZ` to `KC`, and `MGC` and `DBA` to `CC`. A quarterly rule on five-year prices uses none of them, so the thesis neither agrees nor disagrees with them.

**Rule.** At the start of each quarter, for each of `KC`, `SB` and `CC`, find the mean of its closes over 252 bars that end 1,134 bars ago (about 4.5 to 5.5 years ago). Hold the ticker long when that mean is above today's close (its value ratio is above 1). Split the book equally between the tickers held. Hold bills when none is held. Parameters: `value_near: 1134`, `value_window: 252` and `one: 1`, all set before the test from the source. The benchmark is buy-and-hold of the three, equally weighted.

**Expected.** A Sharpe ratio above the benchmark's over the full sample, with a smaller drawdown, because the rule stays out of the long falls after a boom (sugar from 2011 to 2020, `SB` section 4). The span after 2011-07-31 should keep the edge.

**Refuted** if the Sharpe ratio over the full sample is not above buy-and-hold's, or if the span after the source's sample end shows no edge over buy-and-hold, or if the rule fails the deflated Sharpe ratio.
