# MSFT versus QQQ enterprise and Nasdaq duel

This thesis was written before any backtest.

## In brief

- **Claim:** Monthly dual-momentum rotation between `MSFT` and `QQQ` captures enterprise-software resilience against broader Nasdaq-100 leadership while avoiding deep tech bear markets.
- **Rule:** Monthly rebalance. Hold the stronger of `MSFT` or `QQQ` by trailing 126-day return when its trailing 200-day return is positive, scaled to 15% target volatility; hold `DTB3` bills otherwise.
- **Result:** Sharpe +0.73 against 1/N's +0.75 from 1987 to 2026, with a drawdown of 24.6% against 73.7%; candidate.

## The claim

Both `MSFT` and `QQQ` suffered severe dot-com collapses (over 69% and 82% drawdowns). A trend-gated switch between them should slash those drawdowns while letting the stronger tech vehicle lead during expansions.

## The mechanism

When enterprise cloud spending dominates, `MSFT` outruns the broader Nasdaq-100; when consumer or semiconductor names lead, `QQQ` pulls ahead. The 200-day gate moves to bills when both break down.

## The sources

- Autor, Dorn, Katz, Patterson, and Van Reenen (2020), *The Fall of the Labor Share and the Rise of Superstar Firms*, *Quarterly Journal of Economics* 135(2), 645–709 (`docs/literature/superstar-firms-labor-share.md`).
- `docs/tickers/MSFT.md` (`data_through: 2026-12-24`).

## The exact rule

- Universe: `MSFT`, `QQQ`.
- Score: `return(price, 126)`.
- Gate: `return(price, 200) > 0.0`.
- Sizing: top 1, equal weight, 63-day volatility window, 15% target volatility, long only, monthly rebalance.

## The result expected, and what refutes it

Expected: `candidate` verdict with far lower drawdown than 1/N. Refuted if high correlation between `MSFT` and `QQQ` yields frequent noisy switches that fail DSR.

## The result

`uv run python scripts/backtest.py msft-qqq-enterprise-nasdaq-duel`, from 1987-01-05 to 2026-12-24 (10,071 periods): **`candidate`**. The deflated Sharpe ratio is 1.000, and StepM on alpha at 10% family-wise error rejects zero.

| | a year | Sharpe | max drawdown |
| --- | ---: | ---: | ---: |
| msft-qqq-enterprise-nasdaq-duel, net | +13.24% | +0.732 | -24.63% |
| 1/N | +23.22% | +0.749 | -73.69% |

- **Factor attribution and time in market:** FF5 + momentum alpha is +5.07% ± 1.71% a year. The strategy stayed invested in 8,370 of 10,071 periods (83%).
- **Out of sample (split 2012-12-31):** Sharpe was +0.920 (benchmark +0.804) before the split and +0.998 (benchmark +1.104) after.
