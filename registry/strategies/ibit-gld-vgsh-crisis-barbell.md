# IBIT, GLD, and VGSH crisis-barbell triad

## In brief

- **Claim:** Pairing `IBIT`, `GLD`, and short-term US Treasuries (`VGSH`) under a 126-day trend filter and inverse-volatility weighting delivers ultra-low drawdown and near-zero equity beta.
- **Rule:** Each month, hold each of `IBIT`, `GLD`, and `VGSH` with positive 126-day return, weighted inversely by 63-day volatility and scaled to an 8% volatility target.
- **Result:** Sharpe +0.44 and +4.0% a year, against buy and hold's +8.0% a year, from 2005 to 2026, with a drawdown of 11.4%; candidate.

## The claim

Short-duration US Treasuries (`VGSH`) carry minimal duration risk during Federal Reserve tightening cycles while anchoring inverse-volatility weights against `IBIT`'s `49.21%` volatility.

## The mechanism

Because `VGSH` volatility is far lower than `IBIT` and `GLD`, inverse-volatility sizing concentrates defensive capital in short Treasuries while allocating smaller risk-balanced slices to trending hard assets.

## The sources

- Liu, Y., & Tsyvinski, A. (2021). Risks and Returns of Cryptocurrency. *Review of Financial Studies*, 34(6), 2689–2727 (`docs/literature/bitcoin-risks-and-returns.md`).
- Moreira, A., & Muir, T. (2017). Volatility-Managed Portfolios. *Journal of Finance*, 72(4), 1611–1644.
- `docs/tickers/IBIT.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `IBIT`, `GLD`, `VGSH`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.08`.
- Benchmark: 1/N buy and hold of `IBIT`, `GLD`, and `VGSH`.

## The result expected, and what refutes it

Expected: maximum drawdown under 15%, positive DSR-passing Sharpe, and `Mkt-RF` near zero. Refuted if drawdown exceeds 20% or DSR fails.

## The test

`uv run python scripts/backtest.py --jobs 1 ibit-gld-vgsh-crisis-barbell` over `2005-06-02` to `2026-12-31` (`5,430` trading days). Record: `backtests/ibit-gld-vgsh-crisis-barbell.json`.

## The result

**Candidate.** Net of costs, the barbell returned `+4.04%` a year at `5.3%` volatility for a Sharpe of `+0.44` (versus `+0.50` for buy and hold) and a tight `-11.39%` maximum drawdown. It cleared DSR with minimal equity exposure (`Mkt-RF = +0.019`, `R² = 0.021`, FF5+Mom alpha `+2.06%/yr`), though it did not pass StepM.
