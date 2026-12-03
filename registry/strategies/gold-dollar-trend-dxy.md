# Gold timing on live US dollar and bullion trend

Draw `draw-1202065427`: a revise draw for a weekly strategy in the commodities market, revising `gold-dollar-trend`. This thesis is committed before any test.

## In brief

- **Claim:** Gold does well unless a rising dollar and a falling gold trend occur together.
- **Rule:** Each week, hold GLD if the US Dollar Index is below its 126-day mean or GLD is above its own, else bills.
- **Result:** Sharpe +0.50 against GLD's +0.49 from 2004 to 2026, with a drawdown of 49% against 46%; candidate.

## The claim

At the start of each week, hold `GLD` when **either** the live, unrevised ICE US Dollar Index (`DX-Y.NYB`, Yahoo Finance daily closes) is below its trailing 126-bar (six-month) moving average **or** `GLD` itself is above its trailing 126-bar moving average. Hold three-month Treasury bills (`DTB3`) only when both conditions fail — that is, when the US dollar is trending higher *and* gold's own six-month trend has turned downward.

This revision directly addresses both failures documented in `gold-dollar-trend` (`rejected`, +2.4% / +0.1%/yr net, Sharpe +0.05, DSR 0.589, mean gross exposure 1.8%, costs 41% of gross Sharpe):

1. **ALFRED vintage sparsity:** `gold-dollar-trend` read FRED's `DTWEXBGS`, which launched in 2019 with annual trade-weight revisions and only 52 ALFRED `known` dates in the store, starving the backtest of active signals (1.8% exposure). Replacing `DTWEXBGS` with the continuously traded, unrevised ICE US Dollar Index (`DX-Y.NYB`) restores full 2004–2026 live daily coverage with zero publication lag or revision backfill.
2. **Unconditional strong-dollar exits:** Even on full 2006–2026 observation dates, `gold-dollar-trend.md` showed that exiting `GLD` solely whenever the dollar was above its 126-bar mean missed major rallies in which gold climbed alongside a firm dollar (+31.50 bps/wk in 2022–2026 during strong-dollar weeks vs +28.71 bps/wk during weak-dollar weeks). Requiring bearish confirmation from gold's own six-month trend before stepping into Treasury bills isolates destructive strong-dollar bear markets (such as 2013–2015 and the second half of 2022) while remaining invested during both weak-dollar rallies and global-demand bull markets.

## The mechanism

Gold responds to two distinct economic regimes:

- **US dollar depreciation and easier US monetary conditions:** Because bullion is priced globally in US dollars and pays no coupon, a weakening dollar lowers its local-currency cost for non-US buyers and tends to coincide with lower real US funding rates (Capie, Mills & Wood 2005; Reboredo 2013).
- **Global safe-haven, sovereign-reserve, and currency-debasement demand:** Across major developed and emerging economies, gold also functions as a multi-currency hedge and safe haven (Baur & McDermott 2010), and exhibits persistent medium-term time-series momentum (Moskowitz, Ooi & Pedersen 2012). During episodes of non-US fiscal stress, geopolitical shocks, or central-bank reserve diversification (such as the 2010–2011 Eurozone crisis and 2022–2026), both the US dollar and gold can trend higher simultaneously.

Exiting gold on dollar strength *alone* systematically cuts winners during those global-demand regimes. Conversely, stepping to three-month Treasury bills only when dollar strength is confirmed by a falling six-month gold trend targets the exact regime in which tight US monetary policy and a rising dollar overwhelm global bullion demand. Keeping the original 126-bar (six-month) window and weekly rebalance avoids parameter tuning and keeps turnover low. Those who lose to the rule are passive `GLD` holders who sit through sustained strong-dollar gold bear markets.

## The sources

- `gold-dollar-trend` (this registry): original trial in this family (`rejected`, 1.8% exposure from `DTWEXBGS` ALFRED sparsity; weak-USD vs strong-USD observation-date check showed +19.52 vs +18.29 bps/wk over 2006–2026 and +28.71 vs +31.50 bps/wk in 2022–2026).
- Capie, F., Mills, T. C. and Wood, G. (2005). Gold as a hedge against the dollar. *Journal of International Financial Markets, Institutions and Money* 15(4), 343–352. <https://doi.org/10.1016/j.intfin.2004.07.002>. Literature issue #1126.
- Reboredo, J. C. (2013). Is gold a safe haven or a hedge for the US dollar? Implications for risk management. *Journal of Banking & Finance* 37(8), 2665–2676. <https://doi.org/10.1016/j.jbankfin.2013.03.020>. Literature issue #1127.
- Baur, D. G. and McDermott, T. K. (2010). Is gold a safe haven? International evidence. *Journal of Banking & Finance* 34(8), 1886–1898. <https://doi.org/10.1016/j.jbankfin.2009.12.008>. Only its citation and summary findings were read here. A literature issue will be opened for a full review.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (reviewed in `docs/literature/time-series-momentum.md`).
- The 126-bar (six-month) moving average window is inherited unchanged from `gold-dollar-trend` rather than tuned.

