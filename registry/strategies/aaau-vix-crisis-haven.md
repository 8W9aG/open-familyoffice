# AAAU VIX crisis safe-haven entry

## In brief

- **Claim:** Holding `AAAU` only during elevated equity stress (`VIXCLS > 20`) captures gold's crisis safe-haven payoff without calm-market drag.
- **Rule:** Weekly, hold `AAAU` when FRED `VIXCLS` exceeds 20, else three-month Treasury bills.
- **Result:** Net +3.35%/yr, Sharpe +0.10, max drawdown -25.6%; rejected.

## Thesis

Grounded in Baur and Lucey (2010) and [AAAU.md](../../docs/tickers/AAAU.md) (`data_through: 2026-12-29`). Baur and Lucey document that gold acts as a safe haven during extreme equity stress, but warn that the impulse fades after roughly 15 trading days. This rule directly tests whether waiting for high VIX captures that payoff or misses gold's primary bull runs.

## Result

Over 2018-08-21 to 2026-12-29 (2,100 bars), net return was +3.35%/yr at 11.58% volatility (Sharpe +0.098, Sortino +0.136, max drawdown -25.55%, 38.2% time in market) versus +13.69%/yr (Sharpe +0.662, max drawdown -34.73%) for `AAAU` buy-and-hold. It failed DSR (0.611) and StepM (`rejected`), confirming that sitting out calm-VIX gold rallies destroys over 10 points of annual return.
