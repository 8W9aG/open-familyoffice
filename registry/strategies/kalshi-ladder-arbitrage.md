## The claim

Each Kalshi Fed, CPI and payrolls event is a ladder of markets: "above 4.25%", "above 4.50%", and so on, all settled by one number. The yes price must fall as the threshold rises, because "above the higher threshold" implies "above the lower one". When the last traded prices break that order by 5c or more, buy yes on the lower threshold and no on the higher one, as a taker who pays the fee, and hold both to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

A pair that breaks the order is a combinatorial arbitrage in the sense of Saguillo et al. (2025). Yes on the lower threshold at price a, and no on the higher threshold at 1 − b, cost 1 − (b − a). At least one of the two pays $1 whatever the number is, and both pay when the number falls between the thresholds. So a gap b − a larger than the two fees is a profit at settlement, with no view on the number.

Such gaps can open because each threshold is its own order book. A trader who has a view on one threshold trades only that book, and nobody is paid to keep the books in line except an arbitrageur. Kalshi's ladders are thin far from the threshold near the forecast, so one book can lag another for hours or days. The losers are the traders who pay a price in one book that the next book already contradicts.

The unit trades only markets that close within a quarter (92 days). Far from the decision, the replay's earlier units found few fills, and a gap there is more likely to be a stale last trade than a price that a taker can still take.

## The sources

- Saguillo, Ghafouri, Kiffer and Suarez-Tangil (2025), "Unravelling the probabilistic forest: arbitrage in prediction markets", arXiv:2508.03474, reviewed in `docs/literature/prediction-market-arbitrage.md`. Its data are Polymarket's markets resolved from 1 April 2024 to 1 April 2025, so its sample end is 2025-04-01. Version 1 was published on 5 August 2025. It measures about $40 million of arbitrage taken on Polymarket in that year, almost all within single markets, and very little across linked markets. It keeps only opportunities worth at least $0.05 on the dollar, because the legs are not atomic. This unit takes that $0.05 as its gap.
- The paper studies Polymarket, and this unit trades Kalshi, whose ladders are linked by their rules, so no LLM or manual check of the link is needed. The settled payouts confirm the order: in all 1,176 adjacent pairs of settled thresholds in the three series, the higher threshold paid no more than the lower one.

## The exact rule

- **Markets:** each Kalshi market of the Fed decision (`KALSHI-FED`), CPI (`KALSHI-CPI`) and payrolls (`KALSHI-PAYROLLS`) series whose id ends in a threshold (`-T4.25`, or `-TN0.1` for −0.1). The markets of one series that close at the same time form one ladder.
- **When:** each day at 00:00 UTC, for each ladder whose markets close within 92 days (`days_to_close: 92`).
- **Prices:** each market's last traded yes price, only when that trade is at most 3 days old (`fresh: 3`).
- **Signal:** a pair of thresholds, lower L and higher H, in which H's price is above L's by 5c or more (`gap: 0.05`).
- **Orders:** buy yes on L and no on H. Within a ladder, the pairs are taken from the largest gap down, and each market is in at most one pair a day.
- **Size:** each leg spends 2% of the bankroll (`stake: 0.02`). The replay fills it as a taker, at the prices of later trades in which a taker bought the same side, within a day, and pays Kalshi's taker fee. The two legs fill apart, so one can fill without the other. The replay buys a market at most once, and holds it to its payout.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: a positive return a dollar staked after fees, and a return a year above bills', with a Sharpe ratio above zero after the bill rate. Pairs in which both legs filled should earn on almost every pair.

Refuted: a return a dollar staked at or below zero after fees, or a return a year at or below bills'. That would say the gaps were stale last trades that no taker could take, or that the legs filled apart too often to lock in the gap.
