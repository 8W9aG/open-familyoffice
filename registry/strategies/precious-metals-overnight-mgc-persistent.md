# Micro gold night-minus-day book, held only in months after its own gain

Draw `draw-1223041835`: a revise draw for `precious-metals-overnight-mgc-neutral` (`strategies`, `futures`, `hourly`). This unit is trial 8 of `family: precious-metals-overnight`. The seven earlier members stay published unchanged. This thesis was committed before any test.

## In brief

- **Claim:** The gap between gold's night and US-day returns persists from month to month, so the zero-exposure night book earns more when held only after its own gain.
- **Rule:** Hold trial 7's MGC book, long at night and short by day, in months that start after it gained over 483 hourly bars, else bills.
- **Result:** Return +16.5% a year against bills' +4.1% from 2024 to 2026, Sharpe +0.80, with a drawdown of 15%; rejected.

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

## The result

The test: `scripts/backtest.py precious-metals-overnight-mgc-persistent`, on Yahoo Finance hourly `MGC=F` bars from 2024-09-01 to 2026-12-23 (13,242 hourly periods, 2.3 years). The run starts later than trial 7's, because the filter first needs 483 bars. Idle capital earns FRED's three-month bill rate (`DTB3`), which is also the benchmark. Fills pay IBKR's fee and half of the 1 bp quoted spread. The harness's UK tax rules do not cover short positions, so the result is before tax.

