# SPLV versus SPY low-volatility market duel

## In brief

- **Claim:** Monthly dual momentum between `SPLV` and `SPY` with volatility targeting outperforms an equal-weight pair.
- **Rule:** Hold the stronger of `SPLV` or `SPY` by 126-day return when its 200-day return is positive, scaled to 12% volatility, else bills.
- **Result:** Sharpe +0.45 against `1/N`'s +0.50 from 1993 to 2026 (drawdown -27.3% against -55.4%, DSR 0.995); candidate.

## Claim

A monthly dual-momentum switch between `SPLV` and `SPY` scaled to a 12% volatility target captures low-volatility and broad-market leadership cycles with much smaller drawdowns than buy-and-hold `1/N`.

## Mechanism

Garcia-Feijóo, Kochard, Sullivan, and Wang (2015) (`docs/literature/low-volatility-cycles.md`) show that low-volatility equities outperform and lag the broad market in multi-year cycles governed by valuation and momentum. `SPLV` carries a 0.67 beta to `SPY` (`docs/tickers/SPLV.md`).

## Rule

Each month, select the stronger of `SPLV` or `SPY` by trailing 126-day return whenever its trailing 200-day return is positive, scaled to a 12% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: positive risk-adjusted return with substantially lower drawdown than `1/N`. Refuted if net Sharpe fails DSR or lags `1/N` on both Sharpe and drawdown.

## Results

Backtested `1993-12-02` to `2026-12-24` (8,322 periods; `backtests/splv-spy-lowvol-market-duel.json`). Net return `+6.77%/yr` at `11.25%` volatility, Sharpe `+0.445`, Sortino `+0.61`, maximum drawdown `-27.30%`. Equal-weight `1/N` benchmark earned `+9.54%/yr`, Sharpe `+0.501`, maximum drawdown `-55.40%`. DSR `0.995` (passes `0.95`), StepM does not reject zero alpha, FF5+Mom alpha `-1.49% ± 1.21%` ($R^2 = 58.6\%$), post-2012 OOS Sharpe `+0.66` against `+0.96` benchmark. Verdict: **candidate**.
