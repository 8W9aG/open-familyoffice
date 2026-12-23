# PBR relative strength over MSCI Brazil (EWZ)

## In brief

- **Claim:** Requiring positive Brazil equity momentum (`EWZ`) and `PBR` outperformance over `EWZ` isolates Petrobras-specific strength from Brazil-wide selloffs (Pástor and Veronesi, 2013).
- **Rule:** Each week hold `PBR` scaled to a 25% volatility target whenever `EWZ`'s trailing 63-day return is positive and `PBR`'s trailing 63-day return exceeds `EWZ`; otherwise hold three-month Treasury bills.
- **Result:** Across 2000-11-14 to 2026-12-21 (6,563 days), the rule compounded at +1.08%/yr (Sharpe +0.020, DSR 0.540, max drawdown -36.6%) versus +9.51%/yr (Sharpe +0.392, max drawdown -95.4%) for buy-and-hold `PBR`; rejected.

## Thesis

Because `PBR` shares a 0.801 full-sample daily correlation with `EWZ`, conditioning on positive Brazil momentum and positive `PBR`-minus-`EWZ` relative strength targets regimes where both Brazilian macro and Petrobras fundamentals align (`docs/literature/political-uncertainty-risk-premia.md`).

## Test

Each week the rule holds `PBR` scaled to 25% annualized volatility when `EWZ`'s 63-day return is positive and `PBR`'s 63-day return exceeds `EWZ`'s 63-day return; otherwise it holds Treasury bills.

## Findings

The rule achieved the tightest maximum drawdown of all ten `PBR` tests (-36.6% vs. -95.4%) at 14.60% volatility. However, the double gate kept the strategy in cash 70.6% of the time (18.4% mean gross exposure), leaving net return at +1.08%/yr (Sharpe +0.020, DSR 0.540, `exposure null p = 0.880`).
