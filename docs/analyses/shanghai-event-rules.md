# Three event rules for Shanghai (2026-12-31)

These are ideas S1, S6, S17, S18 and S19 of `event-ideas-shanghai-asx.md`. This page fixes each rule before any return is read for it. Each rule runs once.

## PC1: the policy calendar

**Why it should pay:** Guo, Jia and Sun (2023) find that shares rise in the three days before the central bank's money data. Another study finds a gain before top government meetings. Borrowed money also leaves before long holidays.

**A limit:** the central bank doesn't publish the dates of its money data in advance. We also found no advance notice of the Politburo's meetings. So the rule uses only dates that a trader knew before the day.

- **Asset:** the CSI 300 fund `510300`, from its first price in May 2012. It holds cash on other days.
- **Money data:** hold over each session dated from the 8th to the 12th of a month. The data normally come out from about the 10th to the 15th.
- **Parliament:** hold over the two sessions before 5 March. In 2020 the session opened on 22 May, and the rule uses that date.
- **Long holidays:** hold over the last three sessions before each closure of seven calendar days or more. The state publishes these dates in the year before.
- **Costs:** 5 basis points for each buy and each sale. Cash at 2% a year is taken off on each day held.
- **Comparison:** the mean return on all other days.

## VS1: heavy volume in the CSI 300 funds

**Why it should pay:** the state's funds buy through these funds in a fall. Their buying shows as volume.

- **Signal:** the traded value of `510300`, `510310`, `510330` and `510050` together is three times its median over the 60 sessions before, or more. The CSI 300 fund is also 5% or more under its close of 20 sessions before.
- **Trade:** buy `510300` at the close of the next session. Hold for 20 sessions. A new signal in that time starts the 20 sessions again.
- **Costs and cash:** as in PC1.
- **Comparison:** the same fall of 5% without the volume.
- **A warning:** the state's buying in early 2024 and in April 2025 is well known. So the years before 2023 count more.

## LD1: large shares at the lower limit in a panic

**Why it should pay:** holders on borrowed money must sell at any price on such a day.

- **Shares:** the Shanghai shares that `china-lock-up-expiry.md` uses, of any listing date, without codes from 688000 up. The codes from 600000 to 600999 aren't here.
- **Panic:** 5% or more of the shares that trade that day close 9.5% or more down.
- **Trade:** buy each of those fallen shares with a mean traded value of CNY 200 million a day over the 60 sessions before. Buy at the close of the next session, and hold for 5 sessions.
- **No trade** when the share closes 9.5% or more up or down on the entry day, or doesn't trade.
- **Size:** 5% of the capital a trade. With more than 20 open, they share 100% equally.
- **Hedge:** a short of `510300` equal to the long.
- **Costs:** as in CN1.
- **Comparison:** the same shares 60 sessions later.

## A pass

All of these, on monthly returns after costs:

- a Sharpe ratio of +0.6 or more from 2018.
- a t-statistic of 3 or more over all years, because 40 ideas are in the queue.
- a ratio above 0 before 2018, and above 0 from 2023.
- a mean return, before costs, of more than twice the comparison's.

A pass also needs a check of what a foreign investor can trade.

## The results: all three fail

Each rule ran once, on prices from 28 May 2012 to 30 December 2026.

| Measure | PC1 | VS1 | LD1 | Bar |
| --- | --- | --- | --- | --- |
| Sharpe ratio from 2018 | +0.09 | +0.595 | +0.25 | +0.6 |
| t-statistic, all years | 1.4 | 2.5 | 0.9 | 3 |
| Sharpe ratio before 2018 | +0.76 | +0.82 | +0.19 | above 0 |
| Sharpe ratio from 2023 | +0.31 | +0.44 | +0.26 | above 0 |
| Mean return before costs | +0.108% a day | +0.94% a signal | +1.01% a trade | |
| The comparison | +0.001% a day | +0.42% a signal | +0.55% a trade | under half |

- **PC1:** in 2015 it gained 35.4%, and most of its result is from that year. The sessions before long holidays gained 0.37% a day (standard error 0.18%). The sessions before parliament lost 0.34% a day (standard error 0.27%).
- **VS1:** the nearest to a pass, and it still misses two bars. It has only 18 signal days, and many of them follow each other. The gain a signal has a standard error of 0.97%, so it isn't clear of zero.
- **LD1:** 2,504 trades fall on only 84 entry days. The year 2024 gave 24.1%, and 2026 lost 11.4%. Costs take about 40% of the ratio from 2018.
