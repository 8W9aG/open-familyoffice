# AAAU dollar and bullion trend filter

## In brief

- **Claim:** Holding `AAAU` whenever the US dollar weakens or gold trends higher avoids prolonged strong-dollar drawdowns.
- **Rule:** Weekly, hold `AAAU` if `DX-Y.NYB` is below its 126-bar mean or `AAAU` is above its 126-bar mean, else T-bills.
- **Result:** Net +11.94%/yr, Sharpe +0.61, max drawdown -26.8%; candidate.

## Thesis

Grounded in Capie, Mills, and Wood (2005) and [AAAU.md](../../docs/tickers/AAAU.md) (`data_through: 2026-12-29`). Replicates the `gold-dollar-trend-dxy` candidate rule on `AAAU`, staying invested during global-demand rallies even when the dollar strengthens, and exiting only when both dollar strength and gold weakness align.

## Result

Over 2019-02-20 to 2026-12-29 (1,976 bars), net return was +11.94%/yr at 15.69% volatility (Sharpe +0.614, Sortino +0.845, max drawdown -26.84%, 77.4% time in market) versus +13.02%/yr at 18.14% volatility (Sharpe +0.615, max drawdown -34.73%) for `AAAU` buy-and-hold. It passed DSR (0.957, `candidate`) and trimmed drawdown by nearly eight points while matching passive Sharpe, though it did not pass StepM.
