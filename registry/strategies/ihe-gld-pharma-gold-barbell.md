# IHE versus GLD defensive pharmaceuticals and gold barbell

## In brief

- **Claim:** Rotating monthly between `IHE` and `GLD` pairs defensive pharmaceutical drugmakers with an orthogonal gold hedge.
- **Rule:** Monthly, hold the stronger of `IHE` or `GLD` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +9.27%/yr, Sharpe +0.564, DD −45.93%, DSR 0.995 over 5,340 days; candidate.

## The claim and mechanism

`IHE` carries 18.70% volatility and 0.044 daily correlation to `GLD` (`docs/tickers/IHE.md`). Pairing defensive pharma with gold (an HMRC reporting fund since 2011) tests whether monthly momentum captures macro leadership shifts.

## Results (2005-10-04 to 2026-12-24, 5,340 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +9.27% | +11.49% |
| Annualized volatility | 14.44% | — |
| Net Sharpe | +0.564 | +0.756 |
| Net Sortino | +0.798 | — |
| Max drawdown | −45.93% | −24.61% |
| Trades / Time in market | 14 / 91.2% | — |
| DSR / StepM | 0.9953 / Failed | — |
| Post-2013 OOS Sharpe | +0.510 | +0.790 |

## Caveats

- **Tax and concentration drag:** Although this strategy posted the highest full-sample Sharpe (+0.564) and CAGR (+9.27%/yr) of the ten `IHE` rules, switching into a single leg worsened max drawdown (−45.93% vs −24.61%) and triggered UK offshore income tax on `IHE` disposals, trailing equal-weight 1/N (+0.756 Sharpe).
