# Fade a jump in a Polymarket Fed market that one wallet made

Draw `draw-1231085405`: an explore draw for an hourly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, has prices with no size or side, so the contract replay can't fill it (`open_familyoffice/data/markets/polymarket_prices.py`). This unit takes the second, `POLYMARKET-FED`, which only one unit has used, and the dataset `polymarket-wallets`, which names the taker's wallet on each trade.

This thesis was committed before any test. Only signals were counted first, on the trades to 30 December 2026: how many hours had a move of 3c, 5c or 10c, and how many of those one wallet made. No payout and no later price was read. The count set `move` at 5c, because 10c left 328 signals in 181 markets, and 5c gives 1,062 signals in 294 markets.

## The claim

When the price of a Polymarket Fed market moves by 5c or more within an hour, and one wallet bought at least 80% of the dollars on the side that rose, the move goes too far. The side that fell then wins more often than its price says, by more than Polymarket's taker fee and the bill rate. So the bankroll's mean excess return over bills is above 0.

## The mechanism

News about the Fed is public. A data release or a speech reaches many traders at once, so many wallets should trade on it in the same hour. A move that one wallet made is more likely to be the price of its own haste: it wanted size now, and it walked up a thin book. The price should then come back as others refill the book. The loser is the wallet that paid for immediacy. The buyer of the other side is paid for supplying it.

Why it may fail:

- The lone wallet may be the first to react to news, or may know more than the market. Mitts and Ofir (2026) use bet size and concentration as signs of informed trading on Polymarket.
- Others may refill the book within minutes. The rule acts at the end of the hour and fills at later trades, so it may buy after the price is back.
- `kalshi-hourly-jump-fade` and `kalshi-jump-fade-maker` faded all jumps of 10c on Kalshi, and both were rejected. Neither could tell news from one trader's order. That is the gap that this unit tests.

## The sources

- Sung, McDonald, Johnson, Tai and Cheah (2019), "Improving prediction market forecasts by detecting and correcting possible over-reaction to price movements", *European Journal of Operational Research* 272(1), 389–405. It is the source of the family's idea, and issue #1743 asks for its review. This thesis read none of its text. It was published in 2019, and its sample end is not known here. All of this test is after 2019.
- Mitts and Ofir (2026), `docs/literature/informed-trading-prediction-markets.md`: evidence against the claim, as above.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers on Kalshi lose far more than makers, so a taker's haste costs money. This rule is also a taker and pays a fee.

## What the dependency graph says

The graph holds price and macro series, not event contracts, so no edge points at this ticker, and it has no research report. The rule uses no edge.

## The exact rule

- Series: `POLYMARKET-FED`, every Polymarket market in an event with the tag `fed-rates`.
- Decision: once an hour, on the hour (UTC), for each open market that closes from `min_days_to_close` = 1 to `days_to_close` = 90 days later. The last day is left out, because the decision itself moves it.
- The move: p is the price of the last trade, which must be in the last `fresh` = 1 hour. q is the price of the last trade strictly before that hour, and in the last `base` = 24 hours. The move p − q, with each price rounded to the cent, is at least `move` = 5c up or down.
- One wallet: add the dollars that each taker wallet spent in that hour on the side that rose. The largest wallet spent at least `share` = 80% of them, and at least `min_dollars` = 100 dollars. A small print by one wallet is not a push.
- Side: the one that fell, if its last price is from `low` = 0.15 to `high` = 0.85.
- Stake: `stake` = 2% of the bankroll for each market, and each market is bought at most once.
- Fill: as a taker, at the prices of later trades on the same side within the hour, up to each trade's size less the replay's haircut. Each fill pays the fee of `polymarket-economics` on its date.
- Exit: none. Each contract is held to its payout, so the rule crosses the spread once.
- Idle cash earns the bill rate, and the benchmark is cash.

## The family

This is the idea of `kalshi-hourly-jump-fade` on a new venue with a new filter. So the spec names that family, and the deflated Sharpe ratio counts its trials.

## The result expected, and what refutes it

Expected: a gain of a few cents a contract after fees, and a small one on the bankroll, because one hour's trades on the unpopular side are few.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects the rule. A loss on each dollar staked would say that a lone wallet's push is information, not haste.
