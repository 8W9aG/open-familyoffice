# MSFT versus SPY superstar core switch

This thesis was written before any backtest.

## In brief

- **Claim:** Monthly dual-momentum rotation between `MSFT` and `SPY` concentrates into `MSFT` during superstar platform expansions and steps back into `SPY` or bills during multi-year stagnation.
- **Rule:** Monthly rebalance. Hold the stronger of `MSFT` or `SPY` by trailing 126-day return when its trailing 200-day return is positive, scaled to 15% target volatility; hold `DTB3` bills otherwise.
- **Result:** Sharpe +0.72 against 1/N's +0.72 from 1987 to 2026, with a drawdown of 26.1% against 58.4%; candidate.

## The claim

Superstar firms alternate between multi-year outperformance (1993–1999, 2014–2025) and long digestion phases (2000–2013, 2026). Switching between `MSFT` and `SPY` should harvest the superstar upside while dodging single-name stagnation.

## The mechanism

With a 0.658 daily correlation and 1.10 beta to `SPY`, `MSFT` shares macro direction with the S&P 500 but diverges sharply across product and capex cycles. Relative 126-day momentum tracks those multi-year regimes.

## The sources

- Autor, Dorn, Katz, Patterson, and Van Reenen (2020), *The Fall of the Labor Share and the Rise of Superstar Firms*, *Quarterly Journal of Economics* 135(2), 645–709 (`docs/literature/superstar-firms-labor-share.md`).
- `docs/tickers/MSFT.md` (`data_through: 2026-12-24`).

## The exact rule

- Universe: `MSFT`, `SPY`.
- Score: `return(price, 126)`.
- Gate: `return(price, 200) > 0.0`.
- Sizing: top 1, equal weight, 63-day volatility window, 15% target volatility, long only, monthly rebalance.

## The result expected, and what refutes it

Expected: `candidate` verdict with a much shallower drawdown than 1/N and strong Sharpe. Refuted if whipsaws between correlated legs erode excess return below the DSR gate.

## The result

`uv run python scripts/backtest.py msft-spy-superstar-core-switch`, from 1987-01-05 to 2026-12-24 (10,071 periods): **`candidate`**. The deflated Sharpe ratio is 1.000, and StepM on alpha at 10% family-wise error rejects zero.

| | a year | Sharpe | max drawdown |
| --- | ---: | ---: | ---: |
| msft-spy-superstar-core-switch, net | +12.77% | +0.717 | -26.13% |
| 1/N | +20.26% | +0.724 | -58.40% |

- **Factor attribution and time in market:** FF5 + momentum alpha is +4.28% ± 1.68% a year. The strategy stayed invested in 8,560 of 10,071 periods (85%).
- **Out of sample (split 2012-12-31):** Sharpe was +0.861 (benchmark +0.750) before the split and +1.075 (benchmark +1.033) after.
