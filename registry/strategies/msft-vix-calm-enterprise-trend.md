# MSFT VIX calm enterprise trend

This thesis was written before any backtest.

## In brief

- **Claim:** Holding `MSFT` only when `VIXCLS < 25` and its trailing 126-day return is positive avoids turbulent high-volatility regimes without sacrificing calm-market compounding.
- **Rule:** Weekly rebalance. Hold `MSFT` at 15% target volatility when `series(fred.VIXCLS) < 25.0` and `return(price, 126) > 0.0`; hold `DTB3` bills otherwise.
- **Result:** Sharpe +0.49 against buy and hold's +0.70 from 1990 to 2026, with a drawdown of 34.6% against 70.3%; candidate.

## The claim

In `docs/tickers/MSFT.md`, `MSFT`'s daily standard deviation rises from 1.704% in calm Condition 1 to 2.401% in turbulent Condition 4 while mean daily returns stay nearly flat (0.079% to 0.105%). Filtering out `VIXCLS >= 25` should improve risk-adjusted returns.

## The mechanism

High-VIX regimes widen single-name tails and amplify drawdown compounding. Stepping into bills above VIX 25 avoids panic liquidations while keeping the bulk of `MSFT`'s calm-market drift.

## The sources

- Eisfeldt and Papanikolaou (2013), *Organization Capital and the Cross-Section of Expected Returns*, *Journal of Finance* 68(4), 1365–1406 (`docs/literature/organization-capital-expected-returns.md`).
- `docs/tickers/MSFT.md` (`data_through: 2026-12-24`).

## The exact rule

- Universe: `MSFT`, macro series `fred.VIXCLS`.
- Score: `return(price, 126)`.
- Gate: `series(fred.VIXCLS) < 25.0 and return(price, 126) > 0.0`.
- Sizing: equal weight, 63-day volatility window, 15% target volatility, long only, weekly rebalance.

## The result expected, and what refutes it

Expected: `candidate` verdict with much lower drawdown than buy-and-hold `MSFT`. Refuted if exiting above VIX 25 misses V-shaped recoveries (such as 2020) and drags Sharpe below DSR.

## The result

`uv run python scripts/backtest.py msft-vix-calm-enterprise-trend`, from 1990-01-09 to 2026-12-24 (9,309 periods): **`candidate`**. The deflated Sharpe ratio is 0.998, and StepM on alpha at 10% family-wise error does not reject zero.

| | a year | Sharpe | max drawdown |
| --- | ---: | ---: | ---: |
| msft-vix-calm-enterprise-trend, net | +8.25% | +0.485 | -34.65% |
| buy and hold | +20.91% | +0.701 | -70.25% |

- **Factor attribution and time in market:** FF5 + momentum alpha is +3.10% ± 1.81% a year. The strategy stayed invested in 5,685 of 9,309 periods (61%).
- **Out of sample (split 2008-12-31):** Sharpe was +0.715 (benchmark +0.720) before the split and +0.710 (benchmark +0.926) after.
