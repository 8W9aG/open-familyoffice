# Long-only time-series momentum in CME futures with fixed equal slots

Draw `draw-1203030615`: a revision draw for a monthly strategy in the futures market, revising `time-series-momentum-futures-long`. It is a new trial in the `time-series-momentum` family. This thesis is committed before any test.

## In brief

- **Claim:** Long-only futures trend following fails on uneven weights, so fixed equal slots fix it.
- **Rule:** Each month, hold each of eight CME futures long in a fixed 12.5% slot if its 252-day return is positive, else bills.
- **Result:** Sharpe +0.38 and +4.2% a year, against bills' +1.8% a year, from 2001 to 2026, with a drawdown of 16%, under decision rule version 6 (#1562); rejected.

## The claim

The trend signal of `time-series-momentum-futures-long` can stay the same while its trading falls a lot. Give each of the eight contracts a fixed slot of one eighth of capital. A contract with a positive 252-weekday return fills its slot. A contract without one leaves its slot in three-month Treasury bills. Then a flip in one contract trades only that contract's slot, and the other seven slots stay as they are.

## What failed, and why this change addresses it

`time-series-momentum-futures-long` was a paper trade over 1 trial. With the family's trials counted (#1217), its DSR fell to 0.936 and it was rejected. Its `trading speed` check also warned: costs took 46% of the Sharpe ratio before costs, over Carver's limit of one third. `time-series-momentum-futures-slow` slowed the volatility window to 252 weekdays and dropped `ZC`. Its cost share fell only from 46% to 43%, so the volatility window was not the main cause of the trading.

The cause is in the sizing. With `side: long` and `weights: inverse_volatility`, the interpreter divides each active contract's 1/σ by the sum over the active contracts only (`open_familyoffice/interpreter.py`, `size`). So when one contract's signal flips, the share of every other active contract changes. For example, when `ZN` (low volatility, large share) turns off, each equity and commodity share grows, until the 25% cap binds. Each flip thus trades most of the book, not one contract.

With `weights: equal` and `cap: 1/8`, each active contract gets 1/k of capital, with k the number of active contracts, and the cap cuts that to 1/8 for every k up to 8. So each slot is fixed at 12.5%, and a flip trades 12.5% of capital. Only the monthly reset of drift still trades the other slots.

## The mechanism

The trend premium is the same as in the revised unit. Moskowitz, Ooi and Pedersen (2012) and Hurst, Ooi and Pedersen (2017) find that a futures contract's own 12-month return predicts its next month's return, in equity indexes, bonds, currencies and commodities. Slow reaction to news and the hedging demand of other traders give it. Those who lose to it are the traders who sell into a trend that continues.

The change is in the cost, not in the signal. Carver (2015, *Systematic Trading*) sets the limit that costs take at most one third of the Sharpe ratio before costs. He keeps each instrument's position independent of the others, so one instrument's forecast change does not trade the rest. Fixed slots apply this to a long-only book in the grammar.

The cost of the change is the risk balance. Equal notional slots give `NQ` (volatility near 25%) about four times the risk of `ZN` (near 6%). The revised unit's own decomposition showed that a 1/N book of these eight futures had a Sharpe ratio before costs of +0.75, above the inverse-volatility book's +0.72. So equal notional weights are not expected to lose return before costs.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (`docs/literature/time-series-momentum.md`). The main source. Its sample ends in 2009 and it was published in 2012, as the spec of the revised unit gives them.
- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing. *Journal of Portfolio Management* 44(1), 15–29 (`docs/literature/century-of-trend-following.md`).
- Carver, R. (2015). *Systematic Trading*. Harriman House (`docs/literature/systematic-trading-carver.md`): the one-third cost limit and independent positions per instrument.
- `registry/strategies/time-series-momentum-futures-long.md` and `registry/strategies/time-series-momentum-futures-slow.md`: the two earlier futures trials in this family.

## The exact rule

- Tickers: `ES`, `NQ`, `ZN`, `ZB`, `6E`, `GC`, `HG`, `ZC`, the same eight CME Group contracts as `time-series-momentum-futures-long`, on Yahoo Finance continuous front-month series.
- Horizon: `monthly`. Benchmark: `cash` (FRED `DTB3`).
- Parameters: `lookback: 252`, `zero: 0`, `max_weight: 0.125`.
- Score: `return(price(days: weekdays), lookback)`.
- Condition: `gt(return(price(days: weekdays), lookback), value(zero))`.
- Sizing: `weights: equal`, `side: long`, `cap: max_weight`.
- `family: time-series-momentum`. `source`: Moskowitz, Ooi and Pedersen (2012), sample end 2009, published 2012.

Only the sizing changes from the revised unit: equal weights and a cap of 1/8, in place of inverse-volatility weights over 63 weekdays and a cap of 1/4.

## The result expected, and what refutes it

Expected: the costs' share of the Sharpe ratio before costs falls from 46% to under one third, so `trading speed` passes. The net Sharpe ratio rises above the revised unit's +0.48. The excess return over `cash` after costs and tax stays positive. The mean gross exposure is near the revised unit's 81%, because the slots are filled in the same months.

