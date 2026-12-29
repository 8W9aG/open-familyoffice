# TXT durable-goods credit-spread regime filter

## In brief

- **Claim:** Holding `TXT` only when high-yield credit spreads are below their one-year median and trend is positive avoids durable-goods recession crashes.
- **Rule:** Weekly, hold `TXT` when the 21-day mean of `BAMLH0A0HYM2` is at or below its 252-day median and `TXT`'s 200-day return is positive, scaled to 20% volatility, else T-bills.
- **Result:** Net -2.70%/yr, Sharpe -0.51, max drawdown -14.4%; rejected.

## Thesis

Grounded in Gomes, Kogan, and Yogo (2009) and [TXT.md](../../docs/tickers/TXT.md) (`data_through: 2026-12-28`). Durable-goods orders and commercial finance arms contract sharply when corporate credit spreads widen.

## Result

Because our store's `BAMLH0A0HYM2` history after the 252-day warmup begins on 2024-11-19, the backtest covers only 527 trading days through 2026-12-28. Over that short window, net return was -2.70%/yr at 12.07% volatility (Sharpe -0.512, max drawdown -14.36%) versus -0.61%/yr (Sharpe -0.022, max drawdown -29.16%) for `TXT` buy-and-hold. It failed DSR and StepM and requires a longer credit-spread history before any further evaluation.
