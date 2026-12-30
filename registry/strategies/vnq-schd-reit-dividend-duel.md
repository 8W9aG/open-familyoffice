# VNQ versus SCHD REIT-dividend duel

## In brief

- **Claim:** Monthly dual momentum between `VNQ` and `SCHD` with volatility targeting outperforms an equal-weight pair.
- **Rule:** Hold the stronger of `VNQ` or `SCHD` by 126-day return when its 200-day return is positive, scaled to 12% volatility, else bills.
- **Result:** Sharpe +0.22 against `1/N`'s +0.41 from 2005 to 2026 (drawdown -36.0% against -73.5%); rejected.

## Claim

Rotating monthly between `VNQ` and `SCHD` on 126-day relative momentum with a 200-day trend gate and 12% volatility target improves risk-adjusted returns over a `1/N` buy-and-hold pair.

## Mechanism

`VNQ` delivers high real-estate dividend payouts with heavy equity value exposure, while `SCHD` screens for high return on equity and cash-flow-to-debt profitability (Novy-Marx 2014). Dual momentum tilts toward whichever income regime leads while exiting both in bear markets.

## Rule

Each month, select the stronger of `VNQ` or `SCHD` by trailing 126-day return when its trailing 200-day return is positive, scaled to 12% annualized volatility (63-day window); otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: higher net Sharpe and lower drawdown than `1/N`. Refuted if net Sharpe lags `1/N` or fails DSR and StepM checks.

## Results

Backtested `2005-08-02` to `2026-12-24` (5,384 periods; `backtests/vnq-schd-reit-dividend-duel.json`). Net return `+3.25%/yr` at `11.68%` volatility, Sharpe `+0.184`, Sortino `+0.246`, maximum drawdown `-36.49%`, mean gross exposure `62.01%`. Equal-weight `1/N` benchmark earned `+7.54%/yr`, Sharpe `+0.403`, maximum drawdown `-73.49%`. DSR `0.802`, StepM does not reject zero alpha, FF5+Mom alpha `-2.42% ± 2.15%` ($R^2 = 37.5\%$). Verdict: **rejected**.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.25% | +3.65% |
| Sharpe ratio, net | +0.184 | +0.218 |
| Maximum drawdown | -36.5% | -36.0% |
| Costs, of capital | 32.0% | 19.3% |
| Deflated Sharpe ratio | 0.802 | 0.844 |

The verdict does not change.
