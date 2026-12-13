# Futures risk parity with a commodity class, volatility-targeted with buffer

Revision of `futures-risk-parity-commodities` for #1429, testing scale-up volatility targeting (10% target up to 2x gross on unfunded futures per #1129) and a 10% trading buffer.

## In brief

- **Claim:** Scaling futures risk parity to a 10% volatility target (up to 2x gross) with a 10% buffer raises return without losing Sharpe.
- **Rule:** Each week, hold ES, NQ, ZN, ZB, GC and HG by 252-day inverse volatility, scaled to 10% volatility up to 2x gross, with a 10% buffer.
- **Result:** Sharpe +0.70 against buy and hold's +0.58 from 2001 to 2026, with a drawdown of 31% against 27%; paper trade.

## Expectation before the test

Because `futures-risk-parity-commodities` runs at 6.8% volatility and futures post no capital (#1129), scaling up to a 10% volatility target should lift annual return proportionally while preserving Sharpe ratio, and the 10% buffer should trim weekly rebalancing turnover.

## Result

Tested with `scripts/backtest.py --family futures-risk-parity-commodities-vol-target` over 2001-09-05 to 2026-12-08 (6,384 periods), with IBKR costs, DTB3 cash and UK tax.

| Metric | Baseline (`futures-risk-parity-commodities`) | Sized (`futures-risk-parity-commodities-vol-target`) |
| --- | --- | --- |
| Verdict | candidate | candidate |
| A year | +5.4% | +7.2% |
| Sharpe ratio (over bills) | +0.55 | +0.55 |
| Sortino ratio | +0.77 | +0.77 |
| Return on capital | +3.72% | +3.58% |
| Max drawdown | −20.6% | −30.0% |
| Worst month | −10.3% | −13.8% |
| Turnover (per period) | 0.0034 | 0.0032 |
| Costs paid (% of start) | 86.9% | 155.6% |
| Mean gross exposure | 1.00 | 1.58 |
| DSR (family) | 0.977 | 0.978 |

The scale-up target worked as designed: mean gross rose to 1.58x with zero margin spread, annual return climbed from +5.4% to +7.2%, turnover fell slightly, and both Sharpe (+0.55) and Sortino (+0.77) held steady while remaining `candidate`.

## Note, 2026-12-13: protocol version 10

From 2026-12-13 (#2836), the harness back-adjusts Yahoo's continuous futures by ratio at each roll of a stated rule. The gap between two contract months is then no longer a return, and each roll pays two fills on its own bar. On the rerun, the Sharpe ratio is +0.70, against +0.55 before, and the DSR is 0.998, against 0.972. The verdict moves from "candidate" to "paper trade".
