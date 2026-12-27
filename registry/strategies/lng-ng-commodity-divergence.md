## In brief

- **Claim:** Take-or-pay SPAs decouple `LNG` from domestic Henry Hub gas gluts (Masten and Crocker, 1985).
- **Rule:** Weekly, hold `LNG` at 25% target vol when 126-day `LNG` return is positive and beats `NG=F`; else bills.
- **Result:** +10.30%/yr, Sharpe +0.501, DD −45.5%, DSR 0.995 over 6,485 days; candidate.

## Thesis

Masten and Crocker (1985) show that take-or-pay natural gas contracts protect capital-intensive infrastructure from volume and commodity gluts. Cheniere passes Henry Hub (`NG=F`) feedstock costs to buyers while collecting fixed liquefaction fees. When `LNG` rises and beats `NG=F` over 126 days, equity demand reflects export-margin strength rather than domestic gas noise.

## Result

From `2001-03-13` to `2026-12-22` (6,484 trading days), `lng-ng-commodity-divergence` earned +9.82%/yr at 18.8% volatility (Sharpe +0.479, Sortino +0.74, max drawdown −45.5%, DSR 0.992). Buy-and-hold `LNG` earned +23.91%/yr at 64.8% volatility (Sharpe +0.630, max drawdown −97.8%). The rule cut volatility by 71% and cut maximum drawdown in half while staying invested 53.2% of days.

## Caveats

- The rule fails StepM and excess-Sharpe tests against buy-and-hold `LNG` after costs because inverse-volatility sizing held 34.4% mean gross exposure during multi-year rallies.
- Single-stock survivorship bias applies to `LNG`.
