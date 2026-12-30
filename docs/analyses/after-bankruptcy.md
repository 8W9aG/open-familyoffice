# New shares of companies that leave bankruptcy

**Status:** the rule was written on 2026-12-30, before any return of it was computed. The list uses filings and dates only.

## Idea

When a company leaves Chapter 11, its lenders get the new shares. Many are banks and credit funds that don't hold shares, so they sell. Few analysts follow the company. Greenblatt (`docs/literature/stock-market-genius.md`) describes it beside spin-offs. The sale is forced, as in the rights offerings that pay in this search.

## Rule CH1

- **New share:** the first price of a symbol from 10 days before to 120 days after an 8-K with item 1.03 (bankruptcy) of the same company. A pause in trading of more than 20 days that ends in that window counts too. A symbol that ends in Q is left out, because that share is still in the case.
- **Entry, exit, size, hedge and costs:** those of SO1 in `spin-offs.md`, with no change. Buy at the close of session 21, hold 252 sessions, 5% each, half IWM and half SPY sold short.
- **Pass:** from 2018, a monthly Sharpe ratio of +0.6 or more, a t-statistic of 2 or more, and a ratio above 0 from 2023. One run.
- **Limits known before the test:** the list has 69 lines from 2009 to 2026, so few are open at a time. Of 365 companies with such an 8-K, 297 show no new share in our data. Some symbols in the list are other cases, such as banks whose parent failed.

## Result: passes the limits, and isn't used

The rule bought 35 shares. Of the other lines, 23 were too small, six had no price on the entry day, and one was too new.

| Version | From 2018 | t | From 2023 | 2010 to 2017 | All years |
| --- | --- | --- | --- | --- | --- |
| **CH1, as written** | **+0.76** | **2.3** | +0.33 | -0.72 | +0.26 |
| Energy companies hedged with XLE | +0.62 | 1.8 | +0.33 | -0.64 | +0.15 |
| No energy companies | +0.27 | 0.8 | +0.33 | -0.81 | -0.17 |

The last two rows were run after the result, to find its cause.

- **It is mostly one event.** Eight oil and gas companies left bankruptcy from October 2020 to June 2021, just before oil shares rose. Those eight gained 50% to 349% in the next year.
- **The years to 2017 lost money** (18 trades, -24% a trade against the hedge, t -2.1).
- **So it doesn't join the portfolio,** although it passed the limits set before the test. The limits had no test of the years before 2018, and that was a fault in them. This choice makes the portfolio's figure lower and not higher.
- **From now on, a pass also needs a ratio above 0 before 2018,** where the data has those years.
