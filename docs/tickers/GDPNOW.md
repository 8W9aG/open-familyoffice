---
ticker: GDPNOW
written: 2026-12-17T13:40:36Z
quarter: 2026Q4
data_through: 2026-10-01
driver: ""
summary: >-
  The Atlanta Fed's GDPNow, a model's running estimate of the current quarter's US real GDP
  growth at an annual rate, read from FRED with every vintage that ALFRED keeps. Nobody can
  trade it. Our copy has a nowcast as it was known on each day only from May 2016, and the
  values for 2011 to 2015 were filled in later. The strategies here read it to choose a side
  of Kalshi's GDP markets, and the harness rejected each of them.
sources:
  - "Registry dataset fred, series GDPNOW (852 vintage values of 62 quarters, 2011-07-01 to 2026-10-01, from ALFRED's vintages of 2016-05-17 to 2026-12-16)"
  - "Registry dataset macro-calendar, series release.53 (GDP), release.9, release.10, release.46 and release.50"
  - registry/tickers/GDPNOW.yaml
  - registry/tickers/GDP.yaml
  - registry/tickers/GDP-RELEASE.yaml
  - registry/tickers/KALSHI-GDP.yaml
  - registry/datasets/fred.yaml
  - registry/datasets/macro-calendar.yaml
  - "backtests/*.json for the strategies in section 6"
  - registry/strategies/kalshi-gdp-nowcast.md
  - registry/strategies/kalshi-gdp-final-week-revision.md
  - registry/strategies/kalshi-gdp-final-week-revision-agree.md
  - registry/strategies/kalshi-far-momentum.md
  - registry/strategies/kalshi-gdp-credit-spread.md
  - "scripts/ticker_profile.py GDPNOW and scripts/ticker_news.py GDPNOW, run on 2026-12-17"
  - docs/literature/fred-api-point-in-time.md
  - docs/literature/prediction-markets-survey.md
  - docs/literature/kalshi-contract-efficiency.md
  - docs/literature/economic-causality.md
---

## 1. What it is

`GDPNOW` is GDPNow, the Federal Reserve Bank of Atlanta's nowcast of each quarter's US real GDP growth (`registry/tickers/GDPNOW.yaml`). It is a number from a model, not an asset, so nobody can trade it. It has no venue, cost or tax. FRED, the database of the Federal Reserve Bank of St. Louis, republishes it, and the repo reads it there (`registry/datasets/fred.yaml`).

