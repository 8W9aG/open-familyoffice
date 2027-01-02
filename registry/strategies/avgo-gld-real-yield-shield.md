# AVGO and GLD real-yield shield

## In brief

- **Claim:** Gating an `AVGO` and `GLD` inverse-volatility barbell on flat or falling 10-year TIPS real yields (`DFII10`) avoids rate-driven drawdowns while keeping equity beta near zero.
- **Rule:** Each month, hold `AVGO` and `GLD` sleeves with positive 126-day return when the 63-day change in `DFII10` is at or below zero, weighted inversely by 63-day volatility to a 12% target.
- **Result:** Sharpe +0.87 and +9.6% a year, against buy and hold's +31.6% a year, from 2005 to 2026, with a drawdown of 16.0%; candidate.

## The claim

Rising real yields compress long-duration growth multiples and raise the opportunity cost of holding gold. Stepping into three-month Treasury bills during real-yield spikes should cut tail risk and market beta.

## The mechanism

Combining a 126-day price trend filter with a 63-day `DFII10` rate-change gate keeps the sleeve invested only when both trend and discount-rate conditions align (Macher, 2006; Baur & Lucey, 2010).

## The sources

- Macher, J. T. (2006). Technological Development and the Boundaries of the Firm. *Management Science*, 52(6), 826–843 (`docs/literature/semiconductor-firm-boundaries.md`).
- Baur, D. G., & Lucey, B. M. (2010). Is Gold a Hedge or a Safe Haven? *Financial Review*, 45(2), 217–229 (`docs/literature/gold-hedge-or-safe-haven.md`).
- `docs/tickers/AVGO.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `AVGO`, `GLD`; dataset: `fred.DFII10`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0 and difference(series(fred.DFII10), lag(series(fred.DFII10), 63)) <= 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.12`.
- Benchmark: 1/N buy and hold of `AVGO` and `GLD`.

## The result expected, and what refutes it

Expected: `Mkt-RF` beta below `0.15`, drawdown under `18%`, and DSR above `0.95`. Refuted if net Sharpe falls below `0.50` or fails DSR.

## The test

`uv run python scripts/backtest.py --jobs 1 avgo-gld-real-yield-shield`. Record: `backtests/avgo-gld-real-yield-shield.json`.

## The result

**Candidate.** Net of costs, the real-yield shield returned `+9.59%` a year at `9.17%` volatility for a Sharpe of `+0.87` and slashed maximum drawdown from `-45.61%` to `-15.96%` while invested only `49.8%` of the time. It cleared both DSR (`1.000`) and StepM (`Mkt-RF = +0.110`, `R² = 0.079`, FF5+Mom alpha `+6.52%/yr`) and beat the benchmark out-of-sample after 2005 (`+1.04` versus `+1.03`).
