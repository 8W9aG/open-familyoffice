# Lean hogs when the hog-corn ratio is low

Draw `draw-1212094748`: explore, futures, quarterly. The draw suggested `HE` as a ticker that no strategy holds at this horizon.

## Thesis

**Claim.** When lean hogs are cheap against corn, they tend to gain on the next quarter. So holding lean hog futures (`HE`) for a quarter only when the hog-corn price ratio is below its own mean over the past three years earns more a year than holding them at all times.

**Mechanism.** Corn is most of the feed cost of a hog. The hog-corn ratio is a measure of how much money a hog farmer makes. When the ratio is low, farmers lose money. They keep back fewer gilts and sell sows, so the supply of hogs falls some quarters later and the price of hogs goes up. When the ratio is high, the opposite occurs. This is the hog cycle. The futures price should already contain the expected supply. Liu (2005) found that hog, corn and soybean meal futures share one long-run relation, with coefficients near the ratios that the USDA uses, and that trading on its reversion made money. So the market seems to put too little weight on the reversion. The trader who loses is the one who extrapolates the present margin, such as a hedger who sells deferred hogs when the margin is low.

**Sources.**

- Liu, Q. W. (2005), "Price relations among hog, corn, and soybean meal futures", *Journal of Futures Markets* 25(5), 491-514. Published 2005. The abstract that we could read does not state the sample end, so this write-up gives none. The harness splits the backtest at the end of 2005.

**What the dependency graph says.** No ticker report exists for `HE`. The build as of 2020-01-01 has the edges `yahoo-finance/MGC=F -> yahoo-finance/HE=F` (lag 3, sign -1) and `fred/TRFVOLUSM227NFWA -> yahoo-finance/HE=F` (lag 5, sign -1). This thesis uses neither of them, and the graph has no edge from corn to hogs in the suggestions. So the rule does not rest on an edge.

**Rule.** At the start of each quarter, compute the ratio of the `HE` close to the `ZC` close on each of the last 756 daily bars (about three years, near the length of the hog cycle). Hold `HE` long for the quarter when the newest ratio's z-score against those 756 bars is below 0, so the ratio is below its three-year mean. Hold bills at all other times. `ZC` is read and is never held. The window and the zero threshold are set before the test and are not tuned. The benchmark is `HE` bought and held.

The prices are Yahoo's continuous front months, which have roll jumps (#464). Hog futures have a strong seasonal pattern between contract months, so these jumps are larger for `HE` than for most futures.

**Expected result.** A Sharpe ratio above the benchmark's, with a smaller drawdown, because the rule is out of the market for about half of the quarters.

**What refutes it.** The thesis is refuted if the rule's Sharpe ratio is not above `HE`'s buy-and-hold Sharpe ratio, or if the mean excess over the benchmark after 2005 is not above zero.
