# Buy a Kalshi Fed, CPI or payrolls side at its five-day low, only between releases

Draw `draw-1203192611`: a revise draw for an hourly strategy in the prediction markets market. It revises `kalshi-hourly-dip-buy` as a new trial in its family. This thesis was written before any test.

`kalshi-hourly-dip-buy` bought a side at its five-day low in each market's last 30 days and held it to the payout. It was rejected: the sides it bought lost 9.9% of each dollar staked, and its write-up concluded that the new low was often news, not a seller's impatience. This revision keeps that rule and changes one thing: it doesn't buy in a market's last 7 days, when the news about the release arrives. The breakdown of the earlier trial by days to close was not read before this thesis was written.

## The claim

A side of a Kalshi Fed, CPI or payrolls market that trades at its lowest price of the last five days, from 30 to 7 days before the market closes, is priced below its chance of winning. Bought within the hour as a taker who pays the fee and held to settlement, it earns more than the bill rate on the bankroll.

## The mechanism

The mechanism of `kalshi-hourly-dip-buy` is that one impatient seller pushes a thin market to a new low, and the price is then too low. Its result says that a new low was often news instead. The news on a CPI print, a payrolls report or an FOMC decision comes mostly in the week before it: the other indicators of the month (ADP's payrolls, jobless claims, the Cleveland Fed's inflation nowcast) and, for the Fed, the last speeches before the blackout and the press's reports on the decision. Between releases, little of this arrives, so a fall to a new low is more often order pressure than news. The losers are the sellers who dump a side into a thin book between releases, when there is no new reason to.

## The sources

- Dujava, C. (2026), "Exploiting mean-reversion in decentralized prediction markets: evidence from Polymarket binary contracts", Quantpedia blog, reviewed in `docs/literature/polymarket-mean-reversion.md`. Its prices run to 1 January 2026, its sample end. It was published on 17 April 2026. It buys a binary contract at its X-day rolling minimum.
- `kalshi-hourly-dip-buy`, the unit that this revises, and its write-up's conclusion that the low was often news.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, so the edge must pay a taker's fee.

## The exact rule

The rule of `kalshi-hourly-dip-buy`, with one more condition:

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS` markets, with their earlier series.
- Decision: once an hour, on the hour (UTC), for each open market that closes from `min_days` = 7 to `days_to_close` = 30 days after the decision. Each market is bought at most once.
- Fresh: only a side that traded in the last `fresh` = 1 hour, at price p.
- Low: m is the lowest price of that side in the market's trades from `lookback` = 5 days before the decision to strictly before `fresh` before it. With no such trade, the market is skipped. If p ≤ m, the side is at its five-day low.
- Price band: p from `low` = 0.15 to `high` = 0.85.
- Stake: `stake` = 2% of the bankroll per market.
- Fill: as a taker, at later trades in which a taker bought the same side, within one hour, with Kalshi's taker fee.
- Exit: none. Each contract is held to its settlement. Idle cash earns the bill rate.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: the sides bought between releases win more often than their price says, enough to pay the fee, so the return on each dollar staked is above 0 and the bankroll earns a little more than bills.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. A loss on each dollar staked like the earlier trial's would say that the low between releases is news too, or that the dip is priced right.
