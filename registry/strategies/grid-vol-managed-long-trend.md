# GRID volatility-managed long trend

## In brief

- **Claim:** Volatility-managed trend following cuts `GRID`'s 40.56% drawdown and 23.49% volatility while preserving its 17-year compounding (Moreira and Muir, 2017).
- **Rule:** Each month hold `GRID` at 15% target volatility when trailing 200-day return exceeds zero, else T-bills.
- **Result:** +5.41%/yr net, Sharpe +0.35, max drawdown -30.6% versus buy-and-hold Sharpe +0.55 over 2010–2026; rejected.

## Thesis

`GRID` exhibits persistent volatility clustering (`0.161` lag-1 and `0.182` lag-5 absolute-return autocorrelation) and heavy tails (`docs/tickers/GRID.md`). Scaling exposure to a `15%` annualized volatility target above a 200-day trend tests whether volatility management beats buy-and-hold `GRID`.

## Result

Over `4,082` trading days (`2010-10-04` to `2026-12-24`), the strategy was `rejected` with `+5.41%/yr` net, `13.62%` volatility, a `+0.350` net Sharpe ratio (trailing buy-and-hold's `+0.551`), and a `-30.55%` drawdown (versus `-40.56%`). It failed DSR (`0.921` against `0.95`), StepM, and benchmark excess tests, with `-1.59% ± 2.55%` FF5+Mom alpha (`38.8%` $R^2$). Sitting out rapid rebounds and `263` early-era volume-capped days cut average exposure to `0.58`.
