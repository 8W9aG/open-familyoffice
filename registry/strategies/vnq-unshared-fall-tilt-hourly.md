# REITs at half risk, and at full risk for a week after a fall that bonds don't share, hourly

Draw `draw-0102152256`: a revise draw for an hourly strategy in the real estate market. It revises `vnq-late-selloff-rebound-hourly`, and it is trial 6 in the family of `etf-rod-intraday-momentum`. This thesis was written before any test.

## In brief

- **Claim:** A fall of REITs that neither junk bonds nor Treasuries share is price pressure, and it comes back within a week.
- **Rule:** Hold VNQ at half of a 12% volatility, and at all of it for five sessions after such a fall, else bills.
- **Result:** Sharpe +0.42 against VNQ's +0.25 from 2007 to 2026, with a drawdown of 19% against 73%; rejected.

## What failed in `vnq-late-selloff-rebound-hourly`

It bought `VNQ` for five sessions after a day's fall of more than 2% by 15:30, and held bills at other times. It is `rejected`. Each fault has a change here:

| Fault | Change |
| --- | --- |
| It held bills for 79% of the hours, so it gave up most of the premium of REITs | Hold `VNQ` always, at half risk, and go to full risk after the signal |
| A fixed line of 2% put most signals in crises, at full size | Measure the fall in units of the month's volatility, and hold at a constant volatility |
| It could not tell forced selling from news, so it bought falls that went on | Ask two bond markets whether there was news |

Two later revisions tried to tell forced selling from news. `vnq-lags-spy-selloff-switch-hourly` compared the fall with the one in `SPY`, and falls in REITs alone were often news about credit. `vnq-quiet-fall-exit-hourly` read the volume of the fall, and volume did not separate the two. Neither asked the markets that price credit and rates.

The write-ups of the family advise against another price rule before the assets of the leveraged funds (`DRN` and `DRV`) are registered. Those assets are still not registered, and this run was unattended, so it could not add them. The draw asks for a revision, so this one adds information that no member has read, and not another line or holding time on the same price.

## The claim

When `VNQ` falls by more than one standard deviation by 15:30, and neither high-yield bonds (`HYG`) nor long Treasuries (`TLT`) fall by as much on their own scale, more of the fall is price pressure, and it comes back over the next five sessions. So holding `VNQ` at twice the risk in those sessions gives a higher Sharpe ratio after costs than holding it at a constant risk.

## The mechanism

- **What moves REITs.** News about REITs is mostly news about rents and credit, or about the rate that discounts the rents. The first should reach high-yield bonds the same day, and the second long Treasuries. A fall that neither shares has less news in it.
- **Who sells.** Daily-reset leveraged funds, dealers who are short options, and funds that meet redemptions must sell after a fall, whatever the price.
- **Who buys.** This rule does, and asks for the rebound as its pay. Forced sellers lose it.
- **Why hold `VNQ` at other times.** The premium of REITs is most of what any rule on `VNQ` has earned here. The rule shouldn't need the signal to earn it.
- **Why it may fail.** A fall that bonds don't share can be news about property alone, such as rents, supply or tax. Then it may go on. Or all falls come back alike, and the bonds add nothing.

## The sources

- **Lehmann (1990)**, `docs/literature/weekly-reversal-lehmann.md`: weekly reversal in single stocks, read as the price of liquidity.
- **Campbell, Grossman and Wang (1993)**, `docs/literature/review-4118.md`: buyers who take the other side of sellers with no news are paid by a rebound, and a fall on public news has none.
- **Harvey et al. (2018)**, `docs/literature/impact-of-volatility-targeting.md`, for the constant volatility.
- **Baltussen, Da, Lammers and Martens (2021)**, the family's source, for the forced trades at the close. Issue #1070 asks for its review.

None of them tests this rule. This run read no paper.

**What was known before the test.** The rule carries hindsight, so the spec sets `sample_end: 2026-12-30`, the last day of the records that shaped it, and no later span is left to test:

