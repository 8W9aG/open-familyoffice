# ABT volatility-managed trend baseline

## In brief

- **Claim:** Applying a 200-day trend filter and 63-day volatility targeting to `ABT` alone tests whether timing beats buy-and-hold.
- **Rule:** Monthly, hold `ABT` when its 200-day return is positive, scaled to 15% annualized volatility over 63 days, bills otherwise.
- **Result:** 8.94% a year, 13.64% volatility, Sharpe 0.41, Sortino 0.59, max drawdown -27.01%; candidate.

## Thesis

`ABT` displays strong volatility clustering (absolute-return lag-1 autocorrelation 0.185) and higher mean returns with lower dispersion in calm VIX regimes (`docs/tickers/ABT.md`). A single-ticker 200-day trend and 63-day volatility-targeting rule ([volatility-managed-portfolios.md](../../docs/literature/volatility-managed-portfolios.md)) serves as the clean baseline for judging whether multi-asset diversification actually adds value.

## Result

From `1981-01-05` to `2026-12-30` (`11,591` sessions), the baseline returned 8.94% net per year with 13.64% volatility, a 0.41 Sharpe ratio, and a -27.01% maximum drawdown, trailing `ABT` buy-and-hold's 0.47 Sharpe while trimming drawdown from -45.73%. Market beta averaged 0.32, FF5+Mom alpha was +0.87% per year (SE 1.73%, R² 0.208), and post-2015 out-of-sample Sharpe was +0.53 versus +0.57. It passed DSR (0.997) for `candidate` but failed StepM, proving that timing `ABT` alone forfeits compounding without a non-equity sleeve.
