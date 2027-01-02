# Shanghai shares that fell for no market reason (2026-12-31)

This page fixes the rule before any return is read for it. The rule runs once.

## Why it should pay

Private investors do most of the trading in Shanghai. When they sell a share with no news, few others can take the other side, and hardly anyone can sell short. A fall in calm trading is more likely to be a lack of buyers than bad news. So the share should recover.

## The rule QL1

- **Shares:** the Shanghai shares with a code from 601000, 603000 or 605000 up. Each has 250 sessions of prices or more, and a mean traded value of CNY 50 million a day over 60 sessions. The codes from 600000 to 600999 aren't here.
- **The own fall:** the share's return over the last 20 sessions, less its beta times the CSI 300 fund's return. The beta comes from the 250 sessions before the entry.
- **Calm:** the share's traded value over those 20 sessions, divided by its value over the 120 sessions before them. It must be under the median of all the shares.
- **Trade:** at each month's last session, rank the shares by their own fall. From the worst 10%, take the calm ones. Buy them in equal parts at the close of the next session, and hold until the next month's trade.
- **No trade** when a share is at a daily limit on the entry day, or doesn't trade.
- **Hedge:** a short equal to the long. It is the CSI 300 fund `510300` until March 2017, and the CSI 500 fund `510500` after it, when its prices start.
- **Costs:** as in CN1, on what the rule trades each month.
- **Comparison:** all the shares that pass the limits, in equal parts, with the same hedge.

## A pass

The bars of `shanghai-event-rules.md`: +0.6 from 2018, a t-statistic of 3, and a ratio above 0 before 2018 and from 2023. The mean return a month before costs must also be more than twice the comparison's.

## A limit known before the test

The price source leaves some splits out. A day with a fall of more than 11% counts as zero in the holding time. A share with such a day in the last 20 sessions isn't bought.

## The result: QL1 fails

The rule ran once, over 162 months from July 2013 to December 2026. It held about 20 shares a month.

| Measure | Result | Bar |
| --- | --- | --- |
| Sharpe ratio from 2018 | 0.00 | +0.6 |
| t-statistic, all years | -0.7 | 3 |
| Sharpe ratio before 2018 | -0.53 | above 0 |
| Sharpe ratio from 2023 | -0.31 | above 0 |
| Mean month before costs | +0.38% (standard error 0.45%) | more than +0.32% |
| All the shares, mean month before costs | +0.16% (standard error 0.23%) | |

- **Costs take the gain.** They are 0.55% a month, more than the 0.38% that the rule earns before them.
- **The gain isn't steady.** Before costs, the ratio is -0.15 before 2018, +0.46 from 2018 and +0.06 from 2023.
