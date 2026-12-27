# Does the CDX High Yield Index Lead Credit Funds and the Stock Market?

Institutions trade the credit risk of a hundred high yield companies in one swap, the CDX North America High Yield index. If they act there first, its price should move before the funds that hold the same risk. We test this with the index's trades in one public record, from September 2024 to December 2026, and with minute prices of two high yield bond funds, HYG and JNK, and of the stock fund SPY. We fixed six tests before we ran any of them: three funds, an hour ahead and a day ahead. None finds a lead (each Holm-adjusted p-value is 1.00). An hour ahead, the result is informative for the bond funds. A lead large enough to pay for a trade would have been found with a probability of 0.96 in HYG and 0.90 in JNK, and the 95% intervals exclude it. For SPY that probability is 0.19, and a day ahead it is about 0.01 for each fund, so those four tests cannot answer the question. The index and the funds move together within five minutes. The funds seem to move five minutes earlier, but a control shows that the times of the index's trades explain most of this. The results suggest that the index's move over an hour, once it is public, does not predict the bond funds' next hour well enough to pay for a trade.

**Status:** Published 2026-12-27. Changes since are in the addenda at the end.

## Introduction

The same news can reach one market before another. A credit default swap index is a natural place to look for the first move in credit. One trade in it buys or sells the default risk of many companies at once, and a client of a dealer pays little for it. Collin-Dufresne et al. (2020) put it at about 3 cents for each 100 dollars of CDX high yield, each way. The bonds beneath the index trade rarely and cost more. Edwards et al. (2004, [review](../../docs/literature/corporate-bond-transaction-costs.md)) find a median of less than one trade a day for a US corporate bond in 2003, and a cost each way of 11 basis points for a trade of one million dollars. So an institution that changes its view of credit has a reason to act in the index first.

Exchange-traded funds change that argument. HYG and JNK hold high yield bonds, but they trade on a stock exchange through each second of the session, at a quoted spread of about one basis point. They may take in credit news as fast as the index does. A lead of the index over bond prices, which earlier work reports, therefore does not imply a lead over the funds that a small investor can hold.

The question has a practical side. US rules make trades in the index public, and one free file a day holds those reported to the Depository Trust & Clearing Corporation (DTCC). If the index led the funds, that file or its live feed would be a free signal for a fund that anyone can trade. But 28 months of history exist without charge, with no credit crisis among them. A test that finds nothing on so short a sample can mean that nothing is there, or that the test could not see it. A paper that reports the first without checking the second would mislead.

This paper makes these contributions:

- Six tests of whether the index leads HYG, JNK and SPY, an hour and a day ahead, with their design published before the first of them ran. We changed how we report their power after we saw the results, and the Method says how.
- A delay between signal and trade that follows from the rule on when trades become public.
- The power of each test, stated against the slope that would pay for a trade, so that a null result can be read.
- A control for the times of the index's trades, which explains most of the funds' apparent lead.

The paper bears on question 8 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks which series help to predict which. It answers the first of three questions of issue #4598.

## Related work

Gadgil (2024) is the nearest study. He pairs daily changes of the CDX high yield index with those of ICE's high yield bond index, and finds that "the CDX indices lead their corporate bond counterparts" both before and after the margin rules of 2016. His estimate pools the high yield index with the investment grade one, so it is not a result for high yield alone. Our daily test asks a different question. ICE's index is a set of bond prices, whereas our targets are prices at which funds traded. A bond index can follow the swap index because its bonds have not traded yet, and a lead of that kind gives nothing to a trader in a fund. We do not test his finding, and our results do not contradict it.

Collin-Dufresne et al. (2020) study the cost of trading the CDX indices from public trade reports. They read three repositories, and we read one of them, DTCC's. Their open working version reports that a dealer's client pays an effective half-spread of 0.68 basis points of the high yield index's spread, and that a client's trade moves the price by more than a trade between dealers does. They find that this price impact is largely permanent, which means that clients' trades carry information. That is the premise of our thesis: if the trades carry information, other markets may learn from them. Whether other markets learn late is our question, not theirs.

Lo and MacKinlay (1990, [review](../../docs/literature/contrarian-profits-overreaction.md)) show that the returns of large stocks lead those of small stocks. Trades at different times are one known source of such patterns, because a price that is not refreshed takes in old news late. Hoffmann et al. (2013) give the statistical problem its form. In their words, one price process "tends to partially reproduce the oscillations" of another after a delay. They build an estimator of that delay for prices that are not observed at the same times, and they note that it needs no alignment of the prices first. We align prices on a grid instead, because our main tests need fixed windows that a trader could use. The price of that choice is an artefact when one market trades less often than the other, and we measure the artefact with a control.

