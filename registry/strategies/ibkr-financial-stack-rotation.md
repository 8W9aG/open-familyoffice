## In brief

- **Claim:** Rotating monthly across the top two names in `IBKR`, `SCHW`, `GS`, and `JPM` tests whether financial-intermediary breadth reduces single-stock crisis drawdowns (Drechsler, Savov and Schnabl, 2017).
- **Rule:** Monthly, hold the top 2 of `IBKR`, `SCHW`, `GS`, `JPM` by 126-day return when their 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** +7.97%/yr, Sharpe +0.296, DD -70.20%, DSR 0.978 over 11,588 days; candidate.

## Thesis

Combining automated brokerage (`IBKR`), incumbent retail brokerage (`SCHW`), investment banking (`GS`), and money-center banking (`JPM`) tests whether cross-sectional momentum across financial intermediaries outperforms equal-weight ownership.

## Result

From `1981-01-05` to `2026-12-24` (11,588 trading days), `ibkr-financial-stack-rotation` returned +7.97%/yr at 18.82% volatility (Sharpe +0.296, Sortino +0.423, max drawdown −70.20%, DSR 0.978), earning a `candidate` verdict. Across 30 trades (77.5% time in market), it matched `1/N`'s −70.20% max drawdown while giving up half the annual return (+7.97% vs +16.21%) and trailing `1/N` Sharpe (+0.296 vs +0.508; post-2013 OOS +0.522 vs +0.770).

## Caveats

- Financial stocks crash together during systemic crises, leaving top-2 rotation with the same −70.20% max drawdown as `1/N`.
- Fails StepM, `excess after costs and tax`, and exposure null (`p = 0.998`).
