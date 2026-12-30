# New shares of companies that leave bankruptcy

**Status:** the rule was written on 2026-12-30, before any return of it was computed. The list uses filings and dates only.

## Idea

When a company leaves Chapter 11, its lenders get the new shares. Many are banks and credit funds that don't hold shares, so they sell. Few analysts follow the company. Greenblatt (`docs/literature/stock-market-genius.md`) describes it beside spin-offs. The sale is forced, as in the rights offerings that pay in this search.

## Rule CH1

- **New share:** the first price of a symbol from 10 days before to 120 days after an 8-K with item 1.03 (bankruptcy) of the same company. A pause in trading of more than 20 days that ends in that window counts too. A symbol that ends in Q is left out, because that share is still in the case.
- **Entry, exit, size, hedge and costs:** those of SO1 in `spin-offs.md`, with no change. Buy at the close of session 21, hold 252 sessions, 5% each, half IWM and half SPY sold short.
- **Pass:** from 2018, a monthly Sharpe ratio of +0.6 or more, a t-statistic of 2 or more, and a ratio above 0 from 2023. One run.
- **Limits known before the test:** the list has 69 lines from 2009 to 2026, so few are open at a time. Of 365 companies with such an 8-K, 297 show no new share in our data. Some symbols in the list are other cases, such as banks whose parent failed.
