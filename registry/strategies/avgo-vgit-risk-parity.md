# AVGO and VGIT equity-bond risk parity

## In brief

- **Claim:** Pairing `AVGO` with intermediate Treasuries (`VGIT`) under a 126-day trend filter and inverse-volatility weights tests whether Treasuries alone can neutralize `AVGO`'s 1.40 equity beta.
- **Rule:** Each month, hold each of `AVGO` and `VGIT` with positive 126-day return, weighted inversely by 63-day volatility to a 10% volatility target.
- **Result:** Sharpe +0.75 and +7.1% a year, against buy and hold's +34.3% a year, from 2010 to 2026, with a drawdown of 11.5%; candidate.

## The claim

`AVGO` correlates at `0.016` with `AGG`. An inverse-volatility equity-bond sleeve isolates whether Treasury duration alone achieves low-beta compounding or whether gold is required.

## The mechanism

Inverse-volatility weighting gives `VGIT` roughly six times `AVGO`'s capital weight while the 126-day trend gate exits bonds during rising-rate regimes (Asness, Frazzini, & Pedersen, 2012).

## The sources

- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2012). Leverage Aversion and Risk Parity. *Financial Analysts Journal*, 68(1), 47–59 (`docs/literature/leverage-aversion-and-risk-parity.md`).
- Tanriverdi, H., & Uysal, V. B. (2011). Cross-Business Information Technology Integration and Acquirer Value Creation. *Information Systems Research*, 22(4), 703–720 (`docs/literature/it-integration-ma-value.md`).
- `docs/tickers/AVGO.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `AVGO`, `VGIT`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.10`.
- Benchmark: 1/N buy and hold of `AVGO` and `VGIT`.

## The result expected, and what refutes it

Expected: `Mkt-RF` beta below `0.25` and drawdown under `15%`. Refuted if net Sharpe falls below `0.50` or fails DSR `0.95`.

## The test

`uv run python scripts/backtest.py --jobs 1 avgo-vgit-risk-parity`. Record: `backtests/avgo-vgit-risk-parity.json`.

## The result

**Candidate.** Net of costs, the equity-bond sleeve returned `+7.11%` a year at `7.64%` volatility for a Sharpe of `+0.75` and delivered the tightest maximum drawdown of all ten strategies (`-11.46%` versus buy-and-hold's `-45.30%`). It cleared DSR (`0.999`) with low equity exposure (`Mkt-RF = +0.118`, `R² = 0.154`, FF5+Mom alpha `+3.78%/yr`, post-2010 OOS Sharpe `+0.93` versus `+1.06`) but missed StepM.
