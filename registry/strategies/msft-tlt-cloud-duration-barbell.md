# MSFT versus TLT cloud and duration barbell

This thesis was written before any backtest.

## In brief

- **Claim:** Monthly dual-momentum rotation between `MSFT` and `TLT` uses negatively correlated long Treasuries (−0.204 daily correlation) to hedge equity crashes while riding `MSFT` uptrends.
- **Rule:** Monthly rebalance. Hold the stronger of `MSFT` or `TLT` by trailing 126-day return when its trailing 200-day return is positive, scaled to 15% target volatility; hold `DTB3` bills otherwise.
- **Result:** Sharpe +0.48 against 1/N's +0.68 from 1987 to 2026, with a drawdown of 45.6% against 65.2%; candidate.

## The claim

Pairing `MSFT` with `TLT` tests whether negative equity-bond correlation from 2003 to 2021 outweighs the post-2021 inflation shock when both stocks and long bonds fell together.

## The mechanism

During deflationary recessions (2008, 2020), falling yields lift `TLT` as `MSFT` falls. When inflation drives yields up (2022), the 200-day absolute gate should move the book into `DTB3` bills instead of holding a falling bond leg.

## The sources

- Autor, Dorn, Katz, Patterson, and Van Reenen (2020), *The Fall of the Labor Share and the Rise of Superstar Firms*, *Quarterly Journal of Economics* 135(2), 645–709 (`docs/literature/superstar-firms-labor-share.md`).
- `docs/tickers/MSFT.md` (`data_through: 2026-12-24`).

## The exact rule

- Universe: `MSFT`, `TLT`.
- Score: `return(price, 126)`.
- Gate: `return(price, 200) > 0.0`.
- Sizing: top 1, equal weight, 63-day volatility window, 15% target volatility, long only, monthly rebalance.

## The result expected, and what refutes it

Expected: lower drawdown than 1/N, with Sharpe dependent on how badly `TLT`'s 2022–2024 bear market drags relative switches. Refuted if the strategy fails the DSR gate or lags 1/N badly.

## The result

`uv run python scripts/backtest.py msft-tlt-cloud-duration-barbell`, from 1987-01-05 to 2026-12-24 (10,071 periods): **`candidate`**. The deflated Sharpe ratio is 0.999, and StepM on alpha at 10% family-wise error does not reject zero.

| | a year | Sharpe | max drawdown |
| --- | ---: | ---: | ---: |
| msft-tlt-cloud-duration-barbell, net | +9.10% | +0.475 | -45.60% |
| 1/N | +19.93% | +0.678 | -65.16% |

- **Factor attribution and time in market:** FF5 + momentum alpha is +3.11% ± 1.95% a year. The strategy stayed invested in 8,284 of 10,071 periods (82%).
- **Out of sample (split 2012-12-31):** Sharpe was +0.725 (benchmark +0.803) before the split and +0.637 (benchmark +0.915) after.
