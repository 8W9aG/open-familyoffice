## In brief

- **Claim:** Gating `PWR` on positive 200-day trend and `VIXCLS < 25` avoids stressed Condition 4 losses (Moreira and Muir, 2017).
- **Rule:** Weekly, hold `PWR` at 25% target vol when 200-day return is positive and `VIXCLS` is below 25; else bills.
- **Result:** +8.52%/yr, Sharpe +0.397, DD −48.94%, DSR 0.982 over 7,059 days; candidate.

## Thesis

`PWR` averages positive daily returns (+0.143%) at 2.48% daily volatility in calm regimes but turns negative (−0.061%/day at 4.91% daily volatility) in stressed steep-curve Condition 4 markets. Combining a 200-day trend filter with a `VIXCLS < 25` cap tests whether exiting stressed markets tames tail risk.

## Result

From `1998-12-01` to `2026-12-23` (7,059 trading days), `pwr-vix-infrastructure-vol-target` returned +8.52%/yr at 19.99% volatility (Sharpe +0.397, Sortino +0.588, max drawdown −48.94%, DSR 0.982), earning the sole single-stock `candidate` verdict in the PWR suite. Across 72 trades (61.0% in market), it cut buy-and-hold's −97.07% drawdown by 48.1 percentage points and beat buy-and-hold pre-2015 (+0.513 vs +0.342), while trailing post-2015 OOS (+0.479 vs +1.103).

## Caveats

- Stepping out whenever `VIXCLS >= 25` missed sharp V-shaped post-2020 infrastructure rebounds.
- Exposure-null (`p = 0.797`) shows the gate works as a drawdown brake rather than an alpha generator.
