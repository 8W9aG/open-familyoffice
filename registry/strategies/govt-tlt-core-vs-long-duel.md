# GOVT versus TLT core-to-long duration duel

## In brief

- **Claim:** Switching between core (`GOVT`) and long (`TLT`) Treasuries should capture long-end rallies while limiting duration damage during rate hikes (Adrian, Crump, and Moench, 2013).
- **Rule:** Monthly dual-momentum holding the stronger of `GOVT` or `TLT` by 126-day return when its 200-day return exceeds zero, at 8% target volatility.
- **Result:** 1.8% a year, Sharpe 0.03, max drawdown -14.4% over 2003-06-03 to 2026-12-28; rejected.

## Thesis

`TLT` amplifies rate moves with 20+ year duration, whereas `GOVT` blends the full 1- to 30-year Treasury curve near 5.4 years of duration (`docs/tickers/GOVT.md`). Pairing them under a dual-momentum rule tests whether intermediate core Treasuries can rescue long-bond trend following.

## Rule

At each monthly rebalance, rank `GOVT` and `TLT` by trailing 126-day return. Hold the stronger fund scaled to 8% target volatility when its trailing 200-day return exceeds zero, else hold three-month Treasury bills.

## Results

Over 2003-06-03 to 2026-12-28, net annual return is 1.80% at 6.08% volatility (Sharpe 0.029 versus 0.132 for 1/N buy-and-hold). Maximum drawdown drops from -35.67% to -14.40%, and post-2011 out-of-sample Sharpe reaches 0.348 (versus 0.073 buy-and-hold), but full-sample DSR (0.557), StepM, and pool qualification (`null_p = 0.727`) all fail, so the strategy is **rejected**.

## Caveats

`GOVT` enters the series in 2012, leaving 2003 to 2012 as `TLT` versus bills. Neither `GOVT` nor `TLT` is an HMRC reporting fund.
