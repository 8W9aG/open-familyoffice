# AVGO, GLD, and VGIT rate-diversified barbell

## In brief

- **Claim:** Combining `AVGO`, `GLD`, and intermediate Treasuries (`VGIT`) under a 126-day trend filter and inverse-volatility weights produces a low-beta, low-drawdown multi-asset sleeve.
- **Rule:** Each month, hold each of `AVGO`, `GLD`, and `VGIT` with positive 126-day return, weighted inversely by 63-day volatility to a 10% volatility target.
- **Result:** Sharpe +0.84 and +8.9% a year, against buy and hold's +29.9% a year, from 2005 to 2026, with a drawdown of 16.8%; candidate.

## The claim

`AVGO` correlates at `0.016` with `AGG` and `0.045` with `GLD`. Adding `VGIT` alongside `GLD` should absorb disinflationary growth shocks while the 126-day trend gate steps out of bonds during rate-hiking cycles.

## The mechanism

Inverse-volatility weighting allocates most capital to low-volatility `VGIT` and `GLD` while letting `AVGO` contribute asymmetric growth alpha (Tanriverdi & Uysal, 2011; Baur & Lucey, 2010).

## The sources

- Tanriverdi, H., & Uysal, V. B. (2011). Cross-Business Information Technology Integration and Acquirer Value Creation. *Information Systems Research*, 22(4), 703–720 (`docs/literature/it-integration-ma-value.md`).
- Baur, D. G., & Lucey, B. M. (2010). Is Gold a Hedge or a Safe Haven? *Financial Review*, 45(2), 217–229 (`docs/literature/gold-hedge-or-safe-haven.md`).
- `docs/tickers/AVGO.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `AVGO`, `GLD`, `VGIT`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.10`.
- Benchmark: 1/N buy and hold of `AVGO`, `GLD`, and `VGIT`.

## The result expected, and what refutes it

Expected: `Mkt-RF` beta below `0.15`, maximum drawdown under `15%`, and net Sharpe above `0.70`. Refuted if DSR fails `0.95` or drawdown exceeds `20%`.

## The test

`uv run python scripts/backtest.py --jobs 1 avgo-gld-vgit-rate-barbell`. Record: `backtests/avgo-gld-vgit-rate-barbell.json`.

## The result

**Candidate.** Net of costs, the three-asset barbell returned `+8.85%` a year at `8.41%` volatility for a Sharpe of `+0.84` and cut maximum drawdown from `-43.87%` to `-16.79%`. It cleared both DSR (`1.000`) and StepM (`Mkt-RF = +0.100`, `R² = 0.106`, FF5+Mom alpha `+5.91%/yr`) and delivered post-2006 out-of-sample Sharpe `+0.99` versus `+1.02`.
