# Bid at the last price after a week's large move in Kalshi's CPI markets when the month's adjusted gasoline price agreed

Draw `draw-1216014128`: a revise draw for a monthly strategy in the prediction markets market, on `kalshi-cpi-gasoline-month-momentum`. This thesis was written before any test. It is a new trial in the `kalshi-momentum` family.

`kalshi-cpi-gasoline-month-momentum` followed a week's 15c move in a Kalshi CPI market when the reference month's seasonally adjusted change in the mean retail gasoline price had the move's sign. It bought as a taker. It was rejected: at protocol 12 its record gives Sharpe +1.15 and +8.5% a year against bills' +3.7%, but a deflated Sharpe ratio of 0.858 against the level of 0.95. Its write-up names two weaknesses, and both are about the fill:

- One position made almost half of the profit. Yes on `KXCPI-26OCT-T0.3` filled at 5c on a day when taker trades bought yes at prices down to 5c, after a last price of 37c. The taker fill rule fills at the prices of later trades, so a short run of very low trades gave a fill that a real taker could not count on.
- 432 of 558 orders found no later taker trade on their side within a day, so most signals were never traded.

This trial keeps the signal, and changes only how it buys. Each order rests on the book as a maker, at its side's last traded price. It fills only when a later taker of the other side trades through that price. So a fill is never at a price better than the last price, and the maker pays Kalshi's maker fee in place of the taker fee.

## The claim

In Kalshi's CPI markets, after a week's large move in the yes price that agrees with the sign of the reference month's seasonally adjusted gasoline change, a maker bid at the side's last traded price earns more than the bill rate on the money staked, after Kalshi's maker fee, when held to settlement.

## The mechanism

Ottaviani and Sørensen (2015) show that in a binary market with heterogeneous beliefs, the price underreacts to news when each trader can invest only a bounded amount. So after a move on news, the last price is still below the probability that the news implies. A bid at that price buys at the underreacted price, not at the higher prices that later takers pay as the move continues. The gasoline filter, as in `kalshi-cpi-gasoline-month-momentum`, keeps the moves that more probably carry news about the CPI. The losers are the takers who sell into the bid because they read no gasoline price, or last week's.

The risk is adverse selection. A maker's bid fills only when the price goes back through it, that is, when a taker sells the side. When that taker knows more, the filled bids are the ones where the move was wrong. `kalshi-ladder-maker-arbitrage` found this: its lone maker legs lost 70.6% on each dollar. This trial tests whether the news filter leaves enough of the move to pay for it.

## The sources

- Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. This is the main source. It is a theoretical model with no data sample, so it states no sample end. It was published in 2015.
- `kalshi-cpi-gasoline-month-momentum`'s write-up: the signal, its parameters and its result, with the fill weaknesses above.
- `kalshi-ladder-maker-arbitrage`'s write-up: the maker fill rule of the replay, and the adverse selection of lone maker legs in Kalshi's ladders.

## What the dependency graph says

The dependency graph (`registry/graphs/all.json`) has `fred/GASREGW` as a member but has no Kalshi series, so no edge reaches the unit's markets. There is no `docs/tickers/` report for `KALSHI-CPI` or `GASREGW`. The thesis uses no edge from the graph.

## The exact rule

- Series: Kalshi's `KXCPI` (US CPI, month on month), with its earlier series `CPI`.
- Signal: FRED's `GASREGW`, the weekly US regular retail gasoline price, as each value was known at each decision.
- Decision and side: as in `kalshi-cpi-gasoline-month-momentum`, with the same parameters. Once a day at 00:00 UTC, for each open market that closes within `days_to_close` = 30 days and whose last trade is at most `fresh` = 1 day old: p is the last traded yes price, and p0 the last at or before `lookback` = 7 days earlier. The gasoline change is the reference month's mean `GASREGW` over the month before's, less 1, less the mean of that change for the same calendar month in the `years` = 10 years before. Buy yes if p − p0 ≥ `move` = 0.15, p ≤ `cap` = 0.85 and the gasoline change > 0. Buy no if p0 − p ≥ `move`, p ≥ 0.15 and the gasoline change < 0.
- Order: a maker's bid with a limit at the side's price at the market's last trade: p for yes, 1 − p for no. It fills at the limit, only at later trades in which a taker bought the other side at a price for this side strictly below the limit, up to each trade's size, for one day after the decision. Kalshi's maker fee is paid on each fill.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: no fill below the last price, so no single position makes a large share of the profit. A fill rate at least as high as the taker's 126 of 558 orders, because a taker of either side can move the price through a bid. A return on each dollar staked above zero after the maker fee, but below the taker rule's +33.4% without its largest position, because of adverse selection. The bankroll's return is above bills.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. The maker fill is refuted, against the taker fill, if the filled positions earn less on each dollar than the taker rule's positions without its largest one (+33.4%).
