# EUR/USD real level against its five-year mean, sized by a smooth transition

Draw `draw-1214002012`: a revise draw for `eurusd-real-level-band` (`strategies`, `fx`, `quarterly`). It is a new trial in the `fx-five-year-value` family. This thesis is committed before any test.

## In brief

- **Claim:** The euro reverts to its real equilibrium faster the further it is from it, so a bet sized by that distance beats bills.
- **Rule:** Each quarter, hold EURUSD long when its real rate is below its five-year mean and short when above, sized by 1 − exp(−(d/0.10)²).
- **Result:** Sharpe +0.23 and +2.3% a year, against bills' +1.5% a year, from 2009 to 2026, with a drawdown of 11%; rejected.

## The claim

At the start of each quarter, compare the euro's real exchange rate against the US dollar with its mean over the last five years, as `eurusd-real-level-band` does. Hold `EURUSD` on the side that bets on a return to that mean: long when the euro is cheap, short when it is rich. Size the position by a smooth function of the misalignment that is 0 at the mean and goes to 1 as the misalignment grows. Keep the rest of the book in three-month US Treasury bills.

## What this revision changes, and why

`eurusd-real-level-band` held `EURUSD` only when the real level was more than 10% from its five-year mean. That gate opened in only two spans in 18 years (2015–2017 and the second half of 2022), so the unit held `EURUSD` 15% of the time. Its excess over bills was positive (+0.000015 a period), but its Sharpe ratio was +0.10 and its DSR 0.345. Two episodes are too few to tell an edge from luck.

The hard band is a simplification of the source. Taylor, Peel and Sarno (2001) fit an exponential smooth-transition autoregression (ESTAR): the speed of reversion is not 0 inside a band and full outside it, but rises smoothly with the squared misalignment, as `1 − exp(−γ d²)`. Near equilibrium the rate is close to a random walk, and the pull grows as the misalignment grows. So this revision takes the transition function itself as the size of the position: a small bet for a small misalignment, close to a full bet for a large one.

This changes one thing. The anchor (the mean of the real level over 1,260 daily bars), the scale of the misalignment (10%, now the width of the transition and no longer a hard line), the ticker, the benchmark and the horizon stay the same. The unit is in the market in many more quarters, so its result rests on more than two episodes.

## The mechanism

Goods arbitrage between the euro area and the US pulls the real exchange rate back towards its equilibrium level. Transport costs, tariffs and sticky prices make that pull weak for a small misalignment and strong for a large one, and differences between goods and traders make the change smooth and not a single line (Taylor, Peel and Sarno 2001). Long-horizon investors who buy the cheap currency add to the pull. The loser is the momentum or flow-driven holder who keeps buying the expensive currency at the top of a long real appreciation.

## The sources

- Taylor, M. P., Peel, D. A. and Sarno, L. (2001). Nonlinear mean-reversion in real exchange rates: toward a solution to the purchasing power parity puzzles. *International Economic Review*, 42(4), 1015–1042. Published 2001. Its sample end isn't stated here, because only its citation and abstract were read (#1241 is open for a full review). So the spec gives `published: 2001` and no `sample_end`. Its estimate of γ wasn't read, so the width of the transition is the family's round 10% and not the paper's estimate.
- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance*, 68(3), 929–985 (`docs/literature/value-momentum-everywhere.md`): the real-rate value measure of this family.
- `eurusd-real-level-band`, `eurusd-real-value-band` and `eurusd-real-value` in this registry: the earlier trials on the same pair and the same CPI series.

No web search was done for this draw: it is an unattended run, and the sources above are already in the registry.

## What the dependency graph says

`EURUSD` has no research report in `docs/tickers/`, so no edge into it is read here. The rule uses no graph edge: its signal is the real exchange rate, a fixed function of the pair's price and the two CPI series.

## The exact rule

