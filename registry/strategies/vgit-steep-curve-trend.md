# VGIT steep-curve intermediate Treasury trend

## In brief

- **Claim:** Steep yield curves forecast falling intermediate yields and positive excess bond returns over bills (Campbell and Shiller, 1991).
- **Rule:** Monthly rebalance into `VGIT` at 6% target volatility when `T10Y2Y` and trailing 126-day return are both positive.
- **Result:** 2.6% a year, Sharpe 0.38, max drawdown -5.2% over 2010-06-02 to 2026-12-28; rejected.

## Thesis

Campbell and Shiller (1991) show that steep yield spreads predict falling intermediate yields and positive excess bond returns, whereas inverted curves punish duration (`docs/literature/yield-spreads-interest-rate-movements.md`). Combining a positive `T10Y2Y` slope gate with 126-day momentum tests whether curve conditioning rescues standalone `VGIT`.

## Rule

At each monthly rebalance, verify that FRED `T10Y2Y` is positive and `VGIT`'s trailing 126-day return is positive. Hold `VGIT` scaled by trailing 63-day volatility to a 6% annualized target when both hold, and hold three-month Treasury bills otherwise.

## Results

Over 2010-06-02 to 2026-12-28, net annual return reaches 2.56% at 2.77% volatility, yielding a 0.383 Sharpe ratio (Sortino 0.560) against 0.023 for buy-and-hold. Maximum drawdown drops by two-thirds from -16.56% to -5.18%, with exposure-null p-value 0.031, StepM true, and FF5 plus momentum alpha +1.60% +/- 0.62% ($R^2 = 11.7\%$). Despite passing StepM, deflated Sharpe stops at 0.941 — just 0.009 shy of the 0.95 gate — so the verdict is rejected.

## Caveats

Because `T10Y2Y` stayed inverted from July 2022 through late 2024, the filter parked in bills during the worst of the bear market and missed early rebound rallies. The full 2010 to 2026 tape spans only one complete inversion-and-steepening cycle.
