# CRCL and GLD falling-dollar macro filter

## In brief

- **Claim:** Conditioning a `CRCL` and `GLD` inverse-volatility barbell on a non-rising trade-weighted US dollar (`DTWEXBGS`) targets liquidity-easing regimes while cutting drawdown and equity beta.
- **Rule:** Each month, hold each of `CRCL` and `GLD` with positive 63-day return when `DTWEXBGS` 42-day return is at or below zero, weighted inversely by 42-day volatility to a 10% volatility target.
- **Result:** Sharpe +0.38 and +4.3% a year, against buy and hold's +8.0% a year, from 2006 to 2026, with a drawdown of 18.3%; candidate.

## The claim

Both crypto-linked assets and gold suffer during episodes of US dollar liquidity tightening (Baur & Lucey, 2010; Lyons & Viswanath-Natraj, 2023). Adding a non-rising 42-day `DTWEXBGS` macro gate should sidestep dollar-surge drawdowns while keeping market beta near zero.

## The mechanism

When the broad trade-weighted US dollar rises over 42 trading days, the strategy holds three-month Treasury bills (`DTB3`). When the dollar falls or stays flat, trend-positive sleeves are sized inversely by 42-day volatility.

## The sources

- Baur, D. G., & Lucey, B. M. (2010). Is Gold a Hedge or a Safe Haven? *Financial Review*, 45(2), 217–229 (`docs/literature/gold-hedge-or-safe-haven.md`).
- Lyons, R. K., & Viswanath-Natraj, G. (2023). What Keeps Stablecoins Stable? *Journal of International Money and Finance*, 131, 102777 (`docs/literature/what-keeps-stablecoins-stable.md`).
- `docs/tickers/CRCL.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `CRCL`, `GLD`.
- Macro series: `fred.DTWEXBGS`.
- Horizon: monthly.
- Filter: `return(price, 63) > 0 and return(series(fred.DTWEXBGS), 42) <= 0`.
- Sizing: `weights: inverse_volatility`, `window: 42`, `side: long`, `target_volatility: 0.10`.
- Benchmark: 1/N buy and hold of `CRCL` and `GLD`.

## The result expected, and what refutes it

Expected: DSR above `0.95`, sharper drawdown control than unconditional buy and hold, and `Mkt-RF` below `0.10`. Refuted if DSR fails `0.95` or drawdown exceeds `30%`.

## The test

`uv run python scripts/backtest.py --jobs 1 crcl-gld-dollar-falling` over `2006-04-04` to `2026-12-31` (`5,219` trading days). Record: `backtests/crcl-gld-dollar-falling.json`.

## The result

**Candidate.** Spending only `37.2%` of days in the market, the strategy returned `+4.30%` a year at `7.19%` volatility for a Sharpe of `+0.38` (beating buy-and-hold's `+0.37`) and cut maximum drawdown by more than two-thirds, from `-56.52%` to `-18.33%`. It cleared DSR (`0.959`) with virtually zero equity correlation (`Mkt-RF = +0.008`, `R² = 0.009`, FF5+Mom alpha `+2.70%/yr`) and delivered post-2020 out-of-sample Sharpe `+0.99` versus `+0.41`, though it did not pass StepM.
