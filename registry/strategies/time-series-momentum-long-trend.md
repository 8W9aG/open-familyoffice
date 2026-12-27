# Time-series momentum, long only, with a trend filter

A new trial in the `time-series-momentum` family, from issue #1870, not from a draw. Every earlier unit stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Long-only trend timing of six assets, run with the trend filter that time-series-momentum-long-only omitted, beats that unfiltered book.
- **Rule:** Each month, hold each of SPY, TLT, GLD, USO, EURUSD and BTC-USD long if its 252-day return is positive, weighted by inverse volatility, else bills.
- **Result:** Sharpe +0.42 against buy and hold's +0.53 from 1994 to 2026, with a drawdown of 38% against 78%; rejected.

## What failed in `time-series-momentum-long-only`

Its write-up and description say it holds only those of SPY, TLT, GLD, USO, EURUSD and BTC-USD whose 252-day return is above zero. Its spec has `side: long` with no `top` and no `when`, and `weights: inverse_volatility` doesn't read the score. So its backtest held all six assets every month: time in market 1.0 and a mean gross exposure of 99.98% (`backtests/time-series-momentum-long-only.json`). It tested an inverse-volatility book, not a trend rule. Its recorded net Sharpe ratio is +0.42, with a drawdown of −47.8%, and its verdict is rejected.

## The claim

The trend rule that `time-series-momentum-long-only` describes, run as described, does better than the book that its backtest held: a higher net Sharpe ratio and a shallower drawdown.

## The mechanism

Huang, Li, Wang and Zhou (2020) find that time-series momentum's profit comes from its long legs. A long-only trend rule holds an asset after a year of gains and moves to bills after a year of losses. It so avoids part of a long fall, such as SPY's from 2000 to 2002, when SPY was the only one of the six that traded. The cost is the return given up when a trend turns up again before the 252-bar return turns positive.

## The sources

- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`. It gives no sample end here, and was published in 2020.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`.
- `time-series-momentum-long-only`'s run, and `time-series-momentum-long-capped-fx` (#1869), which found the missing filter.

## The exact rule

`time-series-momentum-long-only`'s spec with one addition: `when: return(price, lookback) > $zero`, with `zero: 0`. Each month, the assets among SPY, TLT, GLD, USO, EURUSD and BTC-USD whose return over the last 252 weekday bars is above zero are held, weighted inverse to their volatility over the last 252 bars and scaled to a gross of 1. With none above zero, the book is in bills. `family: time-series-momentum`. Benchmark: 1/N of the six.

## The result expected, and what refutes it

Expected: a time in market below 1.0, a net Sharpe ratio above `time-series-momentum-long-only`'s +0.42, and a drawdown shallower than its −47.8%.

Refuted if the net Sharpe ratio is at or below +0.42, or the drawdown is −47.8% or deeper.

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-long-trend --family`, on Yahoo's prices (Coinbase Exchange's for BTC-USD, #1701) from 1994-02-02 to 2026-12-03 (9,665 periods), with idle cash at the three-month bill rate, FX carry and UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.705 against the level 0.95, over the family's 14 trials. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.000107 a period.

| Metric | This trial, net | `time-series-momentum-long-only`, net | Buy and hold (SPY only until the others list, #1184) | 1/N, from each listing |
| --- | --- | --- | --- | --- |
| Total | +993.0% | +887.0% | +1,826.3% | |
| A year | +7.6% | +7.2% | +9.4% | +9.0% |
| Volatility | 13.2% | 12.4% | 16.7% | |
| Sharpe ratio | +0.43 | +0.42 | +0.47 | +0.66 |
| Max drawdown | −37.9% | −47.8% | −49.4% | −46.7% |

Time in market was 91.3%, against 100% for `time-series-momentum-long-only`, and the mean gross exposure was 91.2%. With `side: long`, the held assets share the whole book, so the gross is 1 in each month that holds anything. Costs came to 112.9% of capital, 30% of the Sharpe ratio before costs, within Carver's limit of a third. Turnover was 1.16% a rebalance, against 0.16% for the unfiltered book. Capital efficiency was 0.062.

**After the source.** Huang, Li, Wang and Zhou was published in 2020. Before 2021 the net Sharpe ratio was 0.74 against the benchmark's 0.60. After it, 0.28 against 0.77, over 2,163 periods: the edge didn't hold after the source.

**The thesis held, narrowly.** It named a net Sharpe ratio at or below +0.42, or a drawdown of −47.8% or deeper, as refutations. The filter lifted the Sharpe ratio by less than 0.01, to +0.43, and cut the drawdown by ten points, to −37.9%. It paid for that in costs: the filter moves assets in and out, so turnover rose sevenfold. The book still trails buy and hold and 1/N on Sharpe ratio, and its mean excess over the benchmark is negative. So the rule that `time-series-momentum-long-only`'s write-up describes is rejected too, as the unfiltered book was.

## What it did without

- **A full 1/N column before each listing.** The buy-and-hold column holds only SPY until the others list (#1184).
- **Equal risk per asset.** With `side: long`, the held assets share the whole book, so a month with few uptrends concentrates the risk. `time-series-momentum-long-capped-trend` caps each share.

## Literature issues opened

None. Its sources are reviewed already.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +7.48% | +7.48% |
| Sharpe ratio, net | +0.424 | +0.423 |
| Maximum drawdown | -38.0% | -38.0% |
| Costs, of capital | 106.2% | 106.5% |
| Deflated Sharpe ratio | 0.307 | 0.304 |

The verdict does not change.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +7.48% | +7.50% |
| Sharpe ratio, net | +0.423 | +0.425 |
| Maximum drawdown | -38.0% | -38.0% |
| Costs, of capital | 106.5% | 100.2% |
| Deflated Sharpe ratio | 0.304 | 0.307 |

The verdict does not change.
