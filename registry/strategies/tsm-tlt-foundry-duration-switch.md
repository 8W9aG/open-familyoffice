# TSM versus TLT foundry equity and long-duration Treasury switch

## In brief

- **Claim:** Pairing `TSM` with `TLT` in a monthly dual-momentum switch hedges semiconductor crashes using negatively correlated long-duration Treasuries.
- **Rule:** Monthly, hold the stronger of `TSM` or `TLT` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +3.02%/yr, Sharpe +0.137, DD −42.86%, DSR 0.767 over 7,143 days; rejected.

## The claim and mechanism

`TSM` shows negative daily correlation to investment-grade US bonds (−0.060 to `AGG`, beta −0.40 in `docs/tickers/TSM.md`). Pairing `TSM` with `TLT` tests whether Treasury duration cushions equity crashes while the 200-day trend gate avoids bond bear markets.

## Results (1998-08-04 to 2026-12-24, 7,143 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +3.02% | +13.36% |
| Annualized volatility | 13.98% | — |
| Net Sharpe | +0.137 | +0.488 |
| Net Sortino | +0.195 | — |
| Max drawdown | −42.86% | −78.75% |
| Trades / Time in market | 23 / 80.8% | — |
| DSR / StepM | 0.7669 / Failed | — |
| Post-2013 OOS Sharpe | +0.474 | +0.979 |

## Caveats

- **Rejected decisively:** Rotating into `TLT` during `TSM`'s choppy 2000–2017 span and post-2021 rate shocks crushed annualized return to +3.02%/yr (Sharpe +0.137, DSR 0.7669).
