# EUR/USD real exchange-rate level against its five-year mean, with a threshold band

Draw `draw-1209080927`: a revise draw for `eurusd-real-value-band` (`strategies`, `fx`, `quarterly`). It is a new trial in the `fx-five-year-value` family. This thesis is committed before any test.

## In brief

- **Claim:** The euro reverts to its real equilibrium, so holding it only when its real level is 10% from its five-year mean beats bills.
- **Rule:** Each quarter, hold EURUSD long if its real rate is over 10% below its five-year mean, short if over 10% above, else bills.
- **Result:** Sharpe +0.10 and +1.8% a year, against bills' +1.5% a year, from 2009 to 2026, with a drawdown of 11%; rejected.

## The claim

At the start of each quarter, compare the euro's real exchange rate against the US dollar with its mean over the last five years. Hold `EURUSD` long when the real rate is more than **10%** below that mean (the euro is cheap), hold `EURUSD` short when it is more than **10%** above that mean (the euro is rich), and hold three-month US Treasury bills inside the band.

## What this revision changes, and why

Every unit of the `fx-five-year-value` family measures value as the **change** of the real exchange rate over five years (Asness, Moskowitz and Pedersen 2013). That change is the real rate now against the real rate on one day five years ago. So the signal depends on where the rate was on that one start day. When the start day was itself far from equilibrium, the change shows a misalignment that is not there, or hides one that is.

`eurusd-real-value-band` added the ±10% band of inaction from Taylor, Peel and Sarno (2001) and doubled the Sharpe ratio of `eurusd-real-value` (+0.14 to +0.28), but it still earned less than bills (−0.000011 a period) and its DSR was 0.908. Its outer-band spot edge (+0.69% a quarter) was real but noisy (`t = +0.81`).

Taylor, Peel and Sarno model the **deviation of the real-rate level from equilibrium**, not a five-year change. This revision changes only the anchor: the equilibrium is the mean of the real rate over the last five years (1,260 daily bars), not its value on one day five years ago. A mean over 1,260 bars is less sensitive to one start day, so the signal should measure misalignment with less noise. The band (±10%), the sizing, the ticker, the benchmark and the horizon stay the same, so the two trials differ in one thing.

## The mechanism

Goods arbitrage between the euro area and the US pulls the real exchange rate back towards its equilibrium level, but only when the misalignment is large enough to pay for transport costs, tariffs and sticky prices (Taylor, Peel and Sarno 2001). Inside the band, the real rate is close to a random walk. Outside it, trade flows and long-horizon investors who buy the cheap currency push the rate back. The loser is the momentum or flow-driven holder who keeps buying the expensive currency at the top of a long real appreciation.

## The sources

