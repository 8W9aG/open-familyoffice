# VHT versus LLY broad healthcare ETF and top-holding leader switch

## In brief

- **Claim:** Rotating monthly between `VHT` and its largest constituent `LLY` tests whether tilting into the breakout pharma leader beats broad healthcare diversification.
- **Rule:** Monthly, hold the stronger of `VHT` or `LLY` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +8.52%/yr, Sharpe +0.338, DD −37.20%, DSR 0.993 over 13,547 days; candidate.

## The claim and mechanism

`LLY` accounts for roughly 14.5% of `VHT` (`docs/tickers/VHT.md`), and both `VHT` (since 2010-09-01) and single-stock `LLY` qualify for UK capital gains tax treatment. Switching tests whether riding `LLY` momentum outperforms equal-weight ownership.

## Results (1973-04-03 to 2026-12-24, 13,547 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +8.52% | +12.22% |
| Annualized volatility | 13.27% | — |
| Net Sharpe | +0.338 | +0.394 |
| Net Sortino | +0.489 | — |
| Max drawdown | −37.20% | −61.35% |
| Trades / Time in market | 39 / 71.0% | — |
| DSR / StepM | 0.9934 / Failed | — |
| Post-2013 OOS Sharpe | +0.948 | +1.041 |

## Caveats

- **Strong OOS Sharpe, still behind 1/N:** The rule cut max drawdown by 24.2 points (−37.20% vs −61.35%) and reached +0.948 Sharpe after 2013, the highest out-of-sample Sharpe of all ten `VHT` strategies, yet still trailed static 1/N (+1.041) and carries survivorship bias from selecting `LLY` after its GLP-1 run.
