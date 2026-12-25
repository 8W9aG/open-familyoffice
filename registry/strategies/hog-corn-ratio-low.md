# Lean hogs when the hog-corn ratio is low

Draw `draw-1212094748`: explore, futures, quarterly. The draw suggested `HE` as a ticker that no strategy holds at this horizon.

## In brief

- **Claim:** Lean hog futures gain more in quarters that start with hogs cheap against corn.
- **Rule:** Each quarter, hold HE while the hog-corn price ratio is below its three-year mean, else bills.
- **Result:** Sharpe +0.11 against HE's -0.04 from 2004 to 2026, with a drawdown of 70% against 87%; rejected.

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

## The test

`uv run python scripts/backtest.py hog-corn-ratio-low` ran the spec once, from 2004-01-05 to 2026-12-11 (5,768 daily periods), with costs, before UK tax. It was the first trial of its family. The first 756 bars only warm up the z-score, so the rule first holds `HE` in 2006.

## The result

The verdict is **paper trade**. Net of costs and before UK tax, the rule made 12.1% a year with a Sharpe ratio of +0.47, a volatility of 29% and a largest drawdown of 58%. `HE` bought and held lost 3.0% a year, with a Sharpe ratio of +0.05 and a drawdown of 78%. The rule held `HE` 55% of the time, in 15 runs of one to eleven quarters. The deflated Sharpe ratio is 0.989 over 1 trial, and StepM rejects a zero alpha. The exposure null puts the rule at its 100th percentile (p = 0.001). In the quarters it held `HE`, its return equals the benchmark's, as it must, because it holds the benchmark then. So the whole edge is in when it holds.

**After the source.** In the 5,268 periods after the publication of Liu (2005), the Sharpe ratio was +0.55 against the benchmark's +0.11, and the mean excess was +0.051% a period. So the edge held after the source's date. Almost all of the sample is after it, because the data starts in 2004.

**The thesis held** by its own test: the Sharpe ratio is above buy and hold's, and the excess after 2005 is above zero.

**But the roll jumps carry much of it.** Yahoo's hog front month is not back-adjusted. The harness flags about 100 daily moves over 4σ as bad ticks. Most of them are rolls on the 15th of a contract month: up in February and April, down in August and October, from the seasonal gap between contract months. On the 53 of those days on which the rule held `HE`, it earned 1.49 of its total log return of 2.63. Without those days, it made about 5.1% a year, not 12.1%. That is a check after the test, not a new trial. No trader earns a roll jump, so the real edge may be much smaller than the record shows. The paper (#2820) must test the rule on a back-adjusted series before the unit is promoted.

## What the unit had to do without

- Back-adjusted futures. The rule and its returns read Yahoo's continuous front month, whose rolls are price jumps (#464).
- Soybean meal. Liu (2005) uses hogs, corn and soybean meal together. `ZM` is not registered, so the rule uses the hog-corn ratio alone.
- History before 2001. Yahoo's `HE` starts in 2001, so the test covers about five hog cycles.
- The paper's own rule and dates. Only its abstract could be read.

## Datasets that would help

`norgate-futures` (Norgate Data, paid) is under `wanted`: back-adjusted hog, corn and soybean meal futures with a stated roll, from the 1980s. It would remove the roll jumps and test the rule over more hog cycles.

## Literature issues

- Issue #2821: review Liu (2005).
- Issue #2820: the unit's paper, by the rule of #1846.

## Note, 2026-12-13: protocol version 10

From 2026-12-13 (#2836), the harness back-adjusts Yahoo's continuous futures by ratio at each roll of a stated rule. The gap between two contract months is then no longer a return, and each roll pays two fills on its own bar. On the rerun, the Sharpe ratio is +0.11, against +0.45 before, and the DSR is 0.705, against 0.984. The verdict moves from "paper trade" to "rejected".
