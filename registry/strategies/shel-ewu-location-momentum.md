## In brief

- **Claim:** Owning `SHEL` only when it leads `EWU` captures UK local-clientele flows and sector strength (Froot and Dabora, 1999).
- **Rule:** Weekly, hold `SHEL` at 20% target vol when 126-day `SHEL` return is positive and exceeds `EWU`; else bills.
- **Result:** +0.25%/yr, Sharpe −0.105, DD −35.81%, DSR 0.281 over 7,611 days; rejected.

## Thesis

Shell's primary listing anchors London's FTSE 100 while `SHEL` trades in New York. Requiring `SHEL` to outperform the iShares MSCI UK ETF (`EWU`) over 126 days inside a positive trend tests whether relative UK-clientele leadership persists after trading costs and tax.

## Result

From `1996-09-24` to `2026-12-23` (7,611 trading days), `shel-ewu-location-momentum` returned +0.25%/yr at 12.29% volatility (Sharpe −0.105, max drawdown −35.81%, DSR 0.281), earning a `rejected` verdict. It cut maximum drawdown by 32.0 percentage points against buy-and-hold `SHEL` (+7.05%/yr, Sharpe +0.314, max drawdown −67.76%), but invested 39.4% of days it lagged sharply on net return.

## Caveats

- Because `SHEL` is one of the largest weights in `EWU`, relative momentum between `SHEL` and `EWU` is noisy and prone to whipsaws during choppy oil regimes.
- Exposure-null testing (`p = 0.992`) rejects timing skill.
