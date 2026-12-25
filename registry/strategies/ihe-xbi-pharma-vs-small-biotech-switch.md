# IHE versus XBI large-cap pharma and equal-weight biotech switch

## In brief

- **Claim:** Rotating monthly between defensive `IHE` and high-beta equal-weight biotech `XBI` harvests biotech booms while stepping back into large pharma in downturns.
- **Rule:** Monthly, hold the stronger of `IHE` or `XBI` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +6.28%/yr, Sharpe +0.383, DD −41.00%, DSR 0.957 over 5,046 days; candidate.

## The claim and mechanism

`IHE` holds mature mega-cap drugmakers (18.7% vol) while `XBI` equal-weights smaller rate-sensitive biotechs (Thakor et al., 2017). Monthly relative-strength rotation tests whether stepping out of `XBI` during rate-hike drawdowns improves risk-adjusted returns.

## Results (2006-12-04 to 2026-12-24, 5,046 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +6.28% | +11.30% |
| Annualized volatility | 14.52% | — |
| Net Sharpe | +0.383 | +0.526 |
| Net Sortino | +0.540 | — |
| Max drawdown | −41.00% | −40.53% |
| Trades / Time in market | 17 / 81.1% | — |
| DSR / StepM | 0.9568 / Failed | — |
| Post-2015 OOS Sharpe | +0.195 | +0.486 |

## Caveats

- **Barely cleared DSR:** Both `IHE` and `XBI` are UK non-reporting offshore funds, so switching left drawdown slightly worse than 1/N (−41.00% vs −40.53%) and dragged post-2015 OOS Sharpe to +0.195 vs +0.486.
