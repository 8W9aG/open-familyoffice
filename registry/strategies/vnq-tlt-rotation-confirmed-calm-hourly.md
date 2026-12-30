# REITs in a calm that prices confirm, long Treasuries in turbulence, hourly

Draw `draw-1230003837`: a revise draw for [`vnq-tlt-rotation-spy-volatility-hourly`](vnq-tlt-rotation-spy-volatility-hourly.md). This thesis was written before any test of the revision.

## What failed in `vnq-tlt-rotation-spy-volatility-hourly`

That unit holds `VNQ` (US real estate investment trusts) while US stocks are calm. In turbulence it holds `TLT` (long-term Treasuries) if they hedge stocks, and bills if not. It is a `candidate`, with a Sharpe ratio of +0.53 against +0.30. But its thesis was refuted: it claimed a smaller drawdown than the benchmark's, and got 48% against 38%.

The whole drawdown ran from 17 December 2008 to 6 March 2009. The rule calls the market calm when a week's volatility is not above the year's. By 2009 the year held the autumn of 2008, so its volatility was very high. A violent week looked calm beside it. The rule bought `VNQ` and lost 43% in nine weeks.

## The claim

A calm that is measured against a crisis year can be false. A falling price shows that it is false. So a rule that ignores such a calm while `VNQ` is falling has a smaller drawdown than the old rule and than the benchmark, and keeps a higher Sharpe ratio than the benchmark.

## The mechanism

- **The yardstick stretches.** The year's volatility is a fair yardstick in most years. After a crash it is not. The rule can see this, because the year's volatility is then above the five-year volatility.
- **Forced selling shows in the price.** While funds and leveraged owners must still sell, `VNQ` keeps falling below its recent mean, although each week is no worse than the last. When the selling ends, the price goes back above the mean. The buyers who trust the first quiet week lose to those who wait.
- **Why not a plain volatility floor.** `vnq-vol-target-hourly` cuts `VNQ` whenever its volatility is high. It missed most of the recovery of 2009, because volatility was still high then. The price test lets the rule back in while volatility is high, once the fall has stopped.

**What speaks against it.** A price test over a month trades more, and can sell at a low before a rebound. The years after 2020 have a high year's volatility and many short falls, so the test can cost money there.

**Hindsight.** I know that the old rule lost its money early in 2009, and I built this test for that loss. So a smaller drawdown in that window is close to certain, and it is weak evidence. The evidence that counts is what the test does in the other windows where it acts. `VNQ`'s path in those years is also known in outline from its ticker report. A fair count of trials is at least four: the commodity, high-yield and `VNQ` units with this volatility state, and this one. The harness counts two, those in the family.

## The sources

No paper states this rule. These sources bear on it:

- **Moskowitz, Ooi and Pedersen (2012)**, [`docs/literature/time-series-momentum.md`](../../docs/literature/time-series-momentum.md): a market's own past return predicts its next one, over 1 to 12 months. The page also records that the rule lost sharply from March to May 2009, as the crisis ended. That is the risk here too.
- **Harvey et al. (2018)**, [`docs/literature/impact-of-volatility-targeting.md`](../../docs/literature/impact-of-volatility-targeting.md): volatility rises after losses, so less exposure in volatile times works like momentum in stocks and credit. The paper does not test REITs.
- **Baele, Bekaert, Inghelbrecht and Wei (2020)**, [`docs/literature/flights-to-safety.md`](../../docs/literature/flights-to-safety.md): bonds beat stocks on days of flight to safety, which cluster when stocks are under stress.

The direct source is the record of the old unit, which read the data to 2026-12-28. The spec's `source` names it with that `sample_end`, so the backtest has no bar after it.

## What the dependency graph says

Section 4 of [`docs/tickers/VNQ.md`](../../docs/tickers/VNQ.md) and of [`docs/tickers/TLT.md`](../../docs/tickers/TLT.md) say that the latest build has no usable edge for either fund. This rule uses no edge.

## The exact rule

- **Tickers:** `VNQ` and `TLT`, on hourly bars from `alpha-vantage-intraday`. The rule reads `SPY` and never holds it.
- **The volatility state,** unchanged: the volatility of `SPY`'s last 35 hourly returns over that of its last 1,764, less 1. Turbulence starts above 0.25. It ends at or below 0, or when the last bar above 0.25 is 147 bars old.
- **The stretched yardstick,** new: the volatility of `SPY`'s last 1,764 hourly returns is above that of its last 8,820 (five years).
- **The falling price,** new: `VNQ` is falling from when it is more than 3% below the mean of its last 147 bars (a month) until it is back at that mean, or until the last bar past the 3% line is 147 bars old.
- **A false calm** is a calm state with a stretched yardstick and a falling `VNQ`. The rule treats it as turbulence.
- **The book:** `VNQ` at 100% in a true calm. Otherwise `TLT` at 100% if its hourly returns moved against `SPY`'s over the last 147 bars, else bills.
- **Parameters:** `short: 35`, `long: 1764`, `open: 0.25`, `close: 0` and `hold: 147` are the old unit's. `cycle: 8820` is five years of bars. `fall: 0.03` is the line that `vnq-tlt-selloff-cause-hourly` uses for a fall. I run this one version only.
- **Benchmark:** `VNQ` and `TLT` bought and held.

## The result expected, and what refutes it

Expected: a drawdown near 35%, and a Sharpe ratio near the old unit's +0.53.

The thesis is refuted if the largest drawdown is not smaller than both the old unit's and the benchmark's, or if the net Sharpe ratio is at or below the benchmark's. If both hold, but the false calms outside December 2008 to March 2009 did not have a lower return for `VNQ` than for what the rule held in its place, then the mechanism is not supported, and the gain is one repaired event. I expect the check after costs and UK tax to fail, as it did for the old unit.
