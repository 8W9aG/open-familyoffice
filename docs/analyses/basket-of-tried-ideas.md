# One basket of every idea that failed alone

**Status:** the rule was written on 2026-12-30, before any return of a basket was computed. The results of the single ideas from 2018 were known, and that is why the rule may not choose among them.

## Idea

Several ideas in `search-catalogue.md` have a ratio of 0.3 to 0.6. Each is too weak to pass, but they have little in common. Many weak sources can make one good source. To take only those that did well would be a choice made with the answers in hand. So this basket takes all of them, and its weights use past returns only.

## Rule BA1

- **Members:** each rule on stocks and funds that this search tested alone, that isn't in the portfolio, and whose saved returns are after costs. There are 36:
  - ten rules on liquid stocks (`liquid-stock-news.md`) and six on micro-caps (`micro-caps-slow.md`);
  - insiders, dividends, index deletions, lock-ups, reverse splits, SPAC mergers, odd lots, takeovers and spin-offs;
  - savings banks (TH1, TH2), business development companies, activists in funds, funds that buy back shares, funds with an end date, and stale bond funds;
  - three indicator rules, option prices, and the rebalancing flow.
- **Weight at each month's start:** a member needs 36 months of returns. Its weight is its past Sharpe ratio over its past volatility, from all months to date. A member with a past ratio of 0 or less has no weight.
- **Scale:** the basket is set to a risk of 1.5% a year, from its own returns of the last 36 months at the weights of the day.
- **Pass:** from 2018, a ratio of +0.6 or more with a t-statistic of 2 or more, and a ratio above 0 from 2023. It must also lift the study's portfolio by 0.05 or more.
- **Also reported:** the same basket with equal risk for all members, with no use of past returns at all.
