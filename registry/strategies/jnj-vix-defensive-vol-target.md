## In brief

- **Claim:** Gating `JNJ` trend exposure by low macro volatility (`VIXCLS < 25`) avoids high-volatility regimes where `JNJ`'s mean return collapses (Moreira and Muir, 2017).
- **Rule:** Weekly, hold `JNJ` at 15% target vol when 200-day return is positive and `VIXCLS < 25`; else bills.
- **Result:** +5.72%/yr, Sharpe +0.306, DD −29.64%, DSR 0.968 over 9,308 days; candidate.

## Thesis

In `docs/tickers/JNJ.md`, `JNJ` averages `+0.082%/day` in calm Condition 1 markets versus `+0.024%/day` at `1.651%` daily volatility in Condition 4 stress. Combining a 200-day trend gate with a `VIXCLS < 25` cap and 15% volatility targeting tests whether avoiding panic regimes improves single-stock risk-adjusted performance.

## Result

From `1990-01-09` to `2026-12-23` (9,308 trading days), `jnj-vix-defensive-vol-target` returned +5.72%/yr at 11.34% volatility (Sharpe +0.306, Sortino +0.436, max drawdown −29.64%, DSR 0.968), earning a `candidate` verdict as the sole single-ticker `JNJ` strategy to clear DSR 0.95. It trailed buy-and-hold (+12.22%/yr, Sharpe +0.528, max drawdown −36.85%) because staying 40.2% in bills forfeited dividend compounding across 102 trades. Post-2015 out-of-sample Sharpe was +0.433 (vs benchmark +0.710).

## Caveats

- `VIXCLS` starts in 1990, excluding the 1972–1977 Nifty Fifty drawdown and the 1987 crash.
- Fails the exposure-null test (`p = 0.956`) and StepM; its value is volatility and drawdown reduction, not alpha over buy-and-hold.
