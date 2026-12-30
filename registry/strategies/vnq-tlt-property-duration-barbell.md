# VNQ versus TLT property-duration barbell

## In brief

- **Claim:** Monthly dual momentum between `VNQ` and `TLT` with volatility targeting beats an equal-weight pair across rate cycles.
- **Rule:** Hold the stronger of `VNQ` or `TLT` by 126-day return when its 200-day return is positive, scaled to 12% volatility, else bills.
- **Result:** Sharpe +0.15 against `1/N`'s +0.35 from 2003 to 2026 (drawdown -30.3% against -37.6%); rejected.

## Claim

A monthly dual-momentum barbell between `VNQ` and `TLT` with volatility targeting outperforms a `1/N` pair of `VNQ` and `TLT` across rate and growth regimes.

## Mechanism

Banati et al. (2015) show equity REITs carry a positive contemporaneous bond beta alongside strong equity market beta, whereas `TLT` rallies in recessions when REITs crash (Pierzak 2025 Quadrant III). Dual momentum with a 200-day gate moves to bills when both assets fall during inflation-driven tightening cycles.

## Rule

Each month, select the stronger of `VNQ` or `TLT` by trailing 126-day return when its trailing 200-day return is positive, scaled to 12% annualized volatility (63-day window); otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: higher net Sharpe and smaller drawdown than `1/N` buy-and-hold. Refuted if net Sharpe lags `1/N` or fails DSR and StepM checks.

## Results

Backtested `2003-06-03` to `2026-12-24` (5,930 periods; `backtests/vnq-tlt-property-duration-barbell.json`). Net return `+2.45%/yr` at `11.18%` volatility, Sharpe `+0.112`, Sortino `+0.156`, maximum drawdown `-32.06%`, mean gross exposure `59.56%`. Equal-weight `1/N` benchmark earned `+5.11%/yr`, Sharpe `+0.320`, maximum drawdown `-37.84%`. DSR `0.706` (below `0.95`), StepM does not reject zero alpha, FF5+Mom alpha `+0.07% ± 2.23%` ($R^2 = 5.0\%$). Verdict: **rejected**.

**Note, 2026-12-28.** [`vnq-tlt-property-duration-equal-risk`](vnq-tlt-property-duration-equal-risk.md) revises this unit, so the family now has two trials. This unit's deflated Sharpe ratio falls from 0.706 to 0.579. Its verdict stays **rejected**.

**Note, 2026-12-29.** [`vnq-tlt-while-treasuries-hedge`](vnq-tlt-while-treasuries-hedge.md) revises `vnq-tlt-property-duration-equal-risk`, so the family now has three trials. This unit's deflated Sharpe ratio falls from 0.579 to 0.533. Its verdict stays **rejected**.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.45% | +2.85% |
| Sharpe ratio, net | +0.112 | +0.146 |
| Maximum drawdown | -32.1% | -30.3% |
| Costs, of capital | 15.8% | 2.8% |
| Deflated Sharpe ratio | 0.533 | 0.625 |

The verdict does not change.
