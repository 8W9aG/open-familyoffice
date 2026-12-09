# EUR/USD real exchange-rate level against its five-year mean, with a threshold band

Draw `draw-1209080927`: a revise draw for `eurusd-real-value-band` (`strategies`, `fx`, `quarterly`). It is a new trial in the `fx-five-year-value` family. This thesis is committed before any test.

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
