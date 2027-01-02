# CRCL versus IBIT crypto-issuer relative-value spread

## In brief

- **Claim:** Ranking `CRCL` and `IBIT` on trailing 42-day return and holding the winner long against the laggard short strips out directional Bitcoin and equity beta while capturing issuer-versus-spot relative strength.
- **Rule:** Each month, rank `CRCL` and `IBIT` on trailing 42-day return and hold the winner long and the laggard short in equal halves.
- **Result:** Sharpe -2.07 and -52.5% a year, against bills' +3.9% a year, from 2025 to 2026, with a drawdown of 66.6%; rejected.

## The claim

Circle Internet Group (`CRCL`) carries a `1.12` beta to `BTC-USD` and `104.77%` annual volatility, whereas `IBIT` tracks spot Bitcoin directly at `49.21%` volatility. Pairing them long-short by 42-day relative momentum should neutralize broad crypto and equity exposure while isolating issuer-specific valuation trends.

## The mechanism

Stablecoin issuers earn reserve income on short-dated Treasuries while bearing equity-market multiple compression and Coinbase distribution-fee drag (Circle Form S-1; Lyons & Viswanath-Natraj, 2023). Holding equal long and short legs cancels shared crypto direction, leaving the idiosyncratic spread between `CRCL` and spot Bitcoin.

## The sources

- Lyons, R. K., & Viswanath-Natraj, G. (2023). What Keeps Stablecoins Stable? *Journal of International Money and Finance*, 131, 102777 (`docs/literature/what-keeps-stablecoins-stable.md`).
- Hornback, A. M., & Whaley, R. E. (2025). Spot Bitcoin ETFs: The Struggle Was Worth It. *Financial Analysts Journal*, 81(2), 39–50 (`docs/literature/spot-bitcoin-etfs-struggle-worth-it.md`).
- `docs/tickers/CRCL.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `CRCL`, `IBIT`.
- Horizon: monthly.
- Score: `return(price, 42)`.
- Sizing: `weights: equal`, `side: long_short`, `top: 1`.
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`).

## The result expected, and what refutes it

Expected: positive net Sharpe above cash with near-zero `Mkt-RF` beta. Refuted if net Sharpe fails to beat cash after costs or drawdown exceeds `25%`.

## The test

`uv run python scripts/backtest.py --jobs 1 crcl-ibit-crypto-spread` over `2025-09-03` to `2026-12-31` (`335` trading days). Record: `backtests/crcl-ibit-crypto-spread.json`.

## The result

**Rejected.** Equity beta stayed near zero (`Mkt-RF = -0.064`, FF5+Mom `R² = 0.031`), but the spread lost `-52.51%` a year at `40.76%` volatility for a Sharpe of `-2.07`, a `-66.60%` maximum drawdown, DSR `0.009`, and FF5+Mom alpha `-69.76%/yr`. `CRCL`'s violent post-IPO mean reversals—including a `+35.47%` (`7.2σ`) single-day squeeze on `2026-02-25`—repeatedly whipsawed trailing 42-day relative momentum.
