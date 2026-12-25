# AAPL short-term weekly post-drop reversion

## In brief

- **Claim:** Buying `AAPL` after sharp 5-day sell-offs below −5% inside a positive 200-day trend captures short-term oversold bounces.
- **Rule:** Weekly, hold `AAPL` scaled to 15% volatility when its 200-day return is positive and its trailing 5-day return is below −5%, else Treasury bills.
- **Result:** Net Sharpe −0.28 vs +0.57 for buy-and-hold (1981–2026), +2.21%/yr, max drawdown −19.79% vs −81.80%, DSR 0.029, StepM failed; rejected.

## The claim and mechanism

`AAPL` suffers heavy-tailed sell-offs (kurtosis 21.79, lower Hill tail exponent 2.86 in `docs/tickers/AAPL.md`). Following Lehmann (1990), this rule tests whether sharp weekly drops inside a rising trend mean-revert over the following week or signal the start of deeper declines.

## Results (1981-10-06 to 2026-12-24, 11,397 days)

| Metric | Net strategy | Buy-and-hold |
| --- | ---: | ---: |
| Annualized return | +2.21% | +21.05% |
| Annualized volatility | 5.05% | 43.33% |
| Net Sharpe | −0.282 | +0.569 |
| Net Sortino | −0.385 | +0.829 |
| Max drawdown | −19.79% | −81.80% |
| Trades / Time in market | 142 / 7.1% | — |
| DSR / StepM | 0.0290 / Failed | — |
| Post-1986 OOS Sharpe | +0.265 | +0.682 |

## Caveats

- **Refuted decisively:** With only 7.1% time in market and 142 trades, the strategy earned less than Treasury bills (+2.21%/yr, Sharpe −0.282) because Apple's sharp weekly drops frequently cluster during earnings warnings and regime breaks rather than bouncing cleanly within five sessions.
