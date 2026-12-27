# MSFT short-horizon pullback in uptrend

This thesis was written before any backtest.

## In brief

- **Claim:** Falsification test of buying 5-day pullbacks in `MSFT` during 200-day uptrends; expected to fail because `MSFT` has near-zero lag-1 autocorrelation (−0.015) and high daily turnover costs.
- **Rule:** Daily rebalance. Hold `MSFT` at 15% target volatility when `return(price, 200) > 0.0` and `return(price, 5) < 0.0`; hold `DTB3` bills otherwise.
- **Result:** Sharpe -0.10 against buy and hold's +0.72 from 1986 to 2026, with a drawdown of 56.6% against 70.3%; rejected.

## The claim

Unlike broad dividend ETFs that exhibit sharp negative lag-1 autocorrelation, `MSFT` displays nearly random short-term returns (−0.015 at lag 1, 0.004 at lag 5). Trading 5-day dips daily should therefore generate heavy turnover costs without a reliable mean-reversion edge.

## The mechanism

Each 5-day sign flip crosses `MSFT`'s 3.04 bp quoted spread (and wider pre-2013 estimated spreads) plus commissions. Without strong short-horizon reversal, cost drag should overwhelm gross excess return.

## The sources

- Eisfeldt and Papanikolaou (2013), *Organization Capital and the Cross-Section of Expected Returns*, *Journal of Finance* 68(4), 1365–1406 (`docs/literature/organization-capital-expected-returns.md`).
- `docs/tickers/MSFT.md` (`data_through: 2026-12-24`).

## The exact rule

- Universe: `MSFT`.
- Score: `return(price, 200)`.
- Gate: `return(price, 200) > 0.0 and return(price, 5) < 0.0`.
- Sizing: equal weight, 63-day volatility window, 15% target volatility, long only, daily rebalance.

## The result expected, and what refutes it

Expected: **rejected** due to heavy turnover cost drag and weak short-term reversal. Refuted if daily dip-buying clears DSR and beats buy-and-hold after costs.

## The result

`uv run python scripts/backtest.py msft-short-term-pullback-trend`, from 1986-12-30 to 2026-12-24 (10,074 periods): **`rejected`**. The deflated Sharpe ratio is 0.254, and StepM on alpha at 10% family-wise error does not reject zero.

| | a year | Sharpe | max drawdown |
| --- | ---: | ---: | ---: |
| msft-short-term-pullback-trend, net | +1.75% | -0.104 | -56.56% |
| buy and hold | +23.26% | +0.722 | -70.25% |

- **Factor attribution and time in market:** FF5 + momentum alpha is -3.36% ± 1.26% a year. The strategy stayed invested in 3,053 of 10,074 periods (30%).
- **Out of sample (split 2008-12-31):** Sharpe was -0.185 (benchmark +0.782) before the split and +0.793 (benchmark +0.926) after.
