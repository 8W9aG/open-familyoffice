# VHT versus IBB broad healthcare and biotechnology switch

## In brief

- **Claim:** Rotating monthly between `VHT` and `IBB` tests whether capturing biotechnology booms while sheltering in broad healthcare beats static ownership.
- **Rule:** Monthly, hold the stronger of `VHT` or `IBB` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +3.44%/yr, Sharpe +0.191, DD −34.91%, DSR 0.830 over 6,285 days; rejected.

## The claim and mechanism

Broad healthcare (`VHT`) generates steady cash flows while biotechnology (`IBB`) concentrates early-stage R&D risk (`docs/literature/biopharmaceutical-investment-returns.md`, `docs/literature/industry-costs-of-equity.md`). Monthly momentum tests whether rotating between them harvests biotech cycles.

## Results (2002-01-03 to 2026-12-24, 6,285 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +3.44% | +8.28% |
| Annualized volatility | 13.51% | — |
| Net Sharpe | +0.191 | +0.411 |
| Net Sortino | +0.263 | — |
| Max drawdown | −34.91% | −54.63% |
| Trades / Time in market | 22 / 77.3% | — |
| DSR / StepM | 0.8302 / Failed | — |
| Post-1995 OOS Sharpe | +0.326 | +0.511 |

## Caveats

- **Biotech whipsaws and non-reporting tax:** Switching reduced drawdown by 19.7 points (−34.91% vs −54.63%), but repeated biotech trend reversals after 2015 and UK offshore income tax on non-reporting `IBB` crushed net return (+3.44% vs +8.28%) and failed DSR (0.830).
