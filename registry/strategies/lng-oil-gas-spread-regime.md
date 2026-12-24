## In brief

- **Claim:** Wide WTI crude versus Henry Hub spreads drive U.S. LNG export margins and equity returns (Ramberg and Parsons, 2012).
- **Rule:** Weekly, hold `LNG` at 25% target vol when 126-day `DCOILWTICO` return beats `NG=F` and `LNG` return is positive; else bills.
- **Result:** +3.89%/yr, Sharpe +0.200, DD −54.0%, DSR 0.845 over 6,484 days; rejected.

## Thesis

Ramberg and Parsons (2012) and Chiappini, Jégourel, and Raymond (2019) document the structural gap between global oil-linked energy prices and U.S. Henry Hub gas. Testing whether `DCOILWTICO` outperforming `NG=F` over 126 days predicts `LNG` equity gains checks if raw commodity arbitrage transfers directly to equity returns.

## Result

From `2001-03-13` to `2026-12-22` (6,484 trading days), `lng-oil-gas-spread-regime` earned +3.89%/yr at 16.5% volatility (Sharpe +0.200, max drawdown −54.0%, DSR 0.845). Buy-and-hold `LNG` earned +23.91%/yr at 64.8% volatility (Sharpe +0.630). The strategy failed DSR, StepM, and the 50% drawdown cap.

## Caveats

- During global gas crises such as 2022, Henry Hub rises alongside European TTF while `LNG` rallies strongly, causing a crude-minus-gas filter to exit at the wrong time.
- Fixed-fee SPAs decouple Cheniere's core earnings from short-term WTI-to-Henry Hub spread swings.
