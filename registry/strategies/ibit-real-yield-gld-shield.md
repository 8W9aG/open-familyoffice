# IBIT, GLD, and VGIT falling real-yield shield

## In brief

- **Claim:** Conditioning `IBIT`, `GLD`, and `VGIT` on non-rising 10-year TIPS real yields (`DFII10`) concentrates exposure in falling-real-rate regimes with tight drawdowns and near-zero equity beta.
- **Rule:** Each month, hold each of `IBIT`, `GLD`, and `VGIT` with positive 126-day return when FRED `DFII10` has a non-positive 63-day change, weighted inversely by 63-day volatility at a 10% target.
- **Result:** Sharpe +0.44 and +4.0% a year, against buy and hold's +8.3% a year, from 2005 to 2026, with a drawdown of 11.7%; candidate.

## The claim

Non-yielding hard assets (`IBIT`, `GLD`) and intermediate Treasuries (`VGIT`) face a common headwind when real interest rates surge. Stepping into Treasury bills whenever 10-year TIPS real yields are rising over 63 days protects capital across tightening cycles.

## The mechanism

Using `difference(series(fred.DFII10), lag(series(fred.DFII10), 63)) <= 0` handles sign crossings cleanly (since `DFII10` was negative in 2020–2021) and shifts the triad to cash during rate-hike regimes like 2022 and late 2026.

## The sources

- Erb, C. B., & Harvey, C. R. (2013). The Golden Dilemma. *Financial Analysts Journal*, 69(4), 10–42 (`docs/literature/golden-dilemma.md`).
- Liu, Y., & Tsyvinski, A. (2021). Risks and Returns of Cryptocurrency. *Review of Financial Studies*, 34(6), 2689–2727 (`docs/literature/bitcoin-risks-and-returns.md`).
- `docs/tickers/IBIT.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `IBIT`, `GLD`, `VGIT`; dataset: `fred/DFII10`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0 and difference(series(fred.DFII10), lag(series(fred.DFII10), 63)) <= 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.10`.
- Benchmark: 1/N buy and hold of `IBIT`, `GLD`, and `VGIT`.

## The result expected, and what refutes it

Expected: drawdown under 15%, near-zero `Mkt-RF`, and stronger post-2018 out-of-sample Sharpe than buy and hold. Refuted if DSR fails or post-2018 Sharpe lags buy and hold.

## The test

`uv run python scripts/backtest.py --jobs 1 ibit-real-yield-gld-shield` over `2005-06-02` to `2026-12-31` (`5,430` trading days). Record: `backtests/ibit-real-yield-gld-shield.json`.

## The result

**Candidate.** Net of costs, the shield returned `+4.02%` a year at `5.2%` volatility for a full-sample Sharpe of `+0.44` (versus `+0.51` for buy and hold) and a `-11.67%` maximum drawdown. Crucially, it delivered virtually zero equity beta (`Mkt-RF = +0.004`, `R² = 0.013`, FF5+Mom alpha `+2.15%/yr`) and outperformed post-2018 out of sample (`+0.73` versus `+0.60`), clearing DSR though not StepM.
