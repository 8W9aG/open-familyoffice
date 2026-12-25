# AAPL versus QQQ flagship single-name and Nasdaq-100 switch

## In brief

- **Claim:** Rotating monthly between `AAPL` and `QQQ` with a 200-day trend filter reduces single-name crash exposure while preserving Nasdaq-100 upside.
- **Rule:** Monthly, hold the stronger of `AAPL` or `QQQ` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** Net Sharpe +0.59 vs +0.46 for 1/N (1981–2026), +11.49%/yr, max drawdown −29.75% vs −81.39%, DSR 1.000, StepM passed; candidate.

## The claim and mechanism

Because `AAPL` is a flagship Nasdaq-100 constituent, switching into `QQQ` during Apple product pauses avoids idiosyncratic hardware stalls while keeping exposure to US large-cap growth.

## Results (1981-10-02 to 2026-12-24, 11,399 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +11.49% | +15.71% |
| Annualized volatility | 13.86% | — |
| Net Sharpe | +0.586 | +0.465 |
| Net Sortino | +0.848 | — |
| Max drawdown | −29.75% | −81.39% |
| Trades / Time in market | 27 / 71.1% | — |
| DSR / StepM | 1.0000 / Passed | — |
| Post-2013 OOS Sharpe | +0.781 | +1.004 |

## Caveats

- **High overlap:** `AAPL` is a major weight inside `QQQ`, limiting diversification benefits and causing post-2013 OOS Sharpe (+0.781) to trail both the benchmark (+1.004) and more orthogonal barbells like `GLD` and `SCHD`.
- **Listing date:** `QQQ` launched in March 1999, so earlier bars trade `AAPL` versus bills.
