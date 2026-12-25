# IHE versus LLY pharma ETF and flagship constituent switch

## In brief

- **Claim:** Rotating monthly between `IHE` and its largest holding `LLY` captures blockbuster growth while shedding `IHE`'s fee and offshore-fund tax drag.
- **Rule:** Monthly, hold the stronger of `IHE` or `LLY` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +9.01%/yr, Sharpe +0.369, DD −42.04%, DSR 0.997 over 13,547 days; candidate.

## The claim and mechanism

`LLY` accounts for roughly 23% of `IHE` (`docs/tickers/IHE.md`) while avoiding `IHE`'s 0.37% expense ratio, mature post-patent-cliff laggards (Grabowski and Vernon, 1992), and UK non-reporting offshore-fund tax penalty.

## Results (1973-04-03 to 2026-12-24, 13,547 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +9.01% | +11.96% |
| Annualized volatility | 13.38% | — |
| Net Sharpe | +0.369 | +0.383 |
| Net Sortino | +0.533 | — |
| Max drawdown | −42.04% | −64.61% |
| Trades / Time in market | 43 / 68.1% | — |
| DSR / StepM | 0.9966 / Failed | — |
| Post-2013 OOS Sharpe | +1.011 | +0.962 |

## Caveats

- **Sole out-of-sample winner:** This was the only rule in the ten-strategy suite to beat its benchmark out of sample (+1.011 vs +0.962 after 2013) while cutting max drawdown by 22.6 percentage points (−42.04% vs −64.61%), though selecting `LLY` in 2026 carries single-stock survivorship hindsight.
