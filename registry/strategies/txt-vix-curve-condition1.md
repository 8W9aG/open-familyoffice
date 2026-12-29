# TXT VIX and yield-curve expansion gate

## In brief

- **Claim:** Restricting `TXT` to calm-VIX, positively sloped yield-curve expansions captures its positive Condition 1 drift while avoiding recessionary drawdowns.
- **Rule:** Weekly, hold `TXT` when the 21-day mean of `VIXCLS` is below 20 and `T10Y2Y` is positive, scaled to 20% volatility, else three-month Treasury bills.
- **Result:** Net +5.42%/yr, Sharpe +0.24, max drawdown -58.9%; rejected.

## Thesis

Grounded in Gomes, Kogan, and Yogo (2009) and [TXT.md](../../docs/tickers/TXT.md) §4 (`data_through: 2026-12-28`). `TXT` averaged +0.130%/day in Condition 1 versus -0.019%/day under inverted curves and 3.178%/day volatility under high VIX.

## Result

Over 1990-02-06 to 2026-12-28 (9,290 bars), net return was +5.42%/yr at 15.46% volatility (Sharpe +0.244, Sortino +0.351, max drawdown -58.87%) versus +8.75%/yr (Sharpe +0.342, max drawdown -94.74%) for `TXT` buy-and-hold. Out-of-sample Sharpe after 2007 collapsed to +0.001 versus +0.245 for buy-and-hold because sitting out the 2009–2010 and 2020 high-VIX recoveries forfeited `TXT`'s strongest durable-goods rebounds. It failed both DSR and StepM.
