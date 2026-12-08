# Pre-FOMC drift on SPY, sized by VIX and volatility target

Revision of `pre-fomc-drift` for #1429, conditioning the FOMC-eve SPY position on pre-announcement VIX (`VIXCLS`, Lucca and Moench 2015) with Carver forecast-scaled sizing and a 15% volatility target up to Reg-T 2x gross.

## In brief

- **Claim:** Sizing the daily pre-FOMC SPY position by pre-announcement VIX and a 15% volatility target (up to 2x gross) raises Sharpe ratio over fixed 100% FOMC-eve exposure.
- **Rule:** On the eve of each scheduled FOMC statement, hold SPY sized by VIXCLS relative to its 60-day average times a 15% 60-day volatility unit, up to 2x gross.
- **Result:** Sharpe +0.28 against the baseline's +0.32 and SPY's +0.48 from 1994 to 2026, with a drawdown of 4% against 6%; rejected.

## Expectation before the test

Because consensus macro surprise series (#1405) are not yet registered, VIX serves as a pre-announcement uncertainty conditioning signal. Scaling by VIX divided by trailing realized volatility should cut exposure in high-realized-vol spells while leaning in when implied stress exceeds recent realized vol.

## Result

Tested with `scripts/backtest.py --family pre-fomc-drift-sized` over 1994-02-07 to 2026-12-07 (8,263 periods), with IBKR costs, DTB3 cash and UK tax.

| Metric | Baseline (`pre-fomc-drift`) | Sized (`pre-fomc-drift-sized`) |
| --- | --- | --- |
| Verdict | rejected | rejected |
| A year | +3.6% | +3.4% |
| Sharpe ratio (over bills) | +0.32 | +0.28 |
| Sortino ratio | +0.54 | +0.47 |
| Return on capital | +33.40% | +26.40% |
| Max drawdown | −6.4% | −4.1% |
| Worst month | −3.0% | −3.4% |
| Turnover (per period) | 0.0632 | 0.0694 |
| Costs paid (% of start) | 34.8% | 33.2% |
| Mean gross exposure | 0.03 | 0.03 |
| DSR (family) | 0.667 | 0.584 |

Drawdown narrowed from −6.4% to −4.1%, but Sharpe slipped from +0.32 to +0.28 and return on capital fell from +33.40% to +26.40%. Conditioning daily close-to-close FOMC holds on VIX did not improve the risk-adjusted return over fixed 1x sizing.
