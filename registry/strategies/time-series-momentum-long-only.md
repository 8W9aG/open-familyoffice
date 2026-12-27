# Time-series momentum, long only, with ETFs and year-long volatility weights

Draw `draw-1202050727`: a revise draw for `time-series-momentum` (monthly, a strategy that holds crypto). It is a new trial in that line of revisions, and every earlier unit stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** The short leg of time-series momentum loses money, so a long-only book does better.
- **Rule:** Each month, hold all of SPY, TLT, GLD, USO, EURUSD and BTC-USD long, weighted by 252-day inverse volatility: the spec lacks the trend filter described (#1870).
- **Result:** Sharpe +0.43 against the benchmark's +0.53 from 1994 to 2026, with a drawdown of 48% against 78%; rejected.

## What failed so far

`time-series-momentum-slow-weights`, the best of the line so far (SPY, TLT, GLD, USO, EURUSD and BTC-USD, `side: sign`, weights inverse to 252-bar volatility), is a candidate. Its record now shows costs at 32% of its Sharpe ratio, within the limit, after #1198 gave these tickers quoted spreads. What still fails is the excess over 1/N: −0.000187 a period, with a net Sharpe ratio of 0.48 against the buy-and-hold column's 0.62. (This said "1/N's 0.62" when the thesis was committed. That column holds only the tickers listed on the first day, #1184.)

## The claim

Its short positions earn nothing and cost money. So the same rule held long only, with each asset in the book when its 12-month return is positive and out when negative, earns more, and comes closer to 1/N.

## The mechanism

Huang, Li, Wang and Zhou (2020) find that time-series momentum's profit comes from its long legs, and that its short legs aren't significant. Assets with a positive risk premium, such as stocks, bonds, gold and BTC over this sample, drift up on average, so a short position fights that drift even after a negative year. Dropping the shorts keeps the trend signal's protection, being out of a falling asset, without paying the premium away.

## The sources

- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`: the long legs earn 0.34% a month for TSM, against short legs that aren't significant.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`.
- `time-series-momentum-long-nofut` is long only too, but it also changed the universe. So it can't say which change helped. This unit changes only the side.

## The exact rule

`time-series-momentum-slow-weights`'s rule with one change: `side: long` in place of `side: sign`. Each month, the assets among SPY, TLT, GLD, USO, EURUSD and BTC-USD whose return over the last 252 weekday bars is above zero are held, weighted inverse to their volatility over the last 252 bars, scaled to a gross of 1. Assets with a negative return are out. With none positive, the book is in bills. Benchmark: 1/N of the six.

With `side: long`, the held assets share the whole book, so when fewer trend up, each holds more. In the signed rule, each asset held a fixed share of the risk.

**A family.** `side` is part of the rule's shape, so this hashes to a new family, and its DSR counts 1 trial (#1217).

## The result expected, and what refutes it

Expected: a higher net Sharpe ratio than `time-series-momentum-slow-weights`'s 0.48, and a mean excess over 1/N closer to zero.

Refuted if the net Sharpe ratio is at or below 0.48, or the deflated Sharpe ratio is below the harness's level.

## The result

**Note, 2026-12-04 (#1870): this backtest didn't test the rule that this write-up describes.** The spec has `side: long` with no `top` and no `when`, and `weights: inverse_volatility` doesn't read the score. So the backtest held all six assets every month, weighted inverse to their volatility over the last 252 bars, whatever the sign of their 252-day return: time in market 1.0, mean gross exposure 99.98% (`backtests/time-series-momentum-long-only.json`). The rule as described, with the trend filter, is the new trial `time-series-momentum-long-trend`. This spec and its record stay unchanged.

The test: `scripts/backtest.py time-series-momentum-long-only`, on Yahoo's prices from 1993-02-01 to 2026-12-02 (10,007 periods), with idle cash at the three-month bill rate, FX carry and UK tax.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/time-series-momentum-long-only.json`) has a DSR of 0.850, against 0.990 before. The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text below is from the run before the change.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, over 1 trial (#1217). StepM rejects a zero alpha. The mean excess over the benchmark after costs and tax is −0.000134 a period, so it isn't a paper trade.

| Metric | This revision, net | `time-series-momentum-slow-weights`, net | Buy and hold (the tickers listed on the first day, #1184) |
| --- | --- | --- | --- |
| Total | +1,005.8% | +493.2% | +2,709.1% |
| A year | +7.4% | +5.4% | +10.4% |
| Volatility | 12.2% | 12.5% | 18.5% |
| Sharpe ratio | +0.64 | +0.48 | +0.62 |
| Max drawdown | −47.8% | −32.9% | −55.4% |

Mean gross exposure was 97.4%. Costs came to 21.5% of capital, 7% of the Sharpe ratio before costs, against 32% for the signed rule. Turnover fell from 1.15% to 0.16% a rebalance.

**The thesis held.** It named a net Sharpe ratio at or below 0.48 as a refutation. Dropping the shorts lifted it to 0.64, above the buy-and-hold column's 0.62, and cut costs to 7% of the Sharpe ratio, since the book now mostly holds its winners and seldom flips. The mean excess over the benchmark moved closer to zero, from −0.000187 to −0.000134 a period, but stays negative. The cost of the change is the drawdown: −47.8%, deeper than the signed rule's −32.9%. It ran from 2000-03-24 to 2002-10-09, the fall after the dot-com peak. SPY was the only one of the six trading until TLT listed in July 2002, so the long-only book could hold only SPY or bills, where the signed rule could be short SPY.

## What it did without

- **The family's trial count.** `side` changes the rule's shape, so this is a new family, and its DSR counts 1 trial (#1217).
- **Equal risk per asset.** With `side: long`, the held assets share the whole book, so a month with few uptrends concentrates the risk.
- **A full 1/N column.** The table's buy-and-hold holds only the tickers listed on the first day (#1184).

## Literature issues opened

None. Its sources are reviewed already.

Also corrected in this PR: `time-series-momentum-etf.md` labelled the same buy-and-hold column "1/N of this revision's six" (#1184).

**2026-12-03 (#1701):** BTC-USD now takes their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. The Sharpe ratio went from +0.44 to +0.42. The verdict doesn't change: rejected.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +7.16% | +7.16% |
| Sharpe ratio, net | +0.428 | +0.428 |
| Maximum drawdown | -47.8% | -47.8% |
| Costs, of capital | 18.6% | 18.6% |
| Deflated Sharpe ratio | 0.283 | 0.280 |

The verdict does not change.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +7.16% | +7.16% |
| Sharpe ratio, net | +0.428 | +0.428 |
| Maximum drawdown | -47.8% | -47.8% |
| Costs, of capital | 18.6% | 17.4% |
| Deflated Sharpe ratio | 0.280 | 0.281 |

The verdict does not change.
