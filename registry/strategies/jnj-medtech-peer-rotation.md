## In brief

- **Claim:** Rotating monthly across five US MedTech leaders (`JNJ`, `ABT`, `MDT`, `ISRG`, `TMO`) captures persistent innovation leadership (Cohen, Diether and Malloy, 2013).
- **Rule:** Monthly, hold the top 2 of `{JNJ, ABT, MDT, ISRG, TMO}` by 126-day return when 200-day return is positive at 18% target vol; else bills.
- **Result:** +11.58%/yr, Sharpe +0.427, DD −46.72%, DSR 1.000 over 16,141 days; candidate.

## Thesis

After spinning off Kenvue in 2023, MedTech is `JNJ`'s second core growth pillar alongside Innovative Medicine. Markets underreact to persistent R&D efficiency across surgical robotics, diagnostics and devices, so monthly relative-strength rotation tests whether price momentum tracks innovation leaders.

## Result

From `1962-11-02` to `2026-12-23` (16,141 trading days), `jnj-medtech-peer-rotation` returned +11.51%/yr at 17.76% volatility (Sharpe +0.424, Sortino +0.622, max drawdown −46.72%, DSR 1.000), earning a `candidate` verdict. Over the full sample it trailed `1/N` (+16.57%/yr, Sharpe +0.566, max drawdown −61.31%) while cutting drawdown by 14.6 percentage points across 28 trades (88.9% in market). Post-2009 out-of-sample, it beat `1/N` on Sharpe (+0.741 vs +0.723).

## Caveats

- Peer histories enter asynchronously (`MDT` 1973, `ABT` and `TMO` 1980, `ISRG` 2000), so early decades hold a narrower set.
- Full-sample exposure-null (`p = 0.999`) and StepM do not pass, indicating survivorship and sector drift drive most of the long-run return.
