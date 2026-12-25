# VHT versus TLT defensive healthcare and Treasury duration switch

## In brief

- **Claim:** Rotating monthly between `VHT` and `TLT` pairs low-beta healthcare equities with long-duration US Treasuries to hedge equity recessions.
- **Rule:** Monthly, hold the stronger of `VHT` or `TLT` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +3.33%/yr, Sharpe +0.177, DD −37.44%, DSR 0.804 over 5,930 days; rejected.

## The claim and mechanism

`VHT` shows 0.024 daily correlation with `AGG` (`docs/tickers/VHT.md`), motivating a classic equity-bond defensive rotation.

## Results (2003-06-03 to 2026-12-24, 5,930 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +3.33% | +6.14% |
| Annualized volatility | 12.92% | — |
| Net Sharpe | +0.177 | +0.470 |
| Net Sortino | +0.247 | — |
| Max drawdown | −37.44% | −28.48% |
| Trades / Time in market | 17 / 86.7% | — |
| DSR / StepM | 0.8044 / Failed | — |
| Post-2013 OOS Sharpe | +0.335 | +0.713 |

## Caveats

- **Worse return and worse drawdown:** The 2022–2023 bond bear market plus UK offshore income tax on non-reporting `TLT` left the switch with both lower return (+3.33% vs +6.14%) and deeper drawdown (−37.44% vs −28.48%) than static 1/N, failing DSR (0.804).
