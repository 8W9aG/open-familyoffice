## In brief

- **Claim:** Switching monthly between low-beta `JNJ` and `SPY` captures defensive outperformance during equity stress and broad upside in expansions (Frazzini and Pedersen, 2014).
- **Rule:** Monthly, hold the stronger of `JNJ` or `SPY` by 126-day return when its 200-day return is positive at 15% target vol; else bills.
- **Result:** +8.77%/yr, Sharpe +0.346, DD −38.98%, DSR 0.997 over 16,141 days; candidate.

## Thesis

`JNJ` carries a 0.53 Newey-West beta against `SPY`, making it a natural defensive counterpart to the broad US equity market. Holding the stronger trailing 126-day performer inside a positive 200-day trend tests whether simple relative momentum improves risk-adjusted returns over a static `50/50` blend.

## Result

From `1962-11-02` to `2026-12-23` (16,141 trading days), `jnj-spy-low-beta-switch` returned +8.77%/yr at 14.04% volatility (Sharpe +0.346, Sortino +0.499, max drawdown −38.98%, DSR 0.997), earning a `candidate` verdict. It trailed `1/N` (+13.86%/yr, Sharpe +0.497, max drawdown −50.97%) on full-sample Sharpe and did not pass StepM, but reduced maximum drawdown by 12.0 percentage points while staying invested 80.7% of days (41 trades). Post-2012 out-of-sample Sharpe reached +0.718 (vs benchmark +1.050).

## Caveats

- `SPY` begins in January 1993, so the 1962–1992 portion holds `JNJ` and bills only.
- The strategy fails the exposure-null test (`p = 0.990`), showing drawdown control rather than timing alpha over static `1/N`.
