# Time-series momentum across six assets, with ETFs in place of continuous futures

Draw `draw-1202023642`: a revise draw for `time-series-momentum` (monthly, a strategy that holds FX). It is a new trial in that family, and `time-series-momentum` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Time-series momentum across six assets fails partly because Yahoo's spliced futures add roll jumps, so use ETFs instead.
- **Rule:** Each month, hold each of SPY, TLT, GLD, USO, EURUSD and BTC-USD long if its 252-day return is positive, else short, weighted by inverse volatility.
- **Result:** Sharpe +0.30 against the benchmark's +0.53 from 1994 to 2026, with a drawdown of 29% against 78%; rejected.

## What failed in `time-series-momentum`

`time-series-momentum` (SPY, TLT, GC, CL, EURUSD and BTC-USD, `side: sign`, inverse-volatility weights, gross 1) is a candidate (DSR 0.996, StepM passes), but:

- **Costs take 59% of its Sharpe ratio** before costs, over Carver's limit of a third (`trading speed`).
- **It trails 1/N** of the same assets: a mean excess of −0.000185 a period, +4.8% a year net against +9.5%.
- **Its gold and oil legs are Yahoo's continuous front months**, which splice contracts with no adjustment (#464). Each roll is a price jump that no one could trade. It enters the returns, the momentum signal and the volatility weights. `time-series-momentum-long-nofut.md` cites a drag of 8.75% a year on Yahoo's futures sleeve.

The two revisions so far each changed several things at once. `time-series-momentum-long-nofut` dropped the shorts, the futures and BTC, and widened the universe, and is a paper trade. `time-series-momentum-futures-long` changed the universe to eight futures. So no test yet isolates the futures series.

## The claim

The original rule, with only its two continuous futures replaced by ETFs that hold the same assets, costs less and earns more after costs. The futures series' roll jumps, not the rule, cause most of its drag.

## The mechanism

An ETF's price already includes its own rolls and fees, so its return is one an investor earned, and it has no splice jump. Without the jumps, the 12-month sign is a cleaner trend signal, and the 63-day volatility behind the weights isn't inflated by roll days. So the rule should flip less often, and its gold and oil legs should be sized on their real risk.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`.
- `time-series-momentum.md`'s run and `time-series-momentum-long-nofut.md`'s analysis of the futures drag.

## The exact rule

- Tickers: SPY, TLT, **GLD** (in place of GC), **USO** (in place of CL, registered in this PR), EURUSD and BTC-USD.
- Everything else is `time-series-momentum`'s: monthly; each asset long if its 252-weekday-bar return is above zero and short if below (`side: sign`); inverse-volatility weights over 63 bars; gross 1.
- Benchmark: the default, 1/N of the same six.

USO starts in April 2006, and GLD in November 2004, so the rule holds those legs only from then. USO carries its own contango cost. That cost is real, and a holder of the futures would have paid it too.

## The result expected, and what refutes it

Expected: costs at or under a third of the Sharpe ratio, a higher net Sharpe ratio than `time-series-momentum`'s 0.45, and a mean excess over 1/N closer to zero.

Refuted if costs still take more than a third of the Sharpe ratio, or the net Sharpe ratio is at or below 0.45. The excess over 1/N may stay negative while BTC dominates 1/N, so that alone doesn't refute the claim about the futures drag.

## The result

The test: `scripts/backtest.py time-series-momentum-etf`, on Yahoo's prices from 1993-02-01 to 2026-12-02 (10,007 periods), with idle cash at the three-month bill rate and FX carry from FRED (#1081, #1130). Tax isn't applied, because the rules here don't cover shorts. `time-series-momentum`'s committed record is from the same code and data (#1164).

**Verdict label: candidate.** The deflated Sharpe ratio is 0.997 against the level 0.95. StepM rejects a zero alpha. The mean excess over 1/N is −0.000194 a period, so it isn't a paper trade.

| Metric | This revision, net | `time-series-momentum`, net | Buy and hold (the tickers listed on the first day, #1184) |
| --- | --- | --- | --- |
| Total | +452.0% | +388.7% | +2,709.1% |
| A year | +5.2% | +4.8% | +10.4% |
| Volatility | 12.5% | 11.9% | 18.5% |
| Sharpe ratio | +0.47 | +0.45 | +0.62 |
| Max drawdown | −31.8% | −26.2% | −55.4% |
| Costs, a share of capital | 107.8% | 261.2% | |
| Costs' share of the Sharpe ratio | 35% | 59% | |

**The thesis held in part, and fails its own test.** Swapping the two continuous futures for ETFs cut the costs by more than half, from 261% to 108% of capital, and their share of the Sharpe ratio from 59% to 35%. The net Sharpe ratio rose from 0.45 to 0.47. So most of the drag was the futures series, as claimed. But the thesis named "costs still over a third of the Sharpe ratio" as a refutation, and 35% is over it. By that test, the thesis is refuted, by two points.

The excess over 1/N stays negative, as the thesis expected while BTC dominates 1/N. Both runs' worst drawdowns span the same years, from a peak in early 2009 to a trough in April 2013, when the trends of 2008 reversed. This revision's is deeper, −31.8% against −26.2%. Which leg makes the difference wasn't measured.

## What it did without

- **USO before 2006 and GLD before 2004.** The rule holds those legs only from then, so the early years run on four assets.
- **Tax on shorts.** The tax rules here don't cover short positions, so the result is before tax.
- **BTC in the benchmark.** 1/N holds BTC-USD from 2014, whose rise makes 1/N hard to beat for any diversified rule.

## Literature issues opened

None. Its sources are reviewed already (`docs/literature/time-series-momentum.md`, `time-series-momentum-is-it-there.md`).

**Correction (2026-12-02).** The table's last column was first labelled "1/N of this revision's six". It is the harness's buy-and-hold run, which holds only the tickers listed on the first day, 1993-02-01, and never adds the others as they list (#1184). The 1/N benchmark that the excess check uses isn't shown in the table.

**Note (2026-12-02, #1217).** `time-series-momentum-long-capped` (draw-1202093335) became the seventh trial in the `time-series-momentum` family. Rerun with the family's 7 trials, this unit's deflated Sharpe ratio fell under the level, and its verdict changed from candidate to rejected. Its returns didn't change.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +5.56% | +5.56% |
| Sharpe ratio, net | +0.306 | +0.306 |
| Maximum drawdown | -29.0% | -29.1% |
| Costs, of capital | 56.7% | 56.9% |
| Deflated Sharpe ratio | 0.098 | 0.097 |

The verdict does not change.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +5.56% | +5.59% |
| Sharpe ratio, net | +0.306 | +0.309 |
| Maximum drawdown | -29.1% | -29.1% |
| Costs, of capital | 56.9% | 52.1% |
| Deflated Sharpe ratio | 0.097 | 0.100 |

The verdict does not change.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from +5.59% to +5.51%, and the daily Sharpe ratio over bills went from +0.309 to +0.303. The figures above, other than those in the summary, are from earlier runs.
