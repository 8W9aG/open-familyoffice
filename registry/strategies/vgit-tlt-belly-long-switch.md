# VGIT versus TLT belly-and-long Treasury switch

## In brief

- **Claim:** Rotating between intermediate Treasuries (`VGIT`) and long bonds (`TLT`) captures falling-rate rallies while limiting long-end drawdowns (Litterman and Scheinkman, 1991).
- **Rule:** Monthly dual-momentum switch holding the stronger of `VGIT` or `TLT` by 126-day return if 200-day return is positive.
- **Result:** 2.0% a year, Sharpe 0.06, max drawdown -17.6% over 2003-06-03 to 2026-12-28; rejected.

## Thesis

Litterman and Scheinkman (1991) show that level and slope drive Treasury returns across maturities (`docs/literature/common-factors-bond-returns.md`). Switching between the 3- to 10-year belly (`VGIT`) and 20-year long bonds (`TLT`) tests whether maturity rotation harvests duration rallies without suffering `TLT`'s severe bear markets.

## Rule

At each monthly rebalance, rank `VGIT` and `TLT` by trailing 126-day return. Hold the stronger ETF if its trailing 200-day return is positive, scaled by trailing 63-day volatility to a 10% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 2003-06-03 to 2026-12-28, net annual return is 2.01% at 7.29% volatility, yielding a 0.064 Sharpe ratio (Sortino 0.091) against 0.108 for 1/N buy-and-hold. Maximum drawdown falls from -34.21% to -17.61%, with market beta -0.116 and FF5 plus momentum alpha +1.66% +/- 1.42% ($R^2 = 10.1\%$). Deflated Sharpe is 0.622 (StepM false, exposure-null p-value 0.560), so the strategy is rejected.

## Caveats

Because `VGIT` launched in November 2009, the 2003 to 2009 span trades `TLT` and bills only. High correlation between intermediate and long Treasuries leaves little cross-sectional dispersion during parallel rate shocks.
