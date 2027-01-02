# Time-series momentum with ETFs and year-long volatility weights

Draw `draw-1202033539`: a revise draw for `time-series-momentum` (monthly, a strategy that holds crypto). It is a new trial in that family. `time-series-momentum` and `time-series-momentum-etf` stay published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Time-series momentum improves when volatility weights use a year of data in place of 63 days.
- **Rule:** Each month, hold each of SPY, TLT, GLD, USO, EURUSD and BTC-USD long if its 252-day return is positive, else short, weighted by 252-day inverse volatility.
- **Result:** Sharpe +0.32 against the benchmark's +0.53 from 1994 to 2026, with a drawdown of 30% against 78%; rejected.

## What failed so far

- `time-series-momentum` (GC and CL futures): costs took 59% of its Sharpe ratio, and its net Sharpe ratio was 0.45.
- `time-series-momentum-etf` (GLD and USO in their place, draw-1202023642): costs fell to 35% of the Sharpe ratio, still over the trading-speed check's limit of a third, and the net Sharpe ratio rose to 0.47. Both trail 1/N, which BTC-USD's rise dominates.

## The claim

Much of the turnover left is the volatility weights, not the trend signs. Each month the weights are inverse to each asset's volatility over the last 63 bars, and BTC-USD's volatility swings most, so its share of the book moves most from month to month. Measuring volatility over 252 bars makes the weights steadier, which cuts costs to under a third of the Sharpe ratio without weakening the signal.

## The mechanism

Volatility clusters over weeks and months, but its level over a year moves slowly. A 252-bar window still sizes each asset to about the same risk, but it ignores most of the short bursts that a 63-bar window chases. The trend sign, from the same 252-bar return, is unchanged. So the book trades mostly when a trend flips, not when a quarter's volatility does.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`. They size by an ex-ante volatility estimate, an exponentially weighted one with a centre of mass of 60 days.
- Carver, *Systematic Trading*, reviewed in `docs/literature/systematic-trading-carver.md`: costs should be counted in Sharpe ratio units, with a ceiling of 0.13 a year. The harness's `trading speed` check fails when costs take more than a third of the Sharpe ratio before costs.

## The exact rule

`time-series-momentum-etf`'s rule with one value changed: `vol_window: 252` in place of 63. Tickers SPY, TLT, GLD, USO, EURUSD and BTC-USD; monthly; each asset long if its 252-weekday-bar return is above zero and short if below; weights inverse to volatility over `vol_window` bars; gross 1. The benchmark is 1/N of the six. The rule's shape is unchanged, so it is a trial in the same family.

## The result expected, and what refutes it

Expected: costs at or under a third of the Sharpe ratio, and a net Sharpe ratio at or above `time-series-momentum-etf`'s 0.47.

Refuted if costs still take more than a third of the Sharpe ratio, or the net Sharpe ratio falls below 0.47.

## The result

The test: `scripts/backtest.py time-series-momentum-slow-weights`, on Yahoo's prices from 1993-02-01 to 2026-12-02 (10,007 periods), on the same scratch store as `time-series-momentum-etf`, with idle cash at the three-month bill rate and FX carry from FRED. Tax isn't applied, because the rules here don't cover shorts.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.997, and StepM rejects a zero alpha. The excess over 1/N is still negative, so it isn't a paper trade.

| Metric | This revision, net | `time-series-momentum-etf`, net |
| --- | --- | --- |
| Total | +485.5% | +452.0% |
| A year | +5.4% | +5.2% |
| Volatility | 12.5% | 12.5% |
| Sharpe ratio | +0.48 | +0.47 |
| Max drawdown | −32.9% | −31.8% |
| Costs, a share of capital | 102.3% | 107.8% |
| Turnover a rebalance | 1.15% | 1.23% |
| Costs' share of the Sharpe ratio | 33%, over a third | 35% |

**The thesis did not hold.** It named costs over a third of the Sharpe ratio as a refutation, and the check still reports them over the limit, at 33% rounded. The year-long window cut turnover by about 6% and costs by about 5%, and lifted the net Sharpe ratio from 0.47 to 0.48. So the volatility weights were a small part of the turnover, not most of it, as the claim said. What makes up the rest wasn't measured. The trend signs flipping, and the monthly return of the drifted weights to target, are the likely parts.

## What it did without

- **Tax on shorts.** The tax rules here don't cover short positions.
- **BTC in the benchmark.** 1/N holds BTC-USD from 2014, which keeps the excess over it negative for any diversified rule.

## Literature issues opened

None. Its sources are reviewed already.

**Note (2026-12-02, #1217).** `time-series-momentum-long-capped` (draw-1202093335) became the seventh trial in the `time-series-momentum` family. Rerun with the family's 7 trials, this unit's deflated Sharpe ratio fell under the level, and its verdict changed from candidate to rejected. Its returns didn't change.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +5.77% | +5.77% |
| Sharpe ratio, net | +0.322 | +0.322 |
| Maximum drawdown | -30.1% | -30.1% |
| Costs, of capital | 53.0% | 53.2% |
| Deflated Sharpe ratio | 0.115 | 0.113 |

The verdict does not change.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +5.77% | +5.80% |
| Sharpe ratio, net | +0.322 | +0.325 |
| Maximum drawdown | -30.1% | -30.1% |
| Costs, of capital | 53.2% | 48.2% |
| Deflated Sharpe ratio | 0.113 | 0.116 |

The verdict does not change.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from +5.80% to +5.72%, and the daily Sharpe ratio over bills went from +0.325 to +0.319. The figures above, other than those in the summary, are from earlier runs.