## Method

**The index.** CDX North America High Yield is a swap on the default risk of 100 companies. A new series starts each March and September (Collin-Dufresne et al., 2020). We use the newest series with a maturity of five years, called *on the run*. It trades as a price in percent of its notional, so a higher price means that credit risk fell. The trades come from DTCC's public file. Trades that were reported to another repository are not in it. We leave out amended and cancelled reports, parts of packages, options and tranches. The sample holds 573 sessions from 3 September 2024 to 24 December 2026.

We take the index's price at a minute as the median of its last three trades. It is missing when the oldest of the three is more than 60 minutes old, and 99.5% of the signal times have a price. The median age of the last trade is 1.35 minutes in the session. When a company defaults, the index gets a new version and its price jumps with no move of the market. No signal crosses such a change or a change of series.

**The funds.** HYG and JNK hold US high yield bonds, and SPY holds the S&P 500. Their minute prices are the regular session's trades, from Alpha Vantage. A log return is in basis points (bp), hundredths of a percent.

**When a trade becomes public.** DTCC's file gives the time of each trade, but not the time at which it was published. For a large trade, called a block, US rules set a "time delay for public dissemination" of 15 minutes after execution (17 CFR 43.5(d)). The file's trade numbers do not help: they follow the time of execution even for blocks. So we assume the block's delay for every trade. That is not the worst case, because the rule lets some large trades outside a trading platform wait longer. The diagnostics therefore repeat the test with 30 and 60 minutes. Each hourly test starts the fund's return 15 minutes after the signal ends, which avoids *look-ahead bias*, the use of data that a trader could not have had.

**The six tests.** Let $s$ be the signal, divided by its standard deviation, and let $y$ be the fund's later return. We estimate

$$
y = a + b\,s + c' x + e,
$$

where $a$ is a constant, $x$ holds the fund's own earlier returns, $c$ their coefficients and $e$ the error. The slope $b$ is then the fund's return, in basis points, after a rise of the index by one standard deviation, beyond what the fund's own price had shown.

- **An hour ahead.** The signal is the index's log return over an hour that ends at 10:30, 11:30, 12:30, 13:30 or 14:30 in New York. The outcome is the fund's return over the hour that starts 15 minutes later. The controls $x$ are the fund's returns in the signal's hour and in the 15 minutes between. Errors are clustered by session.
- **A day ahead.** The signal is the daily change of the index's spread with its sign reversed. DTCC's file for a day appears soon after midnight UTC, so the outcome is the next session's return from open to close. The controls are the fund's return on the signal's day and its move overnight. Errors follow Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)) with five lags, one week of sessions, by the project's convention.

We adjust the six p-values for *multiple testing* with the step-down rule of Holm (1979), at a level of 5% for the family. These six tests are the only trials of the study. They were posted on issue #4598 before any of them ran. We call every other run a diagnostic, and we rest no claim of a lead on one.

**What a trade needs.** The funds' issuers quote a spread of about 1 bp ([HYG](https://www.ishares.com/us/products/239565/ishares-iboxx-high-yield-corporate-bond-etf), [JNK](https://www.ssga.com/us/en/intermediary/etfs/spdr-bloomberg-high-yield-bond-etf-jnk), [SPY](https://www.ssga.com/us/en/intermediary/etfs/spdr-sp-500-etf-trust-spy)), so we charge 1 bp for a trade in and out. Take a rule that buys the fund after a rise of the index and sells it short after a fall. If the slope is $b$, the rule earns about $b\,m$ a trade before costs, where $m$ is the mean size of the signal in standard deviations. This is an approximation, because $b$ is net of the fund's own earlier returns and the rule is not. We therefore also report what the rule earned. By the approximation, the rule pays its cost when

$$
b > b^{*} = \frac{1\ \mathrm{bp}}{m}.
$$

We call $b^{*}$ the *break-even slope*. It is 1.81 bp for the hourly signal and 1.50 bp for the daily one. We charge no tax, no fee to borrow the fund and no price impact, so the true break-even is higher.

