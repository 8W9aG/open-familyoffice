# AAPL versus SCHD buyback compounder and dividend value barbell

## In brief

- **Claim:** Pairing buyback-driven `AAPL` with high-dividend value `SCHD` in a monthly momentum switch cushions tech drawdowns and improves risk-adjusted returns.
- **Rule:** Monthly, hold the stronger of `AAPL` or `SCHD` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** Net Sharpe +0.63 vs +0.54 for 1/N (1981–2026), +12.08%/yr, max drawdown −29.75% vs −81.80%, OOS Sharpe +1.053 vs +1.003, DSR 1.000, StepM passed; candidate.

## The claim and mechanism

Apple returns capital primarily through share repurchases (0.3% dividend yield, Grullon and Michaely, 2004), whereas `SCHD` holds mature high-dividend US equities. Switching between the two styles with a 200-day trend gate captures value leadership during rate-hike sell-offs while keeping Apple exposure during growth expansions.

## Results (1981-10-02 to 2026-12-24, 11,399 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +12.08% | +19.48% |
| Annualized volatility | 13.63% | — |
| Net Sharpe | +0.628 | +0.543 |
| Net Sortino | +0.913 | — |
| Max drawdown | −29.75% | −81.80% |
| Trades / Time in market | 26 / 70.6% | — |
| DSR / StepM | 1.0000 / Passed | — |
| Post-2000 OOS Sharpe | +1.053 | +1.003 |

## Caveats

- **OOS outperformance:** Alongside `aapl-gld-brand-gold-barbell`, this is one of only two strategies in the ten-rule suite to beat its benchmark's Sharpe ratio out of sample (+1.053 vs +1.003 after 2000).
- **Listing date:** `SCHD` launched in October 2011, so earlier years hold `AAPL` or bills.
