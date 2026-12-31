# Why the Baa spread stays at its October 2016 value until March 2017

A rule that reads the latest `BAA10Y` sees the spread for 6 October 2016 through
22 March 2017. The next day it can read the spread for 21 March. The market
moved during that time. Our data source stopped updating.

## What a trader could read

The [Federal Reserve Board](https://www.federalreserve.gov/releases/h15/20160926/)
announced that it would drop corporate bonds from H.15 on 11 October and keep
publishing Treasury yields. It [named Moody's as its supplier](https://www.federalreserve.gov/releases/h15/h15_technical_qa.htm).
A trader needed both the ten-year Treasury yield and Moody's seasoned Baa yield
to reproduce the spread.

ALFRED marks both [the yield](https://alfred.stlouisfed.org/series?seid=DBAA)
and [the spread](https://alfred.stlouisfed.org/series?seid=BAA10Y) as discontinued
from 7 October 2016 through 21 March 2017.
[FRED announced the return of the yields](https://fred.stlouisfed.org/news/2017/03/moodys-corporate-bond-yields-restored-in-fred)
on 23 March. These notices establish a break at FRED. They do not say that a
licence expired or that Moody's stopped selling the data.

The [old H.15 series](https://alfred.stlouisfed.org/series?seid=RIMLPBAARNB)
does include a final yield for 7 October. That observation alone cannot
establish daily access in the following months.

We found no evidence of daily publication of the same Baa yield during the break.
A daily history available today does not establish when traders could read it.
We therefore keep the actual vintage dates. Applying the usual two-day lag as
an estimate would let rules trade on values that FRED had yet to publish.

## How to check the dates

In the local backtest store for `macro-cues`, read
`observations/fred/BAA10Y.jsonl`. Group rows by `time` and take the earliest
`values.known` in each group. Convert both times to UTC before subtracting.

- From January 2015 through September 2016 the median lag was two days.
- For 111 observations from 7 October 2016 through 21 March 2017 the first
  usable date was 23 March, the day after the 22 March vintage.
- Of those, 69 had a lag greater than 62 days. The last was **19 January**,
  63 days before 23 March. That cutoff describes the lag filter in #5121.
  It tells us nothing about when updates resumed.

At the time of the check, 17 strategy specifications named `BAA10Y` and five
portfolios held at least one of those strategies directly. Their inputs stay
the same. Evidence of daily releases with dates for the exact Moody's series
would warrant another review.
