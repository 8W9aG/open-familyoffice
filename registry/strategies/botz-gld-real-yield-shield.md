# BOTZ and GLD real-yield shield

## In brief

- **Claim:** Conditioning a `BOTZ` and `GLD` inverse-volatility barbell on non-rising 10-year TIPS real yields (`DFII10`) avoids real-rate valuation shocks while keeping equity beta below 0.10.
- **Rule:** Each month, hold each of `BOTZ` and `GLD` with positive 126-day return when 63-day `DFII10` change is at or below zero, weighted inversely by 63-day volatility to a 12% volatility target.
- **Result:** Sharpe +0.53 and +6.2% a year, against buy and hold's +9.9% a year, from 2005 to 2026, with a drawdown of 19.0%; candidate.

## The claim

Both long-duration AI/robotics equities (`BOTZ` dropped `55.54%` in `2021–2022`) and gold (`GLD`) suffer sharply when real interest rates surge. Stepping into three-month Treasury bills whenever 10-year TIPS real yields rise over 63 days should protect capital with low equity correlation.

## The mechanism

Combining `difference(series(fred.DFII10), lag(series(fred.DFII10), 63)) <= 0` with the 126-day price trend filter keeps the book invested only when real yields are stable or falling, sized inversely by 63-day volatility.

## The sources

- Graetz, G., & Michaels, G. (2018). Robots at Work. *The Review of Economics and Statistics*, 100(5), 753–768 (`docs/literature/robots-at-work.md`).
- Baur, D. G., & Lucey, B. M. (2010). Is Gold a Hedge or a Safe Haven? *Financial Review*, 45(2), 217–229 (`docs/literature/gold-hedge-or-safe-haven.md`).
- `docs/tickers/BOTZ.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `BOTZ`, `GLD`.
- Macro series: `fred.DFII10`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0 and difference(series(fred.DFII10), lag(series(fred.DFII10), 63)) <= 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.12`.
- Benchmark: 1/N buy and hold of `BOTZ` and `GLD`.

## The result expected, and what refutes it

Expected: DSR above `0.95`, strong post-source out-of-sample Sharpe, and `Mkt-RF` below `0.10`. Refuted if DSR fails `0.95` or drawdown exceeds `30%`.

## The test

`uv run python scripts/backtest.py --jobs 1 botz-gld-real-yield-shield` over `2005-06-02` to `2026-12-31` (`5,430` trading days). Record: `backtests/botz-gld-real-yield-shield.json`.

## The result

**Candidate.** Invested only `43.5%` of days, the shield returned `+6.21%` a year at `8.80%` volatility for a Sharpe of `+0.53` (beating buy-and-hold's `+0.52`) and cut maximum drawdown from `-45.56%` to `-19.00%`. It cleared DSR (`0.994`) with low equity exposure (`Mkt-RF = +0.094`, `R² = 0.058`, FF5+Mom alpha `+3.48%/yr`) and delivered the cohort's strongest post-2007 out-of-sample Sharpe (`+0.64` versus `+0.49`), though it did not pass StepM.
