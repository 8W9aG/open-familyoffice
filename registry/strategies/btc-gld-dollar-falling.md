# BTC-USD and GLD in quarters after the broad dollar falls

## In brief

- **Claim:** Holding inverse-volatility `BTC-USD` and `GLD` only in quarters after the broad US dollar falls harvests global liquidity tailwinds at low turnover.
- **Rule:** Quarterly, hold `BTC-USD` and `GLD` inverse-volatility weighted over 63 days at 15% target volatility when `DTWEXBGS` fell over 63 days, bills otherwise.
- **Result:** 12.75% a year, 13.04% volatility, Sharpe 0.85, Sortino 1.27, max drawdown -34.12%; candidate.

## Thesis

A weaker US dollar eases global bank funding and boosts hard assets (`crypto-dollar-falling`, `docs/tickers/BTC-USD.md`). Pairing `BTC-USD` with `GLD` under quarterly inverse-volatility rebalancing keeps `coinbase-advanced-us` turnover minimal while targeting high Sharpe and low equity correlation ([bitcoin-risks-and-returns.md](../../docs/literature/bitcoin-risks-and-returns.md)).

## Result

From `2006-07-05` to `2026-12-30` (`6,457` sessions), the strategy returned 12.75% net per year with 13.04% volatility, a 0.85 Sharpe ratio, and a -34.12% maximum drawdown, compared with 0.74 Sharpe and -82.50% drawdown for buy-and-hold. Market beta stayed at 0.047, Fama-French five-factor plus momentum alpha reached +11.27% per year (SE 3.06%, R² 0.017), and post-2018 out-of-sample Sharpe jumped to +1.18 versus +0.82 for the benchmark. It passed DSR (1.000), StepM, and drawdown checks, earning `candidate`, while missing the excess-after-costs-and-tax check against buy-and-hold.
