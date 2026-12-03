# Gold timing on broad US dollar trend

Draw `draw-1202001858`: an explore draw for a weekly strategy in the commodities market. This thesis is committed before any test.

## In brief

- **Claim:** Holding gold only while the dollar trends down beats holding gold.
- **Rule:** Each week, hold GLD when the broad dollar index is below its 126-day mean, else bills.
- **Result:** Sharpe +0.26 against GLD's +0.49 from 2004 to 2026, with a drawdown of 39% against 46%; rejected.

## The claim

At the start of each week, hold `GLD` when FRED's Nominal Broad US Dollar Index (`DTWEXBGS`, real-time ALFRED vintages) is below its trailing 126-bar (six-month) moving average. Hold three-month Treasury bills (`DTB3`) otherwise. Holding gold only while the trade-weighted dollar trends downward avoids strong-dollar headwinds while keeping turnover low, earning a higher net Sharpe ratio and shallower maximum drawdown than buying and holding `GLD`.

## The mechanism

Capie, Mills and Wood (2005) find that gold historically hedged US dollar depreciation, and Reboredo (2013) documents significant average and tail dependence between gold gains and US dollar declines across major currencies. Because gold is priced globally in US dollars and pays no coupon, a weakening dollar reduces its local-currency cost for non-US buyers and reflects easier US monetary conditions, boosting demand for bullion. A strengthening dollar creates the opposite headwind, as during the 2013–2015 gold bear market.

