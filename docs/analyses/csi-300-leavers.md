# Buying shares that leave the CSI 300 (2026-12-31)

This is idea S11 of `event-ideas-shanghai-asx.md`. This page fixes the rule before any return is read for it. The rule runs once.

## Why it should pay

Index funds must sell a share when it leaves the index, at any price. The date is known about two weeks before. When their selling ends, the price should recover. The funds and their holders pay for this.

## The data

The dates come from the public repository `unliftedq/index-constitution`, under the MIT licence. It takes them from the notices of China Securities Index. It covers Shanghai and Shenzhen shares, and so does this rule.

## The rule ID1

- **Events:** each date from June 2012 on which five or more shares leave the CSI 300. These are the planned changes, in June and December. A share that leaves alone, for example in a merger, isn't traded.
- **Trade:** buy each leaver at the close of the second session after the date in the file. Hold for 60 sessions.
- **No trade** when the share doesn't trade on the entry day, or closes 9.5% or more up.
- **Size:** 5% of the capital a trade. With more than 20 open, they share 100% equally.
- **Hedge:** a short equal to the long. It is the fund `510300` until March 2017, and the CSI 500 fund `510500` after it.
- **Costs:** 25 basis points a trade and the stamp tax on each sale. The hedge pays 5 basis points a trade and 2% a year.
- **Comparison:** the shares that join the index on the same dates, with the same trade. If the effect is real, the leavers beat them.
- **Splits:** a day with a fall of more than 11%, or 21% for the codes from 300000, 301000 and 688000, marks a missing split. That trade is left out and counted.

## A pass

The bars of `shanghai-event-rules.md`: +0.6 from 2018, a t-statistic of 3, and a ratio above 0 before 2018 and from 2023. The mean trade before costs must also be more than twice the comparison's.

## A limit known before the test

There are only two dates a year. The trades of one date move together, so the number of independent events is about 29.
