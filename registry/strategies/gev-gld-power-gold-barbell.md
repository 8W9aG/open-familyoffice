## In brief

- **Claim:** Pairing high-beta `GEV` with low-correlation gold (`GLD`, corr 0.154) in a volatility-targeted switch cuts drawdown while preserving real-asset diversification (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `GEV` or `GLD` by 126-day return when its 200-day return is positive, scaled to 15% target vol; else bills.
- **Result:** +7.42%/yr, Sharpe +0.513, DD -35.86%, DSR 0.991 over 5,340 days; candidate.

## Thesis

`GEV` exhibits 54.31% annual volatility and a 1.84 `SPY` beta, yet correlates only 0.154 with `GLD` (`docs/tickers/GEV.md`). Rotating monthly into whichever of `GEV` or `GLD` leads over 126 days—when in a 200-day uptrend—tests whether gold cushions industrial sell-offs without sacrificing long-run Sharpe.

## Result

From `2005-10-04` to `2026-12-24` (5,340 trading days), `gev-gld-power-gold-barbell` returned +7.42%/yr at 12.32% volatility (Sharpe +0.513, Sortino +0.729, max drawdown −35.86%, DSR 0.991), earning a `candidate` verdict. Across 13 trades (68.8% time in market), it achieved the lowest volatility and tightest candidate drawdown (−35.86% vs `1/N` −45.56%), while trailing `1/N` Sharpe (+0.513 vs +0.675; post-2013 OOS +0.518 vs +0.814).

## Caveats

- `GEV` joins only in 2024, so the first 18.5 years reflect `GLD` trend-following alone.
- Fails StepM and exposure null (`p = 0.796`), trailing static `1/N` on Sharpe both full-sample and OOS.
