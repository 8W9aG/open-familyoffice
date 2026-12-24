# WDC gross-profitability cycle timing

## In brief

- **Claim:** Holding `WDC` quarterly only when point-in-time `sec-xbrl` gross profitability is positive and rising improves risk-adjusted returns.
- **Rule:** Hold `WDC` quarterly when `(revenue - cogs) / assets` is positive and exceeds its prior filing, else bills.
- **Result:** Beat `WDC` on return (+36.69%/yr vs. +34.46%/yr) and Sharpe (+0.803 vs. +0.753) from 2019 to 2026 (DSR 0.984); candidate.

## Thesis

- **Claim:** Computing point-in-time gross profitability `(revenue - cogs) / assets` from `sec-xbrl` and holding `WDC` only when it is positive and expanding captures nearline HDD operating leverage while stepping out during margin compression.
- **Mechanism:** Novy-Marx (2011, 2013) shows gross profitability predicts returns cleanly without accounting noise, and Brav, Jiang, Partnoy, and Thomas (2008) document lasting operating-margin improvements after activist restructuring.
- **Sources:** Novy-Marx (2013) (`docs/literature/gross-profitability-premium.md`), Brav, Jiang, Partnoy, and Thomas (2008) (`docs/literature/hedge-fund-activism-governance.md`), and `docs/tickers/WDC.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py WDC` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Quarterly rebalance on `WDC`. Hold `WDC` 100% long when `(revenue - cogs) / assets > 0` and exceeds its prior filing in `sec-xbrl`, else three-month Treasury bills.
- **Expected and refuting result:** Expected to pass DSR and outperform buy-and-hold `WDC` on risk-adjusted return. Refuted if filing lags cause late entries and fail DSR.

## Result

- **Outcome (`candidate`, DSR 0.984, StepM not passed):** Over 2019-10-02 to 2026-12-21 (1,815 bars, 1,311 in market, 72.2% time in market), the rule returned **+36.69%/yr** net of costs and before UK tax at 47.9% volatility (**Sharpe +0.803**, Sortino +1.23, max drawdown **−65.0%**) against `WDC`'s +34.46%/yr at 56.2% volatility (Sharpe +0.753, max drawdown −65.0%).
- **Thesis evaluation:** Held. This was the only rule in the ten-strategy suite to beat buy-and-hold `WDC` on both compound annual return (+2.23%/yr) and Sharpe (+0.050) while cutting volatility by 8.3 percentage points with near-zero turnover, though unscaled 100% sizing still took a −65.0% drawdown.
