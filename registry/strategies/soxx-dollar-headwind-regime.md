## In brief

- **Claim:** A weakening trade-weighted U.S. dollar supports multinational semiconductor earnings and `SOXX` uptrends (Bartov and Bodnar, 1994).
- **Rule:** Weekly, hold `SOXX` at 20% target vol when 63-day `DTWEXBGS` return is negative and 126-day `SOXX` return is positive; else bills.
- **Result:** +5.89%/yr, Sharpe +0.413, DD −23.18%, DSR 0.970 over 5,209 days; candidate.

## Thesis

U.S.-listed semiconductor firms derive most of their revenue across Asia and Europe, exposing reported sales and global capex budgets to U.S. dollar tightening. Restricting `SOXX` to periods when the broad dollar (`DTWEXBGS`) falls over 63 days inside a 126-day `SOXX` uptrend tests whether FX tailwinds improve risk-adjusted returns.

## Result

From `2006-04-11` to `2026-12-23` (5,209 trading days), `soxx-dollar-headwind-regime` returned +5.89%/yr at 11.73% volatility (Sharpe +0.413, max drawdown −23.18%, DSR 0.970), earning a `candidate` verdict. It posted the shallowest drawdown of all ten `SOXX` strategies (−23.18% versus buy-and-hold −66.87%) while invested 36.6% of days, though it trailed buy-and-hold (+16.38%/yr, Sharpe +0.630) by 0.217 Sharpe and failed StepM. Post-1989 out-of-sample Sharpe was +0.565.

## Caveats

- Because `DTWEXBGS` begins in 2006, the test skips the 2001–2002 dot-com bust where cash gating helps most, raising buy-and-hold's benchmark Sharpe to +0.630.
- Sitting in cash during 63.4% of days misses strong-dollar U.S. AI rallies like 2023–2024.
