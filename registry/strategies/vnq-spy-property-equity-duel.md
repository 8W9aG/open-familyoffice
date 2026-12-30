# VNQ versus SPY property-equity duel

## In brief

- **Claim:** Monthly dual momentum between `VNQ` and `SPY` with volatility targeting improves risk-adjusted returns over an equal-weight pair.
- **Rule:** Hold the stronger of `VNQ` or `SPY` by 126-day return when its 200-day return is positive, scaled to 12% volatility, else bills.
- **Result:** Sharpe +0.40 against `1/N`'s +0.46 from 1993 to 2026 (drawdown -29.9% against -62.6%, DSR 0.990); candidate.

## Claim

Rotating monthly between `VNQ` and `SPY` via dual momentum with volatility targeting outperforms an equal-weight `1/N` pair of `VNQ` and `SPY` on a risk-adjusted basis.

## Mechanism

`VNQ` carries a 1.10 beta to `SPY` over 22 years, yet Hoesli and Oikarinen (2012) show REITs cointegrate with direct commercial property over multi-year cycles. Relative momentum lets the portfolio tilt into whichever asset leads while the 200-day trend gate exits both during broad bear markets.

## Rule

Each month, hold the stronger of `VNQ` or `SPY` by trailing 126-day return when its trailing 200-day return is positive, scaled to 12% annualized volatility (63-day window); otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: higher net Sharpe and lower drawdown than `1/N`. Refuted if net Sharpe trails `1/N` or fails DSR and StepM checks.

## Results

Backtested `1993-12-02` to `2026-12-24` (8,322 periods; `backtests/vnq-spy-property-equity-duel.json`). Net return `+6.24%/yr` at `11.67%` volatility, Sharpe `+0.382`, Sortino `+0.524`, maximum drawdown `-30.52%`, mean gross exposure `65.62%`. Equal-weight `1/N` benchmark earned `+9.25%/yr`, Sharpe `+0.455`, maximum drawdown `-63.43%`. DSR `0.986` (passes `0.95`), StepM does not reject zero alpha, FF5+Mom alpha `-1.80% ± 1.40%` ($R^2 = 51.0\%$), post-2009 OOS Sharpe `+0.45` against `+0.76`. Verdict: **candidate**.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +6.24% | +6.49% |
| Sharpe ratio, net | +0.382 | +0.403 |
| Maximum drawdown | -30.5% | -29.9% |
| Costs, of capital | 50.0% | 12.4% |
| Deflated Sharpe ratio | 0.986 | 0.990 |

The verdict does not change.
