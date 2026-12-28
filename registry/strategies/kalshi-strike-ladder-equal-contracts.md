# Buy equal contracts on both sides of a crossed Kalshi strike pair

Draw `draw-1228113334`: a revise draw for a monthly strategy in the prediction markets market. It revises `kalshi-strike-ladder-arbitrage`, and is a new trial in that family. This thesis was written before any test.

## In brief

- **Claim:** Equal-contract sizing on crossed Kalshi strike pairs beats bills after taker fees.
- **Rule:** In the last 30 days, on a 5c crossing, split 4% by leg price to buy equal contracts on both strikes.
- **Result:** Sharpe +0.12 and +3.9% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 2.2%; rejected.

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

## The test

`scripts/backtest.py kalshi-strike-ladder-equal-contracts --family` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets from 2 July 2021 to 28 December 2026 (`2,006` daily periods). The rule lives in `open_familyoffice/strategies/kalshi/macro/kalshi_strike_ladder_equal_contracts.py`, with tests in `tests/test_kalshi_strike_ladder_equal_contracts.py`. Running with `--family` also reran `kalshi-strike-ladder-arbitrage` so both records count 2 trials. The parent's verdict stayed `rejected`.

## The result

**Rejected.** The bankroll earned +23.4% total (+3.9% a year) against bills' +22.3% (+3.7% a year). Volatility was 1.7% against bills' 0.1%, Sharpe was +0.12, Sortino was +0.17, and maximum drawdown was 2.2% (`backtests/kalshi-strike-ladder-equal-contracts.json`). Across the parent's same 70 crossed pairs, 57 of 140 orders filled at later taker trades with 0 early sales. Fees took 0.43% of starting capital (parent: 0.47%). Mean gross exposure was 0.20% over 359 in-market periods (in-market Sharpe +0.013, PSR 0.610).

Equal-contract sizing beat `kalshi-strike-ladder-arbitrage` on every headline metric over the same 2,006-day span. Annual return rose from +3.7% to +3.9%, Sharpe rose from -0.01 to +0.12, volatility fell from 2.2% to 1.7%, and maximum drawdown narrowed from 3.3% to 2.2%. Sizing each leg in proportion to its price removed the unhedged directional tilt toward cheaper legs.

The thesis still failed the statistical gates. Over 2 family trials, the deflated Sharpe ratio is 0.567 against the 0.95 threshold, and StepM does not reject alpha against zero at 10% FWER. The monthly excess Sharpe gap over bills is +0.0344 (one-sided p = 0.3856 over 66 months, above the 10% cap). The per-period gap is +0.005306, and mean excess is +0.000005. Fixing the hedge ratio removes a real sizing defect, yet fill slippage and lone-leg fills still leave too little edge to distinguish from zero.

**After the source.** Over the 636 periods after Saguillo, Ghafouri, Kiffer and Suarez-Tangil (2025)'s sample end on 1 April 2025, Sharpe was +1.79 against bills' +23.54. Mean excess return was +0.002% a period (parent: +1.25 and +0.000%), still too small to clear significance.

## What it had to do without

- **Order-book quotes.** Last trades up to a day old still drove the crossings, so taker orders often filled after crossings closed.
- **Paired or atomic fills.** The replay fills each leg independently, so lone-leg fills stay unhedged even in equal contract ratios.
- **Crisis windows.** The 2021 to 2026 sample covers none of the harness's historical crisis windows.

## Literature

The thesis rests on Saguillo, Ghafouri, Kiffer and Suarez-Tangil (2025), already reviewed in `docs/literature/prediction-market-arbitrage.md` (#535). This unit cites no new external source, so it opens no new literature issue.
