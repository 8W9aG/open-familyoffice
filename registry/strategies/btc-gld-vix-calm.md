# BTC-USD and GLD when equity volatility is calm

## In brief

- **Claim:** Holding inverse-volatility `BTC-USD` and `GLD` only when `VIXCLS` sits below its 252-day median avoids equity-stress spillovers.
- **Rule:** Monthly, hold `BTC-USD` and `GLD` inverse-volatility weighted over 63 days at 15% target volatility when `VIXCLS` is below its 252-day median, bills otherwise.
- **Result:** 10.38% a year, 11.63% volatility, Sharpe 0.75, Sortino 1.10, max drawdown -33.07%; candidate.

## Thesis

Bitcoin suffers its steepest losses during equity fear spikes (`docs/tickers/BTC-USD.md` section 4; `crypto-vix-calm`). Gating an inverse-volatility `BTC-USD` and `GLD` barbell on calm `VIXCLS` regimes should cut left-tail equity spillover while capturing hard-asset compounding ([bitcoin-risks-and-returns.md](../../docs/literature/bitcoin-risks-and-returns.md)).

## Result

From `2005-03-02` to `2026-12-30` (`6,795` sessions), the strategy returned 10.38% net per year with 11.63% volatility, a 0.75 Sharpe ratio, and a -33.07% maximum drawdown, compared with 0.75 Sharpe and -82.50% drawdown for buy-and-hold. Market beta stayed at 0.011, Fama-French five-factor plus momentum alpha reached +8.89% per year (SE 2.63%, R² 0.013), and post-2021 out-of-sample Sharpe reached +0.86 versus +0.27 for the benchmark. It passed DSR (1.000), StepM, and drawdown checks, earning `candidate`, while missing the excess-after-costs-and-tax check against buy-and-hold.
