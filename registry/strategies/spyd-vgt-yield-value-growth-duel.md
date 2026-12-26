## In brief

- **Claim:** Monthly dual-momentum rotation between high-dividend value (`SPYD`) and mega-cap technology (`VGT`) exploits their low +0.532 correlation (Asness, Moskowitz, and Pedersen, 2013).
- **Rule:** Monthly, hold the stronger of `SPYD` or `VGT` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +6.34%/yr, Sharpe +0.386, DD −26.75%, DSR 0.965 over 5,551 days; candidate.

## Thesis

`SPYD` concentrates in Real Estate, Staples, Financials, and Utilities while `VGT` concentrates in mega-cap technology (+0.532 daily correlation). Rotating monthly toward the trailing 126-day leader under a 200-day trend filter tests whether trend-following captures style leadership swings with lower crash risk.

## Result

From `2004-12-02` to `2026-12-24` (5,551 trading days), `spyd-vgt-yield-value-growth-duel` returned +6.34%/yr at 14.81% volatility (Sharpe +0.386, Sortino +0.529, max drawdown −26.75%, DSR 0.965), earning a `candidate` verdict. It cut max drawdown in half relative to 1/N `{SPYD, VGT}` (−26.75% vs. −54.65%) across 15 trades while invested 83.7% of days, but lagged 1/N on return (+6.34% vs. +11.68%/yr) and Sharpe (+0.386 vs. +0.600) and did not pass StepM.

## Caveats

- Stepping into bills and capping volatility at 15% sacrificed compounding during long technology bull runs, costing over 5 percentage points a year relative to 1/N.
- `SPYD` only enters the sample in October 2015, so the 2004–2015 portion reflects `VGT` and bills alone.
