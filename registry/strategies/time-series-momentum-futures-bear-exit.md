# Long-only futures, sold only when the 12-month and 2-month trends both fall

Draw `draw-1231233239`: a revision draw for a monthly strategy in the futures market, revising `time-series-momentum-futures-vote`. This thesis is committed before any test.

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
