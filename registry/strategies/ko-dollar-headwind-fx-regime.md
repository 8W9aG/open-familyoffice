## In brief

- **Claim:** A weakening U.S. dollar lifts `KO`'s translated international earnings with a lag (Bartov and Bodnar, 1994).
- **Rule:** Weekly, hold `KO` at 20% target vol when 63-day `DTWEXBGS` return is negative and 126-day `KO` return is positive; else bills.
- **Result:** +3.56%/yr, Sharpe +0.246, DD −14.5%, DSR 0.869 over 5,209 days; rejected.

## Thesis

Coca-Cola generates 60.1% of revenue outside the United States and shows a −0.152 daily correlation with the broad trade-weighted dollar (`DTWEXBGS`, 2006–2026). Under Bartov and Bodnar (1994), holding `KO` when the dollar weakens over 63 trading days tests whether FX tailwinds improve risk-adjusted returns.

## Result

From `2006-04-11` to `2026-12-23` (5,209 trading days), `ko-dollar-headwind-fx-regime` returned +3.56%/yr at 8.8% volatility (Sharpe +0.246, max drawdown −14.5%, DSR 0.869), trailing buy-and-hold `KO` (+10.34%/yr, Sharpe +0.561, max drawdown −40.9%). Out of sample, Sharpe was +0.444. It achieved the smallest maximum drawdown among all ten `KO` rules (−14.5%), but stayed invested only 36.4% of days and failed DSR, StepM, and excess-return checks.

## Caveats

- Active corporate currency hedging and local-currency pricing power allow `KO` to rally even during strong-dollar regimes such as 2022 (+10.61%).
- Missing 63.6% of trading days sacrifices nearly seven percentage points per year of compound growth relative to passive `KO`.
