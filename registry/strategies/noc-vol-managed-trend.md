# NOC standalone volatility-managed trend

## In brief

- **Claim:** Scaling `NOC` by trailing volatility when its 200-day trend is positive avoids multi-year defense slumps and raises Sharpe over buy-and-hold.
- **Rule:** Monthly, hold `NOC` when its trailing 200-day return is positive, scaled by 63-day volatility to 16% annualized volatility, else T-bills.
- **Result:** Net +9.63%/yr at 14.44% volatility (Sharpe +0.45, max drawdown -45.16%) from 1982-11-02 to 2026-12-29, passing DSR and StepM; candidate.

## Thesis

Grounded in Moreira and Muir (2017), Moskowitz, Ooi, and Pedersen (2012), and [NOC.md](../../docs/tickers/NOC.md) (`data_through: 2026-12-29`). `NOC` shows strong volatility clustering (lag-1 absolute autocorrelation 0.203) and multi-year contraction drawdowns (-69.38% in 1985–1990 and -66.90% in 1998–2000).

## Result

Across 11,127 trading days (1982-11-02 to 2026-12-29), net return was +9.63%/yr at 14.44% volatility (Sharpe +0.446, Sortino +0.65, max drawdown -45.16%), improving on `NOC` buy-and-hold's +0.400 Sharpe and -70.26% drawdown (+11.74%/yr at 27.17% volatility). It passed both DSR (0.998) and StepM, with an FF5+Mom market beta of +0.309 ± 0.020 (`R^2 = 0.123`, alpha +1.96% ± 2.13%). Post-2015 out-of-sample Sharpe was +0.554 versus +0.614 for buy-and-hold.