- Ticker: `EURUSD` (Yahoo Finance daily bars; positions earn the FRED EUR–USD short-rate carry, #1081).
- Datasets: `fred` / `CP0000EZ19M086NEST` (euro-area HICP) and `fred` / `CPIAUCSL` (US CPI), each read as it was known at each bar.
- Horizon: `quarterly`. Benchmark: `cash` (three-month bills, `DTB3`).
- Parameters: `window: 1260`, `one: 1`, `minus_width_squared: -0.01`.
- Real rate at each bar: `q = EURUSD × HICP / CPI_US`.
- Misalignment: `d = 1 − q / mean(q, 1260)`. It is positive when the euro is cheap against its five-year mean real level.
- Score: `d`. Sizing: `weights: equal`, `side: sign`, so the side is long when `d > 0` and short when `d < 0`.
- Scale: `1 − exp(d² / minus_width_squared) = 1 − exp(−(d / 0.10)²)`. So the position is 22% of the book at a misalignment of 5%, 63% at 10%, 89% at 15% and 98% at 20%. The rest stays in bills.

The width is the round 10% of the earlier trials. None of the values was tuned.

## The result expected, and what refutes it

Expected: a positive mean excess return over `cash` after costs and carry, a net Sharpe ratio above `eurusd-real-level-band`'s +0.10, and more time in the market than its 15%.

Refuted if the mean excess return over `cash` after costs is at or below 0, or if the net Sharpe ratio is not above +0.10. A DSR below 0.95 with a positive excess and a higher Sharpe ratio fails the verdict, but would show that the smooth size did better than the hard band.

## The result

The test: `scripts/backtest.py eurusd-real-level-smooth`, on Yahoo Finance daily `EURUSD=X` bars and the FRED CPI series as known at each bar, from 2009-01-02 to 2026-12-13 (4,671 periods). Idle cash earns the three-month bill rate (`DTB3`), `EURUSD` positions earn the FRED EUR–USD short-rate carry (#1081), and fills pay IBKR costs. The benchmark is `cash`.

**Verdict label: rejected.** The look-ahead oracle, position, excess after costs and tax (+0.000038 a period over `cash`), competitor, trading speed, FX carry and the after-the-source check passed. The **deflated Sharpe ratio** (DSR 0.564 against 0.95, over the family's 9 trials) and **StepM** failed. The pool-candidate check also failed: the exposure null passed (p = 0.001), but the in-market PSR was 0.850 against 0.95.

| Metric | Strategy, net (before tax) | Bills (`DTB3`) | `eurusd-real-level-band` (rerun) |
| --- | --- | --- | --- |
| Total | +52.8% | +30.0% | +39.0% |
| A year | +2.4% | +1.5% | +1.9% |
| Volatility | 4.0% | 0.1% | 3.9% |
| Sharpe ratio | +0.24 | — | +0.11 |
| Max drawdown | −10.5% | 0.0% | −10.3% |

The figures for `eurusd-real-level-band` are from its record as rerun with this family today.

**How it held EURUSD.** The unit had a position in every period, with a mean gross exposure of 28% of the book. Its costs were 0.45% of the book over 18 years and took 1% of its Sharpe ratio, because the size changes slowly with the five-year anchor. Its returns load on no factor (FF5 and momentum R² 0.009).

**Did the thesis hold?** Yes, by its own test. The mean excess over `cash` after costs and carry is positive, and the net Sharpe ratio (+0.24) is above `eurusd-real-level-band`'s +0.10 in its write-up and +0.11 in its rerun, with the same drawdown. The unit is in the market in every quarter, not 15% of them. So the smooth transition did better than the hard band, as Taylor, Peel and Sarno's model says it should. But a Sharpe ratio of +0.24 over 18 years is not distinct from luck after nine trials of the family (DSR 0.564), so the verdict is rejected. Its rerun Sharpe ratio is the second best in the family, after `fx-g10-value-sort` (+0.33).

The source's whole sample comes before this test, which starts in 2009. So the whole test is after the source, and the after-the-source check reads all 4,671 periods.

## What it did without

- **The paper's estimate of γ.** Only the abstract of Taylor, Peel and Sarno (2001) was read (#1241). The width of the transition is the family's round 10%, not the paper's estimate. A different width is a new trial.
- **A longer sample.** The anchor needs 1,260 bars of `EURUSD`, which Yahoo gives from December 2003, so the test starts in 2009.
- **A measured equilibrium.** A five-year mean moves with a long trend, so a misalignment can shrink with no reversion. Published purchasing-power-parity rates would give a fixed anchor. They are listed under `wanted`.
- **A cross-section.** One pair gives one bet at a time. The same smooth size on the G10 pairs, where `fx-g10-value-sort` already does best in the family, is the next trial to try.

## Literature issues opened

None. Taylor, Peel and Sarno (2001) is already open as #1241, and Asness, Moskowitz and Pedersen (2013) is reviewed in `docs/literature/value-momentum-everywhere.md`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.40% | +2.40% |
| Sharpe ratio, net | +0.245 | +0.245 |
| Maximum drawdown | -10.5% | -10.5% |
| Costs, of capital | 0.5% | 0.5% |
| Deflated Sharpe ratio | 0.481 | 0.480 |

The verdict does not change.
