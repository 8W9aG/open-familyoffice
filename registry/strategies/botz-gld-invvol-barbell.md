# BOTZ and GLD inverse-volatility hard-asset barbell

## In brief

- **Claim:** Pairing `BOTZ` with physical gold (`GLD`) under a 126-day trend filter and inverse-volatility weights cuts `BOTZ`'s 55.54% drawdown and 1.24 equity beta while lifting risk-adjusted returns.
- **Rule:** Each month, hold each of `BOTZ` and `GLD` with positive trailing 126-day return, weighted inversely by 63-day volatility and scaled to a 12% volatility target.
- **Result:** Sharpe +0.59 and +7.8% a year, against buy and hold's +9.9% a year, from 2005 to 2026, with a drawdown of 20.3%; candidate.

## The claim

`BOTZ` correlates at only `0.193` with `GLD` and suffered a `55.54%` drawdown across `2021–2022` that took `1,230` days to recover. Inverse-volatility weighting with gold and a 126-day trend gate should preserve long-run automation and hard-asset upside while keeping equity beta low.

## The mechanism

Gold provides a non-equity safe-haven ballast (Baur & Lucey, 2010), while inverse-volatility sizing caps `BOTZ`'s `26.08%` volatility and exits falling sleeves into three-month Treasury bills (Graetz & Michaels, 2018).

## The sources

- Graetz, G., & Michaels, G. (2018). Robots at Work. *The Review of Economics and Statistics*, 100(5), 753–768 (`docs/literature/robots-at-work.md`).
- Baur, D. G., & Lucey, B. M. (2010). Is Gold a Hedge or a Safe Haven? *Financial Review*, 45(2), 217–229 (`docs/literature/gold-hedge-or-safe-haven.md`).
- `docs/tickers/BOTZ.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `BOTZ`, `GLD`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.12`.
- Benchmark: 1/N buy and hold of `BOTZ` and `GLD` (`BOTZ` enters at its 2016 listing).

## The result expected, and what refutes it

Expected: net Sharpe above 1/N buy and hold, drawdown cut by half, and `Mkt-RF` below `0.15`. Refuted if net Sharpe trails 1/N or DSR fails `0.95`.

## The test

`uv run python scripts/backtest.py --jobs 1 botz-gld-invvol-barbell` over `2005-06-02` to `2026-12-31` (`5,430` trading days). Record: `backtests/botz-gld-invvol-barbell.json`.

## The result

**Candidate.** Net of costs, the barbell returned `+7.81%` a year at `10.93%` volatility for a Sharpe of `+0.59` (beating buy-and-hold's `+0.52`) and more than halved maximum drawdown from `-45.56%` to `-20.26%`. It cleared both DSR (`0.997`) and StepM with low equity exposure (`Mkt-RF = +0.136`, `R² = 0.103`, FF5+Mom alpha `+4.84%/yr`) and delivered post-2007 out-of-sample Sharpe `+0.59` versus `+0.49`.
