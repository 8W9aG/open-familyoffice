## In brief

- **Claim:** Restricting `SOXX` to non-inverted yield curves and positive trends avoids recessionary semiconductor busts (Moskowitz, Ooi and Pedersen, 2012).
- **Rule:** Weekly, hold `SOXX` at 20% target vol when `T10Y2Y` is positive and 126-day `SOXX` return is positive; else bills.
- **Result:** +7.93%/yr, Sharpe +0.479, DD −36.25%, DSR 0.992 over 6,271 days; candidate.

## Thesis

Semiconductor demand is capital-goods cyclical, and `SOXX`'s worst daily mean (−0.331%/day at 3.53% daily std) occurs when the 10Y–2Y Treasury curve (`T10Y2Y`) is inverted during stress. Requiring `T10Y2Y > 0` alongside a positive 126-day trend tests whether macro-cycle gating improves risk-adjusted returns.

## Result

From `2002-01-23` to `2026-12-23` (6,271 trading days), `soxx-yield-curve-cycle` returned +7.93%/yr at 15.48% volatility (Sharpe +0.479, max drawdown −36.25%, DSR 0.992), clearing DSR as a `candidate`. Out of sample after 2009, Sharpe rose to +0.690. It cut maximum drawdown by 32.8 percentage points versus buy-and-hold `SOXX` (+13.49%/yr, Sharpe +0.526, max drawdown −69.06%) while staying invested 58.7% of days, though it trailed buy-and-hold on net Sharpe and failed StepM.

## Caveats

- During 2023–2024, `T10Y2Y` stayed inverted while hyperscaler AI capex propelled `SOXX` sharply higher, causing the macro gate to sit in bills during an early AI rally.
- Macro curve inversions are infrequent, leaving few independent recession cycles across 25 years.
