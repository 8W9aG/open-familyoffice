# VNQ versus GLD real-asset barbell

## In brief

- **Claim:** Monthly dual momentum between `VNQ` and `GLD` with volatility targeting outperforms an equal-weight pair.
- **Rule:** Hold the stronger of `VNQ` or `GLD` by 126-day return when its 200-day return is positive, scaled to 12% volatility, else bills.
- **Result:** Sharpe +0.43 against `1/N`'s +0.50 from 2005 to 2026 (drawdown -35.7% against -44.0%, DSR 0.976); candidate.

## Claim

A monthly dual-momentum switch between `VNQ` and `GLD` scaled to a 12% volatility target delivers higher risk-adjusted returns and lower drawdowns than an equal-weight `1/N` buy-and-hold pair.

## Mechanism

`VNQ` and `GLD` have only 0.062 daily correlation across 5,559 sessions (`docs/tickers/VNQ.md`). Hoesli and Oikarinen (2012) show REITs track equities in short-run panics and direct property over long horizons, while Neville et al. (2021) show gold and trend following protect real wealth during inflationary shocks.

## Rule

Each month, select the stronger of `VNQ` or `GLD` by trailing 126-day return whenever its trailing 200-day return is positive, scaled to a 12% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: net Sharpe ratio above `1/N` buy-and-hold and smaller drawdown. Refuted if net Sharpe lags `1/N` or fails DSR and StepM checks.

## Results

Backtested `2005-08-02` to `2026-12-24` (5,384 periods; `backtests/vnq-gld-real-asset-barbell.json`). Net return `+6.48%/yr` at `12.27%` volatility, Sharpe `+0.426`, Sortino `+0.592`, maximum drawdown `-35.66%`, mean gross exposure `64.37%`. Equal-weight `1/N` benchmark earned `+8.58%/yr`, Sharpe `+0.501`, maximum drawdown `-43.95%`. DSR `0.976` (passes `0.95`), StepM does not reject zero alpha, FF5+Mom alpha `+3.23% ± 2.52%` ($R^2 = 8.0\%$), post-2020 OOS Sharpe `+1.01` against `+0.67` benchmark. Verdict: **candidate**.
