# NVO euro currency-gated trend

## In brief

- **Claim:** Gating `NVO` trend exposure on USD/EUR strength aligns the NYSE ADR with Denmark's ERM II euro peg and filters out currency-drag drawdowns.
- **Rule:** Monthly, hold `NVO` scaled by 63-day volatility to a 10% annualized target when `NVO`'s 126-day return is positive and `DEXUSEU` is at or above its 63-day mean, holding Treasury bills otherwise.
- **Result:** +4.5% a year after costs against +16.0% for buy-and-hold, from 1999 to 2026, with a drawdown of 14.1%; candidate.

## Details

- **Status:** prelive
- **Horizon:** monthly
- **Universe:** `NVO` (with `fred.DEXUSEU`)
- **Benchmark:** `NVO` bought and held
- **Source:** Moreira and Muir (2017); Thomsen and Rose (2004); `docs/tickers/NVO.md`

## Backtest summary

Across 6,959 trading days (`1999-05-04` to `2026-12-31`), `nvo-eur-fx-trend` returned +4.53% a year at 6.89% volatility (Sharpe +0.38, Sortino +0.56, max drawdown −14.14% versus −74.83% for buy-and-hold). It cleared the deflated Sharpe check (0.978) while staying in the market 36.1% of the time with an ultra-low FF5+momentum market beta of +0.066 (`R² = 0.036`) and post-2015 out-of-sample Sharpe of +0.60 versus +0.31 for buy-and-hold. Maximum absolute daily-return correlation against seven prior deep-dive flagships was 0.131.