- After falls of more than one standard deviation in a session, `VNQ` earned 0.51% in five sessions when the volume was ordinary, and 0.16% when it was heavy, against 0.14% after any session (`vnq-quiet-fall-exit-hourly`). So I expect a rebound after falls in general, and a rule that adds after any fall could gain from that alone. **The test of the claim is therefore the difference between falls that bonds don't share and falls that they do.**
- `vnq-vol-target-hourly` holds `VNQ` at the same constant volatility, and its Sharpe ratio is +0.49 against +0.31 for `VNQ`. So this rule can beat `VNQ` by its size alone.
- I did not look at the returns of `VNQ` after falls split by `HYG` or `TLT` before I wrote this.

## What the dependency graph says

The latest build has no usable edge for `VNQ` (`docs/tickers/VNQ.md`, section 4). The report gives a daily autocorrelation of −0.157 at a lag of one day, which agrees with a rebound. The rule uses no edge.

## The exact rule

- **Ticker:** `VNQ`, on the hourly bars of Alpha Vantage, seven a session. It reads `HYG` and `TLT` on the same bars, and never holds them.
- **When it looks:** at the 15:30 bar, New York time. The newest closed bar ends at 15:30, and six bars before it is the previous 16:00 close. The order fills at that day's 16:00 close.
- **The fall:** the total return of `VNQ` over 6 bars, over the standard deviation of its last 147 one-bar total returns (21 sessions), is below −2.45. Six independent bars have a standard deviation of √6 ≈ 2.45 bars, so this is one standard deviation of the day so far.
- **Not shared:** the same ratio is at or above −2.45 for `HYG`, and also for `TLT`.
- **The add:** full risk for 35 bars (five sessions) after the signal. A new signal in that time starts the count again.
- **Full risk:** the share that gives `VNQ` a volatility of 12% a year on its last 35 bars, at most 1, kept while the target is within 25% of it. These three values are those of `vnq-vol-target-hourly`.
- **Half risk:** at all other times, half of that share. Three-month Treasury bills hold the rest.
- **Benchmark:** `VNQ` bought and held.
- **Start:** `HYG` has traded since April 2007, so the run starts a month after that.
- **A limit of the grammar:** `ticker()` reads the price of a fund without its dividends. `HYG` and `TLT` go ex-dividend once a month, and `HYG` then opens about 0.4% lower. Some falls on those days can read as shared, so the rule can miss an add. The write-up counts them.
- I run this one version only.

## The result expected, and what refutes it

Expected: full risk on 15% to 30% of the hours, a Sharpe ratio a little above that of `vnq-vol-target-hourly` over the same span, and a drawdown below 25%.

Refuted if either of these is true:

- The Sharpe ratio after costs is at or below that of `vnq-vol-target-hourly` over the same span. Then the add has no value, whatever the verdict against `VNQ`.
- `VNQ` earned no more in the five sessions after falls that bonds don't share than after falls that they do. Then the two bond markets don't separate pressure from news.

## The result

The test: `scripts/backtest.py vnq-unshared-fall-tilt-hourly`, on 34,485 hourly bars from 2007-05-17 to 2026-12-31. Idle cash earned FRED's three-month bill rate.

**Verdict label: rejected.** Three checks failed that decide it, besides the pool check:

- The deflated Sharpe ratio is 0.000 against the level 0.95, over the family's 6 trials.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- After costs and UK tax, the monthly Sharpe ratio over the bills is 0.015 above that of `VNQ`, which could be chance (one-sided p = 0.38).

The returns, Sharpe ratios and drawdowns in this table are net of costs and before UK tax. Dividends are net of the tax withheld at source.

| Metric | Strategy | VNQ bought and held |
| --- | ---: | ---: |
| Total | +158.9% | +150.9% |
| A year | +5.0% | +4.8% |
| Volatility | 8.7% | 25.4% |
| Sharpe ratio | +0.42 | +0.25 |
| Max drawdown | −18.5% | −72.5% |

- **Exposure:** full risk on 31% of the hours by the script below, just above the 15% to 30% expected. The mean share of `VNQ` was 47%.
- **Costs:** they summed to 8.0% of capital over the run.
- **Chance:** random holdings with the same exposure did as well or better 30% of the time.
- **Factors:** the alpha against the five factors and momentum is +0.9% a year, with a standard error of 1.6%.

