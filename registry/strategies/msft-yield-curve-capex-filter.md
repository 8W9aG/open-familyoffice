# MSFT yield-curve expansion filter

This thesis was written before any backtest.

## In brief

- **Claim:** Holding `MSFT` only when the 10-year minus 2-year Treasury spread (`T10Y2Y`) is positive and trailing 126-day return is positive tests whether yield-curve inversions warn of enterprise-tech drawdowns.
- **Rule:** Weekly rebalance. Hold `MSFT` at 15% target volatility when `series(fred.T10Y2Y) > 0.0` and `return(price, 126) > 0.0`; hold `DTB3` bills otherwise.
- **Result:** Sharpe +0.52 against buy and hold's +0.75 from 1986 to 2026, with a drawdown of 33.0% against 70.3%; candidate.

## The claim

Yield-curve inversions preceded the 2000 dot-com bust and 2008 financial crisis, `MSFT`'s two worst historical eras. However, `T10Y2Y` also stayed inverted throughout the 2023–2024 AI bull market, creating a clean empirical test of whether the macro gate helps or hurts.

## The mechanism

Positive yield curves normally reflect expanding credit and corporate IT budgets. Requiring both a positive curve and positive 126-day trend filters out tightening-cycle traps at the risk of missing rallies that occur while the curve remains inverted.

## The sources

- Cooper, Gulen, and Schill (2008), *Asset Growth and the Cross-Section of Stock Returns*, *Journal of Finance* 63(4), 1609–1651 (`docs/literature/asset-growth-cross-section-returns.md`).
- `docs/tickers/MSFT.md` (`data_through: 2026-12-24`).

## The exact rule

- Universe: `MSFT`, macro series `fred.T10Y2Y`.
- Score: `return(price, 126)`.
- Gate: `series(fred.T10Y2Y) > 0.0 and return(price, 126) > 0.0`.
- Sizing: equal weight, 63-day volatility window, 15% target volatility, long only, weekly rebalance.

## The result expected, and what refutes it

Expected: smaller drawdown than buy-and-hold, but possibly lower Sharpe than an unconditional trend filter if inverted-curve rallies are missed. Refuted if missed upside pushes net Sharpe below the DSR gate.

## The result

`uv run python scripts/backtest.py msft-yield-curve-capex-filter`, from 1986-09-16 to 2026-12-24 (10,147 periods): **`candidate`**. The deflated Sharpe ratio is 1.000, and StepM on alpha at 10% family-wise error does not reject zero.

| | a year | Sharpe | max drawdown |
| --- | ---: | ---: | ---: |
| msft-yield-curve-capex-filter, net | +9.22% | +0.519 | -33.01% |
| buy and hold | +24.61% | +0.751 | -70.25% |

- **Factor attribution and time in market:** FF5 + momentum alpha is +3.10% ± 1.75% a year. The strategy stayed invested in 6,395 of 10,147 periods (63%).
- **Out of sample (split 2003-12-31):** Sharpe was +0.982 (benchmark +0.993) before the split and +0.576 (benchmark +0.719) after.
