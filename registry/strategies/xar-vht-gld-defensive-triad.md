# XAR, VHT, and GLD defensive multi-sector triad

## In brief

- **Claim:** Pairing equal-weighted defense (`XAR`), healthcare (`VHT`), and gold (`GLD`) under trend-filtered inverse-volatility sizing harvests cross-sector diversification return with muted equity beta.
- **Rule:** Monthly, hold each asset with positive 200-day return, inverse-volatility weighted (63 days) to a 13% target; hold bills for excluded sleeves.
- **Result:** Net +9.63%/yr, Sharpe +0.68, max drawdown -24.13%, DSR 0.999, StepM fail; candidate.

## Thesis

Grounded in [Booth and Fama (1992)](../../docs/literature/diversification-returns-asset-contributions.md), [Willenbrock (2011)](../../docs/literature/diversification-return-portfolio-rebalancing.md), and `docs/tickers/XAR.md` (`data_through: 2026-12-29`), combining sovereign-funded aerospace, non-cyclical healthcare, and physical bullion targets steady compounding with lower drawdown than broad equities.

## Result

Net annual return reached +9.63% at 11.96% volatility (+0.683 Sharpe vs +0.782 buy-and-hold), reducing max drawdown from -35.45% to -24.13% at a +0.307 market beta (`FF5 + momentum` alpha +4.41% ± 2.10%, `R^2` 0.327). DSR passes (0.999), while StepM fails because `VHT` adds equity correlation relative to pure gold-Treasury sleeves. Post-2010 Sharpe is +0.87 versus +0.88.
