# G10 currency carry against the dollar, quarterly

Draw `draw-1202140920`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test. Its test waited for a `carry` operator, which reads a pair's own rate difference (#1415, PR #1424).

## In brief

- **Claim:** Currencies with high short rates earn more than the rate gap loses to spot moves.
- **Rule:** Each quarter, hold the two highest-carry pairs long and the two lowest short among seven dollar pairs, ranked by the rate gap.
- **Result:** Sharpe +0.11 against the seven pairs' +0.22 from 2003 to 2026, with a drawdown of 31% against 14%; rejected.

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

## The result

The harness says **candidate**, but much of that label rests on the years before the rule could trade. Run on 1996-11-01 to 2026-12-02, 7,820 daily periods, with each pair's carry, quoted spread and IBKR's FX commission.

| Metric | Strategy, net | Buy and hold (USDJPY only) | 1/N |
| --- | --- | --- | --- |
| A year | +2.7% | +3.8% | +0.4% |
| Volatility | 6.9% | 7.5% | — |
| Sharpe ratio | +0.42 | +0.54 | +0.10 |
| Max drawdown | -30.5% | -23.5% | -33.4% |

- The deflated Sharpe ratio is 0.99, and StepM rejects zero alpha. Its mean excess over the benchmark is below 0, so the excess check fails, and the label is candidate, not paper trade.
- **Its first trade is on 2003-10-09.** Until then, Yahoo has bars for USDJPY alone, so the rule can't fill two long and two short slots, and the book is in bills, at about 5% a year with no risk. Those 7 years count in the deflated Sharpe ratio and StepM (#1353). From its first trade on, over 6,023 periods, its net Sharpe ratio is 0.33, its return 2.2% a year and its worst drawdown -30.5%.
- **The benchmark is USDJPY alone** (#1184, #1422), not the seven pairs: the default buy-and-hold holds only the tickers listed on the first day. Long USDJPY is itself a carry trade, long the higher-rate dollar against the yen. From 2013 its Sharpe ratio is 1.04.
- **After the paper's sample**, which ends in 2012, the net Sharpe ratio is 0.30, against 0.51 before. The out-of-sample check fails only because the USDJPY benchmark did better.
- It lost 18% in 2008, when carry trades unwound, as the mechanism says. It also lost 9%, 7% and 9% in 2013 to 2015, years with no such crash; which pairs it held then was not measured. Its best years are 2009 (+17%) and 2024 (+17%).
- Costs are 5.3% of capital over the run, 6% of its Sharpe ratio before costs: a quarterly rebalance of four pairs costs little.

Partly confirmed. Carry earned a positive net premium from 2003 on, with a Sharpe ratio of about 0.3 and crash losses in 2008. But the claim that it beats the seven pairs held equally was not tested, since the harness's benchmark holds one pair. Its label as candidate depends on 7 years in bills, and should be read again when #1353 is fixed.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.36% | +2.36% |
| Sharpe ratio, net | +0.109 | +0.108 |
| Maximum drawdown | -31.0% | -31.0% |
| Costs, of capital | 1.9% | 2.0% |
| Deflated Sharpe ratio | 0.700 | 0.699 |

The verdict does not change.
