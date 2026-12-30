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

## Result: fails

537 new shares, 286 of them from 2018. About eight are open at a time.

| Version | From 2018 | t | From 2023 | 2010 to 2017 |
| --- | --- | --- | --- | --- |
| **After costs** | **+0.37** | **+1.1** | **-0.04** | **+0.13** |
| Before costs | +0.51 | +1.5 | +0.27 | +0.44 |
| After costs, without payouts | +0.47 | +1.4 | +0.08 | +0.35 |

- **2020 gives most of the gain.** Its 49 trades gain 8.7% each before costs. The 77 trades of 2021 gain 0.2%, and those of 2022 to 2024 lose.
- **The five shares with the largest moves came in March 2020.** Four of them are shares of Atlas, and at least these look like old shares with a new symbol. The limit on the first price doesn't remove an old share that trades near USD 25. They weren't taken out after the result was seen.