**Verdict label: rejected.** The look-ahead oracle, excess after costs (+0.000022 a period over bills), maximum drawdown, position (mean gross exposure 53%), trading speed (costs take 23% of the Sharpe ratio before costs, within Carver's third), regulated venues and survivorship passed. These failed: **deflated Sharpe ratio** (DSR 0.000 against 0.95, over 8 trials) and **StepM** (it does not reject zero alpha at a family-wise error of 10%). Warnings: the result is before tax, the default borrow fee on the short, no crisis window, a heavy lower tail (exponent 1.97), and suspect moves in the bars. It does not qualify for the shared pool (in-market PSR 0.889 against 0.95).

| Metric | Strategy, net | Bills (`DTB3`) |
| --- | --- | --- |
| Total | +42.2% | +9.8% |
| A year | +16.5% | +4.1% |
| Volatility | 16.7% | 0.2% |
| Sharpe ratio | +0.80 | — |
| Sortino ratio | +1.19 | — |
| Max drawdown | −15.4% | 0.0% |

**Against trial 7 on the same bars.** A script read both records from 2024-09-01, with one formula for both. It annualises the Sharpe ratio in a different way from the harness, so its values differ a little from the record's.

| From 2024-09-01, net | This trial | Trial 7 |
| --- | --- | --- |
| A year | +16.5% | +14.6% |
| Sharpe ratio | +0.75 | +0.59 |
| Max drawdown | −15.4% | −23.0% |

**The months held and left out, before costs.** The filter held the book in 19 of 28 calendar months. The table gives the book's mean return a bar. Moves over 5% in one bar are left out, as in trial 7.

| Months | Bars | Book mean a bar | `t` |
| --- | --- | --- | --- |
| Held (19) | 8,987 | +0.33 bps | +1.21 |
| Left out (9) | 4,253 | +0.05 bps | +0.15 |
| All (28) | 13,240 | +0.24 bps | +1.12 |

The difference between the held months and the others has a `t` of +0.63. The harness's exposure null agrees: the unit is at the 51st percentile of books with the same exposure at random times. A second script computed the filter from the bars alone, and it gave the same decision as the record in all 28 months.

**The second test: `GLD` from December 2004 to December 2026, before costs.** The gap is the mean night return less the mean US-day return of a month, in bps a day. The `t` of the slope allows for unequal variances.

| Months | Pairs | Slope on last month's gap | `t` | Mean gap after a gap above 0 | Mean gap after another month |
| --- | --- | --- | --- | --- | --- |
| All | 264 | −0.12 | −1.69 | +1.13 (`t` +0.71) | +3.62 (`t` +1.63) |
| To 2013 | 108 | −0.20 | −2.07 | −3.14 (`t` −1.11) | +5.54 (`t` +1.30) |
| 2014 to 2023 | 120 | −0.11 | −1.25 | +2.11 (`t` +0.98) | +3.85 (`t` +1.67) |
| 2024 to 2026 | 36 | +0.33 | +1.37 | +9.16 (`t` +2.97) | −4.90 (`t` −0.72) |

The night's own return does not persist (slope −0.09, `t` −1.31), and the US day's does not either (slope −0.05, `t` −0.71).

**Did the thesis hold? No.**

- **As a mechanism:** refuted. The thesis asked for a slope above 0 with a `t` of at least 2 on `GLD`. The slope is below 0 over the full sample, and in both parts before 2024. It is above 0 only from 2024, in the same bull market that the `MGC` bars cover, and its `t` there is only +1.37. So the filter fits the one period in which the family found its return.
- **As a strategy:** refuted. It beat bills after costs, and costs were within a third of the Sharpe ratio before costs. But the DSR over 8 trials is 0.000, and StepM does not reject zero alpha.
- **As a revision:** not refuted. Its net Sharpe ratio is more than trial 7's on the same bars (+0.75 against +0.59), with fewer costs and a smaller drawdown. But the `GLD` test says not to expect this gain outside 2024 to 2026.

The costs took 13.2% of capital, against 19.5% for trial 7, because the book was held in 68% of the periods and not in all of them. The `after the source` check has no span before the split (2013-12-31), so the whole sample is after the source.

The long `GLD` sample also gives the mean gap itself: +2.04 bps a day before costs, with a `t` of +1.55 over 265 months. So even with no filter, 22 years do not show a clear night-minus-day gap in gold. Trial 7 estimated the costs of the book at about 2.6 bps a day, which is more than that gap.

## The family, rerun over 8 trials

Each member was run again at the same time (2026-12-23 04:20 UTC), and `scripts/rejudge.py` then judged all eight again and changed nothing. No verdict changed.

| Member | Sample | Net Sharpe ratio | Costs (share of capital) | DSR over 8 trials | Verdict |
| --- | --- | --- | --- | --- | --- |
| `precious-metals-overnight` (`GLD`, `SLV`) | 2004–2026 | −10.08 | 129.7% | 0.000 | rejected |
| `precious-metals-overnight-gld` (`GLD`) | 2004–2026 | −6.54 | 124.0% | 0.000 | rejected |
| `precious-metals-overnight-gc` (`GC`) | 2024–2026 | −0.19 | 78.1% | 0.000 | rejected |
| `precious-metals-overnight-mgc` (`MGC`) | 2024–2026 | +1.29 | 10.3% | 0.000 | rejected |
| `precious-metals-overnight-gld-selloff` (`GLD`) | 2004–2026 | −0.39 | 75.4% | 0.000 | rejected |
| `precious-metals-overnight-mgc-day-short` (`MGC`) | 2024–2026 | +0.87 | 20.9% | 0.000 | rejected |
| `precious-metals-overnight-mgc-neutral` (`MGC`) | 2024–2026 | +0.55 | 19.5% | 0.000 | rejected |
| `precious-metals-overnight-mgc-persistent` (`MGC`) | 2024–2026 | +0.80 | 13.2% | 0.000 | rejected |

## What it did without

- **A long sample of the future itself.** Yahoo keeps about 730 days of hourly bars, and 28 months give only 28 decisions. `databento-cme` is recorded under `wanted`.
- **The same hours in both tests.** `GLD` trades from 09:30 to 16:00, so its night runs from 16:00 to 10:30 New York time, and `MGC`'s from 17:00 to 08:00. The `GLD` test puts the 08:30 US releases in the night. The `MGC` book puts them in the day.
- **A measured spread and tax on shorts,** as in trial 7.

## Literature issues opened

None. Lou, Polk and Skouras (2019) is reviewed in `docs/literature/overnight-intraday-tug-of-war.md`, and #1165 covers Blose, Gondhalekar and Kort (2018). No new source was read in this unattended run.
