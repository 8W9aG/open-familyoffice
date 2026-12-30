# AAAU and SLV precious-metals momentum

## In brief

- **Claim:** Rotating monthly into the stronger of `AAAU` and `SLV` captures silver blow-offs while retreating to gold or cash in bear markets.
- **Rule:** Monthly, hold the top-1 of `AAAU` and `SLV` by 126-day return when positive, else T-bills.
- **Result:** Net +5.40%/yr, Sharpe +0.27, max drawdown -65.8%; rejected.

## Thesis

Grounded in Moskowitz, Ooi, and Pedersen (2012), Ivanov (2013), and [AAAU.md](../../docs/tickers/AAAU.md) (`data_through: 2026-12-29`). Silver exhibits higher beta and sharper momentum bursts than gold. Testing a 126-day winner-take-all switch evaluates whether concentrating into the leading metal beats passive precious-metals exposure.

## Result

Over 2006-11-02 to 2026-12-29 (5,069 bars, with `AAAU` joining at listing on 2018-08-15), net return was +5.40%/yr at 25.20% volatility (Sharpe +0.268, Sortino +0.357, max drawdown -65.81%) versus +5.94%/yr (Sharpe +0.290, max drawdown -72.37%) for 1/N buy-and-hold. It failed DSR (0.886) and StepM (`rejected`), as chasing silver spikes exposed the book to severe mean-reversion crashes.
