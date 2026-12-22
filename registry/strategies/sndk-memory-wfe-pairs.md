# Memory versus wafer-fab equipment mean-reversion pairs

Built for the `SNDK` deep dive to test relative-value mean reversion across memory producers (`SNDK`, `MU`) and wafer-fab equipment suppliers (`LRCX`, `AMAT`).

## In brief

- **Claim:** Extreme 21-day return divergences across memory and equipment peers mean-revert as short-term ASP shocks normalize.
- **Rule:** Daily, score `[SNDK, MU, LRCX, AMAT]` by negative 63-day z-score of 21-day return. Hold long the most oversold name and short the most overbought name in equal halves when $|z| \ge 1.5$. Otherwise hold bills.
- **Result:** Net Sharpe −3.12 (1984–2026), annualized return −40.0%, max drawdown −100.0%, DSR 0.00; rejected.

## The claim and mechanism

Irwin and Klenow (1994) show that memory producers carry steep fixed-cost operating leverage, whereas equipment suppliers (`LRCX`, `AMAT`) sell tools across generations with lower ASP cyclicality. Gatev, Goetzmann, and Rouwenhorst (2006) document short-horizon mean reversion in correlated pairs.

## The sources

- Gatev, E., Goetzmann, W. N., and Rouwenhorst, K. G. (2006). Pairs trading: Performance of a relative-value arbitrage rule. *Review of Financial Studies* 19(3), 797–827 (`docs/literature/pairs-trading.md`).
- Irwin, D. A., and Klenow, P. J. (1994). Learning-by-doing spillovers in the semiconductor industry. *Journal of Political Economy* 102(6), 1200–1227 (`docs/literature/semiconductor-learning-spillovers.md`).

## The result

`scripts/backtest.py sndk-memory-wfe-pairs` ran from 1984-09-05 to 2026-12-21 (10,656 periods) against cash (DTB3) with one trial.

**Verdict label: rejected.** Net annualized return was −40.0% (Sharpe −3.12, Sortino −3.37, volatility 14.4%, max drawdown −100.0%, turnover 16.9%/bar, DSR 0.00) against +3.4% a year for bills.

**What the result means.** Daily short-horizon pairs mean reversion across high-momentum semiconductor stocks fails decisively: daily turnover (16.9%), borrow fees, and shorting runaway cyclical breakouts (like `SNDK` and `MU` rallies) wipe out capital.
