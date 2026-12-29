# TXT versus GLD durables and gold barbell

## In brief

- **Claim:** Pairing high-beta durable-goods stock `TXT` with zero-correlation gold (`GLD`) via dual momentum cuts crisis drawdowns while preserving upside.
- **Rule:** Monthly, hold the stronger of `TXT` or `GLD` by 126-day return when its 200-day return is positive, scaled to 15% volatility, else T-bills.
- **Result:** Net +7.02%/yr, Sharpe +0.24, max drawdown -29.0%; candidate.

## Thesis

Grounded in Gomes, Kogan, and Yogo (2009), Antonacci (2014), and [TXT.md](../../docs/tickers/TXT.md) (`data_through: 2026-12-28`). `TXT` and `GLD` correlate at 0.032 daily, pairing credit-expansion cyclicality with a monetary crisis hedge.

## Result

Over 1974-01-03 to 2026-12-28 (13,358 bars), net return was +7.02%/yr at 13.95% volatility (Sharpe +0.240, Sortino +0.338, max drawdown -29.01%) versus +9.90%/yr (Sharpe +0.318, max drawdown -72.96%) for 1/N buy-and-hold. It passed the deflated Sharpe ratio gate (`candidate`), slashed max drawdown by 44 percentage points versus 1/N (and 66 points versus `TXT`), and beat 1/N out of sample after 2013 (+0.628 vs. +0.581 Sharpe) once `GLD` was live, though it failed StepM.
