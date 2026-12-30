# Closed-end funds that announce a wind-up, a conversion or a merger

**Status:** the rule was written on 2026-12-30, before any return after such an announcement was computed.

## Idea

A closed-end fund trades under its NAV. When it winds up or turns into an open fund, its holders get the NAV, so the gap must close. A study of US funds finds a gain of 6.6% around the announcement, and a small gap that stays until the end (Kittiakaraskun, Misra and Yildirim, University of Texas at San Antonio). This rule buys after the announcement, so it can earn only the part that is left.

## Rule WU1

- **Event:** the first filing in 365 days in which a closed-end fund says that its board approved a plan to liquidate, to turn into an open fund or an ETF, or to merge into another fund. The forms are 8-K, N-14, 425, PRE 14A, DEF 14A and DEFA14A. The source is the SEC's full-text search from 2001. Plans that failed later stay in.
- **Not an event:** a fund that only repeats its known end date, and a proposal from an outside holder that the board opposes.
- **Entry:** buy at the close of the second session after the filing. Hold to the last price, or 252 sessions.
- **Size:** 5% of the capital each, or equal shares of 100% when more than 20 are open.
- **Hedge:** sell short the one of eight ETFs with the highest correlation over the last 252 sessions, as in `fund-payout-cuts.md`.
- **Costs:** 15 basis points a fund trade, none for the final payment, 2 for each ETF trade, and 0.5% a year to borrow the ETF.
- **Prices:** Alpha Vantage, which keeps funds that have ended.
- **Pass, all needed:** from 2018, a monthly Sharpe ratio of +0.6 or more and a t-statistic of 2 or more. A ratio above 0 from 2023, and above 0 before 2018. One run.

## The events, chosen before any price was read

The search gave 661 filings of listed funds. 47 are used, from February 2015 to June 2026. In each, the fund itself ends and its board supports the plan. Left out are the funds that take over another, votes that a charter forces and the board opposes, and four funds whose part wasn't clear (`FAX`, `MIN`, `MMT`, `VFL`). No event before 2015 passed these limits.

## Result: fails

| Years | Sharpe ratio after costs | t | Events | Mean trade before costs | Median |
| --- | --- | --- | --- | --- | --- |
| **From 2018** | **+0.36** | **+1.1** | 38 | +3.0% | +1.1% |
| From 2023 | +0.11 | | | | |
| 2015 to 2017 | +0.79 | | 9 | +14.8% | +6.6% |

- **The gain comes at the announcement,** before this rule can buy. What is left is small, and 37% of the trades lose.
- **Too few:** about two funds are open at a time.
- **A price fault:** the trade in `HYF` in 2016 has a move of 99.8% in a day, so the figure for 2015 to 2017 is too high. It doesn't change the years from 2018.
