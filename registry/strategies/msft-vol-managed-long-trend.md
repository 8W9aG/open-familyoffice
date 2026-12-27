# MSFT volatility-managed long trend

This thesis was written before any backtest.

## In brief

- **Claim:** Scaling `MSFT` to a 15% annualized volatility target when its trailing 200-day return is positive cuts its 69.45% drawdown while preserving strong risk-adjusted compounding.
- **Rule:** Weekly rebalance. Hold `MSFT` at 15% target volatility when `return(price, 200) > 0`; hold `DTB3` bills otherwise.
- **Result:** Sharpe +0.57 against buy and hold's +0.72 from 1986 to 2026, with a drawdown of 43.5% against 70.3%; candidate.

## The claim

`MSFT` compounded at 24.62% a year from 1986 to 2026 but spent more than 14 years recovering from its 1999 peak. A 200-day trend gate paired with 63-day volatility scaling should sidestep multi-year dead zones and trim high-volatility crashes.

## The mechanism

Strong volatility clustering (0.236 lag-1 absolute autocorrelation) means turbulent periods persist without compensating higher mean returns. Volatility scaling trims position size during crises while the trend filter exits secular bear markets.

## The sources

- Eisfeldt and Papanikolaou (2013), *Organization Capital and the Cross-Section of Expected Returns*, *Journal of Finance* 68(4), 1365–1406 (`docs/literature/organization-capital-expected-returns.md`).
- `docs/tickers/MSFT.md` (`data_through: 2026-12-24`).

## The exact rule

- Universe: `MSFT`.
- Score: `return(price, 200)`.
- Gate: `return(price, 200) > 0.0`.
- Sizing: equal weight, 63-day volatility window, 15% annualized target volatility, long only, weekly rebalance.

## The result expected, and what refutes it

Expected: `candidate` verdict with a much smaller maximum drawdown than buy-and-hold `MSFT` (−69.45%) and a competitive net Sharpe ratio. Refuted if net Sharpe drops below the DSR gate or if whipsaw costs destroy the trend advantage.

## The result

`uv run python scripts/backtest.py msft-vol-managed-long-trend`, from 1986-12-30 to 2026-12-24 (10,074 periods): **`candidate`**. The deflated Sharpe ratio is 1.000, and StepM on alpha at 10% family-wise error does not reject zero.

| | a year | Sharpe | max drawdown |
| --- | ---: | ---: | ---: |
| msft-vol-managed-long-trend, net | +10.28% | +0.565 | -43.55% |
| buy and hold | +23.26% | +0.722 | -70.25% |

- **Factor attribution and time in market:** FF5 + momentum alpha is +3.53% ± 1.80% a year. The strategy stayed invested in 7,427 of 10,074 periods (74%).
- **Out of sample (split 2008-12-31):** Sharpe was +0.877 (benchmark +0.782) before the split and +0.685 (benchmark +0.926) after.
