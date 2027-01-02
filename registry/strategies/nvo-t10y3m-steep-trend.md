# NVO 10y-3m curve-steepening trend

## In brief

- **Claim:** Gating `NVO` trend exposure on a steepening 10-year minus 3-month Treasury spread (`T10Y3M`) filters out monetary tightening phases across 44 years.
- **Rule:** Monthly, hold `NVO` scaled by 63-day volatility to a 10% annualized target when `NVO`'s 126-day return is positive and `T10Y3M` is at or above its 63-day mean, holding Treasury bills otherwise.
- **Result:** +4.2% a year after costs against +13.7% for buy-and-hold, from 1982 to 2026, with a drawdown of 14.0%; rejected.

## Details

- **Status:** prelive
- **Horizon:** monthly
- **Universe:** `NVO` (with `fred.T10Y3M`)
- **Benchmark:** `NVO` bought and held
- **Source:** Moreira and Muir (2017); Lakdawalla (2018); `docs/tickers/NVO.md`

## Backtest summary

Across 11,256 trading days (`1982-05-04` to `2026-12-31`), `nvo-t10y3m-steep-trend` returned +4.24% a year at 6.27% volatility (Sharpe +0.11, Sortino +0.16, max drawdown −13.98% versus −74.83% for buy-and-hold) and failed the deflated Sharpe check (DSR 0.774). Although it achieved +0.72 post-2015 out-of-sample Sharpe versus +0.31 for buy-and-hold (and max `|r| = 0.127`), forcing an acyclical pharmaceutical compounder into cash whenever the yield curve flattened kept it sidelined 67.5% of the time across 1982–2015, costing too much full-sample return.
