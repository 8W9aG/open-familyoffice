## In brief

- **Claim:** Rotating monthly across `PWR` and three regulated electric utilities (`NEE`, `DUK`, `SO`) captures rate-base capex cycles (Averch and Johnson, 1962).
- **Rule:** Monthly, hold the top 2 of `{PWR, NEE, DUK, SO}` by 126-day return when 200-day return is positive at 20% target vol; else bills.
- **Result:** +10.42%/yr, Sharpe +0.414, DD −43.37%, DSR 0.999 over 13,356 days; candidate.

## Thesis

Under fair-return regulation, electric utilities expand physical transmission rate base, funding Quanta Services' construction backlog. Rotating monthly between the grid builder and its regulated utility customers tests whether relative momentum captures shifts between defensive yield and infrastructure growth.

## Result

From `1974-01-03` to `2026-12-23` (13,356 trading days), `pwr-utility-capex-rotation` returned +10.42%/yr at 16.50% volatility (Sharpe +0.414, Sortino +0.601, max drawdown −43.37%, DSR 0.999), earning a `candidate` verdict. Across 25 trades (87.7% in market), it cut `1/N`'s −54.82% drawdown by 11.5 percentage points while trailing raw `1/N` Sharpe (+0.414 vs +0.488). The entire sample sits post-1962 OOS (Sharpe +0.681 vs +0.711).

## Caveats

- `PWR` enters in 1998, leaving the first 24 years confined to regulated utilities.
- Exposure-null (`p = 0.878`) shows no standalone timing alpha above exposure-matched buy-and-hold.
