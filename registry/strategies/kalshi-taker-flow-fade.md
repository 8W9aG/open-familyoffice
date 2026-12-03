# Fade a week of one-sided taker buying in Kalshi's Fed, CPI and payrolls markets

Draw `draw-1203125427`: an explore draw for a monthly strategy in the prediction markets market. This thesis was written before any test. The existing Kalshi units read a price's level (`kalshi-macro-favourites`, `kalshi-fed-far-favourites`) or its change (`kalshi-momentum`). This unit reads who traded: the takers' side of each trade, which Kalshi's API records. Polymarket's daily Bitcoin markets, the other suggestion, are claimed by an open draw (#1665), and the replay reads only Kalshi.

## The claim

When most of a week's taker volume in a Kalshi Fed, CPI or payrolls market bought one side, that side is too dear. So buy the other side, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

On Kalshi, a taker accepts a maker's resting offer. Bürgi, Deng and Whelan find that takers lose much more than makers: an average post-fee return of −31.5% on contracts that takers bought against −12.0% on those makers bought. When takers crowd one side for a week, their demand pushes the price of that side up. The makers who sell to them ask a premium for the risk. So the side that takers crowd into is overpriced, and the other side is cheap. The losers are the takers who pay for immediacy on the crowded side.

This is close to `kalshi-momentum`, which bought the side of a week's large price move and lost, because a one-sided week of taker buying usually moves the price. That result is known before this test, so this unit is not independent of it. It differs in two ways: it reads the volume of each side, not the price, and it trades against the flow, not with it.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. Its sample is Kalshi's contracts from 2021 to April 2025. It states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, and the write-up reports the span after April 2025 by hand.

## The exact rule

- **Markets:** each Kalshi market of the Fed decision (`KALSHI-FED`), CPI (`KALSHI-CPI`) and payrolls (`KALSHI-PAYROLLS`) series.
- **When:** each day at 00:00 UTC, for each open market that closes within 30 days (`days_to_close: 30`).
- **Flow:** over the trades of the last 7 days (`lookback: 7`), the contracts that takers bought on the yes side, Y, and on the no side, N. The imbalance is (Y − N) / (Y + N).
- **Enough flow:** Y + N is at least 500 contracts (`min_volume: 500`).
- **Signal:** an imbalance of +0.7 or more (`imbalance: 0.7`, so at least 85% of the takers' contracts bought yes) buys no. An imbalance of −0.7 or less buys yes.
- **Price band:** only when the last traded yes price is from 15c to 85c (`low: 0.15`, `high: 0.85`), so that the unit doesn't buy long shots or favourites by their price, which the other units test.
- **Size:** each order spends 2% of the bankroll (`stake: 0.02`). The replay fills it as a taker, at the prices of later trades in which a taker bought the same side, within a day, and pays Kalshi's taker fee. It buys a market at most once, and holds it to its payout.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: a positive return a dollar staked after fees, and a return a year above bills', with a Sharpe ratio above zero after the bill rate.

Refuted: a return a dollar staked at or below zero after fees, or a return a year at or below bills'. A rule that loses on the side against the flow would say that the takers' flow carried information, not a premium.
