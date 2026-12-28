# NVDA steep yield-curve trend

## In brief

- **Claim:** Tests whether macro recession warnings from curve inversions (Estrella and Mishkin, 1998) protect a high-duration growth stock or falsely sideline it.
- **Rule:** Monthly 200-day trend on `NVDA`, volatility-scaled to 15%, gated on a positive 10Y-2Y Treasury spread (`T10Y2Y`).
- **Result:** 8.8% a year, Sharpe 0.58, max drawdown -33.4% over 1999-12-02 to 2026-12-24; candidate.

## Thesis

Yield-curve inversions predict U.S. recessions (Estrella and Mishkin, 1998), but secular technology booms can accelerate even while monetary policy is tight. Gating `NVDA` trend on `T10Y2Y > 0` tests whether macro curve filtering adds protection or sacrifices gains during inverted-curve rallies such as 2022 to 2024.

## Rule

At each monthly rebalance, hold `NVDA` scaled to a 15% annualized volatility target (63-day window) when FRED `T10Y2Y` is positive and trailing 200-day return is positive. Hold three-month Treasury bills otherwise.

## Results

Over 1999-12-02 to 2026-12-24, net annual return is 8.77% at 13.15% volatility, giving a Sharpe ratio of 0.584 (Sortino 0.904) and a -33.40% maximum drawdown versus 0.744 Sharpe and -89.72% drawdown for buy-and-hold `NVDA`. Deflated Sharpe ratio is 0.999, while Romano-Wolf StepM does not pass. FF5 plus momentum alpha is +5.39% +/- 2.27% ($R^2 = 19.4\%$, market beta 0.26).

## Caveats

The yield-curve gate keeps the same -33.40% maximum drawdown as unconditional `nvda-vol-managed-long-trend` while cutting annual return by 3.36 percentage points and Sharpe by 0.167. Sitting in Treasury bills during inverted-curve AI capex cycles destroys upside without improving tail protection. Exposure-null testing fails (`p = 0.819`).
