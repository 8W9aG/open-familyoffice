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

## Result of the first run

Run once on 2026-12-27, on 221 funds, to 4 December 2026. "Proof" is the time to proof in years, at the whole-sample ratio.

| | Monthly Sharpe ratio | Daily | Monthly, from 2018 | Monthly, from July 2021 | Monthly, from 2023 | Proof |
| --- | --- | --- | --- | --- | --- | --- |
| C1, from October 2003 | +1.03 (t = 5.0) | +1.28 | +1.08 | +0.92 | +0.42 | 5.8 |
| C1, no costs | +1.96 | +2.48 | +2.06 | +2.01 | +1.73 | 1.6 |
| C1, double costs | +0.06 | +0.07 | +0.05 | -0.21 | -0.96 | |
| C2, from October 2008 | +0.77 (t = 3.3) | +0.70 | +0.64 | +0.57 | +0.54 | 10.5 |

The idea holds and the goal fails. C1's monthly correlation with each member of P1 is from -0.08 to +0.27. Costs decide the result: each side turns over 10 times a year.

| Past-only sizes, monthly Sharpe ratio | From 1992 | From 2005 | From July 2021 | Proof at the rate from 2005 | Proof at the rate from July 2021 |
| --- | --- | --- | --- | --- | --- |
| The live eight | +1.21 | +1.47 | +0.95 | 2.9 | 6.9 |
| P1 | +1.50 | +1.60 | +0.93 | 2.4 | 7.2 |
| P2 | +1.64 | +1.80 | +1.22 | 1.9 | 4.2 |

## One revision, fixed before it runs

- **C3:** C1's rule, but it decides on the last session of each month in place of each week. Nothing else changes. It is the third trial of this family.
- **P3:** P2 with C3 in place of C1.
- **The cost:** Abdi and Ranaldo's (2017) estimate of the spread, from each fund's daily high, low and close from 2021, checks the 15 bp a trade.

## Result of the revision

C3 is worse, so C1 stays.

| | Monthly Sharpe ratio | No costs | From July 2021 | Portfolio with it, from 1992 | From 2005 | From July 2021 |
| --- | --- | --- | --- | --- | --- | --- |
| C1, weekly | +1.03 | +1.96 | +0.92 | +1.64 | +1.80 | +1.22 |
| C3, monthly | +0.47 (t = 2.3) | +1.39 | +0.60 | +1.50 | +1.59 | +1.12 |

- **The gaps close fast.** Half as many trades keep only 4.2% of the 7.2% a year before costs.
- **The borrow fee is the larger cost.** Of C1's 3.5% a year, the assumed fee of 4% on short funds takes 2.0%, and the trades take 1.5%. No data on real borrow fees was read.
- **The charge for a trade is about right.** The estimate of half the spread has a median of 12.8 bp over 221 funds from July 2021. It is noisy: 59 funds have an estimate of 0.
- **The funds are small.** The median fund trades USD 1.1 million a day, so the strategy holds little money.

**What weakens it:** the funds are ones that still exist in 2026, some shorts may not be available to borrow, and the goal of 2.0 on monthly returns is not met by any portfolio here. The harness has confirmed none of these figures. This family has three trials: C1, C2 and C3.

## C4, fixed before it runs

C1 can buy bond funds and sell stock funds, so it carries a bet between markets. C4 is C1 with one change: funds compete only with funds of their own type.

