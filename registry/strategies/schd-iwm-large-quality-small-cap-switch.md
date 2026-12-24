## In brief

- **Claim:** Monthly momentum switching between `SCHD` and `IWM` pairs low-beta quality defense with small-cap recoveries (Frazzini and Pedersen, 2014).
- **Rule:** Monthly, hold the stronger of `SCHD` or `IWM` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +3.21%/yr, Sharpe +0.173, DD −35.08%, DSR 0.809 over 6,471 days; rejected.

## Thesis

Low-beta quality dividend stocks (`SCHD`, beta 0.80) protect during late-cycle slowdowns while small caps (`IWM`) lead early-cycle recoveries. Switching monthly between `SCHD` and `IWM` under a 200-day trend gate tests whether cycle rotation beats a static 50/50 split.

## Result

From `2001-04-03` to `2026-12-24` (6,471 trading days), `schd-iwm-large-quality-small-cap-switch` returned +3.21%/yr at 12.84% volatility (Sharpe +0.173, Sortino +0.237, max drawdown −35.08%, DSR 0.809), earning a `rejected` verdict. Although it cut max drawdown versus equal-weight `{SCHD, IWM}` (−35.08% vs. −58.76%) across 23 trades while invested 74.5% of days, it lagged equal weight on return (+3.21% vs. +9.16%/yr) and post-2012 out-of-sample Sharpe (+0.292 vs. +0.772).

## Caveats

- `IWM` experienced repeated false breakouts after 2021, whipsawing the 126-day momentum selector.
- Before `SCHD` listed in October 2011, the rule held `IWM` or Treasury bills alone.
