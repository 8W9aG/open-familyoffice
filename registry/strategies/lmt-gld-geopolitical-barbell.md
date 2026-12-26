## In brief

- **Claim:** Rotating monthly between `LMT` and `GLD` combines two nearly uncorrelated geopolitical hedges (0.036 daily correlation) into one risk-managed trend sleeve (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `LMT` or `GLD` by 126-day return when its 200-day return is positive, scaled to 15% target vol; else bills.
- **Result:** Sharpe +0.41 against +0.30 for 1/N from 1962 to 2026, with a drawdown of 38% against 95%; candidate.

## Thesis

Lockheed Martin and gold respond to geopolitical and fiscal stress through separate channels: sovereign procurement contracts versus monetary reserve demand. With 0.036 daily return correlation, monthly dual momentum tests whether alternating between `LMT` and `GLD` raises Sharpe and suppresses crisis drawdowns.

## Result

From `1962-11-02` to `2026-12-24` (16,141 trading days), `lmt-gld-geopolitical-barbell` returned +9.72%/yr at 13.46% volatility (Sharpe +0.413, max drawdown −37.70%, DSR 1.000), earning a `candidate` verdict and passing StepM. It outperformed `1/N` on full-sample Sharpe (+0.413 vs +0.296), cut maximum drawdown by 57.6 percentage points (−37.70% vs −95.31%), and posted strong post-2013 OOS performance (+0.773 vs +0.866 for `1/N`).

## Caveats

- Pre-2004 history reflects standalone `LMT` trend filtering before `GLD` launched.
- Fails `after the source` and `excess after costs and tax` slightly after 2013 as both `LMT` and `GLD` rallied together.