- **Type:** at the start of each month, a fund's type is the market whose returns have the highest correlation with its NAV's weekly returns, over the last 252 days. The markets are SPY, MUB, HYG, LQD, EEM, XLE, VNQ and PFF. A type needs 8 funds or more, and other funds are left out.
- **Choice:** in each type, buy the fifth with the lowest scores and sell short the fifth with the highest. Each type's share of each side is its share of the funds.
- **Costs:** 15 bp a trade, and each fund's own borrow fee on the broker's list of 27 December 2026 (4% for a fund that isn't on it).

This is the family's fourth trial, and a further look at the same years. **P8** is the best portfolio with C4 in place of C1, with C1's margin rule and date.

## Result of C4

Run once on 27 December 2026. The time to proof counts out-of-sample years, as `out-of-sample-proof.md` sets out.

| | Monthly Sharpe ratio | Daily | Monthly, from 2018 | From July 2021 | From 2023 |
| --- | --- | --- | --- | --- | --- |
| C4, from March 2004 | +1.31 | +1.85 | +1.51 (t = 4.5) | +1.51 | +0.64 |
| C4, no costs | +2.74 | +4.03 | +3.11 | +3.31 | +2.75 |
| C4, double costs | -0.26 | -0.34 | -0.27 | -0.40 | -1.65 |

C4 earns 3.5% a year over bills at 1.9% volatility, with a drawdown of 4.3%.

| Portfolio, from 2018 | Monthly Sharpe ratio | t | From July 2021 | From 2023 | Years needed | Proven above 0 |
| --- | --- | --- | --- | --- | --- | --- |
| With C1 | +1.63 | 4.9 | +1.40 | +1.12 | 2.3 of 9.0 | yes |
| P8, with C4 | +1.87 | 5.6 | +1.62 | +1.22 | 1.8 of 9.0 | yes |

P8 earns 8.2% a year over bills at 4.4% volatility, with a drawdown of 5.7%. It lost 3.6% in 2026. The goal of 2.0 is not met.

**What weakens it:**

- **Costs decide the result.** Each side turns over 14.4 times a year, and C4 loses money at double costs.
- **It is weaker lately.** From 2023, C4 gives +0.64, and P8 is not proven on those four years alone.
- **It is the fourth trial of the family,** on years that the first three had already shown.
- **The borrow fees are those of one day in 2026,** and they stand in for every year.
- **The live eight were chosen in December 2026,** with these years known. So each portfolio's ratio is too high.
- **The standard error of a ratio over nine years is about 0.35.** So P8 is not shown to be better than the portfolio with C1.

## C5, fixed before it runs (2026-12-28)

Costs are C4's weak point: +2.74 before them, +1.31 after them, and below 0 when they double. C4 sets every position back to its equal weight each week, so it pays for trades that carry no new signal. C5 is C4 with a no-trade band, the usual cure (Gârleanu and Pedersen, 2013). The project's harness has the same tool, `rule.sizing.buffer`.

- **The band:** a fund that stays in the book is traded only when its weight is more than half of its target away from the target. Funds that enter and leave trade as in C4.
- **Balance:** a new fund enters at its target weight. When a side's total leaves the range from 0.9 to 1.1, all of that side's weights are scaled back to a total of 1.
- **All else is C4's:** the types, scores, fifths, exits, timing and costs.
- **When C5 replaces C4:** only when its turnover is lower, its monthly Sharpe ratio since 2004 is higher, and its ratio at double costs is higher. All three are needed.
- **P18, the headline:** P15 with C5 in place of C4, if C5 replaces it.

C5 is the fifth trial of its family, on the same years. It changes how the rule trades, not what it predicts.

## Result of C5 and P18

C5 ran once, and it meets all three conditions, so it replaces C4. The script first reproduced C4's +1.31.

| | Turnover a side, a year | Monthly Sharpe ratio since 2004 | From 2018 | From July 2021 | From 2023 | Costs half as high again | Double costs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C4 | 14.4 | +1.31 | +1.51 | +1.51 | +0.64 | not run | -0.26 |
| C5 | 11.0 | +1.47 | +1.74 | +1.67 | +0.85 | +0.78 | +0.05 |

P18 is P15 of `fund-risk-premiums.md` with C5 in place of C4. It holds every source that passed its own test.

| Portfolio, monthly | From 2018 | t | From July 2021 | From 2023 | Without 2020 | Quarterly |
| --- | --- | --- | --- | --- | --- | --- |
| **P18, the headline** | **+2.02** | 6.1 | +1.78 | +1.96 | +1.83 | +1.77 |
| P18 without convertible arbitrage | +2.12 | 6.4 | +1.93 | +1.96 | +1.94 | +1.85 |
| P18, bets at prices 2% worse | +1.96 | 5.9 | +1.74 | +1.91 | +1.76 | +1.71 |
| P18, C5's costs half as high again | +1.78 | 5.3 | +1.54 | +1.69 | +1.57 | +1.56 |
| P18, C5's costs doubled | +1.54 | 4.6 | +1.30 | +1.42 | +1.31 | +1.34 |

**P18 met the goal of 2.0 at these costs, but not at measured ones (see below).** It earns 6.8% a year over bills, at 3.5% volatility and a drawdown of 4.1%. At its ratio, 1.5 years prove it above 0, and it has 9.0 years.

**The margin is thin, and this is not proof of a true ratio of 2.0:**

- **The 90% range is 1.46 to 2.78,** from resampling the months in blocks.
- **Each cost stress takes it below 2.0.**
- **It is below 2.0 from July 2021, from 2023, and without 2020.** That one year gives 16.3 of the 63.1 points of excess return, before compounding.
- **The search inflates it.** About 30 rules and 16 portfolios were tried on mostly the same years. The live eight were chosen with those years known.
- **Nothing here comes from the project's harness.** C5, the bets above Pinnacle's price and the catastrophe-bond funds have no unit in the registry yet.

## C5 and P18 at measured costs (2026-12-28)

This section replaces the flat 15 bp with measured costs. It changes no part of the rule, so it is a correction and not a new trial. **With all the order costs, P18 no longer meets the goal of 2.0.**

- **Spreads:** half of each fund's average effective spread, from the execution reports that exchanges file under SEC Rule 605. They cover one month in December 2011, and ten months from October 2018 to June 2026. Months between them are interpolated, and years before 2011 use December 2011's spread in cents. March to May 2020 use March 2020's.
- **Commission:** the harness's broker fee, USD 0.005 a share with a minimum of USD 1 an order, and at most 1% of the order.
- **Price impact:** the harness's square-root law, on each fund's volume over the last 20 days.

The minimum was the cost that C5 left out. The book has many small orders, so the result depends on its size.

| Size of the fund book | Spread, bp a trade | Commission | Impact | C5 since 2004 | C5 from 2018 | C5 from 2023 | P18 from 2018 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Flat 15 bp, as first run | | | | +1.47 | +1.74 | +0.85 | +2.02 |
| USD 100,000 | 11.3 | 13.9 | 1.9 | +1.02 | +1.09 | +0.06 | +1.82 |
| USD 300,000 | 11.3 | 5.9 | 3.4 | +1.32 | +1.50 | +0.50 | +1.94 |
| USD 1,000,000 | 11.3 | 4.7 | 6.1 | +1.29 | +1.47 | +0.46 | +1.93 |
| USD 3,000,000 | 11.3 | 4.6 | 10.6 | +1.15 | +1.31 | +0.28 | +1.88 |
| USD 10,000,000 | 11.3 | 4.6 | 19.3 | +0.80 | +0.93 | -0.09 | not run |

- **The size is that of the fund book, not of the portfolio.** P18 gives this book only part of its capital, so a portfolio of USD 100,000 does worse than the USD 100,000 row.
- **The harness starts with USD 100,000,** so C5's record there should be near the first of these sizes.
- **Only the fund book was priced again.** P18's other members keep their earlier cost models.
- **Borrow fees matter as much.** With measured spreads but no minimum or impact, C5 gives +1.47. Twice the borrow fees cut that to +0.66. The fees are still those of one day in 2026.

## What costs would take P18 to 2.0? (2026-12-29)

This is arithmetic on known results. It isn't a trial, and it doesn't meet the goal. P18's members are read again from `main` (`new-strategies-screen.md`), at 0.75% risk each. The rule of C5 is the same, and only its order costs change. "Spread paid" is the part of the half spread that each order pays. At 0% each order fills at the middle price.

| Fund book | Minimum fee an order | Spread paid | C5 from 2018 | C5 from 2023 | P18 from 2018 | P18 from July 2021 |
| --- | --- | --- | --- | --- | --- | --- |
| **USD 100,000** | **1.00** | **100%** | **+1.09** | **+0.06** | **+1.79** | +1.57 |
| USD 100,000 | 1.00 | 50% | +1.39 | +0.41 | +1.88 | +1.66 |
| USD 100,000 | 1.00 | 0% | +1.66 | +0.75 | +1.97 | +1.76 |
| USD 100,000 | 0.35 | 100% | +1.54 | +0.55 | +1.93 | +1.70 |
| USD 100,000 | 0.35 | 50% | +1.81 | +0.89 | +2.01 | +1.79 |
| USD 300,000 | 1.00 | 100% | +1.50 | +0.50 | +1.91 | +1.69 |
| USD 300,000 | 1.00 | 50% | +1.78 | +0.85 | +2.00 | +1.78 |

- **The minimum fee costs the small book more than the spread does.** It is most of the 13.9 basis points of commission a trade, and the spread is 11.3.
- **P18 reaches 2.0 only with two changes together:** a larger book or a smaller minimum fee, and orders that pay half of the spread.
- **Neither is shown to be possible.** A minimum of USD 0.35 is what the author remembers of the broker's Tiered plan. The broker's page refuses automated requests, and that plan adds exchange fees that aren't in the table. `costs.py` leaves the plan out for the same reason.
- **A limit order isn't free.** It fills most often when the price goes against it, and some orders never fill. A backtest on daily prices can't show this. Only orders in a paper account can.
- **From July 2021, no row reaches 2.0.**

# An idea for later: the same rule on UK investment trusts (2026-12-30)

No return was computed, and no rule is fixed yet.

- **Why:** the fund rule is one of the pool's best members. London has a few hundred listed trusts of the same kind, with other holders, so its result may be unrelated.
- **The data:** the Association of Investment Companies (AIC) publishes a monthly file with the price, net asset value, discount and sector of each trust. A sample of March 2019 was read. Files for some months of 2018 to 2021 exist. A trust that closed later is in the files of its time.
- **What stops it:** the AIC's terms allow personal and non-commercial use. They forbid robots, scraping and data mining without its written consent. The search for the files' dates was a script, so it was stopped when the terms were read, and the sample was deleted.
- **What it needs:** written consent from the AIC, or another source.
- **Known costs:** a buyer of UK shares pays a stamp duty of 0.5%, which a rule with frequent trades may not earn back. Shorts in small trusts may be hard to borrow.

## C6, fixed before it runs (2026-12-30)

`property-funds-own-discount-pairs` on main trades five property funds on almost the same score as C5. Since 2018 it has a Sharpe ratio of +0.97, and no correlation with C5. It was found by looking at 472 records, so its ratio since 2018 proves nothing. It suggests that each type of fund is a separate bet. C5 gives each type a weight equal to its share of the funds, so a few large types decide most of it.

- **C6:** C5, with equal risk for each type. A type's weight is one over the volatility of its own long and short book in the last 252 days, before costs. Until a type has 60 such days, it gets the mean weight of the others. The weights add to 1 on each side.
- **All else is C5's:** the types, scores, fifths, exits, band, timing and costs. No type is chosen or left out.
- **When C6 replaces C5:** only when its monthly Sharpe ratio after costs is higher both since 2004 and from 2018, and its ratio at double costs since 2004 is higher.
- **It is the sixth trial of the family,** on the same years.

## Result of C6: it doesn't replace C5

The script first gave C5's own numbers again.

| | Monthly Sharpe ratio since 2004 | From 2018 | From 2023 | Double costs, since 2004 | Turnover a side, a year |
| --- | --- | --- | --- | --- | --- |
| C5 | +1.47 | +1.74 | +0.85 | +0.05 | 11.0 |
| **C6** | **+1.38** | **+1.73** | +0.83 | -0.09 | 13.1 |

C6 is worse on all three conditions, so C5 stays. Before costs, C6 is better from 2018 (+3.45 against +3.23) and not since 2004 (+2.74 against +2.77). Its higher turnover takes the gain. So separate bets by type don't explain the property funds' ratio since 2018, and luck is the simpler reading.

## The rule at the true size of its slice (2027-01-01)

The harness ran the rule again from 2017, with a new account at each size. The ratios are over the bills.

| Account of the fund book (USD) | Before costs, a year | Costs, a year | After costs, a year |
| --- | --- | --- | --- |
| 20,000 | 4.7% | 12.9% | -8.2% |
| 40,000 | 4.7% | 7.5% | -2.8% |
| 100,000 | 4.7% | 4.5% | +0.2% |

- **The record shows 1.7% a year for the same years.** Its account starts in 1980 and is 5.6 times larger by 2018. So the minimum fee of USD 1 for an order takes a smaller part of each trade.
- **In `fifteen-sources-new-listings`, the book is about 33% of the capital.** An account of USD 100,000 gives it USD 32,500, and it loses money there.
- **The cause is the number of orders.** The rule makes about 48,000 trades in nine years.

## C7, fixed before it runs (2027-01-01)

C7 is the same rule with few, large positions. It is the seventh trial of the family, on the same years.

- **The change:** each side opens the most extreme 5% of a type, in place of 20%. A type needs 20 funds, in place of 8, so that 5% is one fund or more.
- **All else stays:** the scores, types, exits at the middle of the type, weekly decisions, equal sides and the band of half a target.
- **The run:** the harness, from 2017, with accounts of USD 32,500 and USD 100,000. Costs are the harness's, with the payout fix of #5170. No interest is paid on short-sale cash.
- **C7 passes when all three hold at USD 32,500, from 2018:** its own monthly ratio is 0.5 or more; it is above 0 from 2023; and the portfolio with C7, at the weights of the old rule, has a higher ratio than the portfolio with no fund book (+1.52).
- **What it can't show:** the borrow fees are still those of one day in 2026, and the funds are those that still trade.

## Result of C7: it fails all three conditions

C7 ran once. The ratios are monthly, over the bills, from 2018, with no interest on short-sale cash.

| Account of the fund book (USD) | Ratio | Ratio from 2023 | Before costs, a year | Costs, a year | After costs, a year |
| --- | --- | --- | --- | --- | --- |
| **32,500** | **-0.63** | **-1.66** | 4.8% | 5.4% | -2.0% |
| 100,000 | -0.02 | -1.08 | 4.8% | 3.5% | -0.1% |

- **The portfolio is worse with it:** +1.26, against +1.52 with no fund book. From 2023 it is +0.70, against +1.51.
- **The extreme funds earn no more.** Before costs, the rule earns 4.8% a year, and the old rule earns 4.7%. So fewer positions only add risk.
- **Costs still take all of it.** The rule holds 54 positions on average and makes 21,500 trades, less than half as many as before.
- **At USD 100,000 the fund rule is closed.** The edge before costs is real in this sample, but a small account cannot collect it.
