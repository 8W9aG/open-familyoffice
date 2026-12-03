# Buy the side of a Kalshi Fed, CPI or payrolls market that has just fallen to its five-day low

Draw `draw-1203144410`: an explore draw for an hourly strategy in the prediction markets market. This thesis was written before any test. The draw suggested Polymarket's daily Bitcoin markets first, but the contract replay can't replay Polymarket yet: its fills can revert on-chain (#1490), and its trades record a side differently (`open_familyoffice/event_replay.py`). So this unit uses Kalshi's macro markets, which the replay reads. It is the first hourly unit on prediction markets. The replay decided once a day, so it first had to decide once each period of the strategy's horizon (a harness change in its own PR).

The existing Kalshi units buy by a price level (the favourites units), by a week's move (`kalshi-momentum`), by taker flow (`kalshi-taker-flow-fade`) and by gaps in a ladder (the arbitrage units). This unit buys a short-run low, the dip that Dujava (2026) buys on Polymarket.

## The claim

When a Kalshi Fed, CPI or payrolls market trades one side at its lowest price of the last five days, that price is too low. Buy that side within the hour, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

A new low in a thin market often comes from one impatient seller, not from news. The seller pays for immediacy, and the price returns when the book refills. Dujava (2026) finds this mean reversion in Polymarket binary contracts sampled every 10 minutes: buying at the X-day rolling minimum beat buy-and-hold before costs. The losers are the impatient sellers who dump a side into a thin book. Here the rule doesn't sell after a few days, as Dujava's does, because the replay can't sell before settlement. So the claim is stronger: the dip's price is below the side's chance of winning, not only below the price a few days later.

`kalshi-momentum` found that a week's large move in payrolls and Fed markets mostly reversed, and that one in CPI markets continued. That points both ways for this rule, which is why the rule was fixed before the test, over all three series.

## The sources

- Dujava, C. (2026), "Exploiting mean-reversion in decentralized prediction markets: evidence from Polymarket binary contracts", Quantpedia blog, reviewed in `docs/literature/polymarket-mean-reversion.md`. Its prices run to 1 January 2026, its sample end. It was published on 17 April 2026. Its rule buys when the price is at or below its X-day rolling minimum, with X of 5, 10 or 20 days, and sells Y days later. At 0.1% a trade, most variants lost. It tested three contracts, and none of their events happened.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, so any edge here must pay a taker's fee.

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS` markets, with their earlier series, as their tickers name them.
- Decision: once an hour, on the hour (UTC), for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Fresh: only a side that traded in the last `fresh` = 1 hour. That trade's price, for that side, is p.
- Low: m is the lowest price of that side in the market's trades from `lookback` = 5 days before the decision to `fresh` before it. A market with no trade before that hour in the window is skipped. If p ≤ m, the side is at its five-day low.
- Price band: only p from `low` = 0.15 to `high` = 0.85. This keeps the rule off the favourites and longshots, which the favourites units test. When both sides qualify, which can't happen in a binary market with one price, the yes side is taken.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one hour. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day, and the returns are daily.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: a side bought at its five-day low wins more often than its price says, by a few cents a contract, enough to pay the taker's fee: a return on the bankroll a little above bills.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. A loss on each dollar staked would say that the low was news, not a seller's impatience.
