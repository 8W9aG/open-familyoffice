# AAPL versus TLT equity growth and long-duration Treasury switch

## In brief

- **Claim:** Rotating monthly between `AAPL` and `TLT` hedges equity bear markets with long-duration Treasury bonds while preserving upside in tech expansions.
- **Rule:** Monthly, hold the stronger of `AAPL` or `TLT` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** Net Sharpe +0.56 vs +0.42 for 1/N (1981–2026), +11.26%/yr, max drawdown −29.75% vs −81.39%, DSR 1.000, StepM passed; candidate.

## The claim and mechanism

`AAPL` has near-zero daily correlation to investment-grade US bonds (−0.011 to `AGG` in `docs/tickers/AAPL.md`). Pairing `AAPL` with `TLT` tests whether Treasury duration cushions equity crashes and whether a 200-day trend filter sidesteps the post-2021 bond bear market.

## Results (1981-10-02 to 2026-12-24, 11,399 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +11.26% | +13.58% |
| Annualized volatility | 13.83% | — |
| Net Sharpe | +0.565 | +0.422 |
| Net Sortino | +0.823 | — |
| Max drawdown | −29.75% | −81.39% |
| Trades / Time in market | 26 / 70.9% | — |
| DSR / StepM | 0.9999 / Passed | — |
| Post-2013 OOS Sharpe | +0.908 | +1.002 |

## Caveats

- **Lowest Sharpe among monthly switches:** Although it beat 1/N by +0.143 Sharpe over the full sample and avoided the 2022–2023 bond collapse via the trend gate, `TLT` delivered the weakest return (+11.26%/yr) and Sharpe (+0.565) of the eight monthly switches.
- **Listing date:** `TLT` launched in July 2002, so pre-2002 bars trade `AAPL` versus bills.
