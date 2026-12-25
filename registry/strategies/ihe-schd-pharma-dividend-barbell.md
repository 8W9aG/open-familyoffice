# IHE versus SCHD pharmaceuticals and dividend equity barbell

## In brief

- **Claim:** Pairing defensive `IHE` with dividend-value `SCHD` in a monthly momentum switch preserves low-volatility compounding across value and healthcare cycles.
- **Rule:** Monthly, hold the stronger of `IHE` or `SCHD` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +7.40%/yr, Sharpe +0.507, DD −27.00%, DSR 0.988 over 4,987 days; candidate.

## The claim and mechanism

Both `IHE` and `SCHD` tilt toward cash-generative, lower-beta US equities. Rotating monthly between them tests whether defensive style switching reduces drawdowns further without sacrificing Sharpe.

## Results (2007-03-02 to 2026-12-24, 4,987 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +7.40% | +10.98% |
| Annualized volatility | 12.53% | — |
| Net Sharpe | +0.507 | +0.650 |
| Net Sortino | +0.711 | — |
| Max drawdown | −27.00% | −38.41% |
| Trades / Time in market | 16 / 80.7% | — |
| DSR / StepM | 0.9880 / Failed | — |
| Post-2013 OOS Sharpe | +0.443 | +0.776 |

## Caveats

- **Double offshore-fund drag:** Cut max drawdown by 11.4 percentage points (−27.00% vs −38.41%), but switching between two non-reporting UK offshore ETFs sacrificed both full-sample (+0.507 vs +0.650) and post-2013 OOS Sharpe (+0.443 vs +0.776).
