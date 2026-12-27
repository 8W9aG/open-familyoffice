# Weekly reversal, pair by pair, across seven major currency pairs

Draw `draw-1210205026`: strategies, explore, FX, weekly. The draw suggested USDCHF, USDCAD, GBPUSD, USDJPY and NZDUSD and the `yahoo-finance` dataset.

## In brief

- **Claim:** Each major dollar pair partly reverses its last week's move over the next week.
- **Rule:** Each week, hold each of seven major pairs against its own 5-day return, long if it fell and short if it rose, in equal shares.
- **Result:** −0.1% a year against bills' +2.3% a year from 1996 to 2026, with a Sharpe of −0.27 and a drawdown of 38%; rejected.

## The claim

A major dollar pair that moved one way over the last week moves part of the way back over the next week. So a book that holds each pair against its own last-week move earns a return above bills.

## The mechanism

Lehmann (1990, `docs/literature/weekly-reversal-lehmann.md`) finds that US stocks that fell most in one week rise the next week, and that stocks that rose most fall. Lo and MacKinlay (1990, `docs/literature/contrarian-profits-overreaction.md`) split a contrarian's profit in two. One part comes from each asset's own negative autocorrelation, which is overreaction. The other part comes from cross-autocorrelation, which is a lead and lag between assets. About half of the weekly stock profit is the own part.

This unit tests only the own part, in currencies. It holds each pair against its own move, so a positive return needs a negative weekly autocorrelation in that pair. The story for that is liquidity provision: a dealer or an investor who absorbs a large week of one-sided flow, such as a hedge or a repatriation, is paid when the flow stops and the price comes back. The loser is the impatient trader who moves the price. The papers are about stocks, so applying the mechanism to currencies is my step, not theirs.

There is a strong reason to expect the opposite. Currency trends are well documented (`docs/literature/currency-momentum.md`, `docs/literature/time-series-momentum.md`), and this registry's `fx-majors-tsmom` holds the same seven pairs on their 252-bar trend. If major-pair returns have small positive autocorrelation at short horizons, this book loses. This unit is the short-horizon opposite of that trend book.

## Sources

- **Lehmann (1990),** "Fads, Martingales, and Market Efficiency", *Quarterly Journal of Economics* 105(1). Its sample is weekly US stock returns from 1962 to 1986, so its sample end is 1986-12-31, as `sp100-weekly-reversal` gives it. It was published in 1990. The harness splits the backtest at the sample end.
- **Lo and MacKinlay (1990),** *Review of Financial Studies* 3(2), for the split of contrarian profit into its own and cross parts.

Both are already reviewed in `docs/literature/`, so this unit opens no literature issue for them.

## What the dependency graph says

Nothing direct. `docs/tickers/` has no page for any of the seven pairs, and `registry/graphs/all.json` lists the Yahoo pairs as members but commits no edges. The rule reads only each pair's own price. It rests on the papers above, not on a graph edge, so the spec has no `edges`.

## The exact rule

- Tickers: EURUSD, USDJPY, GBPUSD, AUDUSD, NZDUSD, USDCAD and USDCHF, from Yahoo Finance. Each held pair earns or pays its short-rate gap as carry (#1081).
- Each week: for each pair, let `r` be its return over its last 5 daily bars. The score is `0 − r`.
- Hold each pair long when its score is positive (it fell last week) and short when its score is negative (it rose last week), in equal shares across the seven pairs (`side: sign`, `weights: equal`).
- The rule acts pair by pair, so it gives the same position whichever way a pair is quoted. A cross-sectional sort, as in Lehmann, would mix pairs quoted with the dollar first and last, so this unit doesn't sort.
- Parameters: `lookback: 5`. This is the only value tried. It is one trading week, as in Lehmann.
- The benchmark is cash, because the book has no fixed net exposure to the dollar.

## The result expected, and what refutes it

I expect a Sharpe ratio near zero before costs and below zero after them. Major pairs are close to a random walk at weekly horizons, and the book turns over about half its positions each week. The thesis holds if the harness gives a Sharpe ratio above bills with a verdict better than `rejected`. A Sharpe ratio at or below zero, or a `rejected` verdict, refutes it.

## The test

`uv run python scripts/backtest.py fx-majors-weekly-reversal`, one run, with the one `lookback` that the thesis gives. The harness ran from 1996-11-12 to 2026-12-09, 7,821 daily bars, with weekly rebalances. Each pair earned or paid its short-rate gap and paid the cost model's spread.

## The result

The verdict is **rejected** (`backtests/fx-majors-weekly-reversal.json`).

| Measure | Value |
| --- | --- |
| Return a year, net | +0.1% |
| Bills, a year | +2.3% |
| Sharpe ratio, net | −0.24 |
| Volatility | 7.9% |
| Maximum drawdown | −36.7% |
| Costs, summed, as a share of capital | 121% |
| Deflated Sharpe ratio | 0.10 |
| In-market PSR | 0.10, against 0.95 for the pool |
| Exposure null p-value | 1.00 |
| Beta to the stock market | 0.02 |

The thesis did not hold. Over 30 years the book earned less than bills, and the result refutes it as the thesis defined.

**Costs.** The record gives a turnover of 0.21, and the summed costs come to 121% of starting capital, or about 4% a year. So before costs, the book earned roughly 4% a year, about 2 points a year above bills, at a volatility of about 8%. That is my estimate from the recorded net return and costs, not a harness number. Some weekly reversal may exist in the major pairs, but it is smaller than the cost of trading it each week at retail spreads.

**By decade,** from the recorded daily series, in net return a year: −1.3% from 1996 to 2005, −1.1% from 2006 to 2015, and +2.5% from 2016 to 2026. The last decade is better, but its Sharpe ratio over bills is only +0.05.

**After the source.** Lehmann's sample ends on 1986-12-31, before the first bar here, so the whole backtest is after the source. The harness has no span before the split to compare with. The edge did not hold after the source date in this market.

## What the unit had to do without

- **Stocks to currencies.** Both papers study US stocks. The step to currencies is mine, and the mechanism may not carry over: a major currency pair has no small, illiquid names like the ones that earn most of Lehmann's profit.
- **The cross part.** The rule tests only each pair's own reversal. Lo and MacKinlay's cross part, one asset's move predicting another's, would need a sort of all pairs quoted the same way. The pairs here are quoted with the dollar first and last, so the unit doesn't sort.
- **Daily closes.** Yahoo's FX closes are not one fixed time of day, so a weekly return has some noise at each end.

## Datasets that would help

Recorded under `wanted` in the spec: CLS Group's FX settlement volumes and flows, which would let a rule reverse only the weeks of large one-sided customer flow, where the liquidity story says the reversal is.

## Literature

No literature issues were opened. Both sources, `weekly-reversal-lehmann.md` and `contrarian-profits-overreaction.md`, are already reviewed in `docs/literature/`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.09% | -0.12% |
| Sharpe ratio, net | -0.241 | -0.268 |
| Maximum drawdown | -36.7% | -38.0% |
| Costs, of capital | 121.0% | 126.0% |
| Deflated Sharpe ratio | 0.093 | 0.071 |

The verdict does not change.
