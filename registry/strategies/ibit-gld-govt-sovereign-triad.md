# IBIT, GLD, and GOVT sovereign-hard-asset triad

## In brief

- **Claim:** Pairing `IBIT`, `GLD`, and broad US Treasuries (`GOVT`) under a 126-day trend filter and inverse-volatility weighting delivers uncorrelated hard-asset and sovereign returns.
- **Rule:** Each month, hold each of `IBIT`, `GLD`, and `GOVT` with positive 126-day return, weighted inversely by 63-day volatility and scaled to a 10% volatility target.
- **Result:** Sharpe +0.48 and +5.3% a year, against buy and hold's +8.9% a year, from 2005 to 2026, with a drawdown of 18.6%; candidate.

## The claim

Broad US Treasury duration (`GOVT`) provides sovereign flight-to-safety ballast alongside `GLD` and `IBIT` with zero equity holdings.

## The mechanism

Inverse-volatility weighting caps `IBIT`'s risk contribution while trend filtering exits `GOVT` during rate-hike sell-offs (2022) and exits `IBIT` during institutional redemption waves (2026).

## The sources

- Liu, Y., & Tsyvinski, A. (2021). Risks and Returns of Cryptocurrency. *Review of Financial Studies*, 34(6), 2689–2727 (`docs/literature/bitcoin-risks-and-returns.md`).
- Moreira, A., & Muir, T. (2017). Volatility-Managed Portfolios. *Journal of Finance*, 72(4), 1611–1644.
- `docs/tickers/IBIT.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `IBIT`, `GLD`, `GOVT`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.10`.
- Benchmark: 1/N buy and hold of `IBIT`, `GLD`, and `GOVT`.

## The result expected, and what refutes it

Expected: positive net Sharpe with drawdown under 20% and `Mkt-RF` near zero. Refuted if DSR fails or equity beta exceeds `0.15`.

## The test

`uv run python scripts/backtest.py --jobs 1 ibit-gld-govt-sovereign-triad` over `2005-06-02` to `2026-12-31` (`5,430` trading days). Record: `backtests/ibit-gld-govt-sovereign-triad.json`.

## The result

**Candidate.** Net of costs, the triad returned `+5.26%` a year at `7.7%` volatility for a Sharpe of `+0.48` (slightly trailing buy-and-hold's `+0.52`) and a `-18.63%` maximum drawdown. It cleared DSR with near-zero equity beta (`Mkt-RF = +0.014`, `R² = 0.019`, FF5+Mom alpha `+3.44%/yr`), though it did not clear StepM and post-2018 OOS Sharpe (`+0.55`) sat slightly below buy and hold (`+0.58`).
