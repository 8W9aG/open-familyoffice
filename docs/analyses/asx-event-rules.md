# Three event rules for Australia (2026-12-31)

These are ideas A1, A2 and A13 of `event-ideas-shanghai-asx.md`. This page fixes each rule before any return is read for it. Each rule runs once.

## The data

The prices come from a free public dataset on Kaggle, which takes them from Yahoo Finance. The maintainer approved it for private tests on 31 December. The prices stay private.

- **It has no closed companies.** All 1,834 shares still traded in December 2026. So these rules use only large shares, and each compares its trades with other days or other shares.
- **It has no funds.** A basket of large shares stands in for a market fund.
- **It has volume from about 2000.** The tests start in 2001.
- **Dividends** come from the gap between the adjusted price and the price.

A pass here is only a first pass. It would need a repeat with closed companies.

## AR1: the session before a Reserve Bank decision

**Why it should pay:** US shares rise before the Federal Reserve's decisions. We found no study that tests this for Australia.

- **Asset:** the 20 shares with the most traded value over the 60 sessions before, in equal parts.
- **Trade:** hold over the one session before each planned announcement. From 2008 the bank announces on the Tuesday, so the session is the one before it. Before 2008 it announced on the Wednesday morning, so the session is the Tuesday. The unplanned cut of March 2020 is left out.
- **Costs:** 10 basis points for each buy and each sale, as for a market fund. The cash rate is taken off on each day held.
- **Comparison:** the mean return on all other days.

## IN1: banks against property after inflation data

**Why it should pay:** high inflation lifts expected interest rates. That helps banks and hurts property trusts, and slow investors may follow late.

- **Date:** the last Wednesday of January, April, July and October, when the quarterly inflation data come out. When that is 25 April, a holiday, the date is the session before.
- **Signal:** the return of the banks less the return of the property trusts on that day.
- **Banks:** `CBA`, `WBC`, `NAB` and `ANZ`. **Property:** `GMG`, `SCG`, `SGP`, `MGR`, `DXS`, `GPT` and `VCX`, each from its first price. Each group is in equal parts.
- **Trade:** at the close of the next session, buy the group that rose more and short the other. Hold for 20 sessions, with 50% of the capital on each side.
- **Costs:** 12 basis points a trade, and 1% a year for the short.
- **Comparison:** the same rule with the signal and the trade 30 sessions later.

## DR1: the run-up to a dividend with a tax credit

**Why it should pay:** Australian holders get a tax credit with many dividends. They must hold the share for 45 days to use it, so they buy before the date.

- **Shares:** a mean traded value of AUD 5 million a day or more over the 60 sessions before the entry.
- **Date:** the date of each dividend one year before, plus 364 days. So the rule doesn't use a date that a trader didn't know.
- **Trade:** buy at the close 30 sessions before that date. Sell at the close of the last session before it.
- **Size:** 5% of the capital a trade. With more than 20 open, they share 100% equally.
- **Hedge:** a short of all the shares that pass the limit, in equal parts, equal to the long.
- **Costs:** 17 basis points a trade for the share. The hedge pays 5 basis points a trade and 2% a year.
- **Comparison:** the same shares 60 sessions later.

## A pass

The bars of `shanghai-event-rules.md`: +0.6 from 2018, a t-statistic of 3 over all years, and a ratio above 0 before 2018 and from 2023. The mean return before costs must also be more than twice the comparison's.

## The results: all three fail

The prices run from June 2000 to 30 December 2026, and the results count from 2001.

| Measure | AR1 | IN1 | DR1 | Bar |
| --- | --- | --- | --- | --- |
| Sharpe ratio from 2018 | -0.31 | -0.11 | -0.46 | +0.6 |
| t-statistic, all years | -2.2 | 0.3 | -1.1 | 3 |
| Sharpe ratio before 2018 | -0.49 | +0.11 | -0.03 | above 0 |
| Sharpe ratio from 2023 | -1.21 | -0.03 | -0.34 | above 0 |
| Mean return before costs | +0.07% a day | +0.75% a trade | +0.18% a trade | |
| The comparison | +0.04% a day | -0.30% a trade | +0.07% a trade | under half |
| Trades | 277 | 104 | 4,380 | |

- **AR1:** the session before a decision gains 0.07% (standard error 0.06%). One purchase and sale costs 0.20%. From 2008 the gain is only 0.03%.
- **IN1:** the gain a trade has a standard error of 0.71%, so it isn't clear of zero.
- **DR1:** the run-up exists before costs, with a t-statistic of 3.0 over all years. It is too small for its costs. Before costs, its ratio fell from +0.81 before 2018 to +0.34 after.

**A repair after the first run:** the adjusted prices of `TAH` show false jumps at most of its dividends, and `FGX` has three. The table leaves both out. The first run, with both, also failed all three rules: -0.31, -0.11 and -0.50 from 2018. A move of more than 50% in one day counts as zero.
