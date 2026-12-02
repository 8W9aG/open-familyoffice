# Gold timing on live US dollar and bullion trend

Draw `draw-1202065427`: a revise draw for a weekly strategy in the commodities market, revising `gold-dollar-trend`. This thesis is committed before any test.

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
