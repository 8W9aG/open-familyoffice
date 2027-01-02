# Four popular signals: the moon, margin debt, a factory survey and dealer gamma

**Status:** the rules were written on 2026-12-30, before any return was read for these tests. Each ran once on the same day, and all four fail.

## Idea

The maintainer listed 31 data sources and asked which are worth paying for. Most are already in the project, or have no test in public. Four of them have a paper behind them or are free, and have a long history. Each gets one rule and one run.

## What the rules share

- **Market:** the return of all US shares over bills (Kenneth French's library, daily). A real trade would use the S&P 500 future. `GX1` uses the fund `SPY`.
- **Costs:** 1.5 basis points for each change of 100% of the capital. For `GX1`, 0.75 basis points a side.
- **Pass, all needed:** a monthly Sharpe ratio of +0.76 or more from 2018, and above 0 before 2018. `GX1` also needs a t-statistic of 2 or more from 2018.
- **Runs:** one for each rule.

## Rule MO1, the moon

Yuan, Zheng and Zhu (2006) find lower returns near a full moon than near a new moon, in 48 countries.

Hold the market on each day that is nearer to a new moon than to a full moon. Sell it short on the other days. The phases come from the mean length of a lunar month, 29.530588853 days, from the new moon of 6 January 2000, 18:14 UTC. The span is 1926 to today. The years from 2007 come after the paper.

## Rule MC1, investors' leverage

Deuskar, Kumar and Poland find that much unused margin credit comes before low returns.

- **Data:** FINRA's monthly table of the free credit in customers' margin accounts.
- **Signal:** the logarithm of that credit, less its straight-line trend. The trend and the standard deviation use only the months so far, and at least 60 of them.
- **Position:** minus the signal in standard deviations, held between -1 and +1.
- **Timing:** FINRA publishes a month in the third week of the next month. So the position for month `t` starts on the first day of month `t + 2`.

## Rule ES1, the Empire State survey

No paper is known for this rule. The survey is monthly, from July 2001.

Hold the market if the month's index is above its mean of the last three months, else sell it short. The survey comes out near the 15th. So the position starts after the first close on or after the 20th, and lasts to the next one. FRED gives today's values, and past values are revised a little each January.

## Rule GX1, dealer gamma

Baltussen, Da, Lammers and Martens (2021) find that the day's move goes on in the last half-hour when dealers hold negative gamma.

- **Data:** Alpha Vantage's daily option chains and 30-minute bars of `SPY`.
- **Gamma:** for each contract, its gamma times its open interest. Add the calls, and subtract the puts. This assumes that dealers own the calls and owe the puts.
- **Rule:** if the sum at the last trading day's close is below 0, trade at 15:30. Buy after a rise from the last close to 15:30, and sell short after a fall. Close the trade at 16:00.
- **Also shown, not judged:** the same trade on days with positive gamma.

## Result of MO1, MC1 and ES1: all fail

The Sharpe ratios are monthly, after costs, to 30 October 2026. The market's own ratio from 2018 is +0.75.

| Rule | From | Before 2018 | From 2018 | From 2023 | A year from 2018 |
| --- | --- | --- | --- | --- | --- |
| `MO1`, the moon | July 1926 | +0.11 | -0.09 | -0.66 | -1.7% |
| `MC1`, margin credit | March 2015 | -0.17 | -0.32 | +0.57 | -4.2% |
| `ES1`, Empire State | October 2001 | +0.20 | -0.37 | -0.20 | -7.2% |

- **The moon:** the ratio is -0.02 from 2007, the years after the paper. Over a century it is +0.09.
- **Margin credit:** FINRA's table gives this column only from February 2010. With 60 months to start the trend, the test starts in 2015. The paper uses a longer history from the New York exchange, and divides by GDP. So this test is short, and isn't a copy of the paper's.
- **Empire State:** the values are today's, with past revisions, which can only help the rule. It loses all the same.

## Result of GX1: fails

4,778 sessions from January 2008. Dealers' gamma is below 0 on 56% of the days, by this measure.

| Days before which gamma is | Period | Trades | Before costs, a trade | After costs, a trade | Sharpe ratio |
| --- | --- | --- | --- | --- | --- |
| **Negative (the rule)** | 2008 to 2017 | 1,564 | +4.75 bp (t = +4.1) | +3.25 bp (t = +2.8) | +0.67 |
| **Negative (the rule)** | **from 2018** | 1,105 | +1.00 bp (t = +0.8) | -0.50 bp (t = -0.4) | **-0.11** |
| Negative (the rule) | from 2023 | 512 | -1.75 bp (t = -1.5) | -3.25 bp (t = -2.8) | -1.42 |
| Positive (not judged) | 2008 to 2017 | 943 | -0.07 bp | -1.57 bp | -0.62 |
| Positive (not judged) | from 2018 | 1,150 | +0.16 bp | -1.34 bp | -0.84 |

- **The paper was right for its time.** Before 2018 the day's move went on in the last half-hour, and only when gamma was negative.
- **The gain is gone.** From 2018 it is smaller than the cost of the trade. From 2023 the move tends to turn back, but by less than the cost.
- **Options that end the same day** now make up much of the trading in `SPY`. Yesterday's open interest doesn't show them. That may be one reason, and it isn't tested here.
