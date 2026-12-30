# XAR, GLD, and VGSH low-duration crisis barbell

## In brief

- **Claim:** Combining `XAR`, `GLD`, and short-term Treasuries (`VGSH`) under trend-filtered inverse-volatility sizing insulates defense returns from rate hikes at near-zero equity beta.
- **Rule:** Monthly, hold each asset with positive 200-day return, inverse-volatility weighted (63 days) to a 10% target; hold bills for excluded sleeves.
- **Result:** Net +6.21%/yr, Sharpe +0.62, max drawdown -15.34%, DSR 0.998, StepM fail; candidate.

## Thesis

`docs/tickers/XAR.md` (`data_through: 2026-12-29`) notes that `XAR` suffered a -27.55% drawdown during the 2022 rate-tightening cycle. Grounded in [Booth and Fama (1992)](../../docs/literature/diversification-returns-asset-contributions.md) and Moreira and Muir (2017), anchoring `XAR` and `GLD` with short-duration `VGSH` eliminates duration risk while holding equity beta near zero.

## Result

Net annual return reached +6.21% at 7.47% volatility (+0.619 Sharpe vs +0.706 buy-and-hold), slashing max drawdown from -33.35% to -15.34% with the lowest positive equity beta in the suite (+0.066, `R^2` 0.085, `FF5 + momentum` alpha +3.74% ± 1.55%). DSR passes (0.998), StepM fails, and post-2015 Sharpe matches the benchmark at +0.75.
