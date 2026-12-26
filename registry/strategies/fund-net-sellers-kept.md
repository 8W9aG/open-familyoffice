# S&P 100 stocks by traded value, weekly

Draw `draw-1226161824`: the control of [`fund-net-sellers-skipped`](fund-net-sellers-skipped.md), in the family of `fund-copy-skilled`. That unit's thesis set this rule before any test of either.

## In brief

- **Claim:** none of its own: it shows what the 13F reports add to `fund-net-sellers-skipped`.
- **Rule:** Each week, hold every S&P 100 member in proportion to its median daily traded value over the last 252 days.
- **Result:** Sharpe +0.81 against the universe's +1.00 from 2008 to 2026, with a drawdown of 35% against 36%; candidate.

## Why it exists

`fund-net-sellers-skipped` changes the weights of the family's rules, and it also reads the 13F reports in a new way. This unit has the same weights and reads no report. So the difference between the two is what the reports add.

## The exact rule

- Universe: the 140 tickers of `sp100-listed`. Only the members of the S&P 100, as known then, can be held.
- Weight: in proportion to the stock's median daily traded value in US dollars over the last `year: 252` bars, long only, with no cap.
- Horizon: weekly. The benchmark is the universe bought and held.

## The result

The test: `scripts/backtest.py`, from 2008-12-09 to 2026-12-24 (4,539 periods). The returns are net of costs and before UK tax.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.998 over the eleven trials of the family, and the drawdown is under the cap of 50%. But StepM does not reject a zero alpha, and the Sharpe ratio after costs and UK tax is below the benchmark's. The rule earned 16.3% a year, against 18.9% for the benchmark.

The book is close to a growth-heavy market index. On the Fama-French five factors and momentum, its market loading is 1.10 and its alpha is +1.0% a year, with a standard error of 1.3 points. [The write-up of the rule](fund-net-sellers-skipped.md) compares the two.

## What it did without

Market values for each stock on each day, and the prices of delisted members. The universe is survivor-biased, as the harness warns.
