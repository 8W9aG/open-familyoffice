# NVO and MUB municipal-bond barbell

## In brief

- **Claim:** Pairing `NVO` with US municipal bonds (`MUB`) under trend-gated inverse-volatility weights suppresses equity-market beta while avoiding gold and Treasury sleeves used in earlier strategies.
- **Rule:** Monthly, hold `NVO` and `MUB` sleeves with positive 63-day return, weighted inversely by 63-day volatility to an 8% annualized target, parking idle capital in Treasury bills.
- **Result:** +5.5% a year after costs against +12.6% for buy-and-hold, from 1981 to 2026, with a drawdown of 13.6%; candidate.

## Details

- **Status:** prelive
- **Horizon:** monthly
- **Universe:** `NVO`, `MUB`
- **Benchmark:** 1/N of `NVO` and `MUB` bought and held
- **Source:** Moreira and Muir (2017); Thomsen and Rose (2004); `docs/tickers/NVO.md`

## Backtest summary

Across 11,445 trading days (`1981-08-04` to `2026-12-31`), `nvo-mub-muni-barbell` returned +5.50% a year at 6.58% volatility (Sharpe +0.26, Sortino +0.37, max drawdown −13.63% versus −71.45% for buy-and-hold). It cleared the deflated Sharpe check (0.960) with `Mkt-RF` beta +0.087 (`R² = 0.051`), edged buy-and-hold out of sample post-2015 (+0.31 versus +0.29), and maintained a maximum absolute correlation of 0.178 against seven prior deep-dive flagships.
