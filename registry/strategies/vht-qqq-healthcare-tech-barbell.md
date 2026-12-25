# VHT versus QQQ defensive healthcare and growth technology barbell

## In brief

- **Claim:** Rotating monthly between `VHT` and `QQQ` pairs low-beta defensive healthcare with high-beta Nasdaq-100 growth to cap tech crash drawdowns.
- **Rule:** Monthly, hold the stronger of `VHT` or `QQQ` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +5.71%/yr, Sharpe +0.352, DD −24.29%, DSR 0.966 over 6,785 days; candidate.

## The claim and mechanism

Healthcare's 0.74 market beta and demographic demand (`docs/literature/demographics-industry-returns.md`) contrast sharply with `QQQ`'s growth sensitivity (`docs/literature/do-industries-lead-stock-markets.md`), creating wide dispersion during equity bear markets.

## Results (2000-01-04 to 2026-12-24, 6,785 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +5.71% | +6.11% |
| Annualized volatility | 13.78% | — |
| Net Sharpe | +0.352 | +0.301 |
| Net Sortino | +0.485 | — |
| Max drawdown | −24.29% | −82.96% |
| Trades / Time in market | 18 / 77.8% | — |
| DSR / StepM | 0.9662 / Failed | — |
| Post-2013 OOS Sharpe | +0.535 | +0.950 |

## Caveats

- **Crash protection versus bull-market lag:** This was the sole `VHT` strategy to beat 1/N full-sample Sharpe (+0.352 vs +0.301) and posted the lowest candidate max drawdown (−24.29% vs −82.96%). Out of sample after 2013, however, static 1/N (+0.950) beat switching (+0.535) easily.
