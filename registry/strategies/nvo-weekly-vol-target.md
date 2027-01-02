# NVO weekly volatility target

## In brief

- **Claim:** Pure weekly inverse-volatility scaling on `NVO` without a directional trend gate dampens volatility clustering around binary trial readouts.
- **Rule:** Weekly, scale `NVO` inversely by its trailing 21-day realized volatility to a 12% annualized target, parking unallocated capital in three-month Treasury bills.
- **Result:** +7.9% a year after costs against +13.5% for buy-and-hold, from 1981 to 2026, with a drawdown of 45.8%; candidate.

## Details

- **Status:** prelive
- **Horizon:** weekly
- **Universe:** `NVO`
- **Benchmark:** `NVO` bought and held
- **Source:** Moreira and Muir (2017); Thomsen and Rose (2004); `docs/tickers/NVO.md`

## Backtest summary

Across 11,484 trading days (`1981-06-09` to `2026-12-31`), `nvo-weekly-vol-target` returned +7.88% a year at 14.70% volatility (Sharpe +0.32, Sortino +0.44, max drawdown −45.82% versus −74.83% for buy-and-hold). Although it cleared the deflated Sharpe check (0.984) and edged buy-and-hold post-2015 (+0.37 versus +0.31), staying 100% in the market without a trend filter left it exposed to a −45.82% drawdown during `NVO`'s multi-year 2024–2026 derating—nearly triple the −15.90% drawdown of `nvo-vol-managed-trend`. Maximum absolute correlation to seven prior flagships was 0.174.
