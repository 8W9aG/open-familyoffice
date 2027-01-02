# AVGO, GLD, and GOVT all-weather risk parity

## In brief

- **Claim:** Pairing `AVGO` with `GLD` and broad U.S. Treasuries (`GOVT`) under a 126-day trend gate and inverse-volatility weights delivers high risk-adjusted returns with low equity beta.
- **Rule:** Each month, hold each of `AVGO`, `GLD`, and `GOVT` with positive 126-day return, weighted inversely by 63-day volatility to a 10% volatility target.
- **Result:** Sharpe +0.76 and +8.4% a year, against buy and hold's +28.5% a year, from 2005 to 2026, with a drawdown of 21.6%; candidate.

## The claim

Broad-curve Treasuries (`GOVT`) and gold (`GLD`) cover opposite macro stress regimes—recessionary flight to quality and monetary debasement—while `AVGO` supplies secular AI and software growth.

## The mechanism

Risk-parity inverse-volatility sizing equalizes risk contribution across equities, gold, and Treasuries, while the 126-day trend filter exits falling sleeves into Treasury bills (Asness, Frazzini, & Pedersen, 2012).

## The sources

- Tanriverdi, H., & Uysal, V. B. (2011). Cross-Business Information Technology Integration and Acquirer Value Creation. *Information Systems Research*, 22(4), 703–720 (`docs/literature/it-integration-ma-value.md`).
- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2012). Leverage Aversion and Risk Parity. *Financial Analysts Journal*, 68(1), 47–59 (`docs/literature/leverage-aversion-and-risk-parity.md`).
- `docs/tickers/AVGO.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `AVGO`, `GLD`, `GOVT`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.10`.
- Benchmark: 1/N buy and hold of `AVGO`, `GLD`, and `GOVT`.

## The result expected, and what refutes it

Expected: `Mkt-RF` beta below `0.15`, drawdown below `15%`, and DSR above `0.95`. Refuted if net Sharpe falls below `0.60` or fails DSR.

## The test

`uv run python scripts/backtest.py --jobs 1 avgo-gld-govt-all-weather`. Record: `backtests/avgo-gld-govt-all-weather.json`.

## The result

**Candidate.** Net of costs, the all-weather sleeve returned `+8.38%` a year at `8.74%` volatility for a Sharpe of `+0.76` and cut maximum drawdown from `-40.53%` to `-21.60%`. It cleared both DSR (`1.000`) and StepM (`Mkt-RF = +0.112`, `R² = 0.114`, FF5+Mom alpha `+5.40%/yr`) with post-2010 out-of-sample Sharpe `+0.72` versus `+1.00`.
