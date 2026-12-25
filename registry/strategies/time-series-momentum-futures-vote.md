# Long-only futures trend on a vote of 1-, 3- and 12-month returns, in fixed slots

Draw `draw-1209193445`: a revision draw for a monthly strategy in the futures market, revising `time-series-momentum-futures-long`. This thesis is committed before any test.

## In brief

- **Claim:** A long-only vote of 1-, 3- and 12-month trends times eight CME futures better than the 12-month trend alone.
- **Rule:** Each month, hold each of eight CME futures long in a fixed 12.5% slot if two of its 21-, 63- and 252-day returns are positive, else bills.
- **Result:** Return +4.9% a year against bills' +1.8% from 2001 to 2026, Sharpe +0.53, with a drawdown of 14%; rejected.

## The claim

In the eight regulated CME futures of `time-series-momentum-futures-long`, a long-only trend signal that votes over 1-, 3- and 12-month returns times the market better than the 12-month return alone. So the book's excess over bills, and its Sharpe ratio over bills, rise.

## What failed in the revised unit

`time-series-momentum-futures-long` is rejected in its current record (`backtests/time-series-momentum-futures-long.json`, 2001 to 2026):

- **The deflated Sharpe ratio.** DSR 0.49 against the level 0.95, over the family's 19 trials. Its Sharpe ratio over bills is 0.029 a day, about +0.45 a year.
- **The timing adds nothing over random exposure.** The exposure null's p-value is 1.00: books with the same exposure at random times did as well. The write-up's own split gave a gross spread of positive-momentum over negative-momentum contract-months of only +0.19% a month, t = +0.67.
- **Costs are no longer the cause.** In the current cost model, costs take 26% of its Sharpe ratio before costs, inside Carver's limit of a third. Its sibling `time-series-momentum-futures-slots` (fixed 12.5% slots) cut the daily turnover from 1.22% to 0.61% and takes 22%, but it is still rejected on the DSR (0.65).

So the weak link is the signal, not the costs or the weights. Earlier revisions changed the weights (`-slow`, `-slots`) and the contracts (`-slow` dropped `ZC`). None changed the 12-month signal in futures.

## The mechanism

Hurst, Ooi and Pedersen (2017) trade an equal mix of 1-, 3- and 12-month time-series momentum, after Moskowitz, Ooi and Pedersen (2012). A 12-month return turns many months after a trend breaks: it stays positive through most of a fall that follows a long rise, so the long-only book holds through the fall. The 1- and 3-month returns turn sooner. A vote that needs two of the three to be positive leaves a contract after a fall of one to three months, even when the 12-month return is still positive. It also enters a new rise before the 12-month return turns positive. The money comes from investors who underreact to news and then chase it, as Moskowitz, Ooi and Pedersen describe; the sooner signal takes more of each trend and gives back less at its end.

The vote trades more than the 12-month signal, because short returns change sign more often. Fixed slots, as in `time-series-momentum-futures-slots`, keep each flip to one eighth of the book, so the costs should stay inside a third of the Sharpe ratio before costs.

## The sources

- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing. *Journal of Portfolio Management* 44(1), 15–29. Reviewed in `docs/literature/century-of-trend-following.md`. Its sample ends in 2016, and it was published in 2017; the page gives the years, not days. This is the main source: the backtest is split at its sample end.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`.
- `time-series-momentum-futures-long` and `time-series-momentum-futures-slots`, whose records show the failures above.

The source's rule is long and short, and it sums the three signals into a graded position. This unit is long only, and it uses a two-of-three vote, because a long-only book has no short side for a graded mix to use and the grammar's equal weights take a yes or no. That is this thesis's own choice, not the source's.

## The exact rule

- Tickers: `ES`, `NQ`, `ZN`, `ZB`, `6E`, `GC`, `HG`, `ZC`, as in the revised unit, on Yahoo Finance continuous front-month series.
- Horizon: `monthly`. Benchmark: `cash` (three-month Treasury bills, FRED `DTB3`).
- Parameters: `fast: 21`, `medium: 63`, `slow: 252` weekdays (1, 3 and 12 months, as in the source), `zero: 0`, `max_weight: 0.125`.
- Condition (`when`): at least two of `return(price(weekdays), fast)`, `return(price(weekdays), medium)` and `return(price(weekdays), slow)` are above zero.
- Sizing: `weights: equal`, `side: long`, `cap: max_weight`. Each contract has a fixed slot of one eighth of capital, and an empty slot earns bills.
- `family: time-series-momentum`. No parameter is tuned: the lookbacks are the source's, and the slots are the sibling's.

## The result expected, and what refutes it

Expected: the exposure null's p-value falls below the revised unit's 1.00 and the slots unit's 0.25. The Sharpe ratio over bills rises above the slots unit's 0.034 a day. The costs take under a third of the Sharpe ratio before costs. With 20 trials in the family, a DSR under 0.95 is still likely, so the verdict may be `rejected` even if the signal improves.

Refuted as a better signal if the Sharpe ratio over bills is not above the slots unit's 0.034 a day, or if the exposure null's p-value is not below 0.25. Refuted as a strategy if the mean excess over `cash` after costs and tax is at or below zero, or if the DSR is under 0.95.

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-futures-vote --family`, on Yahoo Finance daily continuous front-month bars for the eight contracts, from 2001-09-05 to 2026-12-09 (6,386 periods). Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the `cash` benchmark. Fills pay IBKR futures costs, with spreads estimated from the daily range. The returns are before UK tax. This unit is the family's 20th trial, so the run also reran the 19 earlier members. No member's verdict changed: all 20 are rejected.

