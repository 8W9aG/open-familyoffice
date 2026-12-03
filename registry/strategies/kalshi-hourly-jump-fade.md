## The claim

When a Kalshi Fed, CPI or payrolls market's price moves by 10c or more within one hour, the move goes too far. Buy the side that fell within the hour, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

A thin book moves far on one hour's order flow. Traders who react to a headline, or to the move itself, take what liquidity there is and push the price past the probability that the news supports. The losers are those who chase the jump and pay for immediacy. The winners are those who supply the other side after it. This is an overreaction in one hour, not a slow drift. So it differs from `kalshi-hourly-dip-buy`, which buys a five-day low whatever the size or speed of the fall, and from `kalshi-momentum`, which follows a week's move of 15c.

Two earlier results point both ways. `kalshi-momentum` found that a week's large move in payrolls and Fed markets mostly reversed, and that one in CPI markets continued. `kalshi-large-taker-follow` lost 3.0% a year when it followed a day's large taker trades. That supports a fade of flow. But `kalshi-hourly-dip-buy` lost when it bought a side at its low, which goes against a fade. The rule is fixed before the test, over all three series, so the test can't choose between them.

## The sources

- Restocchi, McGroarty and Gerding (2019), "Improving prediction market forecasts by detecting and correcting possible over-reaction to price movements", European Journal of Operational Research (doi 10.1016/j.ejor.2018.08.029). This is the idea's source, as recalled. The publisher's page and the repository refused the fetch, so nothing here rests on its text. Its sample end and its publication day are not given, because no page that states them was read. A literature issue asks for it to be read.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, so any edge here must pay a taker's fee.

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS` markets, with their earlier series, as their tickers name them.
- Decision: once an hour, on the hour (UTC), for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Now: the market's last trade must be in the last `fresh` = 1 hour. Its yes price is p.
- Before: q is the yes price of the market's last trade at or before `fresh` before the decision. That trade must be in the `base` = 24 hours before the decision, so that the move is a fast one. A market with no such trade is skipped.
- Jump: when p − q ≥ `move` = 0.10, yes rose, and the rule buys no. When q − p ≥ 0.10, yes fell, and the rule buys yes. Prices are rounded to the cent first.
- Price band: only a side priced from `low` = 0.15 to `high` = 0.85 at p. This keeps the rule off the favourites and longshots, which the favourites units test.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one hour. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day, and the returns are daily.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: the side that fell 10c or more in an hour wins more often than its price says, by a few cents a contract, enough to pay the taker's fee: a return on the bankroll a little above bills.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. A loss on each dollar staked would say that the jump was news that the price hadn't yet fully taken in, not an overreaction.
