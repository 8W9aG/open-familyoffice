# TSM versus SPY foundry leader and US broad market switch

## In brief

- **Claim:** Switching monthly between `TSM` and `SPY` with a 200-day trend filter captures semiconductor rallies while capping foundry drawdowns.
- **Rule:** Monthly, hold the stronger of `TSM` or `SPY` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +8.44%/yr, Sharpe +0.493, DD −36.29%, DSR 0.998 over 8,322 days; candidate.

## The claim and mechanism

`TSM` carries a 1.28 beta and 0.570 correlation to `SPY` (`docs/tickers/TSM.md`). Stepping into `SPY` when semiconductor momentum fades and into Treasury bills when both trend down tests whether broad-market fallback tames `TSM`'s 15-year dot-com drawdown.

## Results (1993-12-02 to 2026-12-24, 8,322 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +8.44% | +14.97% |
| Annualized volatility | 14.07% | — |
| Net Sharpe | +0.493 | +0.586 |
| Net Sortino | +0.703 | — |
| Max drawdown | −36.29% | −68.32% |
| Trades / Time in market | 23 / 83.5% | — |
| DSR / StepM | 0.9977 / Failed | — |
| Post-2013 OOS Sharpe | +0.819 | +0.999 |

## Caveats

- **Strong drawdown control, lower Sharpe:** Delivered the lowest drawdown among the monthly switches (−36.29% vs −68.32%) and third-highest Sharpe (+0.493), but lagged 1/N in both full-sample and post-2013 OOS Sharpe (+0.819 vs +0.999).