**Verdict label: rejected.** The failed gating checks are the deflated Sharpe ratio (**DSR 0.404** against 0.95, over 20 trials) and StepM (it does not reject a zero alpha at a family-wise error of 10%). The excess after costs and tax is positive (+0.000082 a period over `cash`), the mean gross exposure is 60.3%, and UK tax and regulated venues pass.

All three units below are from the same run, on the same data. "Sharpe" is the record's net Sharpe ratio, on the return less the bill rate, a year.

| Metric | Vote (this unit) | `time-series-momentum-futures-slots` | `time-series-momentum-futures-long` |
| --- | --- | --- | --- |
| Signal | 2 of 1, 3, 12 months | 12 months | 12 months |
| Weights | fixed 12.5% slots | fixed 12.5% slots | inverse volatility, 25% cap |
| DSR (20 trials) | 0.404 | 0.659 | 0.500 |
| StepM | fails | passes | fails |
| A year, net | +4.2% | +5.4% | +5.0% |
| Volatility | 6.4% | 6.9% | 7.5% |
| Sharpe | +0.40 | +0.54 | +0.45 |
| Max drawdown | −22.6% | −15.7% | −15.1% |
| Daily turnover | 1.50% | 0.61% | 1.24% |
| Costs, sum over capital | 82.4% | 80.4% | 97.2% |
| Costs' share of the Sharpe ratio before costs | 30% | 22% | 26% |
| Mean gross exposure | 60.3% | 64.2% | 84.3% |
| Exposure null p-value | 0.997 | 0.306 | 1.000 |

**After the source.** The split is at 2016-12-31, the sample end of Hurst, Ooi and Pedersen (2017). Before it (3,885 periods), the Sharpe ratio is +0.50. After it (2,501 periods), it is +0.97, with a mean excess over `cash` of +0.014% a period. So the vote did better after the source's date than before. That doesn't rescue it: over the whole sample it is below the 12-month slots unit, and its timing is no better than random exposure.

**Did the thesis hold? No.**

- **As a better signal, it is refuted.** The Sharpe ratio over cash fell from the slots unit's 0.034 a day to 0.026 a day (+0.54 to +0.40 a year), not above it. The exposure null's p-value rose from 0.31 to 0.997, not below 0.25: books with the same exposure at random times did as well or better. The faster signals left trends at their pauses and came back late, and the max drawdown grew from 15.7% to 22.6%.
- **The cost forecast held.** Turnover rose from 0.61% to 1.50% a day, as expected for shorter lookbacks, and the costs took 30% of the Sharpe ratio before costs, inside a third.
- **As a strategy, it is refuted.** The excess over `cash` is positive, but the DSR is 0.404 and StepM does not reject a zero alpha.

The source's rule is long and short, graded and volatility-targeted across 67 markets. This book is long only, binary and in eight markets, so the result does not test the source's own rule. It shows that, in this book, the 12-month signal is the better one, and that neither signal times these eight contracts better than random exposure.

## What it did without

- **Back-adjusted futures.** Yahoo Finance's continuous front-month series are unadjusted at rolls (#464). A roll jump moves a 21-day return much more than a 252-day return, so the 1-month vote reads more roll noise than the 12-month signal. Back-adjusted series (#898) would make the fast signal cleaner.
- **The short side and the graded mix.** The source sums three long-or-short signals. A long-only book in the grammar's equal slots takes a yes or no, so this unit used a two-of-three vote.
- **Breadth.** The source trades 67 markets; this book trades 8.

## Literature issues opened

None. Both sources are reviewed in `docs/literature/` (`century-of-trend-following.md`, `time-series-momentum.md`).
