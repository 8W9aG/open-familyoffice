# New preferred shares in their first weeks

**Status:** the rule was written on 2026-12-30, before any return of a new share was computed. The prices are those that `preferred-share-pairs.md` pulled. Nothing new was downloaded.

## Idea

Banks sell a new preferred share to brokers at USD 25, less a fee. Some buyers sell in the first days for a quick gain, before the index funds may buy it. A buyer from them earns the way back, and the first payout.

## Rule NP1

- **New share:** a preferred share in Alpha Vantage's lists whose first price is in 2010 or later. The list of six months before doesn't have it. Its first close is USD 23 to 27, so that an old share with a new symbol is left out.
- **Entry:** buy at the close of its fifth session. Hold 63 sessions, or to the last price.
- **Size:** 5% of the capital each, or equal shares of 100% when more than 20 are open. A share needs a median of USD 200,000 a day in its first five sessions.
- **Hedge:** sell the fund `PFF` short for the same amount.
- **Costs:** half the measured spread of the share (SEC Rule 605), from the study of pairs, plus 2 basis points for each `PFF` trade, 1 for commission, and 0.5% a year to borrow `PFF`.
- **Missing payouts:** Alpha Vantage can lack a payout. The result without the payouts, on both sides, is also shown. It doesn't decide.
- **Pass, all needed:** from 2018, a monthly Sharpe ratio of +0.6 or more and a t-statistic of 2 or more. A ratio above 0 from 2023, and above 0 before 2018. One run.
