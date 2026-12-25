# TSM versus NVDA foundry supplier and AI accelerator customer switch

## In brief

- **Claim:** Rotating monthly between `TSM` and `NVDA` captures alternating leadership between the leading-edge foundry and its flagship AI accelerator customer.
- **Rule:** Monthly, hold the stronger of `TSM` or `NVDA` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +10.60%/yr, Sharpe +0.619, DD −51.95%, DSR 1.000 over 7,143 days; candidate.

## The claim and mechanism

`TSM` fabricates `NVDA`'s leading-edge AI GPUs and CoWoS packaging (Cohen and Frazzini, 2008; Barrot and Sauvagnat, 2016). Switching monthly between supplier and customer concentrates in the faster-compounding leg of the AI hardware cycle while stepping to bills in crashes.

## Results (1998-08-04 to 2026-12-24, 7,143 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +10.60% | +28.82% |
| Annualized volatility | 15.29% | — |
| Net Sharpe | +0.619 | +0.750 |
| Net Sortino | +0.948 | — |
| Max drawdown | −51.95% | −81.58% |
| Trades / Time in market | 15 / 82.2% | — |
| DSR / StepM | 0.9995 / Failed | — |
| Post-2004 OOS Sharpe | +0.994 | +0.923 |

## Caveats

- **Sole OOS winner, high drawdown:** This strategy posted the highest full-sample Sharpe (+0.619) and was the only rule in the ten-strategy suite to beat its benchmark out of sample (+0.994 vs +0.923 after 2004), though its −51.95% max drawdown breached 50% and both tickers carry 2026 survivorship hindsight.
