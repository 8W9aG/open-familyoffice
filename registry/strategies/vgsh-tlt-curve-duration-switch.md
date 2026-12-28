# VGSH versus TLT Treasury curve duration switch

## In brief

- **Claim:** Switching between 20+ year Treasuries (`TLT`) and 1- to 3-year Treasuries (`VGSH`) captures rate-cut rallies while dodging hiking-cycle duration losses (Fama and Bliss, 1987).
- **Rule:** Monthly dual-momentum switch between `TLT` and `VGSH` using 126-day relative return, 200-day trend gate, and 8% target volatility.
- **Result:** 1.7% a year, Sharpe 0.02, max drawdown -15.0% over 2003-06-03 to 2026-12-24; rejected.

## Thesis

[Do Actions Speak Louder Than Words?](../../docs/literature/monetary-policy-actions-statements.md) and [The Information in Long-Maturity Forward Rates](../../docs/literature/fama-bliss-forward-rates.md) show that front-end and long-end Treasuries respond differently across policy cycles. Rotating between `TLT` and `VGSH` tests whether curve-duration momentum delivers positive risk-adjusted excess returns over `DTB3`.

## Rule

At each monthly rebalance, rank `TLT` and `VGSH` by trailing 126-day return. Hold the stronger asset if its trailing 200-day return is positive, scaled by trailing 63-day volatility to an 8% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 2003-06-03 to 2026-12-24, net annual return is 1.72% at 5.94% volatility, producing a 0.016 Sharpe ratio (below 1/N buy-and-hold's 0.095) despite cutting maximum drawdown from -29.09% to -15.01%. Deflated Sharpe ratio is 0.532 and Romano-Wolf StepM fails, so the strategy is rejected.

## Caveats

Rotating strictly inside nominal U.S. Treasuries suffers from both the short-end convenience yield and the 2020 to 2023 long-bond bear market, failing to generate meaningful excess return over bills.
