# GOOG versus SPY market-neutral idiosyncratic momentum spread

## In brief

- **Claim:** A market-neutral long-short momentum spread between `GOOG` and `SPY` earns positive alpha at near-zero equity beta.
- **Rule:** Monthly rank `GOOG` and `SPY` by trailing 126-day return, holding the leader long and the laggard short in equal dollar weights against cash.
- **Result:** 2005–2026, -1.3% a year net, Sharpe -0.21, max drawdown -65.1%; rejected.

## Thesis

Because `GOOG`'s search-auction and AI-capex cycles diverge from the broad S&P 500 (Edelman, Ostrovsky, and Schwarz, 2007; [GOOG](../../docs/tickers/GOOG.md)), this rule tests whether cross-sectional momentum (Jegadeesh and Titman, 1993) can monetize `GOOG`'s idiosyncratic moves in a zero-beta dollar-neutral structure.

## Result

Across 5,492 bars (2005-03-02 to 2026-12-29), the spread loses -1.20% a year net at 11.62% volatility (Sharpe -0.20, Sortino -0.27, max drawdown -64.60%). Despite achieving near-zero market beta (-0.007, `R^2 = 0.023`), FF5+Momentum alpha is -2.38% ± 2.49% and DSR fails at 0.176, earning a rejected verdict. Shorting positive-skew `GOOG` after pullbacks or shorting `SPY` during broad recoveries systematically bleeds capital.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from -1.20% to -1.28%, and the daily Sharpe ratio over bills went from -0.199 to -0.206. The figures above, other than those in the summary, are from earlier runs.