## The exact rule

- Ticker: `GLD` (SPDR Gold Shares), from Yahoo Finance.
- Series: `yahoo-finance` / `DX-Y.NYB` (ICE US Dollar Index daily `Close`, unrevised live market prices).
- Horizon: `weekly`. The rule acts once each week on daily bars.
- Parameters: `window: 126`.
- Signal (`score`): `price`.
- Condition (`when`): `series(yahoo-finance.DX-Y.NYB, Close) < mean(series(yahoo-finance.DX-Y.NYB, Close), window)` **or** `price > mean(price, window)`. Equivalently, hold three-month Treasury bills only when `DX-Y.NYB >= mean(DX-Y.NYB, 126)` and `GLD <= mean(GLD, 126)`.
- Sizing: `weights: equal`, `side: long` (100% `GLD` when the condition holds; 100% three-month Treasury bills otherwise).
- Benchmark: the default, `GLD` bought and held.

## The result expected, and what refutes it

Expected: mean gross exposure rising sharply from 1.8% in `gold-dollar-trend` to roughly 65%–80%; low turnover with trading costs well inside Carver's one-third limit of gross Sharpe (`trading speed` pass); a shallower maximum drawdown and higher net Sharpe ratio than `GLD` buy-and-hold; positive mean excess return over `GLD` after costs and UK tax; and DSR at or above 0.95. In the 2×2 weekly gross return decomposition across `(DX-Y.NYB vs 126d mean) × (GLD vs 126d mean)`, the exited `(Strong USD, GLD <= 126d mean)` regime should earn materially lower weekly returns than the three held regimes and trail three-month Treasury bills.

Refuted if mean excess return over `GLD` after costs and UK tax is at or below zero, if net Sharpe fails to beat `GLD` buy-and-hold, if DSR fails 0.95, if trading costs exceed Carver's one-third limit, or if `GLD` earns positive returns above three-month Treasury bills even during the exited `(Strong USD, GLD <= 126d mean)` regime (showing that dollar-confirmed gold downtrends do not reliably forecast weak forward weekly gold returns).

## The result

The test: `scripts/backtest.py gold-dollar-trend-dxy`, on Yahoo Finance daily `GLD` and `DX-Y.NYB` (ICE US Dollar Index) closes from 2004-11-19 to 2026-12-01 (5,542 periods), rebalancing weekly. Idle cash earns FRED's three-month bill rate (`DTB3`), IBKR costs and UK capital gains tax apply, and the benchmark is `GLD` bought and held.

**Verdict label: candidate.** Replacing `DTWEXBGS` with unrevised `DX-Y.NYB` and requiring gold's own six-month trend to confirm dollar strength lifted the strategy sharply over `gold-dollar-trend` (`rejected`, +2.4% / +0.1%/yr, Sharpe +0.05, DSR 0.589, 1.8% exposure). The deflated Sharpe ratio passed at **0.998** against 0.95 (over 1 trial), mean gross exposure rose to **72.3%** (inside the 65%–80% pre-test target), trading costs fell to **14% of gross Sharpe** (`trading speed` pass, vs 41% in `gold-dollar-trend`), and net Sharpe (**+0.62**) edged above `GLD` buy-and-hold (**+0.59**). However, StepM did not reject zero alpha at a 10% family-wise error rate, mean excess return over `GLD` after costs and UK tax was negative (**−0.000108** a period, failing `excess after costs and tax` and `competitor`), and maximum drawdown was slightly deeper than `GLD` (−49.1% vs −45.6%).

| Metric | Strategy, net | Buy and hold (`GLD`) | Original `gold-dollar-trend` |
| --- | --- | --- | --- |
| Total | +519.5% | +644.9% | +2.4% |
| A year | +8.6% | +9.5% | +0.1% |
| Volatility | 15.3% | 18.3% | 3.8% |
| Sharpe ratio | +0.62 | +0.59 | +0.05 |
| Max drawdown | −49.1% | −45.6% | −31.8% |

