# Time-series momentum, long only, with each asset capped at a third

Draw `draw-1202093335`: a revise draw for `time-series-momentum-long-only` (monthly), in the `time-series-momentum` family. Every earlier unit stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Long-only trend following improves when no asset holds more than a third of the book.
- **Rule:** Each month, hold all six assets long, weighted by inverse volatility and capped at a third: the spec lacks the trend filter described (#1870).
- **Result:** Sharpe +0.51 against the benchmark's +0.53 from 1994 to 2026, with a drawdown of 22% against 78%; rejected.

## What failed in `time-series-momentum-long-only`

It holds those of SPY, TLT, GLD, USO, EURUSD and BTC-USD whose 12-month return is positive, weighted inverse to their volatility and scaled to a gross of 1. It is a candidate (net Sharpe ratio 0.64, DSR 0.997 over 6 trials), but:

- **Its drawdown was −47.8%**, deeper than the signed rule's −32.9%. It ran from 2000-03-24 to 2002-10-09, when SPY was the only one of the six trading, so the long-only book held all of it in SPY.
- **Its write-up names the cause in general:** with `side: long`, the held assets share the whole book, so a month with few uptrends concentrates the risk.
- **Its mean excess over the benchmark is still negative.**

## The claim

Capping each asset's share at a third keeps the book from concentrating when few assets trend up, with the rest of the book in bills. This cuts the drawdown well below −47.8% and keeps the net Sharpe ratio at or near 0.64.

## The mechanism

Time-series momentum sizes each asset on its own: in Moskowitz, Ooi and Pedersen, each position is scaled to its own risk, not to a share of what is left. `side: long` without a cap breaks that, so the book's risk rises exactly when trends are scarce, which is often when markets turn. A cap restores a ceiling on each asset's share. With six assets, a third binds only when two or fewer are held, so the cap changes little in most months.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`, for dropping the shorts.
- `time-series-momentum-long-only`'s run.

## The exact rule

`time-series-momentum-long-only`'s rule with one addition: `cap: third`, with `third: 0.3333`. Each month, those of the six assets with a positive 252-weekday-bar return are weighted inverse to their 252-bar volatility, scaled to a gross of 1, and each share is capped at a third, with the rest in bills. `family: time-series-momentum`. Benchmark: 1/N of the six.

## The result expected, and what refutes it

Expected: a maximum drawdown no deeper than the signed rule's −32.9%, and a net Sharpe ratio of at least 0.60.

Refuted if the drawdown is deeper than −32.9%, or the net Sharpe ratio is below 0.60, or the deflated Sharpe ratio, over the family's trials, is below the harness's level.

## The result

**Note, 2026-12-04 (#1870): this backtest didn't test the rule that this write-up describes.** The spec has `side: long` with no `top` and no `when`, and `weights: inverse_volatility` doesn't read the score. So the backtest held all six assets every month, weighted inverse to their volatility over the last 252 bars and capped at a third, whatever the sign of their 252-day return: time in market 1.0, mean gross exposure 80.7% (`backtests/time-series-momentum-long-capped.json`). The rule as described, with the trend filter, is the new trial `time-series-momentum-long-capped-trend`. This spec and its record stay unchanged.

The test: `scripts/backtest.py time-series-momentum-long-capped`, on Yahoo's prices from 1993-02-01 to 2026-12-02 (10,007 periods), with idle cash at the three-month bill rate, FX carry and UK tax.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/time-series-momentum-long-capped.json`) has a DSR of 0.948, against 1.000 before. The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text below is from the run before the change.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, over the family's 7 trials (#1217). StepM rejects a zero alpha. The mean excess over the benchmark after costs and tax is −0.000168 a period, so it isn't a paper trade.

| Metric | This revision, net | `time-series-momentum-long-only`, net | 1/N, from each listing | Buy and hold (SPY only, #1184) |
| --- | --- | --- | --- | --- |
| A year | +6.4% | +7.4% | +9.4% | +10.4% |
| Volatility | 7.4% | 12.2% | | 18.5% |
| Sharpe ratio | +0.88 | +0.64 | +0.69 | +0.62 |
| Max drawdown | −22.7% | −47.8% | −46.7% | −55.4% |

Mean gross exposure was 78.8%. Costs came to 14.9% of capital.

**The thesis held.** It named a drawdown deeper than −32.9%, a net Sharpe ratio below 0.60, or a DSR under the level as refutations, and none applies. The cap more than halved the drawdown, from −47.8% to −22.7%, and lifted the net Sharpe ratio from 0.64 to 0.88, above 1/N's 0.69. The book gave up a point of return a year for it, since it holds bills whenever the cap binds. Its mean excess per period over the benchmark stays negative, so it trails 1/N on mean return while beating it on risk.

**The family's trial count rose to 7**, and the reruns it needs moved three verdicts. `time-series-momentum` (0.955 to 0.901), `time-series-momentum-etf` (0.962 to 0.913) and `time-series-momentum-slow-weights` (0.966 to 0.920) are now rejected. Each new trial in a family raises the bar for all its members, as the DSR intends. `time-series-momentum-long-only` (0.990) and the paper trade `time-series-momentum-long-nofut` (0.999) keep their verdicts.

## What it did without

- **Equal risk per asset.** The cap bounds each share. It doesn't size each asset to its own risk target, as Moskowitz, Ooi and Pedersen do.
- **A full 1/N column before each listing.** The buy-and-hold column holds only SPY until the others list (#1184).

## Literature issues opened

None. Its sources are reviewed already.

**2026-12-03 (#1701):** BTC-USD now takes their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. The Sharpe ratio went from +0.54 to +0.52. The verdict doesn't change: rejected.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +6.20% | +6.20% |
| Sharpe ratio, net | +0.508 | +0.508 |
| Maximum drawdown | -22.2% | -22.2% |
| Costs, of capital | 14.2% | 14.3% |
| Deflated Sharpe ratio | 0.474 | 0.471 |

The verdict does not change.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +6.20% | +6.21% |
| Sharpe ratio, net | +0.508 | +0.509 |
| Maximum drawdown | -22.2% | -22.2% |
| Costs, of capital | 14.3% | 13.4% |
| Deflated Sharpe ratio | 0.471 | 0.473 |

The verdict does not change.