**Power.** The *power* of a test is the probability that it finds a slope that is there. We compute it at the strictest level in Holm's rule, 5% over six, in two ways. The first takes each test's own standard error and a normal estimate. The second gives each session's returns to another session at random, 2,000 times, adds a known slope, and counts the rejections. The second way breaks the link between the volatile days of the two markets, so its errors are smaller and its power is higher. We report the first, which is the more cautious. The published design named only the second. We added the first after we saw the results, and it lowers the power that we claim.

## Does the index lead the funds an hour or a day ahead?

No test finds a lead. The smallest of the six unadjusted p-values is 0.17, and after Holm's adjustment each is 1.00 (Table 1). An hour ahead, a rise of the index by one standard deviation, about 9 bp, comes before a rise of 0.04 bp in HYG and 0.18 bp in JNK. The slope for SPY is larger, at 1.04 bp, but SPY's returns vary three times as much and its interval holds zero.

**Table 1.** The six main tests. The slope is the fund's return in basis points after a rise of the index by one standard deviation. The last two columns give the mean return a trade of the rule that follows the signal's direction, before and after a cost of 1 bp.

| Horizon | Fund | Observations | Slope | 95% interval | p | Holm p | Before cost | After cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hour | HYG | 2,850 | 0.04 | −0.78 to 0.86 | 0.92 | 1.00 | 0.21 | −0.79 |
| Hour | JNK | 2,850 | 0.18 | −0.73 to 1.08 | 0.70 | 1.00 | 0.23 | −0.77 |
| Hour | SPY | 2,850 | 1.04 | −0.97 to 3.04 | 0.31 | 1.00 | 0.34 | −0.66 |
| Day | HYG | 568 | −3.70 | −10.41 to 3.01 | 0.28 | 1.00 | −1.23 | −2.23 |
| Day | JNK | 568 | −4.88 | −12.55 to 2.80 | 0.21 | 1.00 | −1.45 | −2.45 |
| Day | SPY | 568 | −13.93 | −33.93 to 6.07 | 0.17 | 1.00 | −2.78 | −3.78 |

The rule that follows the signal loses money after costs in all six cases. An hour ahead it earns 0.21 to 0.34 bp a trade before costs, between a fifth and a third of what a trade costs. The 95% intervals of these means end at 0.50 bp for HYG and 0.52 bp for JNK, about half the cost, and at 1.37 bp for SPY. A day ahead it loses before costs, with intervals that end at 0.94, 0.76 and 4.66 bp. For HYG and JNK those ends are just below the cost, but they are not adjusted for the number of tests. The daily slopes are negative, which is the opposite of a lead, but none is distinguishable from zero.

![Slopes of the six main tests with their 95% intervals, beside the slope that pays for a trade](media/slopes.svg)

**Figure 1.** The slope of each main test with its 95% interval. The short black bar is the break-even slope. An hour ahead it lies above the whole interval of HYG and of JNK. A day ahead every interval holds both zero and the break-even slope. The two panels have different scales.

Figure 1 shows why the two horizons deserve different readings. An hour ahead, the intervals of HYG and JNK end at 0.86 and 1.08 bp, well below the break-even slope of 1.81 bp. At the strictest Holm level the intervals are wider and end at 1.14 and 1.39 bp, which is still below it. The data therefore reject a lead that would pay, and not only fail to find one. For SPY and for each daily test, the interval holds the break-even slope as well as zero. Those tests leave the question open.

## Could the tests have found a lead that pays?

The power calculation supports the same division (Table 2). If the index led HYG an hour ahead with exactly the break-even slope, the test would have found it with a probability of 0.96, and 0.90 for JNK. For SPY the probability is 0.19. A day ahead it is about 0.01 for each fund, which is close to the test's false positive rate.

**Table 2.** The slope that each test finds with a power of 0.80, and the power at the break-even slope. "Own error" uses the test's own standard error. "Shuffled" uses returns from random sessions, and it overstates the power.

| Horizon | Fund | Break-even slope | Found at 0.80, own error | Power at break-even, own error | Power at break-even, shuffled |
| --- | --- | --- | --- | --- | --- |
| Hour | HYG | 1.81 | 1.45 | 0.96 | 0.99 |
| Hour | JNK | 1.81 | 1.61 | 0.90 | 0.99 |
| Hour | SPY | 1.81 | 3.56 | 0.19 | 0.43 |
| Day | HYG | 1.50 | 11.92 | 0.01 | 0.04 |
| Day | JNK | 1.50 | 13.63 | 0.01 | 0.03 |
| Day | SPY | 1.50 | 35.53 | 0.01 | 0.02 |