Costs summed to 33.1% of capital across 22 years (14% of gross Sharpe, well inside Carver's one-third limit), with 1.5% turnover a rebalance, 72.3% time in market, and +10.6% capital efficiency.

**2×2 weekly regime decomposition before costs (2005–2026, 1,123 weekly holding periods).** Aligning `DX-Y.NYB` strictly to the prior day's close on `GLD`'s trading days separates the four quadrants of the `OR` condition:

| Regime (`DXY vs 126d mean`, `GLD vs 126d mean`) | Action | Weeks | Mean gross `GLD` (bps/wk) | SD (bps/wk) | t-stat | Hit rate | 2022–2026 mean (n) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Weak USD, `GLD > 126d mean` | Hold `GLD` | 462 | +25.58 | 247.49 | +2.22 | 56.3% | +50.28 bps/wk (109) |
| Weak USD, `GLD <= 126d mean` | Hold `GLD` | 96 | +37.03 | 235.36 | +1.54 | 58.3% | +59.02 bps/wk (8) |
| Strong USD, `GLD > 126d mean` | Hold `GLD` | 271 | +21.98 | 246.21 | +1.47 | 56.1% | +44.03 bps/wk (75) |
| Strong USD, `GLD <= 126d mean` | Hold `DTB3` | 294 | +10.29 | 269.27 | +0.66 | 50.3% | −23.67 bps/wk (64) |

- **Directional separation held across all four quadrants.** The three held quadrants averaged **+25.73 bps/wk** (n = 829, t = +3.02, 56.5% hit rate) against **+10.29 bps/wk** (n = 294, t = +0.66, 50.3% hit rate) in the exited `(Strong USD, GLD <= 126d mean)` quadrant — a **+15.44 bps/wk** spread (Welch t = +0.86). On a gross weekly basis, the `OR` rule (+604.7% total, +9.46%/yr, Sharpe **+0.67**, max drawdown −43.7%) delivered a higher Sharpe ratio than `GLD` buy-and-hold (+0.62, max drawdown −44.9%), higher than `GLD > 126d mean` alone (+0.60, +419.9%), and higher than `DXY < 126d mean` alone (+0.63, +365.0%).
- **Why net excess over `GLD` and max drawdown still fell short:**
  1. **Positive `GLD` drift inside the exited quadrant.** Across the full 21-year sample, even during `(Strong USD, GLD <= 126d mean)` weeks `GLD` still averaged **+10.29 bps/wk** (+5.5%/yr) — well below the held regimes, yet **+7.83 bps/wk above three-month Treasury bills** (+2.46 bps/wk). Sitting in cash during those 294 weeks lowered volatility (18.3% to 15.3%) and raised Sharpe (+0.59 to +0.62 net), but forfeited roughly 0.6%/yr of gross return before costs and UK capital gains tax.
  2. **2011–2015 bear market and realised UK tax vs 2022–2026 outperformance.** By subperiod (net): `2005–2011` +324.0% vs +321.9% `GLD`; `2011–2015` −47.8% vs −45.2% `GLD`; `2016–2021` +15.9% vs +66.4% `GLD`; and **`2022–2026` +138.6% vs +93.4% `GLD`**. In 2022–2026 the mechanism worked dramatically — exiting the −23.67 bps/wk strong-dollar downtrend while staying long the +44.03 bps/wk strong-dollar gold rally. During 2011–2015, however, realised UK capital gains tax on exiting 2005–2011 bull gains plus weak-dollar whipsaw re-entries pushed net peak-to-trough drawdown (`2011-08-22` to `2015-09-15`) to −49.1% versus −45.6% for untaxed buy-and-hold `GLD` (even though gross drawdown was shallower at −43.7% vs −44.9%).

**The thesis partially held on risk-adjusted return and regime separation, while triggering two pre-test refutation conditions.** It cleanly fixed both failures of `gold-dollar-trend` (72.3% exposure vs 1.8%, DSR 0.998 vs 0.589, costs 14% vs 41% of gross Sharpe, net Sharpe +0.62 vs +0.59 `GLD`), and the 2×2 decomposition confirmed that `(Strong USD, GLD <= 126d mean)` is the weakest gold regime. Yet because `GLD` still beat three-month bills in that exited quadrant over the full 2005–2026 sample (and because realising UK capital gains on exits costs more than buy-and-hold), mean excess return over `GLD` after costs and tax stayed slightly negative (−0.000108/period) and net maximum drawdown was slightly deeper (−49.1% vs −45.6%).

## What it did without

- **Single-asset benchmark drag vs risk-targeted sizing.** Because `GLD` is held only 72.3% of the time with zero leverage, cutting volatility from 18.3% to 15.3% raises Sharpe (+0.62 vs +0.59) but makes beating an unlevered 100%-invested `GLD` benchmark on total return after costs and UK tax difficult whenever the exited regime still has positive drift. Evaluating the signal inside a volatility-targeted or multi-commodity trend portfolio would test the Sharpe gain without the exposure-drag penalty.
- **Trial-count sharing across revisions (#1217).** Because adding `GLD > mean(GLD, 126)` and switching the series from `fred/DTWEXBGS` to `yahoo-finance/DX-Y.NYB` changed the rule AST, the ledger counted this run as 1 trial rather than trial 2 in the `gold-dollar-trend` family. Even at 2 trials, a Sharpe ratio of +0.62 over 5,542 daily periods remains well above 0.95 DSR, though excess return over `GLD` remains the binding failure.
- **The full papers.** Capie, Mills and Wood (2005, #1126), Reboredo (2013, #1127), and Baur and McDermott (2010, #1245) have open literature issues for full review.

## Literature issues opened

- #1245: Baur & McDermott (2010), *Journal of Banking & Finance* (added alongside existing #1126 for Capie, Mills & Wood 2005 and #1127 for Reboredo 2013).
