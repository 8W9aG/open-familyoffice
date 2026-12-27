# MSFT versus VIG capex and dividend duel

This thesis was written before any backtest.

## In brief

- **Claim:** Monthly dual-momentum rotation between `MSFT` (heavy-capex cloud growth) and `VIG` (diversified dividend-growth quality) shifts into defensive dividend compounders whenever hyperscaler capex digestion weighs on `MSFT`.
- **Rule:** Monthly rebalance. Hold the stronger of `MSFT` or `VIG` by trailing 126-day return when its trailing 200-day return is positive, scaled to 15% target volatility; hold `DTB3` bills otherwise.
- **Result:** Sharpe +0.65 against 1/N's +0.70 from 1987 to 2026, with a drawdown of 35.0% against 70.3%; candidate.

## The claim

`MSFT` and `VIG` share a +0.672 daily correlation across 5,195 sessions but represent opposite ends of capital intensity. Switching between them should preserve `MSFT`'s growth surges while sheltering in `VIG` during periods like 2006–2013 or 2026.

## The mechanism

Cooper, Gulen, and Schill (2008) show that rapid asset expansion often underperforms disciplined capital allocators. When `MSFT`'s capex cycle compresses multiples, `VIG` absorbs the rotation; when Azure growth dominates, `MSFT` takes over.

## The sources

- Cooper, Gulen, and Schill (2008), *Asset Growth and the Cross-Section of Stock Returns*, *Journal of Finance* 63(4), 1609–1651 (`docs/literature/asset-growth-cross-section-returns.md`).
- `docs/tickers/MSFT.md` (`data_through: 2026-12-24`).

## The exact rule

- Universe: `MSFT`, `VIG`.
- Score: `return(price, 126)`.
- Gate: `return(price, 200) > 0.0`.
- Sizing: top 1, equal weight, 63-day volatility window, 15% target volatility, long only, monthly rebalance.

## The result expected, and what refutes it

Expected: `candidate` verdict with lower drawdown than 1/N and higher or comparable Sharpe. Refuted if switching costs and lag trail 1/N or fail DSR.

## The result

`uv run python scripts/backtest.py msft-vig-capex-vs-dividend-duel`, from 1987-01-05 to 2026-12-24 (10,071 periods): **`candidate`**. The deflated Sharpe ratio is 1.000, and StepM on alpha at 10% family-wise error does not reject zero.

| | a year | Sharpe | max drawdown |
| --- | ---: | ---: | ---: |
| msft-vig-capex-vs-dividend-duel, net | +11.53% | +0.649 | -34.98% |
| 1/N | +21.43% | +0.705 | -70.26% |

- **Factor attribution and time in market:** FF5 + momentum alpha is +3.67% ± 1.74% a year. The strategy stayed invested in 7,991 of 10,071 periods (79%).
- **Out of sample (split 2003-12-31):** Sharpe was +1.212 (benchmark +0.939) before the split and +0.598 (benchmark +0.735) after.