The daily tests fail for a simple reason. HYG's return in a session has a standard deviation of 26 bp, and there are 568 sessions. The test can find a slope of about 12 bp, eight times the break-even slope. To find the break-even slope with the same power, the standard error must fall by that factor of eight. It falls with the square root of the sample, so the sample would have to be about 63 times as long. That is roughly 145 years for HYG, and longer for JNK and SPY. No daily rule on this signal can be judged by a test of this kind on any history that will exist soon.

![Power of the six main tests by the size of the true slope](media/power.svg)

**Figure 2.** The probability that each main test finds a true slope, by the size of that slope as a multiple of the break-even slope. The vertical line marks the break-even slope. The hourly curves of HYG and JNK are near one there, whereas the three daily curves are near zero. The two panels have different scales.

Figure 2 gives the power at every size of slope. The hourly tests on the bond funds would also miss a small lead. At half the break-even slope, their power from their own errors is about 0.3. So the hourly result rules out a lead that pays for a trade, but it does not rule out a lead.

## Which market moves first within the hour?

The correlation of short moves at each lag shows the order more finely. We take five-minute moves of the index's last trade and of each fund, and shift one against the other by up to an hour (Figure 3). We leave out April 2025, when a few sessions with extreme moves dominate every average. With that month the errors for HYG at the central lags are about two to six times as large.

![Correlation of five-minute moves of the index and HYG at each lag, beside a control](media/lags.svg)

**Figure 3.** (Animated.) The correlation of five-minute moves at each lag, outside April 2025. The motion reveals the lags from HYG moving an hour first to the index moving an hour first. On the left are the index and HYG. On the right is the control: HYG's own price, read only at the times of the index's trades, against HYG. The two panels have different scales.

Almost all of the common movement falls within the same five minutes, where the correlation of the index and HYG is 0.19. When HYG moves five minutes first, the correlation is still 0.08, with a standard error of 0.01. When the index moves five minutes first, it is only 0.015. Read alone, this says that the fund leads the index.

The control shows that most of this lead is not real. It replaces the index with HYG's own price, as it would look if HYG traded only when the index does. No market can lead itself. Yet HYG's co-movement with the control five minutes first is 0.25 times that at the same time, against 0.34 times for the index (Table 3). The times of the index's trades alone therefore produce about three quarters of HYG's apparent lead. The reason is simple: the five-minute move of a market whose last trade is a few minutes old contains part of the move before it.

**Table 3.** The co-movement of five-minute moves with the fund five minutes first, as a share of the co-movement at the same time. The control is the fund's own price at the times of the index's trades. The interval is for the difference, from 2,000 draws of whole sessions.

| Fund | Sessions | Index | Control | 95% interval of the difference |
| --- | --- | --- | --- | --- |
| HYG | Without April 2025 | 0.34 | 0.25 | 0.02 to 0.21 |
| JNK | Without April 2025 | 0.44 | 0.30 | −0.04 to 0.60 |
| SPY | Without April 2025 | 0.31 | 0.25 | 0.03 to 0.09 |
| HYG | All | 0.15 | 0.18 | −0.13 to 0.11 |
| JNK | All | 0.18 | 0.21 | −0.15 to 0.24 |
| SPY | All | 0.20 | 0.22 | −0.14 to 0.07 |

A small part remains. Outside April 2025 the difference is above zero for HYG and SPY, which suggests that these funds move slightly before the index within a few minutes. Over all sessions no difference is distinguishable from zero. The control reads the fund's price on a line between two minutes, so it cannot settle a difference of this size.

With the index five minutes first, the control gives $-0.02$ for HYG and the real pair gives 0.015, with a standard error of 0.005. This hints that the index also carries a little information about the next five minutes. Neither market clearly leads the other.

## Does the answer depend on the delay, the period or the controls?

The delay matters. If a trader could act at the moment of the last trade in the signal's hour, the slopes for HYG and JNK would be 1.11 and 1.49 bp, with t-statistics of 2.8 and 3.2 (Table 4). With the 15 minutes that the rule allows for a block, both fall to near zero. With 30 or 60 minutes, no slope for a bond fund is distinguishable from zero. The fall is less clear in calm months. Without April 2025 the slopes are 0.66 and 0.82 bp with no delay, and about two thirds of each remains after 15 minutes. The estimates with no delay are below the break-even slope, but over all sessions their intervals end at 1.90 and 2.39 bp and include it. Without April 2025 they end at 1.02 and 1.23 bp and do not.

