# Buy both sides of a crossed pair of strikes in a Kalshi CPI, payrolls or Fed event

Draw `draw-1203134608`: an explore draw for a monthly strategy in the prediction markets market. This thesis was written before any test. The existing Kalshi units each read one market at a time: its price's level (`kalshi-macro-favourites`, `kalshi-fed-far-favourites`), its change (`kalshi-momentum`) or its takers' flow (`kalshi-taker-flow-fade`). This unit reads two markets of the same event together, and trades only when their prices break a rule that the payouts always obey. The draw also suggested Polymarket's daily Bitcoin markets, but the replay reads only Kalshi (`open_familyoffice/betting/event_replay.py`).

## In brief

- **Claim:** When a Kalshi event's higher strike trades dearer than a lower one, buying both sides beats bills after fees.
- **Rule:** In the last 30 days, when a higher strike is 5c or more dearer, buy yes on the lower and no on the higher strike, 2% each.
- **Result:** Sharpe -0.01 and +3.7% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 3.3%; rejected.

## The claim

In a Kalshi CPI, payrolls or Fed event, a higher strike sometimes trades dearer than a lower strike. When that happens, buying yes on the lower strike and no on the higher strike costs less than 1, and the pair pays at least 1 whatever the outcome. So, after Kalshi's taker fees, the pairs earn more than bills.

## The mechanism