FRED publishes `DTWEXBGS` weekly (each Monday with the prior week's daily observations), so a weekly rebalance matches its publication cadence cleanly, while a six-month moving average filters out week-to-week FX noise. Those who lose to the rule are passive gold holders who sit through sustained strong-dollar drawdowns.

## The sources

- Capie, F., Mills, T. C. and Wood, G. (2005). Gold as a hedge against the dollar. *Journal of International Financial Markets, Institutions and Money* 15(4), 343–352. <https://doi.org/10.1016/j.intfin.2004.07.002>. Only its citation and summary findings were read here. A literature issue will be opened for a full review.
- Reboredo, J. C. (2013). Is gold a safe haven or a hedge for the US dollar? Implications for risk management. *Journal of Banking & Finance* 37(8), 2665–2676. <https://doi.org/10.1016/j.jbankfin.2013.03.020>. Only its citation and summary findings were read here. A literature issue will be opened for a full review.
- The 126-bar (six-month) moving average window is an un-tuned choice fixed before testing to track medium-term dollar regimes without the high turnover of short windows.

## The exact rule

- Ticker: `GLD` (SPDR Gold Shares), from Yahoo Finance.
- Series: `fred` / `DTWEXBGS` (Nominal Broad US Dollar Index, daily bars starting January 2006, real-time ALFRED vintages).
- Horizon: `weekly`. The rule acts once each week.
- Parameters: `window: 126`.
- Signal (`score`): `price`.
- Condition (`when`): `series(fred.DTWEXBGS) < mean(series(fred.DTWEXBGS), window)`.
- Sizing: `weights: equal`, `side: long` (100% `GLD` when the dollar index is below its trailing 126-bar mean; 100% three-month Treasury bills otherwise).
- Benchmark: the default, `GLD` bought and held.

## The result expected, and what refutes it

Expected: low turnover and trading costs (well under Carver's one-third limit of gross Sharpe), mean gross exposure near 45% to 55%, a shallower maximum drawdown than `GLD`, and a higher net Sharpe ratio than `GLD` buy-and-hold.

Refuted if mean excess return over `GLD` after costs and UK tax is at or below zero, if net Sharpe fails to beat `GLD`, if DSR fails 0.95, or if `GLD` performs as well or better during strong-dollar regimes than during weak-dollar regimes (for instance, during the 2022–2026 rally when gold climbed alongside a firm US dollar).

## The result

The test: `scripts/backtest.py gold-dollar-trend`, on Yahoo Finance daily `GLD` bars and real-time ALFRED vintages of FRED `DTWEXBGS` from 2004-11-19 to 2026-12-01 (5,542 periods), rebalancing weekly. Idle cash earns FRED's three-month bill rate (`DTB3`), and UK tax applies.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.589 against the level 0.95, over 1 trial. StepM does not reject zero alpha at a 10% family-wise error rate. Mean excess return over `GLD` after costs and UK tax is −0.000422 a period.

| Metric | Strategy, net | Buy and hold (`GLD`) |
| --- | --- | --- |
| Total | +2.4% | +644.9% |
| A year | +0.1% | +9.5% |
| Volatility | 3.8% | 18.3% |
| Sharpe ratio | +0.05 | +0.59 |
| Max drawdown | −31.8% | −45.6% |

Mean gross exposure was only 1.8% (1.75%), and turnover was 0.1% a rebalance. Costs summed to 2.8% of capital and took 41% of the tiny gross Sharpe ratio (`trading speed` fail).

**Why exposure was only 1.8% (ALFRED vintage gap, #1102).** Inspecting `fred/DTWEXBGS` in the store showed only 52 unique ALFRED `known` dates (`2019-02-05` to `2026-12-01`): eight annual trade-weight revision dates between 2019 and 2023, and weekly vintages only from February 2026. Under strict ALFRED release-date alignment (#1074, before #1102), `DTWEXBGS` had no public observations before February 2019 and remained stale across most of 2019–2025, starving the backtest of active signals.

**The underlying signal before costs (observation-date check, 2006–2026).** To separate the ALFRED vintage gap from the economic thesis, we also evaluated `DTWEXBGS < mean(DTWEXBGS, 126)` on observation dates lagged seven days for Monday weekly publication across all 1,065 weeks from 2006 to 2026 (noting that historical `DTWEXBGS` levels incorporate revised trade weights):

| Regime (observation dates, 7-day lag) | Weeks | Mean gross `GLD` (bps/wk) | SD (bps/wk) | t-stat | Hit rate |
| --- | --- | --- | --- | --- | --- |
| Full 2006–2026: weak USD (`< 126d mean`) | 535 | +19.52 | 242.89 | +1.86 | 54.58% |
| Full 2006–2026: strong USD (`>= 126d mean`) | 530 | +18.29 | 259.66 | +1.62 | 53.40% |
| 2022–2026: weak USD | 116 | +28.71 | 292.00 | +1.06 | 53.45% |
| 2022–2026: strong USD | 140 | +31.50 | 251.96 | +1.48 | 57.14% |

**The thesis did not hold.** In the harness, ALFRED vintage sparsity left the rule almost entirely in cash (1.8% exposure, +0.1%/yr). Even with full 2006–2026 observation dates, weak-dollar weeks and strong-dollar weeks produced virtually identical weekly `GLD` returns (+19.52 vs +18.29 bps/wk), and in 2022–2026 `GLD` rose faster during strong-dollar regimes (+31.50 vs +28.71 bps/wk). Like `gold-real-yield-12m`, gold's contemporaneous macro hedge against the dollar does not yield a forward weekly timing edge.

## What it did without

- **Pre-2019 ALFRED vintages (#1102).** `DTWEXBGS` launched in 2019 and backfilled 2006–2018 history; annual weight revisions further compressed ALFRED `known` dates before 2026. Once #1102 estimates pre-vintage release dates (or an unrevised FX basket such as `EURUSD` and `USDJPY` is used instead), exposure would rise toward 50%, though the observation-date table above shows the underlying signal still adds only +1.2 bps/wk over strong-dollar weeks.
- **The full papers.** We read only the citations and summary findings of Capie, Mills and Wood (2005) and Reboredo (2013) before testing. #1126 and #1127 ask for full reviews.

## Literature issues opened

- #1126: Capie, Mills & Wood (2005), *Journal of International Financial Markets, Institutions and Money*.
- #1127: Reboredo (2013), *Journal of Banking & Finance*.

## Its family's trials (2026-12-02, #1256)

Its revisions name this unit as their family (#1217), so its deflated Sharpe ratio now counts every trial of the family: 2, with `gold-dollar-trend-dxy`. Its earlier record counted 1. The rule, its data and its Sharpe ratio are unchanged, so the trial count alone moves its DSR, from 0.973 to 0.942, under the level of 0.95. **Its verdict label changes from candidate to rejected.**
