## In brief

- **Claim:** Monthly dual-momentum rotation between equal-weight dividend large caps (`SPYD`) and Russell 2000 small caps (`IWM`) exploits size-factor cycles (Plyakha, Uppal, and Vilkov, 2021).
- **Rule:** Monthly, hold the stronger of `SPYD` or `IWM` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +3.53%/yr, Sharpe +0.197, DD −28.84%, DSR 0.841 over 6,471 days; rejected.

## Thesis

Equal weighting tilts `SPYD` down the market-cap spectrum, yielding a +0.796 correlation with `IWM`. Switching monthly into the 126-day leader under a 200-day trend filter tests whether rotating between dividend value and small-cap growth improves risk-adjusted returns over holding both.

## Result

From `2001-04-03` to `2026-12-24` (6,471 trading days), `spyd-iwm-equal-weight-size-duel` returned +3.53%/yr at 13.00% volatility (Sharpe +0.197, Sortino +0.270, max drawdown −28.84%, DSR 0.841), earning a `rejected` verdict. Across 21 trades (72.5% invested), it cut max drawdown in half versus 1/N (−28.84% vs. −58.76%), but failed DSR (0.841 < 0.95) and trailed 1/N heavily on return (+3.53% vs. +8.37%/yr) and Sharpe (+0.197 vs. +0.418).

## Caveats

- Both `SPYD` and `IWM` suffer choppy, mean-reverting drawdowns during cyclical slowdowns, whipsawing a 126/200-day momentum switch.
- Post-2012 out-of-sample Sharpe (+0.336) trailed static 1/N (+0.618).
