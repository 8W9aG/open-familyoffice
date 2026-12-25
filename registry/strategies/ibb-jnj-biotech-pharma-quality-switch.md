## In brief

- **Claim:** Monthly momentum switching between `IBB` and `JNJ` pairs biotech upside with defensive commercial pharma cash flows (Thakor et al., 2017).
- **Rule:** Monthly, hold the stronger of `IBB` or `JNJ` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +7.93%/yr, Sharpe +0.281, DD −53.24%, DSR 0.988 over 16,142 days; candidate.

## Thesis

Thakor et al. (2017) show that commercial pharmaceutical firms deliver steadier risk-adjusted returns than high-beta biotechnology firms. Rotating monthly between `IBB` and `JNJ` under a 200-day trend gate tests whether defensive pharma dampens biotech drawdowns.

## Result

From `1962-11-02` to `2026-12-24` (16,142 trading days), `ibb-jnj-biotech-pharma-quality-switch` returned +7.93%/yr at 14.31% volatility (Sharpe +0.281, Sortino +0.406, max drawdown −53.24%, DSR 0.988), earning a `candidate` verdict on DSR. It failed StepM and the maximum drawdown check. Across 50 trades (77.8% time in market), it lagged equal-weight `{IBB, JNJ}` on return (+7.93% vs. +14.09%), Sharpe (+0.281 vs. +0.479), and drawdown (−53.24% vs. −50.97%). Post-2015 out-of-sample Sharpe fell to +0.110 vs. +0.640 for equal weight.

## Caveats

- Over half the test span predates `IBB`'s 2001 launch and reflects `JNJ` trend-following alone.
- Single-stock exposure to `JNJ` introduces company-specific litigation and spin-off risk alongside survivorship bias.
