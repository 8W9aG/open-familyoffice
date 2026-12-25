# TSM versus AAPL foundry supplier and consumer platform switch

## In brief

- **Claim:** Rotating monthly between `TSM` and `AAPL` pairs leading-edge wafer fabrication with its anchor consumer-platform customer while capping crash drawdowns.
- **Rule:** Monthly, hold the stronger of `TSM` or `AAPL` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +10.22%/yr, Sharpe +0.496, DD −38.74%, DSR 1.000 over 11,399 days; candidate.

## The claim and mechanism

`AAPL` has long anchored `TSM`'s newest 3nm and 2nm process nodes (Cohen and Frazzini, 2008; Barrot and Sauvagnat, 2016). Switching between capital-intensive wafer fabrication and capital-light consumer services balances hardware cycles while cutting joint drawdowns.

## Results (1981-10-02 to 2026-12-24, 11,399 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +10.22% | +18.09% |
| Annualized volatility | 14.12% | — |
| Net Sharpe | +0.496 | +0.510 |
| Net Sortino | +0.717 | — |
| Max drawdown | −38.74% | −81.41% |
| Trades / Time in market | 27 / 71.2% | — |
| DSR / StepM | 0.9996 / Passed | — |
| Post-2004 OOS Sharpe | +0.933 | +1.023 |

## Caveats

- **Sole StepM pass:** This was the only strategy in the ten-rule `TSM` suite to pass `StepM`, cutting max drawdown by 42.7 percentage points while nearly matching 1/N's full-sample Sharpe (+0.496 vs +0.510). Note that pre-1997 bars trade `AAPL` versus bills before `TSM`'s NYSE ADR listed.
