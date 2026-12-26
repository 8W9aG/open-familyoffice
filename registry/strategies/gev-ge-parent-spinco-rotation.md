## In brief

- **Claim:** Rotating monthly between spin-off `GEV` and former parent `GE` captures post-separation valuation leadership while trimming single-industrial drawdowns (Krishnaswami and Subramaniam, 1999; Desai and Jain, 1999).
- **Rule:** Monthly, hold the stronger of `GEV` or `GE` by 126-day return when its 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** +8.19%/yr, Sharpe +0.296, DD -40.93%, DSR 0.991 over 16,142 days; candidate.

## Thesis

General Electric's `2024-04-02` spin-off split gas-power and grid equipment (`GEV`) from jet engines (`GE`), reducing conglomerate information asymmetry (Krishnaswami and Subramaniam, 1999). Pairing them in a dual-momentum switch tests whether following relative strength between spinco and parent beats static equal weight while capping severe industrial drawdowns.

## Result

From `1962-11-02` to `2026-12-24` (16,142 trading days), `gev-ge-parent-spinco-rotation` returned +8.19%/yr at 15.55% volatility (Sharpe +0.296, Sortino +0.432, max drawdown −40.93%, DSR 0.991), earning a `candidate` verdict. Across 45 trades (64.4% time in market), it cut `1/N`'s −86.08% drawdown by 45.2 percentage points while trailing full-sample `1/N` Sharpe (+0.296 vs +0.351). Post-1993 out-of-sample Sharpe beat `1/N` (+0.675 vs +0.480 over 8,301 days).

## Caveats

- `GEV` enters only in April 2024, so pre-2024 history is entirely `GE` trend-following against Treasury bills.
- Fails StepM and exposure null (`p = 0.711`), indicating risk compression rather than proven timing alpha.
