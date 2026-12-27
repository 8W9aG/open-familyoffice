# Do closed-end fund discounts earn a Sharpe ratio of 2? (2026-12-27)

A closed-end fund has a fixed number of shares, so its price can differ from the value of its holdings (its NAV). The gap tends to return to its own normal level. The registry has no strategy on it. The idea is old: Pontiff (1995) and Patro, Piccotti and Wu (2017) study it. This page was committed before any return was computed. Before it, only eight series were pulled, to see that Yahoo has the NAVs.

## The target

The maintainer set it on 2026-12-27: a Sharpe ratio of 2.0 on **monthly** returns over bills, with sizes from past data only. Each result also gives the time to proof, about 6.2 over the squared Sharpe ratio, in years (`papers/paper-trading-length`).

## The rules, fixed before the test

- **Funds:** the US closed-end funds in the script's list that have both a price and a NAV on Yahoo. The list comes from memory, before the pull, and isn't changed after it. A fund joins after 252 days of both.
- **Signal:** the gap is the log of the price over the NAV. Its score is the gap less its mean over the last 252 days, over its standard deviation in those days.
- **Bad data:** a day with a gap beyond 50% either way has no score. A fund's daily return beyond 40% either way counts as 0.
- **Timing:** scores read Friday's close and NAV. Trades fill at the next session's close.
- **C1:** buy the fifth of the funds with the lowest scores, and sell short the fifth with the highest. Keep each position until its score crosses the median. Each side is half of the capital, in equal weights.
- **C2:** C1's long side with all the capital, hedged with SPY, MUB and HYG. The hedge ratios come from a regression on the last 252 days, set each month.
- **Costs:** 15 bp for each fund trade, 2 bp for each ETF trade, and a borrow fee of 4% a year on short funds. Double costs are the stress.
- **P2:** the portfolio P1 of `stale-nav-trend.md` with C1 as one more member, at 2% volatility and a size of at most 1. Sizes come from the past only, set each January.

## What would refute it

The goal fails when the monthly Sharpe ratio is under 2.0. The idea fails when C1 is not above 0 by two standard errors, or when it is not above 0 from 2018, after the later paper.
