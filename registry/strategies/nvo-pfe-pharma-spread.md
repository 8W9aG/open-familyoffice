# NVO versus PFE pharma relative-value spread

## In brief

- **Claim:** Ranking `NVO` against large-cap peer `PFE` on 126-day momentum captures asynchronous blockbuster expansion and patent-cliff contraction cycles without equity-market beta.
- **Rule:** Monthly, go long the 126-day winner and short the laggard between `NVO` and `PFE`, using 63-day inverse-volatility leg weights scaled to a 10% annualized volatility target.
- **Result:** +0.7% a year after costs against cash's +3.8% a year, from 1981 to 2026, with a drawdown of 55.3%; rejected.

## Details

- **Status:** prelive
- **Horizon:** monthly
- **Universe:** `NVO`, `PFE`
- **Benchmark:** cash
- **Source:** Lakdawalla (2018); Cunningham, Ederer, and Ma (2021); `docs/tickers/NVO.md`

## Backtest summary

Across 11,381 trading days (`1981-11-03` to `2026-12-31`), `nvo-pfe-pharma-spread` returned +0.68% a year against cash's +3.80% a year (Sharpe −0.24, Sortino −0.34, max drawdown −55.30%, DSR 0.056) and failed decisively despite near-zero market beta (`Mkt-RF = −0.006`, `R² = 0.009`) and 0.058 max correlation to prior flagships. Pairing two binary-event blockbuster drugmakers whipsawed 126-day relative momentum repeatedly around clinical readouts and patent cliffs.