The DSR now counts every trial of the family, and the family has more trials than when `time-series-momentum-futures-slow` failed it at 0.909 over 8. So a DSR under 0.95 is likely, and the verdict may be `rejected` even if the cost share falls.

Refuted as a cost fix if the cost share does not fall under one third, or if the net Sharpe ratio does not rise above +0.48. Refuted as a strategy if the mean excess over `cash` after costs and tax is at or below zero, or if the DSR is under 0.95.

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-futures-slots --family`, on Yahoo Finance daily continuous front-month bars for the eight contracts, from 2001-09-05 to 2026-12-02 (6,381 periods). Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the `cash` benchmark. Fills pay IBKR futures costs, with spreads estimated from the daily range, and UK tax. The `--family` run also reran the eight earlier members, because this unit is the family's ninth trial.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not paper trade.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/time-series-momentum-futures-slots.json`) has a DSR of 0.739, against 0.962 before. The failed gating checks are: deflated Sharpe ratio. The text below is from the run before the change.

**Verdict label: paper trade.** Every gating check passed: the look-ahead oracle, the deflated Sharpe ratio (**DSR 0.962** against 0.95, over the family's 9 trials), StepM (it rejects a zero alpha at a family-wise error of 10%), the excess after costs and tax (**+0.000078 a period** over `cash`), and the position (mean gross exposure 64.2%). UK tax and regulated venues pass.

Both units below are from the same run, on the same data. The Sharpe ratios are annual: "Sharpe" uses the net return, and "Sharpe over cash" uses the net return less the bill rate.

| Metric | Fixed slots (this unit) | `time-series-momentum-futures-long` | `time-series-momentum-futures-slow` |
| --- | --- | --- | --- |
| Verdict | paper trade | rejected | rejected |
| DSR (9 trials) | 0.962 | 0.870 | 0.882 |
| Total, net | +183.3% | +141.2% | +161.7% |
| A year, net | +4.2% | +3.6% | +3.9% |
| Volatility | 6.9% | 7.5% | 8.1% |
| Sharpe | +0.63 | +0.50 | +0.51 |
| Sharpe over cash | +0.38 | +0.27 | +0.29 |
| Max drawdown | −16.0% | −15.4% | −18.8% |
| Daily turnover | 0.61% | 1.22% | 1.25% |
| Costs, sum over capital | 68.4% | 79.0% | 78.3% |
| Costs' share of the Sharpe ratio before costs | 38% | 45% | 43% |
| Mean gross exposure | 64.2% | 84.4% | 89.5% |

**After the source.** The split is at 2009-12-31, the sample end of Moskowitz, Ooi and Pedersen (2012). Before it (2,125 periods), the Sharpe ratio is +0.78. After it (4,256 periods), it is +0.55, with a mean excess over `cash` of +0.009% a period. The edge held after the source's date, at a lower level. The revised unit fell further, from +0.75 to +0.38.

**The family.** No member's verdict changed in the rerun. `time-series-momentum-long-nofut` stays a paper trade (DSR 0.999). `time-series-momentum-long-capped` and `time-series-momentum-long-only` stay candidates. The five others stay rejected.

**Did the thesis hold? In part.**

- **It held on the cause.** Fixed slots halved the daily turnover, from 1.22% to 0.61%, with the same signal, the same contracts and the same months. The net Sharpe ratio rose from +0.50 to +0.63, above the +0.48 named as the bar, and the DSR rose from 0.870 to 0.962, over the level. So the renormalisation over the active contracts was the main source of the revised unit's trading, as the thesis said.
- **It did not hold on the limit.** The costs' share of the Sharpe ratio before costs fell from 45% to 38%, not under one third. `trading speed` still warns. Costs fell less than turnover did (from 79% to 68% of capital). A likely cause, not tested here, is that equal slots put more capital in `HG`, `ZC` and `NQ` and less in `ZN` and `ZB` than inverse-volatility weights do, so the mix of estimated spreads changed. Part of the fall in trading is also from the lower exposure: 64% against 84%.
- **The DSR passed only just.** At 0.962 over 9 trials, a tenth trial in this family can push it under 0.95.

## What it did without

- **Back-adjusted futures and quoted spreads.** Yahoo's continuous front-month series are unadjusted at each roll (#464), and spreads are estimated from the daily range. Real CME top-of-book spreads are much narrower, so the cost share here is likely too high. `databento-cme-globex` is recorded under `wanted` in the spec, as in `time-series-momentum-futures-slow`.
- **Risk balance.** Equal notional slots give the equity and copper contracts about four times the risk of the Treasury notes. A fixed slot sized to each contract's own volatility, as Moskowitz, Ooi and Pedersen size theirs, is not in the grammar: `inverse_volatility` divides over the active contracts only.
- **Breadth.** Eight US-listed contracts, against the 58 markets of the source.

## Literature issues opened

None. Every source cited is already reviewed in `docs/literature/`: `time-series-momentum.md`, `century-of-trend-following.md` and `systematic-trading-carver.md`.
