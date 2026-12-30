# NOC versus XAR prime-versus-equal-weight defense duel

## In brief

- **Claim:** Rotating monthly between `NOC` and `XAR` by 126-day momentum with a 200-day trend gate captures defense-regime leadership while cutting drawdowns.
- **Rule:** Monthly, hold the stronger of `NOC` or `XAR` by 126-day return when its 200-day return is positive, scaled (63d) to 16% volatility, else T-bills.
- **Result:** Net +9.64%/yr at 14.90% volatility (Sharpe +0.44, max drawdown -45.16%) from 1982-11-02 to 2026-12-29, passing DSR and StepM; candidate.

## Thesis

Grounded in Willenbrock (2011), Antonacci (2014), and [NOC.md](../../docs/tickers/NOC.md) (`data_through: 2026-12-29`). Concentrated strategic prime exposure (`NOC`) tends to defend better in rate-tightening cycles, while modified equal-weight `XAR` captures broad mid-cap aerospace rallies.

## Result

Across 11,127 trading days (1982-11-02 to 2026-12-29, with `XAR` joining in 2011), net return reached +9.64%/yr at 14.90% volatility (Sharpe +0.438, Sortino +0.63, max drawdown -45.16%), versus +11.50%/yr (Sharpe +0.394, max drawdown -70.26%) for 1/N buy-and-hold. It passed both DSR (0.998) and StepM, with an FF5+Mom market beta of +0.378 ± 0.024 (`R^2 = 0.187`, alpha +1.25% ± 2.17%). Post-2013 out-of-sample Sharpe was +0.701 versus +0.789 for the benchmark.
