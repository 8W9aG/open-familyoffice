## In brief

- **Claim:** Rotating between capped `SOXX` and concentrated `SMH` captures shifts between sector breadth and mega-cap chip leadership (Moskowitz and Grinblatt, 1999).
- **Rule:** Monthly, hold the stronger of `SOXX` or `SMH` by 126-day return at 20% target vol when 200-day return is positive; else bills.
- **Result:** +8.78%/yr, Sharpe +0.496, DD −39.39%, DSR 0.994 over 6,470 days; candidate.

## Thesis

`SOXX` caps its top five holdings at 8% across 30 semiconductor names, while `SMH` allows weights up to 20% across 25 names. Monthly momentum rotation gated by a 200-day trend tests whether switching between breadth and mega-cap concentration improves on equal-weight `{SOXX, SMH}`.

## Result

From `2001-04-03` to `2026-12-23` (6,470 trading days), `soxx-smh-concentration-rotation` returned +8.78%/yr at 17.55% volatility (Sharpe +0.496, max drawdown −39.39%, DSR 0.994), clearing DSR as a `candidate`. It cut maximum drawdown by 33.6 percentage points versus equal-weight `{SOXX, SMH}` (+13.42%/yr, Sharpe +0.514, max drawdown −72.98%) while staying invested 67.8% of days, though it trailed `1/N` by 0.018 Sharpe and failed StepM. Post-1995 out-of-sample Sharpe was +0.606.

## Caveats

- Because `SOXX` and `SMH` share a +0.972 daily correlation (+0.984 in 2026), almost all drawdown protection comes from the 200-day trend cash gate rather than cross-ETF selection.
- Switching between near-identical ETFs adds taxable realizations without delivering StepM excess over `1/N`.
