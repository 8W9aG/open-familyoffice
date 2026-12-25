# VHT versus IHE broad healthcare and concentrated pharmaceuticals switch

## In brief

- **Claim:** Rotating monthly between `VHT` and `IHE` tests whether switching between broad 400-stock healthcare and concentrated pharmaceuticals adds value net of taxes.
- **Rule:** Monthly, hold the stronger of `VHT` or `IHE` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +6.55%/yr, Sharpe +0.433, DD −37.83%, DSR 0.979 over 5,551 days; candidate.

## The claim and mechanism

`VHT` diversifies across 400+ healthcare companies with HMRC reporting status, whereas `IHE` concentrates roughly 45% in `LLY` and `JNJ` without reporting status (`docs/tickers/VHT.md`, `docs/literature/industry-costs-of-equity.md`).

## Results (2004-12-02 to 2026-12-24, 5,551 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +6.55% | +10.33% |
| Annualized volatility | 13.30% | — |
| Net Sharpe | +0.433 | +0.583 |
| Net Sortino | +0.607 | — |
| Max drawdown | −37.83% | −38.73% |
| Trades / Time in market | 18 / 80.5% | — |
| DSR / StepM | 0.9790 / Failed | — |
| Post-1995 OOS Sharpe | +0.580 | +0.708 |

## Caveats

- **Correlated whipsaw and tax drag:** High overlap between `VHT` and `IHE` produced frequent leadership reversals, while every rotation into non-reporting `IHE` triggered UK offshore income tax on realised gains, leaving the switch 378 bps per year behind 1/N.
