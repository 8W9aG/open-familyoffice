# PPA versus TLT fiscal-duration barbell

## In brief

- **Claim:** Rotating between `PPA` and long-duration Treasuries (`TLT`) tests whether long bonds hedge defense drawdowns despite absorbing fiscal-shock valuation risk (Berndt, Lustig, and Yeltekin, 2012).
- **Rule:** Monthly dual-momentum switch between `PPA` and `TLT` using 126-day score, 200-day trend gate, and 12% target volatility.
- **Result:** 6.0% a year, Sharpe 0.40, max drawdown -31.4% over 2003-06-03 to 2026-12-28; candidate.

## Thesis

Berndt, Lustig, and Yeltekin (2012) show long-term Treasury valuations absorb part of unanticipated U.S. fiscal shocks while defense equities capitalize procurement demand (`docs/literature/fiscal-shocks-debt-financing.md`). Switching between `PPA` and `TLT` tests whether long-duration bonds work as a recession hedge or drag performance during inflationary rate-hike cycles.

## Rule

At each monthly rebalance, rank `PPA` and `TLT` by trailing 126-day return. Hold the stronger asset scaled to 12% annualized volatility when its trailing 200-day return exceeds zero, and hold three-month Treasury bills otherwise.

## Results

Over 2003-06-03 to 2026-12-28, net annual return is 6.00% at 12.09% volatility, giving a Sharpe ratio of 0.395 versus 0.621 for 1/N buy-and-hold. Maximum drawdown worsens to -31.38% versus -27.25% for 1/N. Although the rule clears DSR (0.973) as a candidate, it fails StepM and the shared pool (`null_p = 0.888`), with FF5 plus momentum alpha of +2.56% +/- 2.33% and post-2013 out-of-sample Sharpe of 0.650 versus 0.826.

## Caveats

`PPA` launched in October 2005, so the 2003 to 2005 prefix trades `TLT` and bills only. Long-duration bond bear markets (2021 to 2024) exposed the barbell to heavy rate-driven losses.
