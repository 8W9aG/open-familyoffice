# Property and credit companies at their first listing

**Status:** the rule was written on 2026-12-30, before any price of these companies was read for this test.

## Idea

Some property trusts and lenders sell shares to private savers for years, with no market for them. When the company lists, thousands of holders can sell at last, and few funds are ready to buy. Many companies free the shares in steps over 6 to 12 months. So the selling is forced, slow and known ahead. `new-listings-short-drift` earns from the same habit in companies that sell new shares.

## Rule LL1

- **Companies:** each US share in Alpha Vantage's lists, live or ended, that starts in 2009 or later, with a word for property, lending or funds in its name. Banks, shells, preferred shares and notes are left out. The company filed its first annual report a year or more before that start. Its SEC industry code is in finance or property, or is empty, as for funds.
- **No market before:** the last annual report before the start says that no public market exists for the shares.
- **Listing day:** the first session with USD 1 million of trading. Some companies have a dead quote before it.
- **Entry and exit:** sell short at the close of the third session. Buy back at the close of the 126th, or at the last price.
- **Size:** 10% of the capital each, or equal shares of 100% when more than ten are open. Set back each day.
- **Hedge:** buy the same amount of `VNQ` for property, by the industry codes 65 and 6798. For the others buy `BIZD`, or 70% in `IWM` before `BIZD` starts in February 2013.
- **Costs:** 10 basis points for each trade of the share, 2 for the hedge, and 5% a year to borrow the share. Payouts are paid by the short side.
- **Pass, all needed:** from 2018, a monthly Sharpe ratio of +0.76 or more and a t-statistic of 2 or more. A ratio above 0 before 2018. One run.
- **Known now:** about three companies a year qualify, so a pass would rest on few events. The names of the companies were seen before the rule was written, but no price was read.
