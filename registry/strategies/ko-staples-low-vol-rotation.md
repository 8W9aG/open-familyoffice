## In brief

- **Claim:** Selecting the lowest-volatility consumer staples captures the institutional benchmark-constraint anomaly (Baker, Bradley and Wurgler, 2011).
- **Rule:** Monthly, hold the 2 lowest 63-day volatility stocks in `{KO, PEP, PG, CL.N, WMT, MO}` with positive 200-day return at 20% target vol; else bills.
- **Result:** +8.87%/yr, Sharpe +0.318, DD −56.4%, DSR 0.995 over 16,141 days; candidate.

## Thesis

Baker, Bradley and Wurgler (2011) show that low-volatility stocks earn superior risk-adjusted returns because benchmarked managers avoid them. Selecting the two calmest uptrending names among six mega-cap consumer staples tests whether low-volatility sorting works inside an already defensive sector.

## Result

From `1962-11-02` to `2026-12-23` (16,141 trading days), `ko-staples-low-vol-rotation` returned +8.83%/yr at 17.1% volatility (Sharpe +0.316, max drawdown −57.2%, DSR 0.994), earning a `candidate` verdict. Out of sample after 2008, Sharpe reached +0.580. It stayed invested 94.9% of days but lagged the equal-weight `1/N` benchmark (+14.57%/yr, Sharpe +0.603, max drawdown −56.5%) and failed StepM, drawdown, and excess-return checks.

## Caveats

- Inside a homogeneous six-stock staples basket, volatility dispersion is narrow, so sorting by 63-day volatility delivers nearly the same return (+8.83%/yr) and Sharpe (+0.316) as momentum sorting (+9.07%/yr, +0.320).
- Both rotation rules lose to equal-weight `1/N` because rotating out of four long-term compounders gives up diversification and incurs transaction costs.
