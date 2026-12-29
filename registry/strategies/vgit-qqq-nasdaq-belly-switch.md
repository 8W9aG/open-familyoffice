# VGIT versus QQQ Nasdaq-and-belly Treasury switch

## In brief

- **Claim:** Pairing high-beta Nasdaq equities (`QQQ`) with intermediate Treasuries (`VGIT`) slashes technology bear-market drawdowns (Antonacci, 2014).
- **Rule:** Monthly dual-momentum switch between `QQQ` and `VGIT` using 126-day relative return, 200-day trend gate, and 12% target volatility.
- **Result:** 5.6% a year, Sharpe 0.38, max drawdown -27.1% over 2000-01-04 to 2026-12-28; candidate.

## Thesis

Nasdaq-100 equities experience extreme boom-bust cycles, including an 82.96% dot-com crash. Pairing `QQQ` with negatively correlated intermediate Treasuries (`VGIT`) tests whether dual momentum preserves long-term growth while truncating left-tail equity losses.

## Rule

At each monthly rebalance, rank `QQQ` and `VGIT` by trailing 126-day return. Hold the stronger ETF if its trailing 200-day return is positive, scaled by trailing 63-day volatility to a 12% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 2000-01-04 to 2026-12-28, net annual return is 5.62% at 11.52% volatility, producing a 0.383 Sharpe ratio (Sortino 0.526) versus 0.282 for 1/N buy-and-hold. Maximum drawdown plunges by 55.9 percentage points from -82.96% to -27.08%. Both deflated Sharpe (0.977) and Romano-Wolf StepM (true) pass, making it a candidate with FF5 plus momentum alpha +0.63% +/- 1.54% ($R^2 = 49.0\%$, market beta 0.350).

## Caveats

Because `VGIT` launched in November 2009, the 2000 to 2009 dot-com and financial-crisis windows trade `QQQ` and bills only. Post-2013 out-of-sample gross Sharpe (0.629) trails 1/N buy-and-hold (0.938), and exposure-null p-value is 0.581.
