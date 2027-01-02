# BOTZ, GLD, and SLV hard-asset momentum rotation

## In brief

- **Claim:** Rotating across `BOTZ`, `GLD`, and `SLV` by 126-day momentum with a positive-trend gate and inverse-volatility sizing captures non-equity uptrends while sidestepping thematic robotics bear markets.
- **Rule:** Each month, rank `BOTZ`, `GLD`, and `SLV` by trailing 126-day return, keep positive-trend tickers, hold the top two weighted inversely by 63-day volatility, and scale to a 12% volatility target.
- **Result:** Sharpe +0.47 and +6.7% a year, against buy and hold's +9.2% a year, from 2005 to 2026, with a drawdown of 26.9%; candidate.

## The claim

Grouping robotics equities (`BOTZ`) with gold (`GLD`) and silver (`SLV`) lets cross-sectional momentum shift out of thematic growth during rate-hike drawdowns and into trending precious metals.

## The mechanism

Time-series and cross-sectional momentum (Moskowitz, Ooi & Pedersen, 2012) paired with inverse-volatility sizing bounds `BOTZ` and `SLV` volatility while parking idle capital in three-month Treasury bills (Baur & Lucey, 2010).

## The sources

- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). Time Series Momentum. *Journal of Financial Economics*, 104(2), 228–250 (`docs/literature/time-series-momentum.md`).
- Baur, D. G., & Lucey, B. M. (2010). Is Gold a Hedge or a Safe Haven? *Financial Review*, 45(2), 217–229 (`docs/literature/gold-hedge-or-safe-haven.md`).
- `docs/tickers/BOTZ.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `BOTZ`, `GLD`, `SLV`.
- Horizon: monthly.
- Score: `return(price, 126)`.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `top: 2`, `target_volatility: 0.12`.
- Benchmark: 1/N buy and hold of `BOTZ`, `GLD`, and `SLV`.

## The result expected, and what refutes it

Expected: Sharpe above 1/N buy and hold, drawdown cut by half, and `Mkt-RF` below `0.15`. Refuted if DSR fails `0.95` or Sharpe trails 1/N.

## The test

`uv run python scripts/backtest.py --jobs 1 botz-gld-slv-hard-rotation` over `2005-06-02` to `2026-12-31` (`5,430` trading days). Record: `backtests/botz-gld-slv-hard-rotation.json`.

## The result

**Candidate.** Net of costs, the rotation returned `+6.73%` a year at `11.30%` volatility for a Sharpe of `+0.47` (beating buy-and-hold's `+0.42`) and more than halved maximum drawdown from `-58.45%` to `-26.86%`. It cleared DSR (`0.986`) with low equity beta (`Mkt-RF = +0.145`, `R² = 0.097`, FF5+Mom alpha `+3.77%/yr`) and delivered post-2009 out-of-sample Sharpe `+0.49` versus `+0.41`.