- Taylor, M. P., Peel, D. A. and Sarno, L. (2001). Nonlinear mean-reversion in real exchange rates: toward a solution to the purchasing power parity puzzles. *International Economic Review*, 42(4), 1015–1042. Published 2001. The sample end is not stated here, because only its citation and abstract were read (#1241 is open for a full review). So the spec gives `published: 2001` and no `sample_end`.
- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance*, 68(3), 929–985 (`docs/literature/value-momentum-everywhere.md`): the five-year change of the real rate that this revision replaces.
- `eurusd-real-value-band` and `eurusd-real-value` in this registry: the earlier trials on the same pair and the same CPI series.

No web search was done for this draw: the sources above are already in the registry.

## The exact rule

- Ticker: `EURUSD` (Yahoo Finance daily bars; positions earn the FRED EUR–USD short-rate carry, #1081).
- Datasets: `fred` / `CP0000EZ19M086NEST` (euro-area HICP) and `fred` / `CPIAUCSL` (US CPI), each read as it was known at each bar.
- Horizon: `quarterly`. Benchmark: `cash` (three-month bills, `DTB3`).
- Parameters: `window: 1260`, `one: 1`, `upper_band: 0.10`, `lower_band: -0.10`.
- Real rate at each bar: `q = EURUSD × HICP / CPI_US`, written as `ratio(ratio(price, series(CPIAUCSL)), ratio($one, series(CP0000EZ19M086NEST)))`.
- Score: `1 − q / mean(q, 1260)`. It is positive when the euro is cheap against its five-year mean real level.
- Condition: `score > 0.10` or `score < −0.10`.
- Sizing: `weights: equal`, `side: sign`: +100% `EURUSD` when the score is above 0.10, −100% when it is below −0.10, else bills.

The parameters are the same round values as `eurusd-real-value-band`. None was tuned.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above `eurusd-real-value-band`'s +0.28, a positive mean excess return over `cash` after costs and carry, and a DSR at or above 0.95 over the family.

Refuted if the mean excess return over `cash` after costs is at or below 0, or if the net Sharpe ratio is not above +0.28. A DSR below 0.95 with a positive excess fails the test of the thesis but would still show the level anchor did better than the change.

## The result

The test: `scripts/backtest.py eurusd-real-level-band`, on Yahoo Finance daily `EURUSD=X` bars and the FRED CPI series as known at each bar, from 2009-01-02 to 2026-12-08 (4,669 periods). Idle cash earns the three-month bill rate (`DTB3`), `EURUSD` positions earn the FRED EUR–USD short-rate carry (#1081), and fills pay IBKR costs. The benchmark is `cash`.

**Verdict label: rejected.** The look-ahead oracle, position, excess after costs and tax (+0.000015 a period over `cash`), competitor, trading speed, FX carry and the after-the-source check passed. The **deflated Sharpe ratio** (DSR 0.345 against 0.95, over the family's 7 trials) and **StepM** failed. The pool-candidate check also failed (717 in-market periods, exposure-null p = 0.143, in-market PSR 0.671).

| Metric | Strategy, net (before tax) | Bills (`DTB3`) | `eurusd-real-value-band` (rerun) |
| --- | --- | --- | --- |
| Total | +37.3% | +30.0% | +30.8% |
| A year | +1.8% | +1.5% | +1.5% |
| Volatility | 3.9% | 0.1% | 6.3% |
| Sharpe ratio | +0.10 | — | +0.04 |
| Max drawdown | −10.3% | 0.0% | −18.8% |

The figures for `eurusd-real-value-band` are from its record as rerun with this family today. They are lower than the figures in its own write-up (Sharpe +0.28), because the harness changed after that run.

**When it held EURUSD.** The level of the real rate was more than 10% from its five-year mean in only two spans, and in both the euro was cheap, so the rule was long:

| Span | Strategy | Bills |
| --- | --- | --- |
| 2015-04-02 to 2017-07-03 | +5.4% | +0.7% |
| 2022-07-04 to 2023-01-03 | +2.7% | +1.7% |

It held `EURUSD` 15% of the time and was never short. All of its excess over bills comes from these two long spans.

**Did the thesis hold?** In part. The mean excess over `cash` after costs and carry is positive, which the earlier trials of this family on `EURUSD` did not achieve. The Sharpe ratio (+0.10) is above the rerun record of `eurusd-real-value-band` (+0.04), and the drawdown is about half as large. But the thesis named +0.28, the figure in that unit's write-up, as the bar, and +0.10 is below it. So the thesis is refuted by its own test. The DSR of 0.345 is far below 0.95. Two episodes in 18 years are too few to tell a real edge from luck.

## What it did without

- **A longer sample.** The anchor needs 1,260 bars of `EURUSD`, which Yahoo gives from December 2003, so the test starts in 2009. FRED's `DEXUSEU` starts in 1999, but the grammar can't yet combine a daily series and a monthly series in a node that reads only series, so it can't stand in for the price here.
- **A measured equilibrium.** A five-year mean is a moving anchor: after a long trend, the mean follows the rate, and a misalignment shrinks without any reversion. Published purchasing-power-parity rates (such as the OECD's) would give a fixed anchor. They are listed under `wanted`.
- **A cross-section.** One pair gives two episodes. The G10 trials of this family (`fx-g10-value-band`, `fx-g10-value-carry-agree`) use the five-year change, not the level.

## Literature issues opened

None. Taylor, Peel and Sarno (2001) is already open as #1241, and Asness, Moskowitz and Pedersen (2013) is reviewed in `docs/literature/value-momentum-everywhere.md`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.86% | +1.86% |
| Sharpe ratio, net | +0.113 | +0.113 |
| Maximum drawdown | -10.3% | -10.3% |
| Costs, of capital | 0.0% | 0.0% |
| Deflated Sharpe ratio | 0.278 | 0.277 |

The verdict does not change.