**Table 4.** Diagnostics of the hourly test: the slope in basis points, with its t-statistic. These runs were not adjusted for multiple testing, and no claim of a lead rests on them. "The fund leads" reverses the test, so its slope is the index's return after a rise of the fund by one standard deviation.

| Run | HYG | JNK | SPY |
| --- | --- | --- | --- |
| Main test: a delay of 15 minutes | 0.04 (0.1) | 0.18 (0.4) | 1.04 (1.0) |
| No delay | 1.11 (2.8) | 1.49 (3.2) | 5.63 (2.9) |
| No delay, without April 2025 | 0.66 (3.6) | 0.82 (4.0) | 0.95 (1.0) |
| A delay of 30 minutes | −0.55 (−0.9) | −0.34 (−0.5) | −4.05 (−2.3) |
| A delay of 60 minutes | 0.12 (0.3) | 0.49 (0.8) | −1.08 (−1.0) |
| The last trade alone as the index's price | 0.13 (0.4) | 0.25 (0.7) | 1.70 (2.1) |
| SPY's returns as more controls | −0.49 (−0.9) | −0.41 (−0.7) | — |
| Sessions before November 2025 | −0.40 (−0.6) | −0.39 (−0.5) | 2.12 (1.6) |
| Sessions from November 2025 | 0.50 (1.8) | 0.72 (2.2) | −0.70 (−0.6) |
| Without April 2025 | 0.42 (2.5) | 0.57 (2.9) | −0.36 (−0.4) |
| The fund leads, no delay | 0.96 (2.9) | 1.10 (3.2) | 0.41 (1.5) |
| The fund leads, no delay, without April 2025 | 0.54 (2.6) | 0.63 (3.2) | 0.59 (2.7) |
| The fund leads, a delay of 15 minutes | 0.98 (2.5) | 1.18 (2.8) | 1.01 (1.8) |
| The fund leads, a delay of 15 minutes, without April 2025 | 0.21 (1.1) | 0.26 (1.5) | 0.22 (1.1) |

April 2025 drives several of these numbers. Without it, the main slope is 0.42 bp for HYG and 0.57 bp for JNK, with t-statistics of 2.5 and 2.9. This suggests that a small lead may exist in calm markets. It is a diagnostic, chosen among many, and it would need a new sample to count. It would not pay in any case: the upper ends of the two intervals are 0.75 and 0.95 bp, about half the break-even slope or less.

With no delay, the funds predict the index about as well as the index predicts the funds. So each market holds a little that the other has not yet taken in, and the evidence does not make the index the leader. With a delay of 15 minutes, HYG and JNK seem to lead the index over all sessions, with t-statistics of 2.5 and 2.8. Without April 2025 these fall to 1.1 and 1.5. The large slope of SPY with no delay also rests on that month, because it falls from 5.63 to 0.95 bp without it. A few sessions with extreme moves can make either market appear to lead.

## Discussion

The results fit a simple account. The index and the funds react to the same news within minutes of each other. Each may hold a little that the other lacks, but what the index holds about the bond funds is too small to pay for a trade once a block has to be public.

This account agrees with the literature on two points. Collin-Dufresne et al. (2020) find that clients' trades move the index's price for good, so the index does take in information. The slope with no delay fits that finding, although the funds predict the index as well. And Gadgil (2024) finds that the index leads a bond index by a day. A bond index and a bond fund differ in how often their prices are refreshed, and our tests with funds show no sign of a day's lead. But the daily tests have so little power that this is weak evidence, and we draw no conclusion from it.

Two other explanations deserve attention. The first is that the assumed delay is too long. Trades below the size of a block must be public sooner, and the file does not say how much sooner. A live feed may therefore show many trades within a minute or so. The run with no delay is the limit of that case, and its estimates for the bond funds are also below the break-even slope, although their intervals over all sessions include it. The second is that the median of three trades is a slow measure of the index's price. The run that uses the last trade alone gives slopes of 0.13 and 0.25 bp for the bond funds, which leaves the conclusion as it is.

The practical conclusion concerns research as much as trading. The free history of the index is long enough to judge an hourly rule on a bond fund, and it judges against it. It is far too short to judge a daily rule. A daily backtest on these 28 months that looked good would be a likely false discovery, and one that looked bad would prove nothing.

## Limitations

