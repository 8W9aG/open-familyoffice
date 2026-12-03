# Long-only time-series momentum in CME futures with fixed equal slots

Draw `draw-1203030615`: a revision draw for a monthly strategy in the futures market, revising `time-series-momentum-futures-long`. It is a new trial in the `time-series-momentum` family. This thesis is committed before any test.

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
