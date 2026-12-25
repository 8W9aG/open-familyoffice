# AAPL mega-cap tech winner-take-all rotation

## In brief

- **Claim:** Holding the single strongest US mega-cap technology platform each month with a 200-day trend filter captures secular regime leaders while capping drawdown.
- **Rule:** Monthly, hold the top-1 stock among `AAPL`, `MSFT`, `GOOG`, `AMZN`, and `NVDA` by 126-day return if its 200-day return is positive, scaled to 18% volatility, else bills.
- **Result:** Net Sharpe +0.81 vs +0.74 for 1/N (1981–2026), +19.15%/yr, max drawdown −32.97% vs −76.89%, DSR 1.000, StepM passed; candidate.

## The claim and mechanism

Equity wealth concentrates heavily in a handful of platform leaders (Bessembinder, 2018), and leadership rotates across hardware cycles (Apple), cloud (Microsoft, Amazon), search (Alphabet), and AI silicon (NVIDIA). A top-1 momentum switch with an 18% volatility target concentrates in the prevailing leader while stepping to bills in crashes.

## Results (1981-10-02 to 2026-12-24, 11,399 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +19.15% | +27.88% |
| Annualized volatility | 19.01% | — |
| Net Sharpe | +0.813 | +0.736 |
| Net Sortino | +1.254 | — |
| Max drawdown | −32.97% | −76.89% |
| Trades / Time in market | 15 / 87.3% | — |
| DSR / StepM | 1.0000 / Passed | — |
| Post-2009 OOS Sharpe | +0.978 | +1.129 |

## Caveats

- **Severe survivorship hindsight:** All five tickers are 2026 multi-trillion-dollar winners chosen after the fact.
- **OOS trade-off:** Despite posting the highest full-sample Sharpe (+0.813) and CAGR (+19.15%/yr) in the ten-strategy suite with only 15 trades, it trailed equal-weight 1/N out of sample after 2009 (+0.978 vs +1.129).
