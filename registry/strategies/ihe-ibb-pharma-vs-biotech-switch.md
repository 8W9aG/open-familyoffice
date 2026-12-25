# IHE versus IBB large-cap pharma and biotechnology switch

## In brief

- **Claim:** Switching monthly between mature pharma `IHE` and broad biotech `IBB` captures alternating life-sciences leadership cycles.
- **Rule:** Monthly, hold the stronger of `IHE` or `IBB` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +2.49%/yr, Sharpe +0.122, DD −54.31%, DSR 0.729 over 6,285 days; rejected.

## The claim and mechanism

`IHE` concentrates in profitable large-cap drugmakers while `IBB` tilts toward R&D-stage biotech (Thakor et al., 2017; `docs/tickers/IHE.md`). Rotating between them tests whether intra-healthcare momentum adds value.

## Results (2002-01-03 to 2026-12-24, 6,285 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +2.49% | +8.22% |
| Annualized volatility | 13.73% | — |
| Net Sharpe | +0.122 | +0.398 |
| Net Sortino | +0.170 | — |
| Max drawdown | −54.31% | −54.63% |
| Trades / Time in market | 27 / 72.3% | — |
| DSR / StepM | 0.7292 / Failed | — |
| Post-2015 OOS Sharpe | −0.062 | +0.484 |

## Caveats

- **Rejected decisively:** Switching 27 times between two non-reporting UK offshore healthcare ETFs combined offshore income-tax drag with `IBB`'s prolonged post-2015 slump, yielding −0.062 OOS Sharpe and a −54.31% drawdown.
