# NVO versus JNJ pharma relative-value spread

## In brief

- **Claim:** Ranking `NVO` against diversified healthcare peer `JNJ` on 126-day momentum captures multi-year product-cycle divergence with near-zero equity-market beta.
- **Rule:** Monthly, go long the 126-day winner and short the laggard between `NVO` and `JNJ`, using 63-day inverse-volatility leg weights scaled to a 10% annualized volatility target.
- **Result:** +5.6% a year after costs against cash's +3.8% a year, from 1981 to 2026, with a drawdown of 36.8%; rejected.

## Details

- **Status:** prelive
- **Horizon:** monthly
- **Universe:** `NVO`, `JNJ`
- **Benchmark:** cash
- **Source:** Lakdawalla (2018); Cunningham, Ederer, and Ma (2021); `docs/tickers/NVO.md`

## Backtest summary

Across 11,381 trading days (`1981-11-03` to `2026-12-31`), `nvo-jnj-pharma-spread` returned +5.57% a year versus +3.80% for cash (Sharpe +0.22, Sortino +0.32, max drawdown −36.84%). It achieved near-zero equity-market beta (`Mkt-RF = +0.006`, `R² = 0.008`), max `|r| = 0.081` against seven prior flagships, passed StepM, and posted a strong +0.76 Sharpe in the post-2018 out-of-sample window, but fell just short of the 0.95 deflated Sharpe threshold (DSR 0.927) over the full 45-year span and ended rejected.
