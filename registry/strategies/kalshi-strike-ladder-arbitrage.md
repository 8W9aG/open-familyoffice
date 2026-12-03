# Buy both sides of a crossed pair of strikes in a Kalshi CPI, payrolls or Fed event

Draw `draw-1203134608`: an explore draw for a monthly strategy in the prediction markets market. This thesis was written before any test. The existing Kalshi units each read one market at a time: its price's level (`kalshi-macro-favourites`, `kalshi-fed-far-favourites`), its change (`kalshi-momentum`) or its takers' flow (`kalshi-taker-flow-fade`). This unit reads two markets of the same event together, and trades only when their prices break a rule that the payouts always obey. The draw also suggested Polymarket's daily Bitcoin markets, but the replay reads only Kalshi (`open_familyoffice/event_replay.py`).

## The claim

In a Kalshi CPI, payrolls or Fed event, a higher strike sometimes trades dearer than a lower strike. When that happens, buying yes on the lower strike and no on the higher strike costs less than 1, and the pair pays at least 1 whatever the outcome. So, after Kalshi's taker fees, the pairs earn more than bills.

## The mechanism

Kalshi lists each of these events as a ladder of "above" markets. `KXCPI-25JAN-T0.3` pays when January's CPI rises more than 0.3%, and `KXCPI-25JAN-T0.4` when it rises more than 0.4%. The higher strike can't pay unless the lower one pays too. In the stored data, no settled pair of strikes of one event broke this order (0 of 1,208 adjacent pairs; this checks the ladders' direction, not any price). So the yes price of a higher strike should be at most the yes price of a lower strike.

Each strike is its own market, with its own thin book. A trader who buys one strike doesn't move its neighbours. So the prices of two strikes can cross for a time. The trader who pays too much for the higher strike, or sells the lower strike too cheaply, loses to the trader who buys both sides of the crossing.

The pair yes(low) + no(high) pays 1 when the outcome is below the low strike or above the high strike, and 2 between them. It costs p(low) + 1 − p(high), which is below 1 by the crossing p(high) − p(low). Each leg pays a taker fee of at most 1.75c a contract, and at least 1c an order. So the rule needs a crossing of 5c or more.

The risk is in the fill. The replay fills each leg as a taker, only at later trades in which a taker bought the same side, within a day. So one leg can fill and the other not. A lone leg is a bet on one side of one market, at a price that the crossing says is wrong on one side or the other.

## The sources

- Saguillo, Ghafouri, Kiffer and Suarez-Tangil (2025), "Unravelling the Probabilistic Forest: Arbitrage in Prediction Markets", arXiv:2508.03474. It finds two kinds of arbitrage on Polymarket. "Market rebalancing" is within one market whose conditions' yes prices don't sum to 1. "Combinatorial" is across dependent markets, where a portfolio of bets is sure to win. It estimates about $40 million of profit taken. Its sample is the markets that resolved from 1 April 2024 to 1 April 2025, and v1 was submitted on 5 August 2025. This unit tests the combinatorial kind on Kalshi's strike ladders, where the dependence is exact.

## The exact rule

- **Markets:** each Kalshi market of the Fed decision (`KALSHI-FED`), CPI (`KALSHI-CPI`) and payrolls (`KALSHI-PAYROLLS`) series whose id ends in a numeric strike (`-T<strike>`). The event is the id before the strike.
- **When:** each day at 00:00 UTC, for each open market that closes within 30 days (`days_to_close: 30`) and whose last trade is at most 1 day old (`fresh: 1`).
- **Signal:** in each event, for each pair of strikes low < high, the crossing is the last yes price of the high strike less that of the low strike, to the cent. The pair with the largest crossing, when it is 5c or more (`gap: 0.05`), is bought.
- **Orders:** yes on the low strike and no on the high strike, each with 2% of the bankroll (`stake: 0.02`). The replay fills each leg as a taker and pays Kalshi's taker fee. It buys a market at most once, and holds each leg to its payout.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: a positive return a dollar staked after fees, and a return a year above bills', with a Sharpe ratio above zero after the bill rate. The exposure will be small, because crossings are rare.

Refuted: a return a dollar staked at or below zero after fees, or a return a year at or below bills'. That would say the crossings were last-trade noise that no taker could fill as a pair.
