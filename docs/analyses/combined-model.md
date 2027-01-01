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

## Result: CM1 fails, but not on its costs

The test runs from January 2012 to December 2026. It ran one time. Two checks came first, on made-up returns. The model found a strong planted signal, and found nothing in random returns (−0.20 before costs, t −0.8).

| | All years | To 2017 | From 2018 | From 2023 | A year |
| --- | --- | --- | --- | --- | --- |
| **CM1 after costs** | **+0.42 (t +1.6)** | +0.77 | +0.32 | +0.07 | +7.4% |
| CM1 before costs | +0.55 (t +2.1) | +1.04 | +0.40 | +0.14 | +9.7% |

- **The costs no longer decide.** Each dollar traded earns 50 basis points and costs 11. The middle holding time is 21 sessions.
- **The forecast is weak and fades.** Its rank correlation with the result is 0.019 to 2017, 0.010 from 2018 and 0.010 from 2023.
- **The risk is uneven.** The rule takes the largest forecasts, which belong to the most volatile shares. The yearly result goes from −17.0% to +25.8%.
- **The slow signals lead at the end.** For 2026 the largest weights are the past year's return, volatility and the growth of the share count.
- **The first learning years are short.** The list of shares starts in spring 2008, so the first model has under four years of data. Insider data ends in March 2026.

## The rule CM2, fixed after CM1 and before its own result

This is a second try on the same years, so its bar is higher. It keeps the shares, signals, model, delay and years of CM1. It changes only how the forecast becomes a position:

- **No bet on volatility:** each day, a regression across the shares removes from the forecast (in units of each share's volatility) its links to the volatility rank and to the past sensitivity to the market.
- **Order:** the largest gap between forecast and cost, divided by the share's volatility, goes first.
- **Size:** 2% of the capital times the middle volatility of the list, divided by the share's own. It stays between 1% and 3%, and is fixed when the trade opens.
- **Costs:** as in CM1, but with the minimum fee of USD 1 on each trade, so a small trade costs more.

A pass needs +0.6 from 2018, a t-statistic of 3 or more over all years, and a ratio above 0 before 2018 and from 2023. There is no third version on these years.

## Result: CM2 passes three of its four conditions, and misses the t-statistic

It ran one time. On random returns it gave +0.23 before costs (t +0.9).

| | All years | To 2017 | From 2018 | From 2023 | A year |
| --- | --- | --- | --- | --- | --- |
| **CM2 after costs** | **+0.69 (t +2.7)** | +0.58 | +0.75 | +0.63 | +5.0% |
| CM2 before costs | +0.95 (t +3.7) | +1.02 | +0.93 | +0.77 | +6.9% |

- **Verdict:** a fail by the rule, because the bar was a t-statistic of 3. It isn't rounded up.
- **The even risk did the work.** The volatility goes from 17.5% to 7.2% a year, and the largest fall from 30.0% to 10.2%.
- **Both sides earn before costs.** The bought side gives +0.47, and the side sold short +0.84.
- **It is a second try.** We chose its changes after CM1, on the same years. Its true ratio is probably lower.

## Beside the best portfolio

This check was not fixed before the result, so it is a description and not a test. The portfolio is `fifteen-sources-new-listings`, less bills. Both parts are sized by their volatility over the 36 months before. The correlation from 2018 is −0.17.

| Share of the risk in CM2 | 0% | 6% | 15% | 25% | 35% | 50% |
| --- | --- | --- | --- | --- | --- | --- |
| Monthly Sharpe ratio from 2018 | 1.78 | 1.85 | 1.95 | 2.03 | 2.06 | 1.91 |

- **The goal isn't met.** The harness has not run this, and we read the share of the risk after the result.
- **An equal share isn't enough.** One part in sixteen gives 1.85.
- **Small accounts can't hold it at this size.** The portfolio has a volatility of only 1.8% a year. A quarter of the risk is then about 8% of the capital in CM2. At USD 100,000 its trades would be about USD 160, and the fee of USD 1 would take the gain. CM2 needs about USD 100,000 for itself.

## Stress tests of CM2

We fixed the list before the first test, and the rule doesn't change. Each line changes one assumption. All ratios are after costs.

| Change | All years | From 2018 | From 2023 |
| --- | --- | --- | --- |
| None | +0.69 (t +2.7) | +0.75 | +0.63 |
| Twice the spread | +0.63 | +0.72 | +0.60 |
| Twice the spread and the fee | +0.48 | +0.63 | +0.53 |
| One more session of delay | +0.62 | +0.69 | +0.59 |
| Three more sessions of delay | +0.59 | +0.66 | +0.54 |
| A borrow fee of 3% a year | +0.43 | +0.52 | +0.41 |
| A loss of 0% or 60% at a failure | +0.69 | +0.75 | +0.63 |
| Random half A of the shares | +0.32 | +0.43 | +0.27 |
| Random half B of the shares | +0.69 | +0.84 | +0.47 |
| No own-price signals | +0.23 | +0.14 | −0.06 |
| No accounts | +0.18 | +0.28 | +0.50 |
| No signals of one other group (six tests) | +0.64 to +0.78 | +0.77 to +0.87 | +0.34 to +0.78 |
| Without the 3 best months | +0.56 | +0.55 | |
| Without the 6 best months | +0.44 | +0.36 | |

- **It bends and doesn't break.** The ratio from 2018 is above 0 in each test.
- **Two groups do the work:** own price and accounts. The other six add nothing that we can see, and that includes the score of SA1. We don't remove them now, because that would fit the rule to these years.
- **The borrow fee matters most of the costs.** We have no record of true fees.
- **It is uncertain.** Blocks of six months, drawn again 5,000 times, give a ratio from 0.26 to 1.20 in 95% of the draws.
- **No held share failed,** so the loss at a failure changes nothing.

## The size of the account decides

The pool of the harness gives most members a risk of 0.75% a year. With that rule, CM2 gets about 11% of the capital. We didn't choose this share for its result. The harness runs each member alone on USD 100,000, and then scales its returns. So a member never pays the fees of its true, smaller trades (`docs/soundness.md`).

| The whole account | Money in CM2 | The portfolio alone | With CM2 | With CM2, from 2023 |
| --- | --- | --- | --- | --- |
| As the harness counts | USD 100,000 | 1.83 | **2.05** | 1.75 |
| USD 1,000,000 | USD 104,000 | 1.83 | 2.05 | 1.75 |
| USD 500,000 | USD 52,000 | 1.83 | 2.02 | 1.73 |
| USD 250,000 | USD 26,000 | 1.83 | 1.97 | 1.69 |
| USD 100,000 | USD 10,400 | 1.83 | **1.82** | 1.57 |

- These are monthly Sharpe ratios from 2018, over bills, from a sum of two records. They are not a run of the harness.
- Only the fees of CM2 change with the account here. The other fifteen members have the same problem, so their 1.83 is too high for a small account. We haven't measured by how much.
- At USD 100,000 in all, CM2 adds nothing. With the fees of the harness, it takes the portfolio past 2.0.
