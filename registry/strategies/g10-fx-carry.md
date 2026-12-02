# G10 currency carry against the dollar, quarterly

Draw `draw-1202140920`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test. Its test waits for a `carry` operator, which reads a pair's own rate difference (#1415).

## The claim

Currencies with high short rates earn more than the rate gap loses to their spot moves, so a book long high-rate currencies and short low-rate ones earns a premium. At the start of each quarter, rank the seven dollar pairs with known rates (AUDUSD, EURUSD, GBPUSD, NZDUSD, USDCAD, USDCHF, USDJPY) by their carry: the base currency's 3-month rate less the quote currency's. Hold the two highest long and the two lowest short. The net Sharpe ratio is above 0 and above the seven pairs held equally.

## The mechanism

Uncovered interest parity says a high-rate currency should fall by its rate gap, but on average it does not. The excess return is pay for crash risk: high-rate currencies fall together when global FX volatility jumps, and carry traders unwind (Menkhoff, Sarno, Schmeling and Schrimpf 2012). The ones who pay the premium are hedgers and central banks that hold low-rate currencies for reasons other than return. The ones who lose, at times, are the carry traders themselves, in crashes such as 2008.

## The sources

- Koijen, Moskowitz, Pedersen and Vrugt (2018), "Carry", reviewed in `docs/literature/carry.md`. In its working paper, carry predicts currency returns with a coefficient of 1.09 (t 2.69), on monthly data from 1983 to September 2012. It charges no costs.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), reviewed in `docs/literature/carry-fx-volatility.md`: carry losses come when global FX volatility rises.
- `eurusd-carry`: the same signal on one pair, monthly.
- `aud-calm-filter` and `yen-calm-filter-smoothed`: tests that held one carry currency on a calm-market filter, both rejected.

## The exact rule

- Tickers: AUDUSD, EURUSD, GBPUSD, NZDUSD, USDCAD, USDCHF, USDJPY, each with its quoted spread, its two short rates (#1081) and IBKR's FX commission (#1189).
- Horizon: quarterly, on daily bars.
- Score: `carry`, each pair's base rate less its quote rate, as known at the bar (OECD 3-month interbank rates from FRED, with estimated first-release dates, #1102).
- Sizing: `side: long_short`, `top: 2`, equal weights: the two highest-carry pairs long and the two lowest short.
- Benchmark: the default, the seven pairs bought and held.
- Source split: Koijen et al.'s sample ends in 2012, so the out-of-sample check splits there.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 0 and above the benchmark's, with large losses in 2008. After 2012, a smaller premium, since G10 short rates sat near zero and close together from 2009 to 2021.

Refuted if the net Sharpe ratio is at or below the benchmark's, or the deflated Sharpe ratio is below the harness's level.
