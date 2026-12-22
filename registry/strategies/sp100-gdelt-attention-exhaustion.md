# S&P 100 GDELT fear-spike reversal with cooled attention

Built for the `SNDK` deep dive to test whether combining GDELT fear spikes with cooled Wikipedia attention and 10-day momentum stabilization captures capitulation reversals across S&P 100 equities including `SNDK`.

## In brief

- **Claim:** Buying S&P 100 stocks after a 2-sigma GDELT fear spike once Wikipedia attention cools below 1.5x its annual mean and 10-day return turns positive captures post-panic stabilization.
- **Rule:** Weekly, hold up to ten point-in-time S&P 100 GDELT stocks with a 2-sigma fear jump in the last 21 bars, positive 10-day return, and 5-day Wikipedia views below 1.5x the 252-day mean, inverse-63-day-volatility weighted (20% cap). Idle cash earns bills.
- **Result:** Net Sharpe +0.26 vs. +0.91 for `SPY` (2023–2026), annualized return +7.7%, max drawdown −22.1%, turnover 33.7%, DSR 0.69; rejected.

## The claim and mechanism

Barber and Odean (2008) and Da, Engelberg, and Gao (2011) link extreme retail attention to overheating and subsequent reversal. On `SNDK`, GDELT article share peaked in 2026Q3 as the stock topped, while fear jumped to 3.67 words per 1,000 during the November 2026 selloff.

## The sources

- Barber, B. M., and Odean, T. (2008). All that glitters: The effect of attention and news on the buying behavior of individual and institutional investors. *Review of Financial Studies* 21(2), 785–818 (`docs/literature/in-search-of-attention.md`).

## The result

`scripts/backtest.py sp100-gdelt-attention-exhaustion` ran from 2023-04-04 to 2026-12-21 (933 periods) against `SPY` with one trial.

**Verdict label: rejected.** Net annualized return was +7.7% (total +31.9%, Sharpe +0.26, Sortino +0.37, volatility 13.7%, max drawdown −22.1%, turnover 33.7%, DSR 0.69) against +18.0% a year (Sharpe +0.91, max drawdown −18.8%) for `SPY`.

**What the result means.** Weekly turnover of 33.7% eroded gross returns and the short 3.7-year GDELT sample trailed `SPY` materially. Simpler weekly attention ranking (`sp100-attention`, Sharpe 0.79, `candidate`) outperforms combining fear jumps with short-horizon momentum filters.
