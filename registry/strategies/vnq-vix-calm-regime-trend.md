# VNQ VIX calm-regime trend

## In brief

- **Claim:** Holding `VNQ` only in calm VIX regimes and positive trends improves Sharpe and cuts crisis drawdowns.
- **Rule:** Hold `VNQ` at 12% volatility each week when `VIXCLS < 25` and 126-day return is positive, else bills.
- **Result:** Sharpe +0.30 against `VNQ`'s +0.36 from 2005 to 2026 (drawdown -19.5% against -73.5%); rejected.

## Claim

Holding `VNQ` only when implied equity volatility is below 25 (`VIXCLS < 25`) and `VNQ`'s 126-day trend is positive improves net Sharpe ratio and slashes crisis drawdowns.

## Mechanism

`docs/tickers/VNQ.md` shows `VNQ` averaged +0.102% per day at 1.069% daily volatility in calm regimes versus negative average returns and 3.818% daily volatility in high-VIX stress regimes. Filtering on `VIXCLS` and volatility targeting avoids forced liquidation panics.

## Rule

Each week, hold `VNQ` scaled to 12% annualized volatility (63-day window) when FRED `VIXCLS` is below 25 and trailing 126-day return is positive; otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: higher net Sharpe and much smaller drawdown than `VNQ`. Refuted if net Sharpe fails to beat `VNQ` or fails exposure-null, DSR, and StepM checks.

## Results

Backtested `2005-04-05` to `2026-12-24` (5,467 periods; `backtests/vnq-vix-calm-regime-trend.json`). Net return `+3.47%/yr` at `9.40%` volatility, Sharpe `+0.213`, Sortino `+0.290`, maximum drawdown `-21.20%`, mean gross exposure `46.35%`. Buy-and-hold `VNQ` earned `+6.76%/yr`, Sharpe `+0.362`, maximum drawdown `-73.49%`. DSR `0.840`, StepM does not reject zero alpha, exposure-null `p = 0.828`, FF5+Mom alpha `+0.12% ± 1.92%` ($R^2 = 14.2\%$). Verdict: **rejected**.

**2026-12-28:** a second trial of this family, [`vnq-sell-on-stress-and-downtrend`](vnq-sell-on-stress-and-downtrend.md), sells only when both warnings are on. It is rejected too. With two trials counted, this rule's DSR falls from `0.840` to `0.833`. Its verdict doesn't change.

**2026-12-29:** a third trial of this family, [`vnq-vix-term-structure`](vnq-vix-term-structure.md), switches to the VIX term structure (`VIXCLS < VXVCLS`) and is rejected too. With three trials counted, this rule's DSR falls from `0.833` to `0.778`. Its verdict doesn't change.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.47% | +4.35% |
| Sharpe ratio, net | +0.213 | +0.301 |
| Maximum drawdown | -21.2% | -19.5% |
| Costs, of capital | 38.1% | 4.5% |
| Deflated Sharpe ratio | 0.778 | 0.865 |

The verdict does not change.
