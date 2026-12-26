## In brief

- **Claim:** Switching monthly between `IBKR` and `SCHW` captures shifts between automated benchmark-linked brokerage growth and incumbent retail cash-sweep franchises (Schwarz et al., 2025).
- **Rule:** Monthly, hold the stronger of `IBKR` or `SCHW` by 126-day return when its 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** +9.74%/yr, Sharpe +0.432, DD -66.18%, DSR 0.996 over 9,672 days; candidate.

## Thesis

`IBKR` pays benchmark-linked interest on idle client cash and avoids PFOF on its Pro tier, whereas `SCHW` relies on low-yield cash-sweep deposits and wealth-management scale. Monthly dual momentum tests whether relative strength rotates away from cash-sorting stress and captures broker leadership.

## Result

From `1988-08-02` to `2026-12-24` (9,672 trading days), `ibkr-schw-brokerage-duel` returned +9.74%/yr at 18.27% volatility (Sharpe +0.432, Sortino +0.634, max drawdown −66.18%, DSR 0.996), earning a `candidate` verdict. Across 29 trades (72.5% time in market), it cut `1/N`'s −86.81% drawdown by 20.6 percentage points and **beat `1/N` post-2022 out of sample** (+1.084 vs +0.976 over 999 days), while trailing full-sample `1/N` Sharpe (+0.432 vs +0.594).

## Caveats

- Pre-2007 history consists solely of `SCHW`, including its 2000–2002 post-bubble collapse.
- Fails StepM, `excess after costs and tax`, and exposure null (`p = 0.925`).
