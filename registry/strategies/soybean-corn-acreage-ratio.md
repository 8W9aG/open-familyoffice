# Soybeans against corn: sell the crop that the price ratio tells farmers to plant

Draw `draw-1224190205`: explore, futures, monthly. This thesis was written before any test. The draw suggested `6E`, `MGC`, `HE`, `CT` and `NQ`, and ideas for `CC` and `CL`. This unit uses none of them. It takes a pair of registered futures, soybeans (`ZS`) and corn (`ZC`), whose price ratio no strategy here trades.

## In brief

- **Claim:** Farmers plant more of the dearer crop, so the price ratio of soybeans to corn should revert.
- **Rule:** Each month, hold the crop that is cheap against its three-year ratio long and the other short, in equal halves.
- **Result:** The pair lost 4.0% a year against bills' +1.8% from 2003 to 2026, with a Sharpe ratio of -0.44 and a drawdown of 69%; rejected.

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

## The test

`uv run python scripts/backtest.py soybean-corn-acreage-ratio` ran the spec once, from 2003-12-02 to 2026-12-22 (5,803 daily periods). It was the first trial of its family. The first 756 bars only warm up the z-score. The record's returns, Sharpe ratio and drawdown are net of costs and before UK tax. The tax rules here don't cover short positions, so the verdict's excess is before tax too.

## The result

The verdict is **rejected**, with a deflated Sharpe ratio of 0.017 over 1 trial. The pair lost 4.0% a year, and 61% in total, while bills made 1.8% a year. Its Sharpe ratio was -0.44, its volatility 11.7% and its largest drawdown 68.8%, over the cap of 50%. StepM does not reject a zero alpha.

**The thesis is refuted** by both of its tests: the return is below that of bills, and the Sharpe ratio is below zero.

**Costs are most of the loss, but not all of it.** The harness puts the costs at 523% of the summed return before costs. So the costs were about 4.3 points a year, and the pair made about 0.8% a year before them, as a simple sum. That sum includes the interest on the cash. It is still less than the bills paid, so the ratio did not revert enough to earn anything even with no costs. The costs include the rolls of two futures with seven and five contract months a year.

**The loss is in the first two thirds of the sample.** The pair lost 39.5% to the end of 2011 and 41.7% from 2012 to 2019. It gained 9.8% from 2020 to 2026, which is still less than bills. The worst year was 2013 (-22.0%) and the best 2023 (+16.3%). These spans were chosen after the test, so they describe the result and are not evidence of a better late period.

**The one thing that held** is the low link to the market: the beta to stocks is -0.003.

The result agrees with `wheat-corn-reversion` and `commodity-value`. All three buy a cheap crop against a dear one, and all three were rejected. This test does not show whether farmers move their acres. It shows only that a trader could not earn money from this ratio with this rule.

## What the unit had to do without

- **The new-crop contracts.** A farmer compares the November soybean and December corn contracts before planting. Yahoo gives only the front month, which prices the old crop for much of the year.
- **The spot ratio.** The back-adjusted series remove the roll jumps, so the rule reads a ratio of holders' returns and not the ratio that a farmer sees.
- **Acres.** No registered dataset has the USDA's planting reports (#1402), so the mechanism is not tested directly.

## Datasets that would help

Both are under `wanted`: `norgate-futures` (paid) for the new-crop contracts, and the USDA's crop reports (free, #1402) for the acres and their release dates.

## Literature issues

None opened. Both works that the thesis cites are reviewed in `docs/literature/`. This run read no web page, so it names no work on the acreage response.
