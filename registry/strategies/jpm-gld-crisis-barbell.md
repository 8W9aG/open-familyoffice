# JPM versus GLD crisis-hedge barbell

## In brief

- **Claim:** Rotating between cyclical `JPM` and non-yielding gold (`GLD`, correlation -0.044) captures credit expansions while rotating to bullion during financial stress.
- **Rule:** Each month hold the stronger of `JPM` or `GLD` by trailing 126-day return when its trailing 200-day return exceeds zero, scaled to a 12% annualized volatility target, holding three-month Treasury bills otherwise.
- **Result:** +7.16%/yr net, Sharpe +0.32, max drawdown -29.4% versus 1/N Sharpe +0.41 and -74.9% drawdown over 1981–2026; candidate.

## Thesis

`JPM` and `GLD` share a -0.044 daily return correlation over 5,559 trading days in `docs/tickers/JPM.md`. Grounded in Neville et al. (2021) and `docs/literature/bank-size-anomalies.md`, pairing the largest U.S. universal bank with gold bullion tests whether a low-correlation monetary hedge reduces banking-crisis drawdowns without forfeiting equity-cycle compounding.

## Result

Over 11,588 trading days (`1981-01-05` to `2026-12-24`), this was the strongest strategy in the `JPM` suite, earning `candidate` status with +7.16%/yr net, 11.35% volatility, a net Sharpe of +0.323, and a -29.42% maximum drawdown (cutting `1/N`'s -74.92% drawdown by 61%). It cleared DSR (0.986 vs. 0.95) and trading speed (costs took 6% of gross Sharpe), with near-zero FF5+momentum alpha (-0.13% ± 1.57%, $R^2 = 16.5\%$). It did not beat `1/N` on Sharpe (+0.323 vs. +0.408), failed StepM and excess-after-costs, and trailed `1/N` after 2020 (+0.72 vs. +1.02 Sharpe), so it does not qualify for the shared pool.
