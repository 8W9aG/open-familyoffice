# Buy equal contracts on both sides of a crossed Kalshi strike pair

Draw `draw-1228113334`: a revise draw for a monthly strategy in the prediction markets market. It revises `kalshi-strike-ladder-arbitrage`, and is a new trial in that family. This thesis was written before any test.

## What failed in the unit it revises

`kalshi-strike-ladder-arbitrage` was rejected: +3.7% a year against bills' +3.7%, with a Sharpe ratio of -0.01 (`backtests/kalshi-strike-ladder-arbitrage.json`). Its write-up listed three limits of the replay: last trades instead of an order book, lone-leg fills, and unequal contract counts.

The third limit is in the rule itself, not the replay. The parent spent 2% of the bankroll on each leg. When one leg is cheap and the other is dear, equal dollars buy far more contracts on the cheap leg than on the dear leg. The pair is then a directional bet on the cheap leg, not a hedge. Even when both legs fill at a crossed pair of prices, an equal-dollar pair can lose money when the cheap leg loses.

This revision keeps the parent's signal and taker execution, and fixes the hedge ratio. It splits the same 4% pair budget between the two legs in proportion to their last traded prices, so that both orders target the same number of contracts.

## The claim

In a Kalshi CPI, payrolls or Fed strike ladder, when a higher strike trades 5c or more above a lower strike, split a 4% pair stake in proportion to the two legs' prices so that both legs buy equal contracts at the signal prices. Buying yes on the lower strike and no on the higher strike as a taker then earns a positive return on each dollar staked after fees, and beats bills.

## The mechanism

In a ladder of "above" strikes, a higher strike cannot pay unless each lower strike pays too. One yes contract on the lower strike L and one no contract on the higher strike H together pay $1 when the outcome is below L or above H, and $2 when it lands between them.

At signal prices p(L) for yes on L and 1 - p(H) for no on H, one matched pair costs C = p(L) + 1 - p(H). When p(H) - p(L) >= 0.05, C <= 0.95, so one matched pair locks in at least 5c before fees.

Equal-dollar sizing breaks this hedge whenever p(L) and 1 - p(H) differ. For example, if p(L) = 0.20 and p(H) = 0.30 (so 1 - p(H) = 0.70 and C = 0.90), spending 2% of the bankroll on each leg buys 0.100 bankroll units of yes(L) and 0.0286 units of no(H). If the outcome lands below L, yes(L) pays 0 and no(H) pays 0.0286 against 0.04 spent, a 28.6% loss on a trade that filled at a 10c crossing.

Splitting the same 4% pair budget into `0.04 * p(L) / C` on yes(L) and `0.04 * (1 - p(H)) / C` on no(H) buys `0.04 / C` contracts on each leg at the signal prices. In the example above, it spends 0.89% on yes(L) and 3.11% on no(H) to buy 0.0444 contracts of each, paying at least 0.0444 against 0.0400 spent in every outcome.

The traders who lose are those who buy the higher strike too dear or sell the lower strike too cheaply. The remaining risks are execution slippage (the crossing closes before the next taker trades) and lone-leg fills (only one leg fills within the day, leaving an unhedged position, which is larger in dollars when the dearer leg fills alone and smaller when the cheaper leg fills alone).

## The sources

- Saguillo, Ghafouri, Kiffer and Suarez-Tangil (2025), "Unravelling the Probabilistic Forest: Arbitrage in Prediction Markets", arXiv:2508.03474, reviewed in `docs/literature/prediction-market-arbitrage.md`. Its sample covers Polymarket markets resolved from 1 April 2024 to 1 April 2025 (`sample_end: 2025-04-01`), and v1 was published on 5 August 2025 (`published: 2025-08-05`). It keeps arbitrage gaps of at least $0.05 on the dollar.
- `registry/strategies/kalshi-strike-ladder-arbitrage.md`, which identified equal-dollar sizing as a defect of the parent rule.
- `papers/coherent-strike-ladders` (published 2026-12-24), which found that standing quotes on Kalshi macro ladders almost never cross after fees, while midpoints cross on 13% to 28% of boards. That sets a sceptical prior that fixing the hedge ratio alone may not overcome taker fill slippage and lone-leg fills.

## What the dependency graph says

`registry/graphs/all.json` (built 2026-12-15) has none of `KALSHI-FED`, `KALSHI-CPI` or `KALSHI-PAYROLLS` as a member. Section 4 of `docs/tickers/KALSHI-FED.md` records that the graph has no edge to or from `KALSHI-FED`, and `KALSHI-CPI` and `KALSHI-PAYROLLS` have no ticker reports. This thesis therefore uses no dependency-graph edge, and no edge agrees or disagrees with it.

## The exact rule

All signal parameters match the parent `kalshi-strike-ladder-arbitrage` so that leg sizing is the only change.

- **Markets:** each Kalshi market of `KALSHI-FED`, `KALSHI-CPI` and `KALSHI-PAYROLLS` (`basket: kalshi-macro`) whose id ends in a numeric strike (`-T<strike>`). The event is the id before `-T`.
- **When:** each day at 00:00 UTC, for each open market that closes within 30 days (`days_to_close: 30`) and whose last trade is at most 1 day old (`fresh: 1`).
- **Signal:** in each event, for each pair of strikes low < high, the crossing is `round(p_high - p_low, 2)` from the last traded yes prices. Take the pair with the largest crossing when it is at least 5c (`gap: 0.05`). Skip the pair if `p_low <= 0` or `p_high >= 1`.
- **Orders:** let `low_cost = p_low`, `high_cost = 1 - p_high`, and `total = low_cost + high_cost`. With `pair_stake: 0.04` (matching the parent's `0.02 + 0.02`), place a taker order for yes on the lower strike with stake `pair_stake * low_cost / total` and a taker order for no on the higher strike with stake `pair_stake * high_cost / total`. Each leg fills as a taker at later trades on its side within a day, pays Kalshi's taker fee, is bought at most once, and is held to settlement.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: a higher return per dollar staked and a higher Sharpe ratio over bills than the parent `kalshi-strike-ladder-arbitrage`, with a positive return a year above bills' after fees.

Refuted: a return a year at or below bills', or a return per dollar staked at or below zero after fees. That would show that equal-contract sizing does not rescue daily taker strike-ladder arbitrage, and that fill slippage and lone-leg fills dominate the result.
