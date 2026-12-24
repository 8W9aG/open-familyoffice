# Soybeans against corn: sell the crop that the price ratio tells farmers to plant

Draw `draw-1224190205`: explore, futures, monthly. This thesis was written before any test. The draw suggested `6E`, `MGC`, `HE`, `CT` and `NQ`, and ideas for `CC` and `CL`. This unit uses none of them. It takes a pair of registered futures, soybeans (`ZS`) and corn (`ZC`), whose price ratio no strategy here trades.

## Thesis

**Claim.** When soybeans are dear against corn, they lose to corn over the next months, and the reverse. So a pair that holds the cheaper crop long and the dearer one short earns more than bills after costs.

**Mechanism.** Soybeans and corn grow on the same land in the US Midwest, and a farmer can choose between them each spring. A high soybean price against corn makes the farmer plant more soybeans and less corn. The next harvest then has more soybeans and less corn, and the ratio falls. A low ratio does the opposite. So the supply side pulls the ratio back within one or two crop years. This link is different from the feed substitution in `wheat-corn-reversion`, which acts through demand.

The futures price should already contain the acres that traders expect. The rule earns money only if traders put too little weight on the farmers' response, and treat this year's shortage as if it will last. The trader who loses is the one who buys the scarce crop after its price has gone up.

**Sources.** The rule is our own, so its spec names no `source`, and the backtest has no split at a source's date. This run read no web page, and `docs/literature/` has no work on the acreage response. The mechanism above is therefore an argument, not a cited result. These reviewed works are background:

- `docs/literature/pairs-trading.md`: Gatev, Goetzmann and Rouwenhorst (2006), on pairs of stocks that revert after they diverge.
- `docs/literature/value-momentum-everywhere.md`: Asness, Moskowitz and Pedersen (2013), who find a weaker value premium in commodities than momentum in most of their tests.

**What this project already found.** Two near units lost. `wheat-corn-reversion` buys the grain that lagged over 12 months, each week, and was rejected. `commodity-value` buys the cheapest of eight futures against five years ago, and was rejected. `ZS` and `ZC` are both in its universe. These results lower the chance that this rule works. The rule was not changed because of them.

**What the dependency graph says.** The latest build has no usable edge for `ZC` (`docs/tickers/ZC.md`, section 4). `ZS` has no report. The build as of 2020-01-01 suggests no edge at all. So the thesis uses no edge.

**Rule.**

- Tickers: `ZS` and `ZC`, Yahoo's continuous front months. The harness back-adjusts them by ratio at each roll (#2836).
- For each crop, compute its price divided by the other crop's price, on each of the last 756 daily bars (about three years, so three harvests). The spec writes this as (own price / `ZC`) / (`ZS` / own price), because one expression must serve both tickers. For `ZS` it is `ZS`/`ZC`, and for `ZC` it is `ZC`/`ZS`.
- Each month, take the z-score of the newest value against those 756 bars. Hold the crop with the lower z-score long and the other short, in equal halves, at a gross exposure of 1.
- Benchmark: `cash`, because the pair has equal long and short sides.
- The window is the one that `hog-corn-ratio-low` uses. It was fixed before the test, and no other value was tried.

**A limit of the prices.** Back-adjustment removes the jump at each roll, so the ratio of the two series is a ratio of what holders earned, not of the two spot prices that a farmer sees. The two differ by the difference in the crops' roll yields over the window.

**Expected result.** A Sharpe ratio after costs between 0.1 and 0.4, with little correlation to grain prices as a whole.

**What refutes it.** The thesis is refuted if the pair's return after costs is not above that of bills, or if its Sharpe ratio is not above zero.