- **The sample is short and has no credit crisis.** It holds one month of extreme moves, April 2025. A lead that appears only when credit markets are under stress would be missed.
- **The record is not complete.** We read one repository, and we leave out packages. Trades reported elsewhere could make the index's price fresher than ours.
- **The time of publication is assumed.** DTCC's file does not record it. A recording of the live feed would replace the assumption with a measurement.
- **The tests are linear and average over all hours.** A lead after large trades only, or after trades of one kind, could be hidden in the average.
- **The cost is the quoted spread.** It leaves out tax, the fee to borrow a fund for a short position and price impact. Each would raise the break-even slope.
- **Overnight moves of the index are not used an hour ahead.** The file has trades from about 7:00 in New York, and the first signal starts at the open.
- **The break-even slope belongs to one simple rule.** A rule that trades only after large signals pays the cost less often. We did not try one, because the choice of a threshold would be a further trial.

## Conclusion

The CDX high yield index does not lead HYG or JNK an hour ahead by enough to pay for a trade, once its trades are public. The sample is large enough to say so. Whether it leads SPY by an hour, or any of the three funds by a day, cannot be settled with the free history. The index and the funds move within five minutes of each other, and most of the funds' apparent lead comes from the times at which the index trades.

## References

- Collin-Dufresne, P., Junge, B., & Trolle, A. B. (2020). *Market structure and transaction costs of index CDSs*. The Journal of Finance, 75(5), 2719–2763. [doi.org/10.1111/jofi.12953](https://doi.org/10.1111/jofi.12953). We read the [open version of September 2017](https://aeaweb.org/conference/2018/preliminary/paper/HA3dNy8B).
- Edwards, A. K., Harris, L. E., & Piwowar, M. S. (2004). *Corporate bond market transparency and transaction costs*. Draft 1.0, U.S. Securities and Exchange Commission. [SSRN 593823](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=593823).
- Gadgil, S. (2024). *Do credit default swaps still lead? The effects of regulation on price discovery*. Office of Financial Research Working Paper 24-04. [financialresearch.gov](https://www.financialresearch.gov/working-papers/files/OFRwp-24-04_do-credit-default-swaps-still-lead-the-effects-of-regulation-on-price-discovery.pdf).
- Hoffmann, M., Rosenbaum, M., & Yoshida, N. (2013). *Estimation of the lead-lag parameter from non-synchronous data*. Bernoulli, 19(2), 426–461. [arXiv:1303.4871](https://arxiv.org/abs/1303.4871).
- Holm, S. (1979). *A simple sequentially rejective multiple test procedure*. Scandinavian Journal of Statistics, 6(2), 65–70. [jstor.org/stable/4615733](https://www.jstor.org/stable/4615733).
- Lo, A. W., & MacKinlay, A. C. (1990). *When are contrarian profits due to stock market overreaction?* Review of Financial Studies, 3(2), 175–205. [doi.org/10.1093/rfs/3.2.175](https://doi.org/10.1093/rfs/3.2.175).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).

The rule on public reporting is title 17 of the Code of Federal Regulations, [section 43.5](https://www.law.cornell.edu/cfr/text/17/43.5), paragraph (d).

## Appendices

### Reproduce

The inputs are private, because DTCC's pages state no licence and Alpha Vantage's terms allow personal use only. With access to the project's Modal Volume and an Alpha Vantage key:

```bash
D=~/.cache/open-familyoffice/cdx-lead && mkdir -p $D && cd $D
modal volume get open-familyoffice-data dtcc-swaps/raw .
modal volume get open-familyoffice-data observations/dtcc-swaps/CDX.NA.HY.jsonl .
cd -
uv run python scripts/cdx_lead_study.py --pull
uv run python scripts/cdx_lead_study.py
uv run python scripts/paper_figures.py
```

The seed of the random sessions is 4598. The study takes under a minute, and it writes [`results.jsonl`](results.jsonl). The measures are in [`cdx_lead_measures.py`](../../scripts/cdx_lead_measures.py).

### The daily diagnostics

The daily slopes are as unstable as their power suggests. For HYG the slope is $-8.35$ bp before November 2025 and 1.87 bp after it, with t-statistics of $-1.5$ and 0.8. Without April 2025 it is $-0.48$ bp ($t = -0.3$). For JNK the three figures are $-9.50$, 0.87 and $-0.98$ bp, and for SPY they are $-4.02$, $-17.08$ and $-10.69$ bp. None has a t-statistic beyond 1.8 in size.

### How the work was done

An AI agent (Claude Opus 5.6) proposed the design, wrote the code, ran the study and wrote the text. A second agent, which did not write the paper, checked its numbers and its citations. The maintainer set the question in issue #4598.
