# CRCL, GLD, and GOVT sovereign all-weather sleeve

## In brief

- **Claim:** Pairing `CRCL` with physical gold (`GLD`) and full-curve US Treasuries (`GOVT`) under a 63-day trend filter and inverse-volatility weights builds a low-drawdown, zero-equity-beta all-weather sleeve.
- **Rule:** Each month, hold each of `CRCL`, `GLD`, and `GOVT` with positive trailing 63-day return, weighted inversely by 42-day volatility and scaled to an 8% volatility target.
- **Result:** Sharpe +0.45 and +4.5% a year, against buy and hold's +8.5% a year, from 2005 to 2026, with a drawdown of 13.3%; candidate.

## The claim

Combining `CRCL` with full-curve US Treasuries (`GOVT`) and gold (`GLD`) hedges Circle's short-rate sensitivity (Ahmed & Aldasoro, 2025) and banking-rail risk with risk-parity inverse-volatility weights (Asness, Frazzini & Pedersen, 2012).

## The mechanism

Each month, assets with positive 63-day trend enter the book weighted inversely by 42-day volatility and scaled to an `8%` annualized volatility target, while downtrending sleeves sit in three-month Treasury bills.

## The sources

- Ahmed, R., & Aldasoro, I. (2025). Stablecoins and Safe Asset Prices. BIS Working Paper No. 1270 (`docs/literature/stablecoins-safe-asset-prices.md`).
- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2012). Leverage Aversion and Risk Parity. *Financial Analysts Journal*, 68(1), 47–59 (`docs/literature/leverage-aversion-and-risk-parity.md`).
- `docs/tickers/CRCL.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `CRCL`, `GLD`, `GOVT`.
- Horizon: monthly.
- Filter: `return(price, 63) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 42`, `side: long`, `target_volatility: 0.08`.
- Benchmark: 1/N buy and hold of `CRCL`, `GLD`, and `GOVT`.

## The result expected, and what refutes it

Expected: DSR above `0.95`, drawdown cut by more than half against 1/N buy and hold, and `Mkt-RF` near zero. Refuted if DSR fails `0.95` or `Mkt-RF` exceeds `0.10`.

## The test

`uv run python scripts/backtest.py --jobs 1 crcl-govt-all-weather` over `2005-03-02` to `2026-12-31` (`5,494` trading days). Record: `backtests/crcl-govt-all-weather.json`.

## The result

**Candidate.** Net of costs, the all-weather sleeve returned `+4.52%` a year at `6.34%` volatility for a Sharpe of `+0.45` (matching buy-and-hold's `+0.45`) while slashing maximum drawdown by more than two-thirds, from `-41.52%` to `-13.34%`. It cleared DSR (`0.983`) with negative equity beta (`Mkt-RF = -0.007`, `R² = 0.016`, FF5+Mom alpha `+3.02%/yr`) and delivered post-2024 out-of-sample Sharpe `+0.82` versus `+0.38`, though it did not pass StepM. As with the other multi-decade sleeves, `GLD` and `GOVT` govern the pre-2025 history while the risk-parity filter cushioned `CRCL`'s post-IPO collapse.
