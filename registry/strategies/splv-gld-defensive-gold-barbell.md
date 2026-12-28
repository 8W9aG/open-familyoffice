# SPLV versus GLD defensive gold barbell

## In brief

- **Claim:** Monthly dual momentum between `SPLV` and `GLD` with volatility targeting outperforms an equal-weight pair.
- **Rule:** Hold the stronger of `SPLV` or `GLD` by 126-day return when its 200-day return is positive, scaled to 12% volatility, else bills.
- **Result:** Sharpe +0.68 against `1/N`'s +0.70 from 2005 to 2026 (drawdown -22.1% against -29.4%, DSR 0.999); candidate.

## Claim

A monthly dual-momentum switch between `SPLV` and `GLD` scaled to a 12% volatility target delivers stronger risk-adjusted returns and shallower drawdowns than an equal-weight `1/N` buy-and-hold pair.

## Mechanism

`SPLV` and `GLD` exhibit only 0.078 daily return correlation across 3,933 overlapping sessions (`docs/tickers/SPLV.md`). Pairing low-beta defensive U.S. equities with non-yielding gold bullion diversifies equity and rate regimes (`docs/literature/best-strategies-inflationary-times.md`, `docs/literature/volatility-effect-revisited.md`).

## Rule

Each month, select the stronger of `SPLV` or `GLD` by trailing 126-day return whenever its trailing 200-day return is positive, scaled to a 12% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: net Sharpe ratio competitive with or above `1/N` buy-and-hold and smaller maximum drawdown. Refuted if net Sharpe fails DSR, StepM, or post-2020 out-of-sample checks.

## Results

Backtested `2005-10-04` to `2026-12-24` (5,340 periods; `backtests/splv-gld-defensive-gold-barbell.json`). Net return `+9.53%/yr` at `12.00%` volatility, Sharpe `+0.682`, Sortino `+0.960`, maximum drawdown `-22.15%`. Equal-weight `1/N` benchmark earned `+11.49%/yr`, Sharpe `+0.696`, maximum drawdown `-29.41%`. DSR `0.999` (passes `0.95`), StepM rejects zero alpha at 10% FWER, FF5+Mom alpha `+5.92% ± 2.41%` ($R^2 = 8.0\%$), post-2020 OOS Sharpe `+0.89` against `+0.82` benchmark. Verdict: **candidate**.
