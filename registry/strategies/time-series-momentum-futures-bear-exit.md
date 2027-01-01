# Long-only futures, sold only when the 12-month and 2-month trends both fall

Draw `draw-1231233239`: a revision draw for a monthly strategy in the futures market, revising `time-series-momentum-futures-vote`. This thesis is committed before any test.

## In brief

- **Claim:** A long-only futures book times better when it sells a contract only after its 12-month and 2-month returns are both negative.
- **Rule:** Each month, hold each of eight CME futures long in a fixed 12.5% slot unless its 252- and 42-day returns are both negative, else bills.
- **Result:** Return +6.4% a year against bills' +1.8% from 2001 to 2026, Sharpe +0.65, with a drawdown of 17%; rejected.

## The claim

A long-only book of eight CME futures should leave a contract only when its 12-month and its 2-month returns are both negative. When the two disagree, the market is at a turning point, and the contract should stay in the book. This rule earns a higher Sharpe ratio over bills than the vote of 1-, 3- and 12-month returns, and than the 12-month signal alone.

## What failed in the revised unit

`time-series-momentum-futures-vote` is rejected in its current record (`backtests/time-series-momentum-futures-vote.json`, 2001-09-05 to 2026-12-18):

- **The deflated Sharpe ratio.** DSR 0.46 against the level 0.95.
- **The faster signals made the timing worse.** Its Sharpe ratio is +0.54, against +0.68 for `time-series-momentum-futures-slots`, which reads the 12-month return alone in the same slots. Its exposure null's p-value is 0.74, against 0.03: random books with the vote's exposure did better than the vote more often than not.
- **It trades more.** Its daily turnover is 1.41%, against 0.54% for the slots unit.

The vote needs two of three returns to be positive. So a pause of one to three months sells a contract whose year is still up. The write-up of the vote says that these sales came at pauses, and that the book bought back late. The cause is how the rule reads a disagreement between a fast and a slow signal: the vote lets two fast signals overrule the slow one in both directions. This revision changes only that.

## The mechanism

Goulding, Harvey and Mazzoleni (2023) sort each month of a market by the signs of a slow and a fast trailing return:

| State | 12-month return | 2-month return | This rule |
| --- | --- | --- | --- |
| Bull | not negative | not negative | long |
| Correction | not negative | negative | long |
| Rebound | negative | not negative | long |
| Bear | negative | negative | bills |

A correction is often noise in a rise that goes on, so a sale there gives up the premium. In a rebound the 12-month return still reads the old fall, so the slow signal waits too long to buy. Only in a bear do both signals agree that the price falls.

The holder of a long futures book earns the risk premiums of stocks, bonds and gold. The losers are the investors who sell a pause and buy back later at a higher price, and those who wait for a full year of gains before they return after a fall.

## The sources

