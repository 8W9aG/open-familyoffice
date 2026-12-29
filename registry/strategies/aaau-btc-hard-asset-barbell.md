# AAAU and BTC-USD hard-asset barbell

## In brief

- **Claim:** Pairing `AAAU` with `BTC-USD` (`0.150` correlation) captures monetary-debasement upside while cutting crypto drawdowns sharply.
- **Rule:** Monthly, hold each of `AAAU` and `BTC-USD` with positive 200-day return, inverse-volatility weighted to 15% volatility, else T-bills.
- **Result:** Net +19.82%/yr, Sharpe +1.11, max drawdown -19.3%; candidate.

## Thesis

Grounded in Erb and Harvey (2013) and [AAAU.md](../../docs/tickers/AAAU.md) (`data_through: 2026-12-29`). `AAAU` exhibits `0.150` correlation (`β = 0.05`) with `BTC-USD` while charging a 0.18% sponsor fee. Inverse-volatility weighting lets low-volatility bullion carry the bulk of capital while capping Bitcoin's tail risk.

## Result

Over 2016-03-02 to 2026-12-29 (3,955 bars, with `AAAU` joining at listing on 2018-08-15), net return was +19.82%/yr at 15.25% volatility (Sharpe +1.113, Sortino +1.652, max drawdown -19.32%) versus +49.52%/yr (Sharpe +1.042, max drawdown -76.63%) for 1/N buy-and-hold. It passed both DSR (1.000) and StepM (`candidate`), beating 1/N on Sharpe and cutting drawdown by three quarters, though it failed the UK after-tax excess check.
