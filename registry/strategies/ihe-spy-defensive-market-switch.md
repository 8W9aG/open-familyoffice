# IHE versus SPY defensive pharmaceuticals and broad market switch

## In brief

- **Claim:** Switching monthly between low-beta `IHE` and `SPY` harvests defensive healthcare resilience in slowdowns while capturing broad equity expansions.
- **Rule:** Monthly, hold the stronger of `IHE` or `SPY` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +8.30%/yr, Sharpe +0.523, DD −36.13%, DSR 0.999 over 8,322 days; candidate.

## The claim and mechanism

`IHE` carries a defensive 0.71 beta to `SPY` (`docs/tickers/IHE.md`, Moskowitz and Grinblatt, 1999). Rotating between pharma and the S&P 500 under a 200-day trend filter tests whether sector timing improves on equal-weight buy-and-hold.

## Results (1993-12-02 to 2026-12-24, 8,322 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +8.30% | +10.58% |
| Annualized volatility | 12.99% | — |
| Net Sharpe | +0.523 | +0.551 |
| Net Sortino | +0.723 | — |
| Max drawdown | −36.13% | −47.76% |
| Trades / Time in market | 21 / 81.4% | — |
| DSR / StepM | 0.9987 / Failed | — |
| Post-2013 OOS Sharpe | +0.507 | +0.809 |

## Caveats

- **Offshore tax drag:** Both `IHE` and `SPY` are non-reporting UK offshore funds, so 21 switches incurred income-tax drag that left post-2013 OOS Sharpe (+0.507) well behind buy-and-hold 1/N (+0.809), despite cutting max drawdown by 11.6 percentage points.
