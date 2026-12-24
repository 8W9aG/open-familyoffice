# WDC HDD duopoly relative strength against STX

## In brief

- **Claim:** Holding volatility-managed `WDC` only when it leads duopoly rival `STX` improves risk-adjusted control over buy-and-hold `WDC`.
- **Rule:** Hold `WDC` weekly at 25% target volatility when its 63-day return is positive and beats `STX`, else bills.
- **Result:** Sharpe +0.315 against `WDC`'s +0.586 from 2003 to 2026, cutting drawdown to 45.6% against 75.2% (DSR 0.938); rejected.

## Thesis

- **Claim:** Conditioning 25% volatility-targeted `WDC` exposure on positive 63-day return and relative strength over HDD duopoly rival `STX` captures multi-quarter product and focus leadership while stepping into bills during downturns.
- **Mechanism:** Hou and Robinson (2006) show concentrated industries exhibit distinct pricing-power cycles, while Berger and Ofek (1995) and Daley, Mehrotra, and Sivakumar (1997) link corporate focus to valuation re-ratings.
- **Sources:** Hou and Robinson (2006) (`docs/literature/industry-concentration-returns.md`), Berger and Ofek (1995) (`docs/literature/diversification-discount-firm-value.md`), Daley, Mehrotra, and Sivakumar (1997) (`docs/literature/corporate-focus-spinoffs.md`), and `docs/tickers/WDC.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py WDC` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `WDC`. Hold `WDC` scaled to 25% annualized volatility (63-day window) when `return(WDC, 63) > 0` and `return(WDC, 63) > return(STX, 63)`, else three-month Treasury bills.
- **Expected and refuting result:** Expected to pass DSR and slash drawdown below buy-and-hold `WDC`. Refuted if whipsaws or conglomerate-era drag leave net DSR below 0.95.

## Result

- **Outcome (`rejected`, DSR 0.938, StepM not passed):** Over 2003-03-18 to 2026-12-21 (5,980 bars, 1,970 in market, 32.9% time in market), the rule returned **+5.42%/yr** net of costs and before UK tax at 14.7% volatility (**Sharpe +0.315**, Sortino +0.45, max drawdown **−45.6%**) against `WDC`'s +20.04%/yr at 48.6% volatility (Sharpe +0.586, max drawdown −75.2%).
- **Thesis evaluation:** Refuted on the statistical gate (DSR 0.938 vs. 0.95), though it still beat short-term duopoly reversion (`wdc-stx-cointegration-reversion`, +0.269 Sharpe) and passed the 50% drawdown cap. Contrast with `stx-wdc-duopoly-spread` (`candidate`, +0.395 Sharpe, −31.4% DD) highlights `WDC`'s 2016–2024 conglomerate drag before the SanDisk spin-off.
