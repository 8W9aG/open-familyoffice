# Fade a week of one-sided taker buying in Kalshi's macro markets only when it leaves the other side the favourite

Draw `draw-1212223311`: a revise draw for a monthly strategy in the prediction markets market, on `kalshi-taker-flow-fade`. This thesis was written before any test. It is a new trial in the family `kalshi-taker-flow-fade`, which also holds `polymarket-btc-monthly-taker-flow-fade` and `kalshi-taker-flow-fade-maker`.

## What failed in the units it revises

`kalshi-taker-flow-fade` bought the side against a week of one-sided taker buying, as a taker, and held it to its payout. `kalshi-taker-flow-fade-maker` bid for that side as a maker. Both were rejected:

- **No edge that the trials can tell from noise.** Sharpe ratios of +0.40 and +0.20, deflated Sharpe ratios far under 0.95, and no StepM rejection. The maker's test showed that the sign of each series-and-side cell flipped between the two fill rules on the same signals. So the split by series is noise, and this revision does not use it.
- **Too little money at work.** The mean gross exposure was 0.93% and 0.85%, under the position check's least of 1%. So most of the return was the bill rate.

Both units faded every one-sided week inside a yes price band of 15c to 85c, whatever side that left them holding. So about half of their positions bought the cheaper side, after takers crowded into the dearer one. The source says that takers' losses are not spread evenly over prices. This revision uses that finding, which the source states, not the earlier units' results.

## The claim

A week of one-sided taker buying in a Kalshi Fed, CPI or payrolls market makes the crowded side too dear only when that side is the longshot. So buy the other side only when it is the favourite, at a price from 50c to 85c, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

Bürgi, Deng and Whelan find a favourite–longshot bias on Kalshi: cheap contracts win too rarely, and dear ones slightly too often. Takers lose much more than makers, and the losses are largest on cheap contracts (over 60% on average at 10c or less). Makers who buy at 50c and over earn +2.6% before fees and +1.9% after. So when takers crowd into the cheap side of a market, two biases add: the takers' demand and the longshot's overpricing. The other side is a favourite that is too cheap. When takers crowd into the dear side, the favourite–longshot bias works against the fade: the fade would buy a longshot, which the paper says wins too rarely. The losers are takers who pay for immediacy on a longshot.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. Its sample is Kalshi's contracts from 2021 to April 2025. It states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, and the write-up reports the span after April 2025 by hand, as the family's other Kalshi units did.

## What the dependency graph says

`registry/graphs/all.json` has none of `KALSHI-FED`, `KALSHI-CPI` or `KALSHI-PAYROLLS` as a member, so no edge goes into or out of them. There is no research report `docs/tickers/KALSHI-*.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

- **Markets, window, flow and signal:** the same as `kalshi-taker-flow-fade`. Each day at 00:00 UTC, for each open Kalshi Fed, CPI and payrolls market that closes within 30 days (`days_to_close: 30`), read the contracts that takers bought on each side over the last 7 days (`lookback: 7`). With at least 500 contracts (`min_volume: 500`), an imbalance of +0.7 or more (`imbalance: 0.7`) chooses no, and one of −0.7 or less chooses yes. The last yes price must be from 15c to 85c (`low: 0.15`, `high: 0.85`).
- **The change:** keep the order only when the chosen side's price at the market's last trade is 50c or more (`favourite: 0.5`). With the band, the side bought costs from 50c to 85c.
- **Size:** each order spends 4% of the bankroll (`stake: 0.04`), not 2%. The filter keeps about half the signals, and the earlier units' exposure was already under the position check's least of 1% at 2%. The stake scales the excess return and its risk alike, so it does not change the Sharpe ratio's sign.
- **Fills:** as a taker, at the prices of later trades in which a taker bought the same side, within a day, with Kalshi's taker fee. It buys a market at most once and holds it to its payout.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: a positive return on each dollar staked after fees, a return a year above bills', and a higher Sharpe ratio than `kalshi-taker-flow-fade`'s +0.40.

Refuted: a return on each dollar staked at or below zero after fees, or a return a year at or below bills'. A Sharpe ratio at or below +0.40 would say that the price filter adds nothing to the fade.
