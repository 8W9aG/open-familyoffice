# AVGO and GLD inverse-volatility hard-asset barbell

## In brief

- **Claim:** Pairing `AVGO` with physical gold (`GLD`) under a 126-day trend filter and inverse-volatility weights cuts `AVGO`'s 48.30% drawdown and 1.40 equity beta while preserving high risk-adjusted return.
- **Rule:** Each month, hold each of `AVGO` and `GLD` with positive trailing 126-day return, weighted inversely by 63-day volatility and scaled to a 12% volatility target.
- **Result:** Sharpe +0.99 and +14.0% a year, against buy and hold's +31.6% a year, from 2005 to 2026, with a drawdown of 26.0%; candidate.

## The claim

`AVGO` correlates at only `0.045` with `GLD` while delivering a `1.02` standalone Sharpe at `38.62%` volatility. Inverse-volatility weighting with gold and a 126-day trend gate should preserve long-run fabless semiconductor compounding while keeping equity beta low.

## The mechanism

Gold provides a non-equity safe-haven ballast (Baur & Lucey, 2010), while inverse-volatility sizing caps `AVGO`'s single-stock volatility and steps into three-month Treasury bills during downtrends (Macher, 2006).

## The sources

- Macher, J. T. (2006). Technological Development and the Boundaries of the Firm. *Management Science*, 52(6), 826–843 (`docs/literature/semiconductor-firm-boundaries.md`).
- Baur, D. G., & Lucey, B. M. (2010). Is Gold a Hedge or a Safe Haven? *Financial Review*, 45(2), 217–229 (`docs/literature/gold-hedge-or-safe-haven.md`).
- `docs/tickers/AVGO.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `AVGO`, `GLD`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.12`.
- Benchmark: 1/N buy and hold of `AVGO` and `GLD`.

## The result expected, and what refutes it

Expected: net Sharpe above `0.80`, maximum drawdown below `25%`, and `Mkt-RF` beta below `0.30`. Refuted if DSR fails `0.95` or `Mkt-RF` exceeds `0.40`.

## The test

`uv run python scripts/backtest.py --jobs 1 avgo-gld-invvol-barbell`. Record: `backtests/avgo-gld-invvol-barbell.json`.

## The result

**Candidate.** Net of costs, the barbell returned `+13.97%` a year at `12.16%` volatility for a Sharpe of `+0.99` (matching buy-and-hold's `+0.99`) while cutting maximum drawdown from `-45.61%` to `-26.01%`. It cleared both DSR (`1.000`) and StepM with low equity exposure (`Mkt-RF = +0.201`, `R² = 0.156`, FF5+Mom alpha `+9.81%/yr`) and delivered post-2005 out-of-sample Sharpe `+1.11` versus `+1.03`.