Kalshi lists each of these events as a ladder of "above" markets. `KXCPI-25JAN-T0.3` pays when January's CPI rises more than 0.3%, and `KXCPI-25JAN-T0.4` when it rises more than 0.4%. The higher strike can't pay unless the lower one pays too. In the stored data, no settled pair of strikes of one event broke this order (0 of 1,208 adjacent pairs; this checks the ladders' direction, not any price). So the yes price of a higher strike should be at most the yes price of a lower strike.

Each strike is its own market, with its own thin book. A trader who buys one strike doesn't move its neighbours. So the prices of two strikes can cross for a time. The trader who pays too much for the higher strike, or sells the lower strike too cheaply, loses to the trader who buys both sides of the crossing.

The pair yes(low) + no(high) pays 1 when the outcome is below the low strike or above the high strike, and 2 between them. It costs p(low) + 1 − p(high), which is below 1 by the crossing p(high) − p(low). Each leg pays a taker fee of at most 1.75c a contract, and at least 1c an order. So the rule needs a crossing of 5c or more.

The risk is in the fill. The replay fills each leg as a taker, only at later trades in which a taker bought the same side, within a day. So one leg can fill and the other not. A lone leg is a bet on one side of one market, at a price that the crossing says is wrong on one side or the other.

## The sources

- Saguillo, Ghafouri, Kiffer and Suarez-Tangil (2025), "Unravelling the Probabilistic Forest: Arbitrage in Prediction Markets", arXiv:2508.03474, reviewed in `docs/literature/prediction-market-arbitrage.md`. It finds two kinds of arbitrage on Polymarket. "Market rebalancing" is within one market whose conditions' yes prices don't sum to 1. "Combinatorial" is across dependent markets, where a portfolio of bets is sure to win. It estimates about $40 million of profit taken. Its sample is the markets that resolved from 1 April 2024 to 1 April 2025, and v1 was submitted on 5 August 2025. This unit tests the combinatorial kind on Kalshi's strike ladders, where the dependence is exact.

## The exact rule

- **Markets:** each Kalshi market of the Fed decision (`KALSHI-FED`), CPI (`KALSHI-CPI`) and payrolls (`KALSHI-PAYROLLS`) series whose id ends in a numeric strike (`-T<strike>`). The event is the id before the strike.
- **When:** each day at 00:00 UTC, for each open market that closes within 30 days (`days_to_close: 30`) and whose last trade is at most 1 day old (`fresh: 1`).
- **Signal:** in each event, for each pair of strikes low < high, the crossing is the last yes price of the high strike less that of the low strike, to the cent. The pair with the largest crossing, when it is 5c or more (`gap: 0.05`), is bought.
- **Orders:** yes on the low strike and no on the high strike, each with 2% of the bankroll (`stake: 0.02`). The replay fills each leg as a taker and pays Kalshi's taker fee. It buys a market at most once, and holds each leg to its payout.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: a positive return a dollar staked after fees, and a return a year above bills', with a Sharpe ratio above zero after the bill rate. The exposure will be small, because crossings are rare.

Refuted: a return a dollar staked at or below zero after fees, or a return a year at or below bills'. That would say the crossings were last-trade noise that no taker could fill as a pair.

## The test

`scripts/backtest.py kalshi-strike-ladder-arbitrage` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets, from July 2021 to 3 December 2026. The data are the stored pull that the earlier Kalshi units read. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_strike_ladder_arbitrage.py`, with its tests in `tests/test_kalshi_strike_ladder_arbitrage.py`. The breakdown below comes from the same replay, with each fill recorded. It is not a second trial.

## The result

**Rejected.** The bankroll earned +3.7% a year, the same as bills' +3.7% a year. Its Sharpe ratio was +0.00 after the bill rate, and its drawdown 3.3% (`backtests/kalshi-strike-ladder-arbitrage.json`). The deflated Sharpe ratio is 0.50 against the level of 0.95, over 1 trial, and StepM doesn't reject. The position check fails: the mean gross exposure was 0.19%, under the least of 1%, so the return is almost all the bill rate. Of 140 orders, 59 filled at later taker trades. Fees were 0.47% of the starting capital.

The thesis did not hold. The rule found 70 crossed pairs: 33 in the CPI series, 32 in payrolls, 4 in the older CPI and payrolls series, and 1 in the Fed series. 56 of them were in 2026, when the stored trades are densest. The pairs filled as follows (the return is on the dollars staked, with fees, on the legs that settled):

| Legs filled | Pairs | Return on each dollar |
| --- | --- | --- |
| Both | 20 | +2.5% |
| The lower strike's yes only | 15 | −11.4% |
| The higher strike's no only | 4 | −100.0% |
| Neither | 31 | none |
| All | 70 | +0.4% |

The pairs that filled on both legs earned, as the mechanism says, but only +2.5% on each dollar. A crossing of 5c on a last trade was mostly gone by the next taker trade, or the fill was at a worse price. The lone legs lost, and they cancelled the pairs' gain. Over all fills, the rule earned +0.4% on each dollar staked, for a money-weighted exposure too small to beat bills.

**After the source.** The paper's sample ends on 1 April 2025. The harness's split gives a Sharpe ratio of +1.01 after that date, with a mean excess over bills of +0.000% a period, over 611 days. Almost all of the pairs were after it, so the rule's small edge, if any, is out of sample, but it is too small to matter.

## What it had to do without

- Trades alone, not the order book. A crossing was read from two last trades, which can be a day apart and from one small order each. The best bid and ask of each strike would show whether a crossing could be bought at all, and in what size. Of the 140 legs ordered, 30 were in a market that the rule had already bought, which the replay buys at most once, and 51 more found no later taker trade on their side within a day.
- Paired fills. The replay fills each leg on its own, so 19 of the 39 pairs that filled at all filled on one leg only. A venue's combined order, or a rule that buys the second leg only after the first fills, would remove that risk. The replay can't express either yet.
- Equal contracts. Each leg spends 2% of the bankroll, so the cheaper leg buys more contracts, and the pair is not an exact hedge. An `Order` gives a share of the bankroll, not a number of contracts.
- A short sample with no crisis, and almost no Fed pairs: the Fed ladders' prices rarely crossed by 5c.

## Literature

The thesis rests on Saguillo, Ghafouri, Kiffer and Suarez-Tangil (2025), which `docs/literature/prediction-market-arbitrage.md` already reviews (#535). No new source was cited, so no literature issue was opened.

**Note, 2026-12-28 (`draw-1228113334`): the family now has two trials.** `kalshi-strike-ladder-equal-contracts` splits the 4% pair budget by leg price to target equal contracts. It raised Sharpe from -0.01 to +0.12 and cut drawdown from 3.3% to 2.2%, yet stayed rejected. The family rerun lowers this unit's deflated Sharpe ratio from 0.494 to 0.450 over 2 trials. Its verdict, rejected, did not change.
