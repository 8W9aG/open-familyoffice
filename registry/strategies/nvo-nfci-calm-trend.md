# NVO financial-conditions trend

## In brief

- **Claim:** Combining `NVO` 126-day trend with easing US financial conditions (`NFCI`) sidesteps multiple-compression regimes while keeping equity-market beta near 0.10.
- **Rule:** Monthly, hold `NVO` scaled by 63-day volatility to a 10% annualized target when `NVO`'s 126-day return is positive and `NFCI` is at or below its 63-day mean, holding Treasury bills otherwise.
- **Result:** +6.2% a year after costs against +13.8% for buy-and-hold, from 1981 to 2026, with a drawdown of 14.6%; candidate.

## Details

- **Status:** prelive
- **Horizon:** monthly
- **Universe:** `NVO` (with `fred.NFCI`)
- **Benchmark:** `NVO` bought and held
- **Source:** Moreira and Muir (2017); Lakdawalla (2018); `docs/tickers/NVO.md`

## Backtest summary

Across 11,381 trading days (`1981-11-03` to `2026-12-31`), `nvo-nfci-calm-trend` returned +6.19% a year at 7.82% volatility (Sharpe +0.33, Sortino +0.47, max drawdown −14.62% versus −74.83% for buy-and-hold). It cleared the deflated Sharpe check (0.986) with `Mkt-RF` beta +0.102 (`R² = 0.051`) and delivered the highest 11-year post-2015 out-of-sample Sharpe of any long-only strategy in the suite (+0.75 versus +0.31 for buy-and-hold). Maximum absolute daily-return correlation against seven prior deep-dive flagships was 0.146.
