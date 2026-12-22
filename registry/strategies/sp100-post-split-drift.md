# S&P 100 post-split drift for 12 months

Built for the `SNDK` deep dive to test Ikenberry, Rankine, and Stice's (1996, #1369) post-split drift on point-in-time S&P 100 equities using the new `since(split)` operator.

## In brief

- **Claim:** Forward stock splits signal managerial confidence and earn positive post-split excess returns over the following 12 months.
- **Rule:** Monthly, hold point-in-time S&P 100 members between 2 and 365 calendar days after a forward stock split ex-date (`since(split) >= 2` and `<= 365`), inverse-63-day-volatility weighted (20% cap). Idle cash earns bills.
- **Result:** Net Sharpe +0.67 vs. +0.80 for 1/N (2009–2026), annualized return +9.8%, volatility 12.7%, max drawdown −20.1% vs. −38.1%, DSR 0.9978; candidate.

## The claim and mechanism

Ikenberry, Rankine, and Stice (1996) document +7.93% year-one matched-firm excess returns after forward stock splits. Using `yahoo-finance`'s `Stock Splits` ex-dates via `since(split)` skips the pre-effective announcement window (which our store lacks) and tests strictly post-ex-date drift across S&P 100 equities, including `SNDK`'s eight-for-one split on 2026-11-20.

## The sources

- Ikenberry, D. L., Rankine, G., and Stice, E. K. (1996). What do stock splits really signal? *Journal of Financial and Quantitative Analysis* 31(3), 357–375 (`docs/literature/stock-splits-signal.md`).

## The result

`scripts/backtest.py sp100-post-split-drift` ran from 2009-01-05 to 2026-12-21 (4,519 periods) with one trial.

**Verdict label: candidate.** Net annualized return was +9.8% (total +433.2%, Sharpe +0.67, Sortino +0.99, volatility 12.7%, max drawdown −20.1%, turnover 0.66%, DSR 0.9978) against +14.3% a year (Sharpe +0.80, max drawdown −38.1%) for 1/N buy-and-hold.

**What the result means.** Post-split S&P 100 equities delivered nearly half the maximum drawdown of 1/N (−20.1% vs. −38.1%) at 0.66% turnover and cleared the 0.95 DSR threshold (0.9978), qualifying as a `candidate` low-drawdown equity sleeve.
