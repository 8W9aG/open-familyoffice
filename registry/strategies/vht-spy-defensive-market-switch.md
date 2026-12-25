# VHT versus SPY defensive healthcare and broad market switch

## In brief

- **Claim:** Rotating monthly between `VHT` and `SPY` tests whether shifting between defensive healthcare and the broad S&P 500 improves risk-adjusted returns across business cycles.
- **Rule:** Monthly, hold the stronger of `VHT` or `SPY` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +7.40%/yr, Sharpe +0.452, DD −29.89%, DSR 0.995 over 8,322 days; candidate.

## The claim and mechanism

`VHT` carries a defensive 0.74 beta to `SPY` (`docs/tickers/VHT.md`), backed by secular demographic demand (`docs/literature/demographics-industry-returns.md`) and gradual industry information diffusion (`docs/literature/do-industries-lead-stock-markets.md`).

## Results (1993-12-02 to 2026-12-24, 8,322 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +7.40% | +10.29% |
| Annualized volatility | 13.01% | — |
| Net Sharpe | +0.452 | +0.542 |
| Net Sortino | +0.628 | — |
| Max drawdown | −29.89% | −47.76% |
| Trades / Time in market | 22 / 80.7% | — |
| DSR / StepM | 0.9953 / Failed | — |
| Post-2013 OOS Sharpe | +0.510 | +0.876 |

## Caveats

- **Post-2013 decay:** The switch cut max drawdown by 17.9 points (−29.89% vs −47.76%) and beat 1/N before 2013 (+0.779 vs +0.611), but trailed 1/N sharply after 2013 (+0.510 vs +0.876) as cash exits and `SPY`'s non-reporting offshore tax eroded returns.
