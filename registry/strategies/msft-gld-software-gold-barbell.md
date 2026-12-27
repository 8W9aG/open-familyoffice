# MSFT versus GLD software and gold barbell

This thesis was written before any backtest.

## In brief

- **Claim:** Monthly dual-momentum rotation between `MSFT` and `GLD` captures enterprise-software compounding during equity expansions and shifts into gold during monetary or tech drawdowns.
- **Rule:** Monthly rebalance. Hold the stronger of `MSFT` or `GLD` by trailing 126-day return when its trailing 200-day return is positive, scaled to 15% target volatility; hold `DTB3` bills otherwise.
- **Result:** Sharpe +0.75 against 1/N's +0.73 from 1987 to 2026, with a drawdown of 28.3% against 65.2%; candidate.

## The claim

`MSFT` and `GLD` show a +0.033 daily correlation over 5,559 sessions. Rotating between them with an absolute trend gate should cut drawdowns sharply versus 1/N while preserving a high Sharpe ratio.

## The mechanism

Enterprise software thrives on real-economy IT budgets and falling discount rates, whereas gold rallies during stagflation, currency debasement, and equity crises. Dual momentum stays with whichever asset is trending up and retreats to bills when both break down.

## The sources

- Eisfeldt and Papanikolaou (2013), *Organization Capital and the Cross-Section of Expected Returns*, *Journal of Finance* 68(4), 1365–1406 (`docs/literature/organization-capital-expected-returns.md`).
- `docs/tickers/MSFT.md` (`data_through: 2026-12-24`).

## The exact rule

- Universe: `MSFT`, `GLD`.
- Score: `return(price, 126)`.
- Gate: `return(price, 200) > 0.0`.
- Sizing: top 1, equal weight, 63-day volatility window, 15% target volatility, long only, monthly rebalance.

## The result expected, and what refutes it

Expected: `candidate` verdict with substantially lower drawdown than 1/N and strong DSR/StepM support. Refuted if switching whipsaws trail 1/N sharply or fail the DSR gate.

## The result

`uv run python scripts/backtest.py msft-gld-software-gold-barbell`, from 1987-01-05 to 2026-12-24 (10,071 periods): **`candidate`**. The deflated Sharpe ratio is 1.000, and StepM on alpha at 10% family-wise error rejects zero.

| | a year | Sharpe | max drawdown |
| --- | ---: | ---: | ---: |
| msft-gld-software-gold-barbell, net | +13.41% | +0.746 | -28.26% |
| 1/N | +22.13% | +0.729 | -65.16% |

- **Factor attribution and time in market:** FF5 + momentum alpha is +6.74% ± 1.95% a year. The strategy stayed invested in 8,351 of 10,071 periods (83%).
- **Out of sample (split 2008-12-31):** Sharpe was +1.074 (benchmark +0.855) before the split and +0.826 (benchmark +1.015) after.
