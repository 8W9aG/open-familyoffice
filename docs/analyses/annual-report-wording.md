# Companies that rewrite their annual report

**Status:** the rule was written on 2026-12-30, before any report was read or any return of the rule was computed.

## Idea

Cohen, Malloy and Nguyen (`docs/literature/lazy-prices.md`) find that a company that changes the text of its report does worse in the next six months, and that prices don't react at the filing. Their data ends in 2014. The strategy `lazy-prices-sp100` tested this on the 100 largest companies, and it was rejected (-0.07% a month before costs). This page tests the companies outside that group, which fewer people read about.

## Rule LP1

- **Reports:** each form 10-K from 2007 of the stocks in `filing-events.md`. On the filing's day the stock must cost USD 3 or more, with a median dollar volume of USD 1 million or more. Members of the S&P 100 aren't taken out, because they are few.
- **Text:** the main document only, with no exhibits. Tags and numbers are removed.
- **Similarity:** the words that both reports use, over the words that either uses (Jaccard). The other report is the same company's last 10-K, filed 250 to 500 days before.
- **Rank:** against all similarities of the 12 months before the filing's month end. The top fifth is bought and the bottom fifth is sold short.
- **Trade:** at the close of the first session of the month after the filing. Hold 126 sessions, or to the last price.
- **Size:** each side has 50% of the capital, in equal shares, with at most 2% in one stock.
- **Hedge and costs:** as in `filing-events.md`, with 3% a year to borrow each short share.
- **Pass:** from 2018, a monthly Sharpe ratio of +0.6 or more, a t-statistic of 2 or more, and a ratio above 0 from 2023. One run.
- **Also reported:** each side alone, and 2009 to 2017.
