## In brief

- **Claim:** Rotating monthly among four US Dividend Kings (`JNJ`, `KO`, `PG`, `WMT`) captures defensive quality leadership across rate cycles (Asness, Frazzini and Pedersen, 2019).
- **Rule:** Monthly, hold the top 2 of `{JNJ, KO, PG, WMT}` by 126-day return when 200-day return is positive at 15% target vol; else bills.
- **Result:** +10.37%/yr, Sharpe +0.434, DD −31.66%, DSR 1.000 over 16,141 days; candidate.

## Thesis

Mature Dividend Kings share defensive cash flows and low equity betas, yet rotate in relative strength as inflation, rates and consumer demand shift. Concentrating monthly in the top two names above their 200-day trend aims to harvest quality compounding while sidestepping prolonged bear markets.

## Result

From `1962-11-02` to `2026-12-23` (16,141 trading days), `jnj-dividend-king-rotation` returned +10.38%/yr at 14.50% volatility (Sharpe +0.434, Sortino +0.627, max drawdown −32.21%, DSR 1.000), earning a `candidate` verdict. It trailed `1/N` (+14.60%/yr, Sharpe +0.596, max drawdown −55.05%) on Sharpe and did not pass StepM, but cut maximum drawdown by 22.8 percentage points while staying invested 92.4% of days across 25 trades. Post-2016 out-of-sample Sharpe reached +0.838 (vs benchmark +0.977).

## Caveats

- Choosing four long-lived Dividend Kings in 2026 introduces survivorship bias over the 1962–2026 span (`WMT` enters in 1972).
- The strategy fails the exposure-null test (`p = 1.000`), confirming that gains reflect low-turnover market participation and drawdown control rather than timing alpha over `1/N`.
