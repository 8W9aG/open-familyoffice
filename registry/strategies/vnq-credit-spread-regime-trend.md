# VNQ credit-spread regime trend

## In brief

- **Claim:** Filtering `VNQ` trend by calm high-yield credit spreads avoids recession crashes.
- **Rule:** Hold `VNQ` at 12% volatility each week when `BAMLH0A0HYM2 < 5.0` and 126-day return is positive, else bills.
- **Result:** Sharpe -0.41 against `VNQ`'s +0.35 from 2023 to 2026 (drawdown -12.9% against -17.7%); rejected.

## Claim

Holding `VNQ` only when high-yield credit spreads are calm (`BAMLH0A0HYM2 < 5.0%`) and `VNQ` is in a 126-day uptrend improves risk-adjusted returns over buying and holding `VNQ`.

## Mechanism

Pierzak (2025) shows that equity REIT crashes concentrate in economic contractions (Quadrant III) rather than rising-rate expansions. High-yield credit spreads widen rapidly at the onset of recessions, offering a market-priced growth proxy without GDP publication lags.

## Rule

Each week, hold `VNQ` scaled to 12% annualized volatility (63-day window) when FRED `BAMLH0A0HYM2` is below 5.0 percentage points and trailing 126-day return is positive; otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: higher net Sharpe and far lower drawdown than buy-and-hold `VNQ`. Refuted if net Sharpe fails to beat `VNQ` or fails DSR and StepM checks.

## Results

Backtested `2023-12-05` to `2026-12-24` (767 periods, limited by the local `BAMLH0A0HYM2` span; `backtests/vnq-credit-spread-regime-trend.json`). Net return `-1.54%/yr` at `9.61%` volatility, Sharpe `-0.586`, Sortino `-0.782`, maximum drawdown `-16.13%`, mean gross exposure `53.11%`. Buy-and-hold `VNQ` earned `+8.75%/yr`, Sharpe `+0.350`, maximum drawdown `-17.69%`. DSR `0.153`, costs consumed `254%` of pre-cost Sharpe, FF5+Mom alpha `-6.99% ± 4.83%`. Verdict: **rejected**.

**Note, 2026-12-28.** `vnq-baa-stress-exit` revises this rule as trial 2 of the family. With two trials, the deflated Sharpe ratio of this rule is 0.072. The verdict stays **rejected**.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -1.54% | +0.07% |
| Sharpe ratio, net | -0.586 | -0.411 |
| Maximum drawdown | -16.1% | -12.9% |
| Costs, of capital | 5.5% | 0.5% |
| Deflated Sharpe ratio | 0.072 | 0.140 |

The verdict does not change.
