# Rest maker bids at the gaps between thresholds of Kalshi's Fed, CPI and payrolls ladders

Draw `draw-1210171933`: a revise draw for a quarterly strategy in the prediction markets market. It revises `kalshi-ladder-arbitrage`, and is a new trial in that family. This thesis was written before any test.

## What failed in the unit it revises

`kalshi-ladder-arbitrage` bought each leg of a crossed pair as a taker, at the prices of the next day's taker trades. It was rejected: +3.3% a year against bills' +3.7%. Its write-up found two faults:

1. **The gaps were not there to take.** In 35 of the 36 pairs whose two legs filled, the two taker prices with the fees added to more than $1 (median 17.4c more). The last trades showed a gap, and the next takers paid a price that had closed it.
2. **The legs filled apart.** In 94 of 130 pairs only one leg filled, and those lone legs lost 41.9% on each dollar.

This revision addresses the first fault. It does not take the gap. It offers to buy each leg at the price that keeps the gap. The second fault stays, and this test measures how much of it the maker legs carry.

## The claim

When a higher threshold's last trade is 5c or more above a lower threshold's in a Kalshi ladder, rest a maker bid for yes on the lower threshold at its last traded yes price, and a maker bid for no on the higher threshold at its last traded no price. A pair whose two bids fill costs at most $1 less the gap, with Kalshi's maker fee, which is a quarter of the taker fee. The return on the money staked, after fees, is above the bill rate.

## The mechanism

Yes on the lower threshold L and no on the higher threshold H pay at least $1 together whatever the number is, and $2 when the number falls between them. When the two legs cost a + (1 − b) with b − a ≥ 0.05, the pair earns the gap at least.

Each threshold is its own order book. A trader who sells yes on L, or buys yes on H, trades only that book. A maker bid at the price of the last trade is filled when such a trader comes to the book again. The parent unit showed that the next takers' prices did not keep the gap. A maker does not pay those prices: the replay fills a bid only when a taker sells through it, at the bid's own price. So the pairs that fill keep the gap by construction. The losers are the traders who sell yes on L, or buy yes on H, at a price that the other book already contradicts.

The risk is adverse selection. A bid on yes-L fills when a taker sells yes-L, which is more likely when news lowers the number. A bid on no-H fills when a taker buys yes-H, which is more likely when news raises it. News moves the whole ladder one way, so the two bids tend to fill on different news, and a lone leg fills on news against it.

## The sources

- Saguillo, Ghafouri, Kiffer and Suarez-Tangil (2025), "Unravelling the probabilistic forest: arbitrage in prediction markets", arXiv:2508.03474, reviewed in `docs/literature/prediction-market-arbitrage.md`. Its sample end is 2025-04-01, and version 1 was published on 2025-08-05. It keeps opportunities worth $0.05 or more on the dollar. This unit keeps that gap.
- `docs/literature/kalshi-makers-takers.md` reviews the evidence that Kalshi's makers earn what its takers lose. That is why the legs here rest on the book.
- `kalshi-ladder-arbitrage`'s write-up, for the two faults above.

## What the dependency graph says

`registry/graphs/all.json` (built 2026-12-08) has none of `KALSHI-FED`, `KALSHI-CPI` or `KALSHI-PAYROLLS` as a member, so no edge goes into or out of them. There is no research report `docs/tickers/KALSHI-*.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

The parent's rule and parameters are kept, so that the only change is how each leg is bought.

- **Markets:** each Kalshi market of `KALSHI-FED`, `KALSHI-CPI` and `KALSHI-PAYROLLS` whose id ends in a threshold. The markets of one series that close at the same time form one ladder.
- **When:** each day at 00:00 UTC, for each ladder whose markets close within 92 days (`days_to_close: 92`).
- **Prices:** each market's last traded yes price, only when that trade is at most 3 days old (`fresh: 3`).
- **Signal:** a pair of thresholds L < H in which H's price is above L's by 5c or more (`gap: 0.05`). Within a ladder, the pairs are taken from the largest gap down, and each market is in at most one pair a day.
- **Orders:** a bid for yes on L with its limit at L's last yes price, and a bid for no on H with its limit at 1 less H's last yes price. Each leg spends 2% of the bankroll (`stake: 0.02`). The replay fills each as a maker for one day, only at later trades in which a taker sold through the limit, and charges Kalshi's maker fee. The rule posts the bids again each day while the gap stands. The replay buys a market at most once, and holds it to its payout.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: the pairs whose two legs fill earn on every pair. The return on each dollar staked after fees is positive, and the return a year is above bills', with a Sharpe ratio above zero after the bill rate.

Refuted: a return a year at or below bills', or a return on each dollar staked at or below zero. That would say the lone maker legs, filled on news against them, lose more than the filled pairs earn.
