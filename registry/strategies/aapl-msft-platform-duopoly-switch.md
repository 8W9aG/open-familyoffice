# AAPL versus MSFT capital-light and hyperscaler platform switch

## In brief

- **Claim:** Rotating monthly between `AAPL` and `MSFT` captures multi-year leadership cycles between consumer hardware-services and enterprise cloud while capping crash drawdowns.
- **Rule:** Monthly, hold the stronger of `AAPL` or `MSFT` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** Net Sharpe +0.73 vs +0.65 for 1/N (1981–2026), +14.45%/yr, max drawdown −28.46% vs −76.89%, DSR 1.000, StepM passed; candidate.

## The claim and mechanism

Apple runs a capital-light consumer ecosystem ($9.0 billion FY2026 capex) while Microsoft operates a capital-intensive cloud and AI hyperscaler (`docs/tickers/AAPL.md`, Titman, Wei and Xie, 2004). Across four decades of shared history, leadership alternates between the two platforms, and a 200-day trend filter steps into Treasury bills during broad tech crashes.

## Results (1981-10-02 to 2026-12-24, 11,399 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +14.45% | +22.68% |
| Annualized volatility | 14.92% | — |
| Net Sharpe | +0.734 | +0.653 |
| Net Sortino | +1.071 | — |
| Max drawdown | −28.46% | −76.89% |
| Trades / Time in market | 17 / 82.2% | — |
| DSR / StepM | 1.0000 / Passed | — |
| Post-2013 OOS Sharpe | +0.947 | +1.153 |

## Caveats

- **OOS lag:** While the rule cut max drawdown by 48.4 percentage points and achieved the lowest drawdown among all nine candidates, it trailed equal-weight `AAPL`/`MSFT` out of sample after 2013 (+0.947 vs +1.153) when both platforms compounded together.
- **Survivorship:** Both `AAPL` and `MSFT` are known multi-trillion-dollar winners in 2026.
