# BOTZ and GLD falling-dollar macro filter

## In brief

- **Claim:** Conditioning a `BOTZ` and `GLD` inverse-volatility barbell on a non-rising trade-weighted US dollar (`DTWEXBGS`) targets export-friendly liquidity regimes while cutting drawdown and equity beta.
- **Rule:** Each month, hold each of `BOTZ` and `GLD` with positive 126-day return when `DTWEXBGS` 63-day return is at or below zero, weighted inversely by 63-day volatility to a 12% volatility target.
- **Result:** Sharpe +0.62 and +6.8% a year, against buy and hold's +8.0% a year, from 2006 to 2026, with a drawdown of 14.1%; candidate.

## The claim

Roughly 68% of `BOTZ` sits outside the US (led by ~32% Japan, ~15% China, and ~9% Switzerland), and robot adoption complements international exporting (Koch, Manuylov & Smolka, 2021; Adachi, Kawaguchi & Saito, 2024). Requiring a non-rising US dollar alongside positive price trend should avoid FX-driven drawdowns while driving equity beta near zero.

## The mechanism

When the broad trade-weighted US dollar rises over 63 trading days, the book sits in three-month Treasury bills (`DTB3`). When the dollar falls or holds flat, trend-positive sleeves are sized inversely by 63-day volatility.

## The sources

- Koch, M., Manuylov, I., & Smolka, M. (2021). Robots and Firms. *The Economic Journal*, 131(638), 2553–2584 (`docs/literature/robots-and-firms.md`).
- Adachi, D., Kawaguchi, D., & Saito, Y. U. (2024). Robots and Employment: Evidence from Japan, 1978–2017. *Journal of Labor Economics*, 42(2), 591–634 (`docs/literature/robots-and-employment-japan.md`).
- `docs/tickers/BOTZ.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `BOTZ`, `GLD`.
- Macro series: `fred.DTWEXBGS`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0 and return(series(fred.DTWEXBGS), 63) <= 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.12`.
- Benchmark: 1/N buy and hold of `BOTZ` and `GLD`.

## The result expected, and what refutes it

Expected: highest Sharpe in the `BOTZ` cohort, drawdown cut by two-thirds, and `Mkt-RF` below `0.10`. Refuted if DSR fails `0.95` or Sharpe trails 1/N.

## The test

`uv run python scripts/backtest.py --jobs 1 botz-gld-dollar-falling` over `2006-05-02` to `2026-12-31` (`5,200` trading days). Record: `backtests/botz-gld-dollar-falling.json`.

## The result

**Candidate.** Spending only `43.8%` of days in the market, the strategy delivered the highest Sharpe of all ten tests (`+0.62` versus buy-and-hold's `+0.42`), returning `+6.82%` a year at `8.33%` volatility and slashing maximum drawdown by more than two-thirds from `-45.56%` to `-14.08%`. It cleared both DSR (`0.997`) and StepM with near-zero equity exposure (`Mkt-RF = +0.053`, `R² = 0.036`, FF5+Mom alpha `+4.67%/yr`) and delivered post-2017 out-of-sample Sharpe `+0.58` versus `+0.56`.
