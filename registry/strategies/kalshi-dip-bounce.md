# Bid for a Kalshi Fed, CPI or payrolls side at its five-day low, and sell it five days later

Draw `draw-1204213705`: a revise draw for an hourly strategy in the prediction markets market. It revises `kalshi-hourly-dip-buy` as a new trial in its family, after `kalshi-quiet-dip-buy`. This thesis was written before any test.

Both earlier trials bought a side at its five-day low as a taker and held it to the payout. Both were rejected. Their write-ups found that a side at its low was priced about right against its chance of winning, and that the taker's fee made it a loss. Both said that they couldn't test Dujava's own rule, which sells a few days after the dip, because the replay couldn't sell before settlement. The replay can now sell (`Order.hold`, `open_familyoffice/contract_fills.py`). This trial tests Dujava's rule as the source says it should trade: it rests a bid at the low as a maker, which pays Kalshi's maker fee and not the taker's, and it sells 5 days after the fill. It doesn't use the split by series and side that `kalshi-quiet-dip-buy` found after its test.

## The claim

When a Kalshi Fed, CPI or payrolls side trades at its lowest price of the last five days, the price rises over the next few days. A bid that rests at that low, and fills only when a seller trades through it, buys below the price five days later by more than the maker's fee and the taker's fee on the sale.

## The mechanism

A new low in a thin market often comes from an impatient seller. The seller pays for immediacy, and the price comes back when the book refills. The one who earns that payment is the trader whose bid the seller hits: a maker, not a taker who buys after the dip. The earlier trials bought as takers and held to the payout, so they tested whether the dip was below the chance of winning. This trial tests the bounce: whether the price five days later is above the fill. The losers are the sellers who dump a side into a thin book.

## The sources

- Dujava, C. (2026), "Exploiting mean-reversion in decentralized prediction markets: evidence from Polymarket binary contracts", Quantpedia blog, reviewed in `docs/literature/polymarket-mean-reversion.md`. Its prices run to 1 January 2026, its sample end. It was published on 17 April 2026. Its rule buys when the price is at or below its X-day rolling minimum and sells after exactly Y days, with X of 5, 10 or 20 and Y of 1, 2, 3 or 5. At no cost, which it calls passive limit-order execution, most variants beat buy-and-hold. At 0.1% a trade only the slow variants, with Y of 5, kept a positive return. This trial fixes X at 5, the family's lookback, and Y at 5, the slowest hold.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, and makers lose less.

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS` markets, with their earlier series, as their tickers name them.
- Decision: once an hour, on the hour (UTC), for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- The dip: the same as `kalshi-hourly-dip-buy`. Only a side that traded in the last `fresh` = 1 hour, at a price p at or below its lowest price over the market's trades from `lookback` = 5 days before the decision to `fresh` before it, with p from `low` = 0.15 to `high` = 0.85.
- Entry: a maker's bid for that side at the limit p, with `stake` = 2% of the bankroll, for one hour. It fills only at a later trade in which a taker sold that side below p, at p, up to the trade's size. Kalshi's maker fee is paid on each fill.
- Exit: `hold` = 5 days after the last fill, the position is sold as a taker at the later trades, and Kalshi's taker fee is paid. A position not sold before the close is held to its payout.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day, and the returns are daily.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: a fill at the low is below the price five days later by more than about 2c a contract, the two fees, so the bankroll earns a little above bills.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. A loss on the round trips would say that a seller who trades through the low has news, and that the price goes on falling.
