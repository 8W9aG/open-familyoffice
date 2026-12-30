# GOOG, VHT, and GLD tech-healthcare-gold defensive triad

## In brief

- **Claim:** Pairing `GOOG` with defensive healthcare (`VHT`) and gold (`GLD`) under trend-filtered inverse-volatility sizing delivers high Sharpe and shallower drawdowns.
- **Rule:** Monthly hold each ticker with positive trailing 200-day return, inverse-volatility weighted (63d) to 14% target volatility, else three-month bills.
- **Result:** 2004–2026, +10.6% a year net, Sharpe +0.73, max drawdown -27.8%; candidate.

## Thesis

Alphabet's advertising and cloud platform growth (Armstrong, 2006; [GOOG](../../docs/tickers/GOOG.md)) complements acyclical US healthcare (`VHT`) and zero-correlation bullion (`GLD`). Inverse-volatility sizing prevents `GOOG`'s 30.8% volatility from dominating portfolio risk while the 200-day trend filter sidesteps prolonged bear markets.

## Result

Across 5,553 bars (2004-12-02 to 2026-12-29), the triad returns +10.56% a year net at 12.70% volatility (Sharpe +0.73, Sortino +1.05, max drawdown -27.78% versus -39.65% for 1/N). It passes both DSR (1.000) and StepM at 0.372 market beta (`R^2 = 0.344`), delivers +4.88% ± 2.12% FF5+Momentum alpha, and beats 1/N post-2009 out of sample (+0.95 versus +0.83 Sharpe).