## Against the same rule with no signal

The record of `vnq-vol-target-hourly` is this rule at full risk always. I computed this section after the test, on the 34,461 bars that the two records share, to 2026-12-28. The Sharpe ratios are over the bills, net of costs and before UK tax.

| Period | This rule | No signal | VNQ |
| --- | ---: | ---: | ---: |
| All | 0.43 | 0.38 | 0.26 |
| To 2021 | 0.55 | 0.55 | 0.35 |
| From 2022 | 0.08 | −0.09 | −0.12 |
| 2008, 2009 and 2020 | 0.17 | 0.12 | 0.05 |
| All other years | 0.48 | 0.43 | 0.41 |

The signal added 0.05 to the Sharpe ratio. In monthly returns the gap is 0.08, with a standard error of 0.08 from a paired block bootstrap (blocks of six months, 4,000 draws). Until 2021 the gap is zero. The smaller drawdown, 18.5% against 28.9%, is what a rule that holds half the risk for most of the time should have.

## What followed the falls

I computed this section after the test too, with a script that rebuilt the signal from the text above. Its returns have a correlation of 0.994 with the record's. The figures are the returns of `VNQ` over the bills in the five sessions after the entry, before the rule's costs. The standard errors allow for falls that share a month.

| The five sessions after | Number | Mean | Standard error |
| --- | ---: | ---: | ---: |
| Any session | 4,903 | +0.14% | 0.11% |
| A fall that bonds don't share | 348 | +0.34% | 0.31% |
| A fall that bonds share | 415 | +0.12% | 0.31% |

The gap between the two kinds of fall is 0.22 points. A bootstrap over months gives it a standard error of 0.39 points and a 95% interval of −0.58 to +0.96.

| Period | Not shared | Shared |
| --- | ---: | ---: |
| To 2021 | +0.37% | +0.18% |
| From 2022 | +0.22% | −0.03% |
| 2008, 2009 and 2020 | +0.55% | +0.19% |
| All other years | +0.29% | +0.11% |

`VNQ` earned 0.94 bp an hour over the bills in the hours at full risk, and 0.15 bp in the others. I moved the pattern of those hours to 4,000 random start points, and 12% of them gave a gap as large.

**Dividends of the bond funds.** The limit that the thesis named is small. 14 falls read as shared only because `HYG` or `TLT` went ex-dividend. With those counted as not shared, the two means are +0.32% and +0.13%.

## Did the thesis hold?

**It was not refuted, and it is not shown.** Neither refutation came true: the Sharpe ratio is above that of `vnq-vol-target-hourly`, and `VNQ` earned more after falls that bonds don't share. The sign is as claimed in each period of the last table. But both gaps are about one standard error or less, so chance explains them as well as price pressure does.

- **The test has little power.** With 763 falls, a standard error of 0.39 points would need a true gap of about 1.1 points a week to show in four tests out of five. That is more than any rebound this family has found.
- **Most of the lead over `VNQ` is its size.** Constant volatility alone took the Sharpe ratio from 0.26 to 0.38. The signal took it to 0.43.

**After the source.** The spec sets the source's end at 2026-12-30, so only 7 bars come after it. That is too few to judge.

**For the family.** The other five members were rerun with 6 trials, and each is still `rejected`. Six trials now read the day's fall in REITs, with its size, its volume, the fall of stocks and the fall of bonds. The signal here had the sign that its thesis gave, but no member has shown an effect larger than chance. A seventh split of the same falls can't show a gap of this size. The next trial needs the assets of the leveraged funds, or the same rule, unchanged, on other sector funds, where the falls are new.

## What it did without

- **The forced flow itself.** The spec lists the daily assets of `DRN` and `DRV` under `wanted`.
- **News about property alone.** Bonds don't show a change in rents, supply or tax, so some falls counted as pressure were news.
- **The years before 2007.** `HYG` didn't trade, so the run starts near the peak of REITs. That lowers the figures of `VNQ` against those in the other write-ups of the family.

## Literature issues

None opened. Lehmann (1990), Campbell, Grossman and Wang (1993) and Harvey et al. (2018) have their pages, and #1070 asks for the review of Baltussen et al. (2021).
