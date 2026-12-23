# Micro gold night-minus-day book, held only in months after its own gain

Draw `draw-1223041835`: a revise draw for `precious-metals-overnight-mgc-neutral` (`strategies`, `futures`, `hourly`). This unit is trial 8 of `family: precious-metals-overnight`. The seven earlier members stay published unchanged. This thesis was committed before any test.

## What failed in the family

- **Trials 1, 2 and 5** (`GLD`, `SLV`): rejected. On Alpha Vantage's hourly bars from 2004, the cost of a round trip each night was more than the night's return.
- **Trial 3** (`GC`): rejected on costs.
- **Trials 4 and 6** (`MGC`): rejected by the DSR and StepM. They beat bills, but they were net long gold in a bull market.
- **Trial 7, `precious-metals-overnight-mgc-neutral`** (`MGC`): rejected. It held `MGC` long at 9/14 size at night and short at full size in the US day, so its mean exposure to gold was zero. It earned +0.24 bps a bar before costs (`t` +1.15). Costs took 33% of its Sharpe ratio before costs, at the limit. The gap between night and day had the wrong sign in 2025 (−0.09 bps a bar), and the book paid for two switches on each of those days.

So trial 7 failed on two points that a rule can address: it traded each day whether or not the gap was there, and it paid full costs in the year when the gap was absent. This trial holds the same book, but only in a month that follows a month in which the book gained.

## The claim

The gap between gold's night return and its US-day return persists from month to month. So trial 7's book, held only in calendar months that start after its own last 21 trading days gained before costs, earns more than bills after costs, and has a higher Sharpe ratio than trial 7.

## The mechanism

Lou, Polk and Skouras (2019) find that stocks' overnight returns persist from month to month, and that their intraday returns do too. They read this as two clienteles, one that trades near the open and one that trades later, whose demand changes slowly. Blose, Gondhalekar and Kort (2018) find that gold's return comes overnight. The proposed cause is that Asian and London demand arrives at night, and US paper flows arrive in the day. If these flows are also slow, last month's gap forecasts this month's gap. The losers are the US-hours traders who buy, month after month, at a price that the night has already raised.

The evidence in the paper is for the cross-section of stocks, not for one future through time. So this is an extension of the paper, not a test of it.

## The sources

- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213, reviewed in `docs/literature/overnight-intraday-tug-of-war.md`. This is the source of the filter, and the spec's `source`. The review gives its US sample as 1993 to 2013 and its publication year as 2019.
- Blose, L. E., Gondhalekar, V. and Kort, A. (2018). Overnight versus day returns in gold and gold related assets. *Journal of Economics and Finance* 42(3), 526–549. <https://doi.org/10.1007/s12197-017-9403-0>. No open copy has been read. Literature issue #1165 asks for a full review.
- `precious-metals-overnight-mgc-neutral` (this registry): the book, its sizes and its hours.

This run is unattended (`OFO_UNATTENDED=1`), so no new source was read.

**Hindsight.** Trial 7's write-up gives the book's return by year on these same `MGC=F` bars, and says that 2025 was the bad year. This filter was chosen after that was known. So this trial is not out of sample, and the family's DSR counts it (8 trials). Trial 7 also said that the family should not have another trial on Yahoo's 730 days of bars. The draw asks for one, so the thesis adds a test of the mechanism on a longer sample (*The second test*, below), which no earlier trial has made.

## What the dependency graph says

No ticker report covers `MGC` or `GC`. Trial 7 found that the graph's edges onto `MGC=F` and `GC=F` are daily or monthly, so they say nothing about the split of a day into night and US hours. The thesis uses none of them.

## The exact rule

- Family: `precious-metals-overnight` (trial 8). Ticker: `MGC`. Horizon: `hourly`. Benchmark: `cash` (three-month bills, `DTB3`).
- **The book** is trial 7's, unchanged: long at 9/14 of capital from the 17:00 to the 08:00 ET close, and short at full size from 08:00 to 17:00. `open_hour: 16`, `exit_hour: 7`, `half: 0.5`, `one: 1`, `night_cut: 2.8`.
- **The filter** (`when`): at the first bar of each calendar month, sum the book's own return before costs over the last `formation: 483` bars. Hold the book for that month only when the sum is above `zero: 0`. Otherwise hold bills.
- 483 bars are 21 trading days of 23 bars, one month, as in the paper. It is not fitted, and no other length was tried.
- Each past bar's return is `return(price, one)` over a divisor: 14/9 when the book was long and −1 when it was short. The divisor is `difference(ratio(night, night_share), one)`, with `night_share: 0.391304347826087`, which is 9/23. The night flag is lagged by two bars (`fill_lag: 2`), because the return of a bar belongs to the decision made two reads before it.
- The decision is made once a month (`period_first(..., month)`, `month: 1`), so the filter adds no switches inside a month.

## The second test

`MGC`'s sample has about 28 months, too few to see persistence. So a script also reads `GLD`'s Alpha Vantage hourly bars from 2004, before costs. For each calendar month, it takes the gap: the mean night return (16:00 close to 10:30 close) less the mean US-day return (10:30 close to 16:00 close). It then regresses each month's gap on the gap of the month before, and compares the mean gap after a positive month with the mean gap after a negative month. This test is part of the thesis, and it is reported whatever it shows. It is a check of the mechanism, not a trial of a strategy.

## The result expected, and what refutes it

Expected: the book is held in about 60% of months, so costs fall by about 40%. The return before costs a held bar is a little above trial 7's +0.24 bps. The DSR over 8 trials stays near 0, because the family's Sharpe ratios are so far apart and the sample is short. So the expected verdict is `rejected`.

- **Refuted as a strategy** if the net excess return over `cash` is zero or less, if costs take more than a third of the Sharpe ratio before costs, or if the DSR over 8 trials is less than 0.95.
- **Refuted as a mechanism** if, on `GLD` from 2004, the slope of the gap on last month's gap is not above 0 with a `t` of at least 2. On `MGC`, it is also refuted if the held months do not earn more a bar, before costs, than the months left out.
- **Refuted as a revision** if its net Sharpe ratio is not more than trial 7's, with both read on the same bars.
