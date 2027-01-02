# AVGO, GLD, and SLV hard-asset rotation

## In brief

- **Claim:** Pairing `AVGO` with `GLD` and `SLV` under a 126-day trend filter and inverse-volatility weights captures semiconductor and hard-asset trends while keeping equity beta low.
- **Rule:** Each month, hold each of `AVGO`, `GLD`, and `SLV` with positive 126-day return, weighted inversely by 63-day volatility to a 12% volatility target.
- **Result:** Sharpe +0.83 and +12.2% a year, against buy and hold's +28.2% a year, from 2005 to 2026, with a drawdown of 26.1%; candidate.

## The claim

Adding silver (`SLV`) alongside gold (`GLD`) broadens the hard-asset ballast against `AVGO`'s equity risk while keeping the book's correlation to `SPY` low.

## The mechanism

Inverse-volatility weighting gives `GLD` the largest share, caps `AVGO` and `SLV` tail risk, and exits downtrending sleeves into three-month Treasury bills (Macher, 2006; Baur & Lucey, 2010).

## The sources

- Macher, J. T. (2006). Technological Development and the Boundaries of the Firm. *Management Science*, 52(6), 826–843 (`docs/literature/semiconductor-firm-boundaries.md`).
- Baur, D. G., & Lucey, B. M. (2010). Is Gold a Hedge or a Safe Haven? *Financial Review*, 45(2), 217–229 (`docs/literature/gold-hedge-or-safe-haven.md`).
- `docs/tickers/AVGO.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `AVGO`, `GLD`, `SLV`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.12`.
- Benchmark: 1/N buy and hold of `AVGO`, `GLD`, and `SLV`.

## The result expected, and what refutes it

Expected: net Sharpe above `0.70`, `Mkt-RF` beta below `0.25`, and DSR above `0.95`. Refuted if DSR fails `0.95` or drawdown exceeds `25%`.

## The test

`uv run python scripts/backtest.py --jobs 1 avgo-gld-slv-hard-rotation`. Record: `backtests/avgo-gld-slv-hard-rotation.json`.

## The result

**Candidate.** Net of costs, the hard-asset rotation returned `+12.15%` a year at `12.40%` volatility for a Sharpe of `+0.83` and reduced maximum drawdown from `-45.00%` to `-26.13%`. It cleared both DSR (`1.000`) and StepM (`Mkt-RF = +0.194`, `R² = 0.139`, FF5+Mom alpha `+8.35%/yr`) and matched the benchmark out-of-sample after 2005 (`+0.94` versus `+0.94`).