- **Main source:** Goulding, C. L., Harvey, C. R. and Mazzoleni, M. G. (2023). Breaking bad trends. *Financial Analysts Journal* 80(1), 84–98, [doi:10.1080/0015198X.2023.2270084](https://doi.org/10.1080/0015198X.2023.2270084). It uses 43 futures: 11 equity indices, 8 bond markets and 24 commodities. Its data end in December 2022, and it was published online on 20 November 2023. The backtest is split at 2022-12-31.
- Goulding, C. L., Harvey, C. R. and Mazzoleni, M. G. (2023). Momentum turning points. *Journal of Financial Economics* 149(3), 378–406. It defines the four states (#2291).
- Hurst, Ooi and Pedersen (2017), `docs/literature/century-of-trend-following.md`, the source of the revised unit's three lookbacks.
- Huang, Li, Wang and Zhou (2020), `docs/literature/time-series-momentum-is-it-there.md`. It finds that trend rules earn mostly the mean returns of the assets. A rule that holds more of the time leans on that, so the exposure null is the check that matters here.

**Where this rule differs from the source.** The source goes short in a bear, and this book holds bills, as the revised unit does. After corrections and rebounds, the source blends the slow and the fast position, with a weight for each market that it estimates again every 30 months from past returns. It says that the weight tilts to the long side in a state when past returns after that state were positive. It doesn't tabulate those weights. This rule fixes both states at fully long. That is this thesis's own choice, and it adds no fitted parameter.

## What the dependency graph says

The rule uses no graph edge. The reports on `NQ`, `ZB` and `ZC` (`docs/tickers/`, section 4) say that the latest build has no usable edge for them. The other five contracts have no report. `registry/graphs/suggested-edges.json` holds no edge.

## The exact rule

- Tickers: `ES`, `NQ`, `ZN`, `ZB`, `6E`, `GC`, `HG`, `ZC`, as in the revised unit.
- Horizon: `monthly`. Benchmark: `cash` (three-month Treasury bills, FRED `DTB3`).
- Parameters: `fast: 42` and `slow: 252` weekdays (2 and 12 months, the source's main lookbacks), `zero: 0`, `max_weight: 0.125`.
- Condition: `return(price(weekdays), slow) >= $zero or return(price(weekdays), fast) >= $zero`.
- Sizing: `weights: equal`, `side: long`, `cap: max_weight`. Each contract has a fixed slot of one eighth of capital, and an empty slot earns bills.
- `family: time-series-momentum`. No parameter is tuned, and no other lookback will be tried in this draw.

## The result expected, and what refutes it

Expected: the Sharpe ratio is above the slots unit's +0.68, with a daily turnover between the slots unit's 0.54% and the vote's 1.41%. The mean gross exposure rises to about 80%. The exposure null's p-value is below 0.05. The family has about 40 trials, so a DSR below 0.95 is likely, and the verdict may be `rejected` even if the signal improves.

- **Refuted as a better signal than the vote** if the Sharpe ratio is not above +0.54, or if the exposure null's p-value is not below 0.74.
- **Refuted as a better signal than the 12-month return** if the Sharpe ratio is not above +0.68.
- **Refuted as timing** if the exposure null's p-value is 0.05 or more: then the book only holds the assets more of the time.
- **Refuted as a strategy** if the mean excess over `cash` after costs is at or below zero, or if the DSR is below 0.95.

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-futures-bear-exit`, on Yahoo Finance daily continuous front-month bars, back-adjusted at each roll, from 2001-09-05 to 2026-12-29 (6,399 periods). Idle cash earns the three-month bill rate (`DTB3`), which is also the benchmark. This unit is the family's 41st trial, so the 40 earlier members were rerun at the time of their own records. No member's verdict changed.

**Verdict label: rejected.** One gating check fails: the deflated Sharpe ratio, **0.675** against 0.95 over 41 trials. StepM, the excess over bills after costs and tax (one-sided p = 0.005), the drawdown and the exposure pass.

The Sharpe ratio is on the return less the bill rate, a year. The other two records end on 2026-12-18.

| Metric | This unit | Vote (the revised unit) | `time-series-momentum-futures-slots` |
| --- | --- | --- | --- |
| Sells a contract when | 12 and 2 months both fall | 2 of 1, 3 and 12 months fall | 12 months fall |
| A year, net | +6.4% | +5.0% | +6.2% |
| Volatility | 7.2% | 6.1% | 6.6% |
| Sharpe | +0.65 | +0.54 | +0.69 |
| Max drawdown | −17.3% | −14.4% | −15.8% |
| Mean gross exposure | 76.9% | 60.5% | 63.7% |
| Daily turnover | 0.87% | 1.41% | 0.54% |
| Costs' share of the Sharpe ratio before costs | 22% | 26% | 18% |
| Exposure null p-value | 0.044 | 0.735 | 0.032 |
| DSR | 0.675 | 0.462 | 0.737 |

**Did the thesis hold? In part.**

- **Against the vote, it held.** The Sharpe ratio rose from +0.54 to +0.65, and the null's p-value fell from 0.735 to 0.044. On the 6,393 days that both records share, this book earned 1.45% a year more (t = 2.15). It also held 16.5 points more exposure, so part of that is more of the assets' premium.
- **Against the 12-month return alone, it is refuted.** The Sharpe ratio is not above the slots unit's. The two books differ only in the rebound months, when the 12-month return is negative and the 2-month return is not. Those months added 0.23% a year (t = 0.41), for 13.2 points more exposure, and more volatility.
- **As timing, it held, narrowly.** The null's p-value is 0.044, just under 0.05. The slots unit does as well with fewer trades.
- **As a strategy, it is refuted** by the DSR.

So the vote's fault was its sales in corrections. The other half of the thesis, that a rebound is worth buying early, has no support here. The comparison of the daily differences was made after the test, and it describes the result. It is not a new trial.

**After the source.** The split is at 2022-12-31, the end of the data of Goulding, Harvey and Mazzoleni (2023). After it (1,004 periods), the mean excess over bills is +0.009% a period, against +0.020% before. Over bills, the Sharpe ratio on the shared days is about +0.31 after the split and +0.72 before. The record's own split shows +0.90 for both spans, because it doesn't subtract the bill rate, which was high after 2022. The excess after the split is positive but far from significant (t = 0.6). It is above that of the slots unit (+0.25) and of the vote (+0.20) in the same span.

## What it did without

- **The short side.** The source goes short in a bear. This book holds bills, so its result says nothing about the source's short positions.
- **The fitted blend.** The source estimates a weight for each market after corrections and rebounds. The grammar has no such estimate, and this rule fixes both states at fully long. The weak rebound months suggest that a fitted weight would have been smaller there.
- **Breadth.** The source trades 43 futures, and this book trades 8, of which only one is a non-US market (`6E`).
- **Quoted spreads.** The futures' spreads are estimated from the daily range, which is wider than a quote.

## Literature issues opened

- Goulding, Harvey and Mazzoleni (2023), "Breaking bad trends" (#5153). It is now reviewed in `docs/literature/breaking-bad-trends.md`.

"Momentum turning points" already has its issue, #2291. The other two sources are reviewed in `docs/literature/`.
