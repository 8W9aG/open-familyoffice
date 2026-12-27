# Time-series momentum, long only and capped at a third, with a trend filter

A new trial in the `time-series-momentum` family, from issue #1870, not from a draw. Every earlier unit stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** The capped long-only trend rule, run with the trend filter that time-series-momentum-long-capped omitted, beats that unfiltered capped book.
- **Rule:** Each month, hold each of the six assets long if its 252-day return is positive, weighted by inverse volatility, capped at a third, else bills.
- **Result:** Sharpe +0.54 against buy and hold's +0.53 from 1994 to 2026, with a drawdown of 19% against 78%; rejected.

## What failed in `time-series-momentum-long-capped`

Its write-up and description say it holds only those of SPY, TLT, GLD, USO, EURUSD and BTC-USD whose 252-day return is above zero, each capped at a third. Its spec has `side: long` with no `top` and no `when`, and `weights: inverse_volatility` doesn't read the score. So its backtest held all six assets every month, with time in market 1.0 (`backtests/time-series-momentum-long-capped.json`). Its mean gross exposure of 80.7% came from the cap alone, mostly before the other five listed. Its recorded net Sharpe ratio is +0.51, with a drawdown of −22.7%, and its verdict is rejected.

## The claim

The capped trend rule that `time-series-momentum-long-capped` describes, run as described, does better than the capped book that its backtest held: a higher net Sharpe ratio, and a drawdown no deeper.

## The mechanism

As for `time-series-momentum-long-trend`: a long-only trend rule moves an asset to bills after a year of losses, and so avoids part of a long fall. The cap at a third keeps the book from concentrating when only one or two assets trend up, so the rest stays in bills.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`. Its sample ends in 2009, and it was published in 2012.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`, for dropping the shorts.
- `time-series-momentum-long-capped`'s run, and `time-series-momentum-long-capped-fx` (#1869), which found the missing filter.

## The exact rule

`time-series-momentum-long-capped`'s spec with one addition: `when: return(price, lookback) > $zero`, with `zero: 0`. Each month, the assets among the six whose return over the last 252 weekday bars is above zero are weighted inverse to their 252-bar volatility, scaled to a gross of 1, and each share is capped at a third (`third: 0.3333`), with the rest in bills. `family: time-series-momentum`. Benchmark: 1/N of the six.

## The result expected, and what refutes it

Expected: a time in market below 1.0, a net Sharpe ratio above `time-series-momentum-long-capped`'s +0.51, and a drawdown no deeper than its −22.7%.

Refuted if the net Sharpe ratio is at or below +0.51, or the drawdown is deeper than −22.7%.

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-long-capped-trend --family`, on Yahoo's prices (Coinbase Exchange's for BTC-USD, #1701) from 1994-02-02 to 2026-12-03 (9,665 periods), with idle cash at the three-month bill rate, FX carry and UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.882 against the level 0.95, over the family's 14 trials. StepM rejects a zero alpha. The mean excess over the benchmark after costs and tax is −0.000139 a period.

| Metric | This trial, net | `time-series-momentum-long-capped`, net | Buy and hold (SPY only until the others list, #1184) | 1/N, from each listing |
| --- | --- | --- | --- | --- |
| Total | +762.1% | +631.4% | +1,826.3% | |
| A year | +6.8% | +6.2% | +9.4% | +9.0% |
| Volatility | 8.1% | 7.5% | 16.7% | |
| Sharpe ratio | +0.54 | +0.51 | +0.47 | +0.66 |
| Max drawdown | −20.7% | −22.7% | −49.4% | −46.7% |

Time in market was 91.3%, against 100% for `time-series-momentum-long-capped`, and the mean gross exposure was 64.9%, against 80.7%. Costs came to 52.3% of capital, 19% of the Sharpe ratio before costs. Turnover was 0.69% a rebalance, against 0.14%. Capital efficiency was 0.067.

**After the source.** Moskowitz, Ooi and Pedersen's sample ends in 2009. Before 2010 the net Sharpe ratio was 1.04 against the benchmark's 0.49. After it, 0.75 against 0.79, over 5,601 periods: the edge over the benchmark didn't hold after the source.

**The thesis held.** It named a net Sharpe ratio at or below +0.51, or a drawdown deeper than −22.7%, as refutations, and neither applies. The filter lifted the Sharpe ratio from +0.51 to +0.54 and cut the drawdown from −22.7% to −20.7%. It beats buy and hold on Sharpe ratio, but not 1/N from each listing, and its mean excess over the benchmark is negative. The DSR, 0.882 over 14 trials, is below the level. So the capped rule that `time-series-momentum-long-capped`'s write-up describes is rejected too, as the unfiltered book was.

## What it did without

- **A full 1/N column before each listing.** The buy-and-hold column holds only SPY until the others list (#1184).
- **Equal risk per asset.** The cap bounds each share. It doesn't size each asset to its own risk target, as Moskowitz, Ooi and Pedersen do.

## Literature issues opened

None. Its sources are reviewed already.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +6.68% | +6.68% |
| Sharpe ratio, net | +0.539 | +0.539 |
| Maximum drawdown | -18.7% | -18.7% |
| Costs, of capital | 48.5% | 48.7% |
| Deflated Sharpe ratio | 0.552 | 0.549 |

The verdict does not change.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +6.68% | +6.70% |
| Sharpe ratio, net | +0.539 | +0.542 |
| Maximum drawdown | -18.7% | -18.7% |
| Costs, of capital | 48.7% | 43.8% |
| Deflated Sharpe ratio | 0.549 | 0.555 |

The verdict does not change.
