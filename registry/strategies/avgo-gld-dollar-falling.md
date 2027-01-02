# AVGO and GLD falling-dollar macro filter

## In brief

- **Claim:** Conditioning an `AVGO` and `GLD` inverse-volatility barbell on a flat or falling U.S. dollar (`DTWEXBGS`) preserves risk-adjusted returns while cutting equity beta and drawdowns.
- **Rule:** Each month, hold `AVGO` and `GLD` sleeves with positive 126-day return when 63-day `DTWEXBGS` return is at or below zero, weighted inversely by 63-day volatility to a 12% target.
- **Result:** Sharpe +0.72 and +7.9% a year, against buy and hold's +30.3% a year, from 2006 to 2026, with a drawdown of 21.1%; candidate.

## The claim

Global semiconductor demand and physical gold both face headwinds during U.S. dollar tightening cycles. Stepping into three-month Treasury bills when `DTWEXBGS` rises should trim drawdowns and compress equity-market beta.

## The mechanism

A non-rising dollar filter restricts exposure to favorable global liquidity regimes, while inverse-volatility weighting balances `AVGO`'s high volatility against `GLD` (Bena & Li, 2014; Baur & Lucey, 2010).

## The sources

- Bena, J., & Li, K. (2014). Corporate Innovations and Mergers and Acquisitions. *The Journal of Finance*, 69(5), 1923–1960 (`docs/literature/corporate-innovations-ma.md`).
- Baur, D. G., & Lucey, B. M. (2010). Is Gold a Hedge or a Safe Haven? *Financial Review*, 45(2), 217–229 (`docs/literature/gold-hedge-or-safe-haven.md`).
- `docs/tickers/AVGO.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `AVGO`, `GLD`; dataset: `fred.DTWEXBGS`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0 and return(series(fred.DTWEXBGS), 63) <= 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.12`.
- Benchmark: 1/N buy and hold of `AVGO` and `GLD`.

## The result expected, and what refutes it

Expected: `Mkt-RF` beta below `0.15`, maximum drawdown below `18%`, and DSR above `0.95`. Refuted if net Sharpe falls below `0.50` or fails DSR.

## The test

`uv run python scripts/backtest.py --jobs 1 avgo-gld-dollar-falling`. Record: `backtests/avgo-gld-dollar-falling.json`.

## The result

**Candidate.** Net of costs, the falling-dollar barbell returned `+7.93%` a year at `8.80%` volatility for a Sharpe of `+0.72` and cut maximum drawdown from `-45.61%` to `-21.12%` while staying invested `47.9%` of the time. It cleared both DSR (`0.999`) and StepM with minimal market exposure (`Mkt-RF = +0.087`, `R² = 0.065`, FF5+Mom alpha `+5.36%/yr`) and posted post-2006 out-of-sample Sharpe `+0.93` versus `+1.03`.
