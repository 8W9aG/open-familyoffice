# NVO and EWL Swiss healthcare barbell

## In brief

- **Claim:** Pairing Danish `NVO` with Swiss defensive equities (`EWL`, anchored by Roche, Novartis, and Nestle) diversifies single-drug concentration within European healthcare.
- **Rule:** Monthly, hold `NVO` and `EWL` sleeves with positive 63-day return, weighted inversely by 63-day volatility to a 10% annualized target, parking idle capital in Treasury bills.
- **Result:** +5.9% a year after costs against +12.5% for buy-and-hold, from 1981 to 2026, with a drawdown of 22.6%; candidate.

## Details

- **Status:** prelive
- **Horizon:** monthly
- **Universe:** `NVO`, `EWL`
- **Benchmark:** 1/N of `NVO` and `EWL` bought and held
- **Source:** Moreira and Muir (2017); Thomsen and Rose (2004); `docs/tickers/NVO.md`

## Backtest summary

Across 11,445 trading days (`1981-08-04` to `2026-12-31`), `nvo-ewl-swiss-barbell` returned +5.87% a year at 9.42% volatility (Sharpe +0.25, Sortino +0.35, max drawdown −22.64% versus −73.00% for buy-and-hold). It cleared the deflated Sharpe check (0.954) with `Mkt-RF` beta +0.207 (`R² = 0.132`), matched buy-and-hold post-2015 (+0.31 versus +0.31), and showed the highest flagship correlation of the ten strategies (max `|r| = 0.280`) because European equity beta overlaps more with broad risk assets than municipal bonds or floating-rate loans.
