# MSFT versus NVDA cloud and silicon pair

This thesis was written before any backtest.

## In brief

- **Claim:** Monthly dual-momentum rotation between `MSFT` (the hyperscaler buyer) and `NVDA` (the AI silicon supplier) captures whichever side of the capital-spending ledger is capturing excess margins.
- **Rule:** Monthly rebalance. Hold the stronger of `MSFT` or `NVDA` by trailing 126-day return when its trailing 200-day return is positive, scaled to 15% target volatility; hold `DTB3` bills otherwise.
- **Result:** Sharpe +0.77 against 1/N's +0.86 from 1987 to 2026, with a drawdown of 51.4% against 74.0%; candidate.

## The claim

`MSFT` and `NVDA` correlate at +0.458 over 7,024 sessions and sit on opposite sides of hyperscaler data-center spending. Rotating toward the leader with a trend gate and 15% vol target should tame `NVDA`'s extreme volatility while capturing AI-cycle upside.

## The mechanism

Under Cooper, Gulen, and Schill (2008), aggressive balance-sheet expansion can temporarily depress the spender's returns while enriching its equipment suppliers; during software monetization phases, the buyer outperforms. Dual momentum tracks that capital-cycle handoff.

## The sources

- Cooper, Gulen, and Schill (2008), *Asset Growth and the Cross-Section of Stock Returns*, *Journal of Finance* 63(4), 1609–1651 (`docs/literature/asset-growth-cross-section-returns.md`).
- `docs/tickers/MSFT.md` (`data_through: 2026-12-24`).

## The exact rule

- Universe: `MSFT`, `NVDA`.
- Score: `return(price, 126)`.
- Gate: `return(price, 200) > 0.0`.
- Sizing: top 1, equal weight, 63-day volatility window, 15% target volatility, long only, monthly rebalance.

## The result expected, and what refutes it

Expected: `candidate` verdict with dramatically lower drawdown than 1/N and strong Sharpe. Refuted if volatility-targeted concentration lags 1/N or fails DSR.

## The result

`uv run python scripts/backtest.py msft-nvda-cloud-silicon-pair`, from 1987-01-05 to 2026-12-24 (10,071 periods): **`candidate`**. The deflated Sharpe ratio is 1.000, and StepM on alpha at 10% family-wise error rejects zero.

| | a year | Sharpe | max drawdown |
| --- | ---: | ---: | ---: |
| msft-nvda-cloud-silicon-pair, net | +14.43% | +0.772 | -51.42% |
| 1/N | +32.79% | +0.858 | -73.98% |

- **Factor attribution and time in market:** FF5 + momentum alpha is +7.74% ± 2.02% a year. The strategy stayed invested in 8,536 of 10,071 periods (85%).
- **Out of sample (split 2003-12-31):** Sharpe was +1.242 (benchmark +0.951) before the split and +0.767 (benchmark +0.884) after.
