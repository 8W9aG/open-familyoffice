# IHE versus QQQ defensive pharmaceuticals and Nasdaq-100 barbell

## In brief

- **Claim:** Pairing defensive `IHE` with growth-heavy `QQQ` in a monthly dual-momentum switch captures cross-sector rotation while slashing tech drawdowns.
- **Rule:** Monthly, hold the stronger of `IHE` or `QQQ` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +6.23%/yr, Sharpe +0.388, DD −26.29%, DSR 0.978 over 6,785 days; candidate.

## The claim and mechanism

`IHE` (0.71 `SPY` beta) and `QQQ` occupy opposite ends of the equity style spectrum. Rotating between them with a 200-day trend gate tests whether defensive pharma cushions Nasdaq drawdowns.

## Results (2000-01-04 to 2026-12-24, 6,785 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +6.23% | +6.36% |
| Annualized volatility | 13.92% | — |
| Net Sharpe | +0.388 | +0.309 |
| Net Sortino | +0.534 | — |
| Max drawdown | −26.29% | −82.96% |
| Trades / Time in market | 17 / 77.2% | — |
| DSR / StepM | 0.9781 / Failed | — |
| Post-2013 OOS Sharpe | +0.597 | +0.881 |

## Caveats

- **Sole full-sample Sharpe beat and lowest drawdown:** Cut max drawdown by 56.7 percentage points (−26.29% vs −82.96%, lowest of all six candidates) and beat 1/N Sharpe over 2000–2026 (+0.388 vs +0.309), though post-2013 OOS Sharpe (+0.597) trailed equal-weight (+0.881) during the secular tech bull market.
