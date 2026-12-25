# TSM versus SMH foundry single-name and semiconductor ETF switch

## In brief

- **Claim:** Switching monthly between `TSM` and `SMH` cushions Taiwan-specific sell-offs by rotating into the broader semiconductor ETF when `TSM` lags.
- **Rule:** Monthly, hold the stronger of `TSM` or `SMH` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +5.39%/yr, Sharpe +0.308, DD −51.03%, DSR 0.950 over 7,143 days; rejected.

## The claim and mechanism

Because `TSM` is a top weight inside `SMH`, rotating between the single-name foundry and the diversified semiconductor ETF tests whether sector breadth improves risk-adjusted returns during single-stock drawdowns.

## Results (1998-08-04 to 2026-12-24, 7,143 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +5.39% | +17.37% |
| Annualized volatility | 14.07% | — |
| Net Sharpe | +0.308 | +0.570 |
| Net Sortino | +0.438 | — |
| Max drawdown | −51.03% | −85.85% |
| Trades / Time in market | 18 / 77.3% | — |
| DSR / StepM | 0.9496 / Failed | — |
| Post-2013 OOS Sharpe | +0.819 | +1.042 |

## Caveats

- **Rejected on DSR and drawdown:** High overlap between `TSM` and `SMH` offered little diversification in semiconductor bear markets, leaving max drawdown at −51.03% (above the 50% cap) and DSR at 0.9496 (just below 0.95).
