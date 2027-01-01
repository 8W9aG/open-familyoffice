# IBIT and GLD falling-dollar macro filter

## In brief

- **Claim:** Restricting `IBIT` and `GLD` exposure to falling trade-weighted US dollar regimes improves risk-adjusted returns and slashes drawdown with near-zero equity beta.
- **Rule:** Each month, hold each of `IBIT` and `GLD` with positive 126-day return when FRED `DTWEXBGS` has a non-positive 63-day return, weighted inversely by 63-day volatility at a 14% target.
- **Result:** Sharpe +0.56 and +6.7% a year, against buy and hold's +7.3% a year, from 2006 to 2026, with a drawdown of 16.5%; candidate.

## The claim

Hard assets—both physical gold (`GLD`) and spot Bitcoin (`IBIT`)—respond negatively to broad US dollar tightening. Conditioning entry on both positive price trend and a non-rising trade-weighted dollar (`DTWEXBGS`) focuses exposure on dollar-debasement regimes while avoiding tight-liquidity drawdowns.

## The mechanism

Global dollar strength raises funding costs and triggers cross-asset deleveraging across both gold and institutional crypto ETFs. Stepping into Treasury bills whenever the 63-day dollar change is positive cuts time in adverse macro regimes without introducing equity tickers.

## The sources

- Liu, Y., & Tsyvinski, A. (2021). Risks and Returns of Cryptocurrency. *Review of Financial Studies*, 34(6), 2689–2727 (`docs/literature/bitcoin-risks-and-returns.md`).
- Baur, D. G., & Lucey, B. M. (2010). Is Gold a Hedge or a Safe Haven? *Financial Review*, 45(2), 217–229 (`docs/literature/gold-hedge-or-safe-haven.md`).
- `docs/tickers/IBIT.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `IBIT`, `GLD`; dataset: `fred/DTWEXBGS`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0 and return(series(fred.DTWEXBGS), 63) <= 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.14`.
- Benchmark: 1/N buy and hold of `IBIT` and `GLD`.

## The result expected, and what refutes it

Expected: higher Sharpe and smaller drawdown than unconditional 1/N buy and hold with `Mkt-RF` near zero. Refuted if conditional Sharpe trails 1/N or fails DSR.

## The test

`uv run python scripts/backtest.py --jobs 1 ibit-gld-dollar-falling` over `2006-05-02` to `2026-12-31` (`5,200` trading days). Record: `backtests/ibit-gld-dollar-falling.json`.

## The result

**Candidate.** Net of costs, the rule returned `+6.68%` a year at `9.2%` volatility for a Sharpe of `+0.56` (versus `+0.38` for buy and hold) and a `-16.50%` maximum drawdown. It passed both DSR and StepM, achieved post-2018 out-of-sample Sharpe `+0.69` versus `+0.62`, and held virtually zero equity-factor exposure (`Mkt-RF = +0.027`, `R² = 0.012`, FF5+Mom alpha `+4.87%/yr`).