**What it estimates.** Each value is the model's estimate of one quarter's growth of real GDP, in percent at an annual rate. It estimates the growth that the Bureau of Economic Analysis (BEA) will first publish, in its advance estimate. `registry/strategies/kalshi-gdp-nowcast.md` describes the model from Higgins (2014). It sums the monthly data of the quarter, such as retail sales, trade and inventories, as each release comes out. No page in `docs/literature/` reviews the paper yet (#1769), so this report says nothing more about the method.

**Units and dates.** The value is a growth rate, not a level. 1.66 means 1.66% a year. FRED dates each value on the first day of its quarter: the nowcast of the fourth quarter of 2026 has the date 2026-10-01. So the last bar in the numbers block, 2026-10-01, is the quarter that is still in progress.

**Release.** The store shows a pattern, not a calendar. A quarter's first vintage has the same date as the BEA's advance estimate of the quarter before. Then a new value comes after many of the monthly releases, about 20 times a quarter. The median count is 20 vintages for each quarter from 2016 to 2026. The last vintage of a quarter has a date one or two days before its advance estimate. For example, the third quarter of 2026 had 21 vintages, from 2026-07-30 to 2026-10-28. The BEA's GDP release came on 2026-10-29 (`macro-calendar`, `release.53`). The repo has no copy of GDPNow's own release calendar.

**Revisions.** A nowcast is replaced, not revised: each vintage gives a new estimate of the same quarter. Once the advance estimate is out, the series' value for that quarter stays at its last nowcast. So the series' history is the model's last estimate of each quarter, not GDP itself, and not the model's error.

## 2. Who runs it

Not applicable. The series is untradable. The Federal Reserve Bank of Atlanta makes the nowcast (`registry/tickers/GDPNOW.yaml`), and FRED, the Federal Reserve Bank of St. Louis, republishes it (`registry/datasets/fred.yaml`).

## 3. The data

The one registered source is `fred`, symbol `GDPNOW`. The fetcher asks ALFRED, FRED's archive, for every vintage, and marks each value as known from the day after its vintage date (`registry/datasets/fred.yaml`). The store holds 852 values of 62 quarters, from 2011-07-01 to 2026-10-01. They come from 831 vintages, from 2016-05-17 to 2026-12-16.

- **No real-time history before May 2016.** The 18 values from 2011-07-01 to 2015-10-01 all first appear in the vintage of 2016-05-17, with one value each. So they are the model run over past data, not nowcasts that anyone had at the time. A rule that reads the store as of each day sees no nowcast before 2016-05-18. `../literature/fred-api-point-in-time.md` explains why ALFRED's history starts when a series joins FRED. Kalshi's GDP markets start in 2021, so the strategies in section 6 read only real-time vintages.
- **The 2025 to 2026 gap.** The store has no vintage between those of 2026-01-29 and 2026-04-07, 68 days apart, the longest gap since 2016. The nowcast of the fourth quarter of 2025 has only five vintages, from 2025-12-24 to 2026-01-29. That quarter's advance estimate came on 2026-02-20, three weeks after the last of them (`release.53`). `registry/strategies/kalshi-gdp-nowcast.md` says that release was late because of the government shutdown. The nowcast of the first quarter of 2026 has only four vintages, from 2026-04-07 to 2026-04-29. This report read no source that says why GDPNow, or ALFRED's copy of it, has no values in the gap.
- **The last value of a quarter only.** The numbers block reads one value for each quarter: the last nowcast. It does not show the path within the quarter, where most of the information is. The strategies here read the vintages.
- **The day after.** Each value is known from 00:00 UTC on the day after its vintage date. A nowcast made on the morning of a data release is known to a rule only the next day (`registry/strategies/kalshi-gdp-final-week-revision.md`).
- **No GDP growth to compare.** The registry has `GDP`, which is nominal GDP as a level (`registry/tickers/GDP.yaml`), but not real GDP growth as first published. So the store can't give the nowcast's error against the advance estimate.

**What our copy cannot show, and better sources:**

- **Real GDP growth with its vintages** (FRED `A191RL1Q225SBEA`, free, high): the BEA's own growth rate, at an annual rate, with each estimate as first published. #3338 lists real GDP among the FRED series that the repo lacks. It would give the nowcast's error against each advance estimate, by the days to the release.
- **GDPNow's published errors** (Federal Reserve Bank of Atlanta, free, medium): `kalshi-gdp-nowcast` lists this under `wanted`. It would let a rule scale its margin to the nowcast's own error.
- **The New York Fed's Staff Nowcast** (Federal Reserve Bank of New York, free, medium): a second nowcast from a factor model, also in `kalshi-gdp-nowcast`'s `wanted`. #3376 is the review of the method behind it.
- **The Census Bureau's advance report on goods trade and inventories** (free, medium): `kalshi-gdp-final-week-revision` lists it under `wanted`. Its two largest gains came in quarters when imports moved the nowcast in the last week.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py GDPNOW` through 2026-10-01. They describe the past and test nothing. Each bar is the last nowcast of one quarter. So a "change" is the difference between one quarter's growth and the next. A "loss" is a fall of the growth rate, not a loss of money.

- **History:** 62 quarters, from 2011-07-01 to 2026-10-01, with no gap in the quarters. The last bar, 2026-10-01, is the quarter in progress, at 1.66% on the vintage of 2026-12-16.
- **Level.** The last nowcast of a quarter had a median of 2.42% a year. It was below zero in four quarters: the first and second quarters of 2020, the second quarter of 2022 and the first quarter of 2025. Without 2020, the mean was 2.35% and the standard deviation 1.78 points.
- **Changes:** the mean change from one quarter to the next is −0.03 points, with a standard deviation of 10.77 points. Two quarters make most of that spread: the second quarter of 2020 at −32.08% and the third at +36.97%.
- **Largest fall:** 39.70 points, from +36.97% in the third quarter of 2020 to −2.73% in the first quarter of 2025, "unrecovered". For a growth rate this means only that no later quarter grew as fast as the rebound of 2020.
- **Shape:** the skew is +3.67 and the kurtosis 30.81, against 3 for a normal distribution. The Hill exponents are 1.32 ± 0.42 for falls and 1.16 ± 0.37 for rises. 2020 makes both tails.
- **Autocorrelation:** −0.618 at lag 1, +0.096 at lag 5 and +0.063 at lag 21, each in quarters, with a standard error of 0.128. The negative lag 1 is the fall and rebound of 2020: a large change is followed by a large change the other way. The absolute changes have +0.601 at lag 1 for the same reason.
- **Day of week:** the table gives the weekday of each quarter's first day, not of a release, so it has no meaning here.
- **Quarter:** the means of the changes are −1.83 points in January, −1.49 in April, +4.94 in July and −1.62 in October. The July mean is the rebound of 2020, and its standard error is 4.62. So this report reads no season into them.
- **Market conditions:** the conditions come from VIX and the 2-to-10-year Treasury spread. 29 quarters were in condition 1 and 30 in condition 2. Condition 4 has two quarters, with a mean change of −14.60 points: they are of 2020. The spread of the changes is 14.36 points in condition 1 and 2.44 in condition 2.
- **Benchmarks:** the change has a correlation of +0.357 with SPY's return of the same quarter, over 33 quarters, and +0.126 with AGG's. It is −0.200 with GLD's and +0.045 with BTC-USD's, over 45 quarters. Only SPY's beta is more than two standard errors from zero (496.60 ± 144.71). A quarter's last nowcast is known a day before its advance estimate, after the quarter has ended. So these are correlations of the same quarter, not a lead.
- **Dependency graph:** the latest build has no usable edge, and `fred/GDPNOW` is not among the members of `registry/graphs/all.json`. `registry/graphs/suggested-edges.json`, the build as of 2020-01-01, has no edge from or to it.

**Within a quarter.** The store gives more than the numbers block. Take the 42 quarters from the second quarter of 2016 to the third of 2026. In them, the nowcast moved a median of 0.99 points from its first vintage to its last. It moved more than 2 points in 13 of them. The largest moves were in the second and third quarters of 2020. Next came the third quarter of 2021 (6.09% to 0.20%) and the first quarter of 2025 (2.89% to −2.73%). Then came the fourth quarter of 2020 (2.25% to 7.16%). Outside 2020, one vintage moved the nowcast by a median of 0.21 points, and one in ten moved it by 0.86 points or more. The largest step was 4.99 points.

**The regimes behind the largest moves.**

- **2020.** The nowcast of the second quarter fell from −12.05% on its first vintage to −53.76% at its lowest, and ended at −32.08%. The nowcast of the third quarter rose from +11.88% to +36.97%. This is the pandemic's closures and reopening.
- **2021.** The nowcasts of the first two quarters ended at 7.87% and 6.43%, the highest outside 2020. The third quarter's fell to 0.20%.
- **The first quarter of 2022 and of 2025.** The last nowcasts were 0.37% and −2.73%. `registry/strategies/kalshi-gdp-final-week-revision.md` finds that imports moved the nowcast down in the last week of both quarters.
- **The fourth quarter of 2025.** The nowcast rose from 2.97% to 5.40% and ended at 4.24%. `registry/strategies/kalshi-gdp-nowcast.md` records the advance estimate, out on 2026-02-20, as from 1.25% to 1.5%, a miss of about three points.

## 5. What drives it

GDPNow is a sum of the monthly data, so its moves come from the data releases that it takes in. The model and its inputs are what drive it:

1. **The data of the quarter.** `registry/strategies/kalshi-gdp-nowcast.md` names retail sales, trade and inventories as inputs. A release that moves one part of GDP, such as net exports, moves the nowcast on the day after it.
2. **How much of the quarter is known.** Early in a quarter the model has few of the quarter's data, so its value rests more on the model's own forecast. Near the release it rests on the data. The within-quarter moves in section 4 show this: a nowcast can move several points from its first vintage to its last.
3. **The BEA's own method.** The nowcast estimates the advance estimate, not the true growth. So a change in how the BEA counts a part of GDP, such as imports, changes what the nowcast aims at.

These three are a frame from the repo's records, and this report read no source that tests them.

**What the reviews in the repo say.**

- **Point in time.** `../literature/fred-api-point-in-time.md` explains ALFRED's vintages and why a series' history before it joined FRED is not point in time (section 3).
- **Prediction markets.** `../literature/prediction-markets-survey.md` reviews Wolfers and Zitzewitz (2004), who find that a prediction market follows news with a lag behind deeper markets. The GDP units in section 6 test this with GDPNow as the news.
- **Kalshi's efficiency.** `../literature/kalshi-contract-efficiency.md` finds on 244 Kalshi contracts that simple contrarian and momentum rules lose, because the prices already forecast well. It cites the repo's rejected Kalshi rules as support.
- **GDP in a causal graph.** `../literature/economic-causality.md` reviews a post whose graph ranks GDP among its lowest nodes. The author explains that GDP is a lagging indicator.

**Literature still to review.** Each source behind the strategies in section 6 has an open review issue:

- **#1769:** Higgins (2014), the GDPNow model.
- **#3376:** Giannone, Reichlin and Small (2008), nowcasting GDP from the flow of monthly data.
- **#1682:** Ottaviani and Sørensen (2015), on why a binary market's price underreacts to news.
- **#1321:** Diercks, Katz and Wright (2026), on Kalshi's macro markets.

This report opened no new issue.

## 6. What the project knows

Three strategies read this series, and a fourth lists it under `wanted`. The numbers are from the records in `backtests/` on 2026-12-17. Each strategy reads GDPNow as the store knew it at the time, and each trades Kalshi's GDP markets (`KALSHI-GDP`) with cash as its benchmark.

| Strategy | Rule | Span | Net return a year | Net Sharpe | Largest loss | Verdict |
| --- | --- | --- | ---: | ---: | ---: | --- |
| `kalshi-gdp-nowcast` | Within 90 days of the close, buy the side that GDPNow favours by 1 point or more, at 10c to 85c | 2021–2026 | +3.8% | +0.02 | −7.4% | **rejected** |
| `kalshi-gdp-final-week-revision` | In the last week, buy the side of the past week's GDPNow revision of 0.3 points, at 15c to 85c | 2021–2026 | +5.3% | +0.36 | −3.4% | **rejected** |
| `kalshi-gdp-final-week-revision-agree` | The same, only where the nowcast is 0.5 points past the threshold | 2021–2026 | +8.1% | +0.57 | −1.4% | **rejected** |
| `kalshi-far-momentum` | Follow a 15c move in four weeks in GDP and Fed markets, 30 to 100 days out. It lists GDPNow under `wanted` | 2021–2026 | +5.9% | +0.51 | −6.1% | **rejected** |

Bills earned +3.7% a year over the same span.

What they found:

- **The market does not ignore the level.** In `kalshi-gdp-nowcast`, the nowcast's side won 87 of 115 settled positions at a mean price of 69c. But by the dollar the positions gained only +0.6%. The cheap contracts won and the dear ones, where the market already agreed with the nowcast, lost. The fourth quarter of 2025, a miss of about three points, cost the rule all that it staked there.
- **A late revision paid in two quarters.** `kalshi-gdp-final-week-revision` gained +17.6% on each dollar staked, but the first quarters of 2022 and 2025 made all of it. Its revision `kalshi-gdp-final-week-revision-agree` cut the losses on the far side of the print. Both were rejected because the exposure was far under the harness's least of 1%: 0.03% and 0.05%.
- **Fills are the bottleneck.** Each Kalshi rule fills only at later taker trades. `kalshi-gdp-nowcast` filled 118 of 3,138 orders. Each of the three lists Kalshi's order book under `wanted`.
- **Other signals did no better.** `kalshi-gdp-credit-spread` (Sharpe −0.84) and `kalshi-gdp-two-year-yield` (Sharpe −0.46) read credit spreads and the 2-year yield in place of the nowcast. Both were rejected.
- **Families.** `kalshi-gdp-final-week-revision` has two trials. `kalshi-gdp-nowcast` names no family. `kalshi-far-momentum` is a trial of `kalshi-momentum`.

**Earlier draws.** `draw-1204115057` led to `kalshi-gdp-nowcast`, `draw-1210123039` to `kalshi-gdp-final-week-revision` and `draw-1214085602` to its revision. `draw-1204073825` led to `kalshi-far-momentum`. Each of these draws was in the prediction markets market. This draw, `draw-1217133514`, is the first research draw for the series.

## 7. This quarter

### The quarter's news

From 2026-10-01 to 2026-12-16, the store holds 21 vintages of the nowcast of the third quarter of 2026 and 11 of the fourth quarter. Each date below is the vintage date. A rule knows each value from 00:00 UTC on the next day.

- **The third quarter's last nowcasts.** The nowcast of the third quarter stood at 5.02% on the vintage of 2026-09-25. It fell to 3.74% on 2026-09-30, then to 3.27% on its last vintage, 2026-10-28. The BEA's GDP release came the next day, 2026-10-29 (`release.53`). The store has no advance estimate, so this report can't give the nowcast's error.
- **The fourth quarter's path.**

| Vintage | Nowcast | Change | Releases in `macro-calendar` that day |
| --- | ---: | ---: | --- |
| 2026-10-29 | 3.22% | first | GDP (`release.53`) |
| 2026-11-02 | 3.74% | +0.52 | none |
| 2026-11-04 | 3.44% | −0.30 | none |
| 2026-11-09 | 3.48% | +0.04 | none |
| 2026-11-17 | 3.38% | −0.10 | retail sales (`release.9`) |
| 2026-11-18 | 3.21% | −0.17 | none |
| 2026-11-25 | 2.90% | −0.31 | GDP (`release.53`) |
| 2026-12-01 | 3.10% | +0.20 | none |
| 2026-12-08 | 1.61% | −1.49 | none |
| 2026-12-09 | 1.51% | −0.10 | none |
| 2026-12-16 | 1.66% | +0.15 | retail sales (`release.9`) |

- **The fall of 8 December.** The vintage of 2026-12-08 cut the nowcast by 1.49 points, from 3.10% to 1.61%. That is the largest step of the quarter, and larger than nine in ten steps since 2016 outside 2020 (section 4). The twelve releases in `macro-calendar` have none on that day. The repo has no record of which data the model took in. This report names no cause.
- **The level now.** At 1.66%, the nowcast of the fourth quarter is below the median last nowcast since 2011, 2.42%. It is above the last nowcasts of the first and second quarters of 2026, 1.24% and 1.54%, and below that of the third, 3.27%.
- **Sentiment:** Not applicable. `gdelt` has no series for `GDPNOW` (`scripts/ticker_news.py GDPNOW`).

### Ahead

From 2026-12-16 to the end of 2027Q1 (2027-03-31). This run read no release calendar of the BEA or of GDPNow. `macro-calendar` stores only days that have passed. So each date below is a pattern of the store's past dates, not a date that the BEA set.

- **More nowcasts of the fourth quarter.** In past quarters the nowcast took a new vintage about every few days up to a day or two before the advance estimate. In 2026, the BEA's GDP release came near the end of each month. The days were 2026-01-22, 2026-02-20, 2026-03-13, 2026-04-09, 2026-04-30, 2026-05-28, 2026-06-25, 2026-07-30, 2026-08-26, 2026-09-30, 2026-10-29 and 2026-11-25 (`release.53`). The advance estimate of a quarter came at the end of the month after it. It came on 2026-04-30 for the first quarter, 2026-07-30 for the second and 2026-10-29 for the third. So the advance estimate of the fourth quarter of 2026 should come in late January 2027. The quarter's last nowcast should come a day or two before it.
- **The first nowcast of 2027.** The first vintage of a quarter has had the date of the advance estimate of the quarter before, as on 2026-10-29 and 2026-07-30. So the first nowcast of the first quarter of 2027 should come in late January or early February 2027.
- **Kalshi's GDP markets.** The markets on the fourth quarter of 2026 resolve on its advance estimate (`registry/tickers/KALSHI-GDP.yaml`, `events: GDP-RELEASE`). The three prelive strategies in section 6 read the nowcast for those markets.
- **The delay risk.** In the fourth quarter of 2025, the advance estimate came three weeks after the nowcast's last vintage. The next quarter's first vintage came only in April (section 3). A late release would leave the nowcast stale for its markets.

No notice of a change to the model or to FRED's copy appears in the project's files.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the full history to `data_through`, so a test counts as a trial in its family and splits at `data_through`. Three strategies already read GDPNow for Kalshi's GDP markets, and each was rejected, so any new rule adds to that search.

- **Measure the nowcast's error before using it.** Register FRED's `A191RL1Q225SBEA` with its vintages (#3338). Then measure GDPNow's error against each advance estimate from 2016, by the days to the release, as a description, not a strategy. Source: section 3 here and `kalshi-gdp-nowcast`'s `wanted`. Compare the root-mean-squared error in a quarter's last 30 days with that in its first 30 days. The idea is refuted if the error in the last 30 days is not smaller. Then a margin that scales with the days to the release has no basis. `data_through: 2026-10-01`.
- **Scale `kalshi-gdp-nowcast`'s margin to the nowcast's measured error.** Use the error from the idea above. Buy a side only when the nowcast is past the threshold by more than 1.5 times that error, in place of the fixed 1 point. Source: `registry/strategies/kalshi-gdp-nowcast.md`, which lost all it staked in the fourth quarter of 2025, and #1769. This is a second trial of `kalshi-gdp-nowcast`. Refuted if the mean excess over bills is at or below zero, or if the harness rejects it. `data_through: 2026-10-01`.
- **Skip the markets of a quarter with a stale nowcast.** The fourth quarter of 2025 had five vintages and a late release (section 3). Rule: in `kalshi-gdp-nowcast`, skip a market when the nowcast's last vintage is more than 14 days old. Source: sections 3 and 6 here. A trial of `kalshi-gdp-nowcast`. Refuted if the rule changes no position outside the fourth quarter of 2025, because then only the one quarter tests it. Also refuted if the harness rejects it. `data_through: 2026-10-01`.
- **Follow a large single step, not a week's sum.** Outside 2020, one vintage in ten moved the nowcast by 0.86 points or more (section 4). Rule: after one vintage moves the nowcast by 0.86 points or more, buy that side of the quarter's Kalshi markets at 15c to 85c. Buy only where the nowcast is 0.5 points past the threshold, at any time before the close. Source: section 4 here and Ottaviani and Sørensen (2015), #1682. A trial in the `kalshi-gdp-final-week-revision` family. Refuted if the mean excess over bills is at or below zero, or if the harness rejects it. `data_through: 2026-10-01`.
