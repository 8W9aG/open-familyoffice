# Selling US shares short after they join an index (2026-12-31)

`csi-300-leavers.md` found by chance that shares lose 3.3% in the 60 sessions after they join the CSI 300. This page tests the same idea on US shares, which that test didn't use. It fixes the rule before any return after a US joining date is read for it. The rule runs once.

## Why it should pay

Index funds must buy a share when it joins, at any price. Traders buy before them. When the funds have finished, that buying stops. A share also joins after a strong rise, so its price can be too high.

## The rule JN1

- **Events:** each share that joins the S&P 500 or the Nasdaq-100 from June 2008. The dates come from the repository `unliftedq/index-constitution`. A share that joins both within 60 sessions trades once.
- **Trade:** sell short at the close of the second session after the date in the file. Hold for 60 sessions, as for the CSI 300.
- **Hedge:** a long of `SPY`, sized by the share's past beta.
- **Size:** 5% of the capital a trade. With more than 20 open, they share 100% equally.
- **Costs:** the half spread that the panel estimates for each share, which includes the commission, and 2 basis points for the hedge. The borrow costs 0.5% a year, because these are large shares.
- **Comparison:** the same shares 120 sessions later.

## A pass

The bars of `shanghai-event-rules.md`: +0.6 from 2018, a t-statistic of 3, and a ratio above 0 before 2018 and from 2023. The mean trade before costs must also be more than twice the comparison's.

## Limits known before the test

- **The list of dates** is complete for the S&P 500 only from 2016, and for the Nasdaq-100 only from 2020.
- **Missing prices:** 25 of 385 joiners of the S&P 500 and 21 of 196 joiners of the Nasdaq-100 have none.
- **A placeholder date** of 1 January 2006 in the Nasdaq-100 file is before the start, so it isn't used.

## The result: JN1 fails

The rule ran once, on 464 trades from July 2008 to December 2026. Another 63 events had no price on the day, and 8 were a second index within 60 sessions.

| Measure | Result | Bar |
| --- | --- | --- |
| Sharpe ratio from 2018 | -0.15 | +0.6 |
| t-statistic, all years | -0.5 | 3 |
| Sharpe ratio before 2018 | -0.10 | above 0 |
| Sharpe ratio from 2023 | -0.24 | above 0 |
| Mean short trade before costs | -0.33% (standard error 0.88%) | |
| The same shares 120 sessions later | +0.56% (standard error 0.72%) | |

The fall of the joiners in China doesn't appear in the US. Costs aren't the reason, because the rule also loses before them.
