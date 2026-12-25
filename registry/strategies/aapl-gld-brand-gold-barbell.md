# AAPL versus GLD consumer platform and gold barbell

## In brief

- **Claim:** Rotating monthly between `AAPL` and `GLD` with a 200-day trend filter and 15% volatility target cuts Apple's 81.8% crash risk while lifting risk-adjusted return.
- **Rule:** Monthly, hold the stronger of `AAPL` or `GLD` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** Net Sharpe +0.63 vs +0.49 for 1/N (1981–2026), +12.28%/yr, max drawdown −29.75% vs −81.80%, OOS Sharpe +1.114 vs +1.003, DSR 1.000, StepM passed; candidate.

## The claim and mechanism

`AAPL` has near-zero daily correlation to `GLD` (0.015, beta 0.03 over 5,559 days in `docs/tickers/AAPL.md`) while carrying 43.57% annualized volatility and an 81.80% historical drawdown. Pairing a high-volatility consumer platform compounder with an orthogonal monetary hedge allows the book to rotate out of equity drawdowns instead of absorbing them.

## Results (1981-10-02 to 2026-12-24, 11,399 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +12.28% | +16.77% |
| Annualized volatility | 13.96% | — |
| Net Sharpe | +0.629 | +0.490 |
| Net Sortino | +0.913 | — |
| Max drawdown | −29.75% | −81.80% |
| Trades / Time in market | 24 / 71.2% | — |
| DSR / StepM | 1.0000 / Passed | — |
| Post-2013 OOS Sharpe | +1.114 | +1.003 |

## Caveats

- **Survivorship:** Selecting `AAPL` in 2026 carries hindsight over its 1981–2026 run, and `GLD` listed in November 2004 so the pre-2004 period trades `AAPL` versus Treasury bills alone.
- **Excess test:** The rule failed the strict monthly excess-over-benchmark test (p = 0.643) because vol targeting to 14.0% sacrifices raw return against unscaled buy-and-hold.
