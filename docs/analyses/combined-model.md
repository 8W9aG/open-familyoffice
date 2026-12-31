# Do many weak signals pay when one model combines them? (2027-01-01)

Zuckerman's book says that the Medallion fund put all its signals into one model (`docs/literature/man-who-solved-the-market.md`). Its trades lasted from a day or two to a week or two. Our signals were each tested alone, and most failed on their costs. This page fixes one combined rule before any result.

## The rule CM1

- **Shares:** the cheapest third to trade of the US shares with a price of USD 3 or more and a middle traded value of USD 1 million a day. The list is new each month, as in `classic-stat-arb.md`.
- **Returns:** net of the market and of small companies, by each share's past sensitivity to them.
- **Signals:** the 25 below. Each is a rank across the shares of one day, scaled to a spread of 1. A missing value counts as the middle.
- **Target:** the return over 10 sessions, less the average of all shares, divided by the share's own volatility. It starts one session after the signal.
- **Model:** one ridge regression for all shares, with a penalty of 1% of the number of rows. It is new at the start of each year. It learns only from targets that ended before that year. The first trades are in 2012, after four years of learning.
- **Open:** when the forecast for 10 sessions is above the cost of a full round trip in that share. The largest gap between forecast and cost goes first.
- **Close:** when the forecast changes sign, or the share leaves the list.
- **Size:** 2% of the capital a share, with at most 50 bought and 50 sold short.
- **Delay:** the signal uses the close of one day, and the trade is at the close of the next.
- **Costs:** the estimated half spread with 5 basis points of commission, the minimum fee on a trade of USD 2,000. The borrow is 0.5% a year. The hedge costs 2 basis points on each change of its net size. A share that fails loses a further 30% at its end.

## The signals

| Group | Signals |
| --- | --- |
| Own price | returns over 1, 5 and 21 sessions; the year before the last month; the same 10 sessions one year before; RSI over 2 and 14 sessions; distance from the 52-week high |
| Time of day | the sum over 21 sessions of overnight returns, and of returns inside the day |
| Risk | volatility over 60 sessions; the best day of the last 21 |
| Volume | the volume of 5 sessions against 60; the same, with the sign of the 5-session return |
| Other shares | the score of SA1; the 5-session return less that of its 20 nearest peers; the peers' return over 21 sessions |
| Company reports | the reaction to the last report, for 60 sessions; the six sessions before the next expected report; the 5-session return if there is a filing in that time |
| Insiders | purchases by officers and directors in the last 63 sessions |
| Accounts | gross profit on assets; accruals; growth of assets; growth of the share count |

Nearly all of these failed alone. No signal is left out because of its result, and the model chooses the signs.

## A pass

- a monthly Sharpe ratio of +0.6 or more from 2018, after costs, and a t-statistic of 2.5 or more over all years.
- a ratio above 0 before 2018, and above 0 from 2023.

We saw the years from 2018 many times, and we knew these signals. So a pass is a candidate for the harness, not a proof. The result before costs is reported, but it can't make a pass.
