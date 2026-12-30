# VNQ versus VIG REIT-growth duel

## In brief

- **Claim:** Monthly dual momentum between `VNQ` and `VIG` with volatility targeting outperforms an equal-weight pair.
- **Rule:** Hold the stronger of `VNQ` or `VIG` by 126-day return when its 200-day return is positive, scaled to 12% volatility, else bills.
- **Result:** Sharpe +0.26 against `1/N`'s +0.44 from 2005 to 2026 (drawdown -32.2% against -59.8%); rejected.

## Claim

Rotating monthly between `VNQ` and `VIG` on 126-day relative momentum with a 200-day trend gate and 12% volatility target improves risk-adjusted returns over a `1/N` buy-and-hold pair.

## Mechanism

`VNQ` offers high current property yield with elevated volatility (28.13%), while `VIG` holds lower-volatility companies with at least 10 consecutive years of dividend growth. Dual momentum shifts between real-asset income and compounding dividend growth across cycles.

## Rule

Each month, select the stronger of `VNQ` or `VIG` by trailing 126-day return when its trailing 200-day return is positive, scaled to 12% annualized volatility (63-day window); otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: higher net Sharpe and smaller drawdown than `1/N`. Refuted if net Sharpe lags `1/N` or fails DSR and StepM checks.

## Results

Backtested `2005-08-02` to `2026-12-24` (5,384 periods; `backtests/vnq-vig-reit-growth-duel.json`). Net return `+3.75%/yr` at `12.03%` volatility, Sharpe `+0.230`, Sortino `+0.313`, maximum drawdown `-33.02%`, mean gross exposure `68.96%`. Equal-weight `1/N` benchmark earned `+7.64%/yr`, Sharpe `+0.422`, maximum drawdown `-60.75%`. DSR `0.856`, StepM does not reject zero alpha, FF5+Mom alpha `-2.62% ± 1.92%` ($R^2 = 45.9\%$). Verdict: **rejected**.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.75% | +4.11% |
| Sharpe ratio, net | +0.230 | +0.261 |
| Maximum drawdown | -33.0% | -32.2% |
| Costs, of capital | 29.9% | 17.9% |
| Deflated Sharpe ratio | 0.856 | 0.886 |

The verdict does not change.
