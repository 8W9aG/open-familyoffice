# CRCL, GLD, and SLV hard-asset momentum rotation

## In brief

- **Claim:** Rotating across `CRCL`, `GLD`, and `SLV` by 63-day momentum with a positive-trend gate and inverse-volatility sizing captures non-equity uptrends while stepping aside during `CRCL` drawdowns.
- **Rule:** Each month, rank `CRCL`, `GLD`, and `SLV` by trailing 63-day return, keep positive-trend tickers, hold the top two weighted inversely by 42-day volatility, and scale to a 12% volatility target.
- **Result:** Sharpe +0.36 and +5.3% a year, against buy and hold's +8.4% a year, from 2005 to 2026, with a drawdown of 45.4%; candidate.

## The claim

Grouping digital-dollar equity (`CRCL`) with gold (`GLD`) and silver (`SLV`) lets cross-sectional momentum allocate capital to whichever non-equity store of value leads, avoiding prolonged drawdowns in any single sleeve.

## The mechanism

Time-series and cross-sectional momentum (Moskowitz, Ooi & Pedersen, 2012) combined with inverse-volatility sizing keeps `CRCL` and `SLV` volatility bounded while holding three-month Treasury bills when fewer than two assets trend up.

## The sources

- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). Time Series Momentum. *Journal of Financial Economics*, 104(2), 228–250 (`docs/literature/time-series-momentum.md`).
- Baur, D. G., & Lucey, B. M. (2010). Is Gold a Hedge or a Safe Haven? *Financial Review*, 45(2), 217–229 (`docs/literature/gold-hedge-or-safe-haven.md`).
- `docs/tickers/CRCL.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `CRCL`, `GLD`, `SLV`.
- Horizon: monthly.
- Score: `return(price, 63)`.
- Filter: `return(price, 63) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 42`, `side: long`, `top: 2`, `target_volatility: 0.12`.
- Benchmark: 1/N buy and hold of `CRCL`, `GLD`, and `SLV`.

## The result expected, and what refutes it

Expected: DSR above `0.95`, lower drawdown than 1/N buy and hold, and `Mkt-RF` below `0.10`. Refuted if DSR fails `0.95` or equity beta exceeds `0.10`.

## The test

`uv run python scripts/backtest.py --jobs 1 crcl-gld-slv-hard-rotation` over `2005-03-02` to `2026-12-31` (`5,494` trading days). Record: `backtests/crcl-gld-slv-hard-rotation.json`.

## The result

**Candidate.** Net of costs, the rotation returned `+5.27%` a year at `10.90%` volatility for a Sharpe of `+0.36` (versus buy-and-hold's `+0.37`) and reduced maximum drawdown from `-58.45%` to `-45.40%`. It cleared DSR (`0.952`) with low equity beta (`Mkt-RF = +0.051`, `R² = 0.024`, FF5+Mom alpha `+3.59%/yr`), though it did not pass StepM or beat 1/N on excess Sharpe (`p = 0.8397`). As with the other multi-decade sleeves, `GLD` and `SLV` drive the pre-2025 history.
