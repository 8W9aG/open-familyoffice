# Coffee, sugar and cocoa when each is cheap against five years ago

Draw `draw-1217110132`: explore, futures, quarterly. The draw suggested `KC` and `SB` among its tickers.

## In brief

- **Claim:** Coffee, sugar and cocoa futures earn more while each is cheap against its price of five years ago.
- **Rule:** Each quarter, hold each of KC, SB and CC while its mean close 4.5 to 5.5 years ago is above today's close, else bills.
- **Result:** Sharpe +0.22 against buy-and-hold of KC, SB and CC's +0.21 from 2005 to 2026, with a drawdown of 51% against 75%; rejected.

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

## The test

`uv run python scripts/backtest.py perennial-softs-five-year-value`, on Yahoo's continuous front months of `KC`, `SB` and `CC`. The value ratio needs 1,386 bars, so the first trade is on 2005-10-04, and the test runs to 2026-12-16 (5,330 bars). This is the first trial of the unit. No parameter was changed after the test.

## The result

The verdict is **rejected**. Numbers are from `backtests/perennial-softs-five-year-value.json`.

| | Rule, net | Buy-and-hold of the three |
| --- | --- | --- |
| Return a year | +4.4% | +4.2% |
| Volatility | 19.8% | 22.2% |
| Sharpe ratio | +0.22 | +0.21 |
| Largest loss | 50.7% | 74.6% |

The 1/N book, rebalanced, had a Sharpe ratio of +0.14. The rule held a soft on 61% of the days, and its beta to the benchmark was 0.56. The deflated Sharpe ratio was 0.84 against the level 0.95. Its excess over an exposure-matched buy-and-hold was zero, and its in-market return was at the 80th percentile of random exposure (p = 0.20). So staying out of the expensive softs took less risk, but it did not earn more per unit of exposure.

The checks that failed are the deflated Sharpe ratio, StepM on alpha, the excess after costs and tax (a mean excess of −0.002% a day), and the largest loss (50.7%, over the cap of 50%).

**After the source.** Before the sample end of 2011-07-31, the rule's Sharpe ratio was +0.55 against buy-and-hold's +0.61. After it, +0.18 against +0.16, with a mean excess of −0.002% a day. The edge did not show in the source's span or after it.

**The thesis did not hold.** The rule kept the Sharpe ratio of the three softs and cut their largest loss by about a third, as expected from leaving the long falls after a boom. But its Sharpe ratio is not meaningfully above buy-and-hold's, and it fails the deflated Sharpe ratio, which the thesis named as a refutation. The supply cycle may be real, but five years is not its period in these prices, or the curve already prices it.

## What the unit had to do without

- Yahoo's continuous front months, which carry roll jumps (#464). These enter both the five-year value ratio and the returns. The harness flagged many large first-session moves as bad ticks.
- Spot prices. The source measures value on spot prices from 1972. Here the front future stands in for spot, and the sample starts in 2000, so the rule sees only about four five-year cycles.
- A cross-section. The source ranks 27 commodities against each other. Three softs on their own past is a much thinner test.

## Datasets that would help

`norgate-futures` (in `wanted`): back-adjusted continuous coffee, sugar and cocoa from the 1970s, with a stated roll. It would remove the roll jumps and add about five supply cycles.

## Literature issues

None opened. The thesis cites only [Value and Momentum Everywhere](../../docs/literature/value-momentum-everywhere.md), which `docs/literature/` covers. The planting lags of the three crops are general knowledge, and the run read no source for them, because it was unattended.
