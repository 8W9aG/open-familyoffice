# PBR conditioned on Brazilian real FX regime

## In brief

- **Claim:** A stronger Brazilian real (`DEXBZUS` falling) signals calmer sovereign risk for `PBR` (Pástor and Veronesi, 2013).
- **Rule:** Weekly hold `PBR` (25% vol target) when `DEXBZUS` fell and `PBR` rose over 63 observations; else T-bills.
- **Result:** 2000–2026 (6,563d): +3.81%/yr, Sharpe +0.193, DSR 0.838, max DD -50.2% vs. B&H +9.51%/yr, Sharpe +0.392; rejected.

## Thesis

`PBR` exhibits a -0.450 full-sample daily correlation with `DEXBZUS` (reals per U.S. dollar). Fiscal crises and political shocks weaken the real and compress `PBR`'s ADR price simultaneously (`docs/literature/political-uncertainty-risk-premia.md`).

## Test

Each week the rule reads point-in-time FRED `DEXBZUS` and holds `PBR` at a 25% annualized volatility target when `DEXBZUS` fell over 63 observations and `PBR` rose over 63 trading days; otherwise it holds Treasury bills.

## Findings

Brazilian real gating ranked second among the ten `PBR` rules and reduced max drawdown from -95.4% to -50.2% at 16.26% volatility (38.8% time in market). Yet low average gross exposure (25.9%) and missed dividends kept net Sharpe (+0.193, DSR 0.838) well short of the hurdle (`exposure null p = 0.726`).
