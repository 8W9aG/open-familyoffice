# Volatility-managed semiconductor and memory trend

Built for the `SNDK` deep dive to test Moreira and Muir (2017) volatility management combined with medium-term trend filtering across ten registered U.S. semiconductor and memory equities.

## In brief

- **Claim:** Pairing a 126-day trend filter with inverse-volatility weights and a 20% portfolio volatility target cuts semiconductor tail drawdowns while preserving compounding.
- **Rule:** Weekly, hold names in `[SNDK, MU, LRCX, AMAT, NVDA, AMD, AVGO, INTC, QCOM, TXN]` with positive 126-day return, inverse-63-day-volatility weighted (25% cap), scaled to 20% annualized volatility. Idle cash earns bills.
- **Result:** Net Sharpe +0.37 vs. +0.52 for 1/N (1972–2026), annualized return +10.1%, volatility 17.7%, max drawdown −67.5%, DSR 0.9965; candidate.

## The claim and mechanism

Memory and semiconductor stocks exhibit extreme market beta (`SNDK` SPY beta 2.76) and clustered volatility shocks. Frazzini and Pedersen (2014) and Moreira and Muir (2017) show that scaling down during high-variance regimes truncates left-tail losses without requiring leverage.

## The sources

- Moreira, A., and Muir, T. (2017). Volatility-managed portfolios. *Journal of Finance* 72(4), 1611–1644 (`docs/literature/volatility-managed-portfolios.md`).
- Frazzini, A., and Pedersen, L. H. (2014). Betting against beta. *Journal of Financial Economics* 111(1), 1–25 (`docs/literature/betting-against-beta.md`).

## The result

`scripts/backtest.py sndk-semi-vol-managed-trend` ran from 1972-12-05 to 2026-12-21 (13,624 periods) with one trial.

**Verdict label: candidate.** Net annualized return was +10.1% (total +18,039%, Sharpe +0.37, Sortino +0.52, volatility 17.7%, max drawdown −67.5%, turnover 2.5%, DSR 0.9965) against +18.9% a year (Sharpe +0.52, max drawdown −80.7%) for 1/N buy-and-hold.

**What the result means.** Volatility targeting cut maximum drawdown by 13.2 percentage points over 54 years and cleared the 0.95 DSR bar (0.9965), qualifying as a `candidate` despite trailing unhedged 1/N return during secular semiconductor bull markets.
