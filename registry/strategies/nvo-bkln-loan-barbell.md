# NVO and BKLN floating-rate loan barbell

## In brief

- **Claim:** Pairing `NVO` with floating-rate senior bank loans (`BKLN`) under trend-gated inverse-volatility weighting cuts both nominal-duration risk and severe single-stock drawdowns.
- **Rule:** Monthly, hold `NVO` and `BKLN` sleeves with positive 63-day return, weighted inversely by 63-day volatility to an 8% annualized target, parking idle capital in Treasury bills.
- **Result:** +6.0% a year after costs against +13.2% for buy-and-hold, from 1981 to 2026, with a drawdown of 10.9%; candidate.

## Details

- **Status:** prelive
- **Horizon:** monthly
- **Universe:** `NVO`, `BKLN`
- **Benchmark:** 1/N of `NVO` and `BKLN` bought and held
- **Source:** Moreira and Muir (2017); Lakdawalla (2018); `docs/tickers/NVO.md`

## Backtest summary

Across 11,445 trading days (`1981-08-04` to `2026-12-31`), `nvo-bkln-loan-barbell` returned +5.95% a year at 6.68% volatility (Sharpe +0.33, Sortino +0.47) and posted the smallest maximum drawdown of all ten strategies (−10.92% versus −71.45% for the buy-and-hold benchmark). It cleared the deflated Sharpe check (0.986) with `Mkt-RF` beta +0.106 (`R² = 0.070`), delivered +0.65 post-2015 out-of-sample Sharpe versus +0.39 for buy-and-hold, and stayed below 0.20 correlation (max `|r| = 0.199`) to all seven prior deep-dive flagships.
