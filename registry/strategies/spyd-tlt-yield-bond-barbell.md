## In brief

- **Claim:** Monthly dual-momentum rotation between high-dividend equities (`SPYD`) and long-term Treasuries (`TLT`) pairs negatively correlated income substitutes (−0.146 correlation) (Hartzmark and Solomon, 2019).
- **Rule:** Monthly, hold the stronger of `SPYD` or `TLT` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +3.65%/yr, Sharpe +0.219, DD −18.83%, DSR 0.856 over 5,930 days; rejected.

## Thesis

Income investors treat high-dividend stocks and long-term government bonds as substitutes, yet `SPYD` and `TLT` correlate at −0.146. Switching monthly into the 126-day leader under a 200-day trend filter tests whether bond-equity momentum improves net risk-adjusted returns over holding both statically.

## Result

From `2003-06-03` to `2026-12-24` (5,930 trading days), `spyd-tlt-yield-bond-barbell` returned +3.65%/yr at 11.18% volatility (Sharpe +0.219, Sortino +0.309, max drawdown −18.83%, DSR 0.856), earning a `rejected` verdict. While it achieved the lowest drawdown of the entire `SPYD` suite (−18.83% vs. −29.39% for 1/N) across 22 trades (69.6% invested, market beta −0.06), it failed DSR (0.856 < 0.95) and lagged 1/N on return (+3.65% vs. +4.83%/yr) and Sharpe (+0.219 vs. +0.301).

## Caveats

- `TLT`'s structural bear market from 2020 to 2024 dragged down both the strategy and 1/N, and spending 30.4% of days in bills capped compounding.
- Post-2015 out-of-sample Sharpe (+0.478) essentially matched 1/N (+0.470) with no net edge.
