---
ticker: DRTSCILM
written: 2026-12-09T13:45:00Z
quarter: 2026Q4
data_through: 2026-10-01
driver: ""
summary: >-
  The net share of US banks that tightened standards on business loans to large and
  middle-market firms. It comes from a quarterly Fed survey, and nobody can trade it. Our
  copy has 147 quarters from 1990-04-01, but release dates before 2010 are estimates. The
  sample has only about five credit cycles.
sources:
  - https://fred.stlouisfed.org/series/DRTSCILM
  - https://www.federalreserve.gov/data/sloos.htm
  - https://www.federalreserve.gov/data/sloos/about.htm
  - https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
  - https://ideas.repec.org/a/mcb/jmoncb/v38y2006i6p1575-1597.html
  - https://ideas.repec.org/a/eee/moneco/v62y2014icp23-40.html
  - https://ideas.repec.org/a/eee/moneco/v74y2015icp117-132.html
---

## 1. What it is

`DRTSCILM` is the net percentage of US banks that tightened their standards for commercial and industrial (C&I) loans to large and middle-market firms. FRED's full title is "Net Percentage of Domestic Banks Tightening Standards for Commercial and Industrial Loans to Large and Middle-Market Firms". It comes from the Federal Reserve Board's Senior Loan Officer Opinion Survey on Bank Lending Practices (SLOOS), and FRED republishes it. It is a number, not an asset, so nobody can trade it.

**Measurement.** Each bank in the panel says whether its standards for these loans tightened, stayed the same or eased in the past three months. The net percentage is the share that tightened less the share that eased. So +20 means that tightening banks outnumbered easing banks by 20 points of the panel. 0 means that the two were equal, not that no bank changed. The Fed's pages read for this report do not say whether the share is weighted by bank size. They also do not define "large and middle-market" by sales.

**The panel.** The Fed's page says the survey covers "up to eighty large domestic banks and twenty-four U.S. branches and agencies of foreign banks". This series counts the domestic banks only. On 2023-03-31 the domestic panel had 73 banks, 37 of them with assets of $50 billion or more (the Fed's "about" page). So a few answers move the series: one bank is more than one point.

**Seasonal adjustment.** None. FRED gives the units as "Percent, Not Seasonally Adjusted".

**Release calendar.** The survey is "typically conducted at the end of each quarter". The Fed times it for four FOMC meetings: January or February, April or May, August, and October or November. It publishes the results "generally on the first Monday following FOMC meetings". FRED dates each value on the first day of the quarter in which banks answered. So the value dated 2026-10-01, +1.7, is the October 2026 survey. FRED posted it on Monday 2026-11-02 at 13:02 Central time. The series has been quarterly since 1992. In 1990 and 1991 the Fed ran the survey five and six times a year, but FRED's series has one value a quarter from 1990-04-01.

**Revisions.** The Fed's pages do not describe a revision policy. Our copy shows revisions, in section 3.

## 2. Who runs it

Not yet researched, see #2434. The next renewal of this report fills in this section.

## 3. The data

The one registered source is `fred`, symbol `DRTSCILM`: 147 quarterly values from 1990-04-01 to 2026-10-01. No quarter is missing. The numbers block's longest spacing is 92 days.

- **Point in time.** The store reads each value from ALFRED, FRED's archive of vintages, and marks it known from the vintage date. ALFRED's vintages of this series start on 2010-04-21, so 81 values have that date as their first known time. A strategy does not use that date. It estimates each earlier survey's release as its own date plus the median lag since 2010 (`open_familyoffice/store/vintages.py`, #1102). That is a model of when each survey was public, not a record.
- **Our known time is late, not early.** The store marks the value of 2026-10-01 as known from 2026-11-03 00:00 UTC. FRED posted it about five hours before, on 2026-11-02 at 19:02 UTC. Since 2024 the first known dates are 4 to 6 weeks after each quarter's first day. For example, they are 2026-08-04 for the July survey and 2026-11-03 for the October survey.
- **Revisions.** 38 values have more than one vintage. A vintage dated 2019-11-05 changed 37 of them. The largest changes were in 1990 to 1992: the value of 1990-07-01 went from 39.5 to 46.7, and that of 1991-10-01 from 9.0 to 16.7. Later changes were 0.1 or 0.2 points. A vintage dated 2012-02-01 changed 2004-04-01 from −23.2 to −22.8. The Fed's pages and FRED's notes do not say why. A backtest that reads the latest values for 1990 to 1992 reads numbers that nobody saw before 2019. The strategies read the store as of each day, so they see the first vintage that ALFRED keeps. Before 2010, that is still not the value as first published.
- **One question, one firm size.** The series covers standards only, not terms such as spreads or collateral, and large and middle-market firms only.
- **A small panel.** Section 1 explains that one bank is more than a point. A change of a few points is within the noise of who answered.

**What our copy cannot show, and better sources:**

- **The release date of each survey before 2010** (`sloos-release-dates`, Federal Reserve Board, free, high): the Fed's archive of survey releases since 1990. It would replace the estimated known times. `vwehx-lending-standards` already lists it under `wanted`.
- **Standards for small firms** (FRED `DRTSCIS`, free, medium): the same question for small firms, which depend more on banks.
- **Demand and terms** (FRED, free, medium): the net share of banks that report stronger loan demand (`DRSDCILM`). The same survey also asks if banks raised their loan spreads. `kalshi-gdp-lending-standards` already lists `DRSDCILM` under `wanted`. Demand would help to tell a cut in supply from a fall in demand.
- **The supply indicator of Bassett and others (2014)** (Federal Reserve Board, unknown access, high): standards less the part that demand and the economy explain. Section 5 explains it. This report did not find a public copy.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py DRTSCILM` through 2026-10-01. They describe the past and test nothing. Changes are in percentage points of the panel, from one quarter to the next. A rise means more net tightening.

- **History:** 147 values, 146 changes, one each quarter.
- **Changes:** the mean change is −0.36, with a standard deviation of 11.6 points a quarter. So a move of 10 points, the threshold of `kalshi-gdp-lending-standards`, is less than one standard deviation.
- **Largest fall in the level:** 116 points, from the peak of 83.6 on 2008-10-01 to the low of −32.4 on 2021-07-01. The numbers block calls this the "largest loss" and says it is unrecovered. For this series a fall is an easing, not a loss. The measure has no meaning for a net percentage that stays between −100 and +100.
- **Shape:** the skew is 0.26 and the kurtosis 4.69, against 3 for a normal distribution. The tail exponents are 3.88 ± 1.23 for falls and 2.07 ± 0.65 for rises. So the largest changes are sudden tightenings, and easing comes more slowly.
- **Autocorrelation:** 0.196 at lag 1, with a standard error of 0.083, so a change tends to continue into the next quarter. Lag 5 is −0.162 and lag 21 is −0.074. Absolute changes have 0.437 at lag 1: large moves cluster in the same crisis.
- **Day of week and month:** the "day of week" table shows the weekday of each quarter's first day, not of a release. So it has no meaning here. The month table shows the four quarters. No quarter's mean is two standard errors from zero. The highest is October (+2.87 ± 2.02).
- **Market conditions:** the change has a standard deviation of 14.8 in condition 4 (20.8% of the quarters) against 9.7 to 11.2 in the others. No mean differs from zero by two standard errors.
- **Benchmarks:** the correlations of the change with each quarter's benchmark return are −0.205 with SPY, −0.152 with AGG, −0.206 with GLD and +0.195 with BTC-USD. They rest on 45 to 73 quarters, and every beta is within about two standard errors of zero. They are of the same quarter, so they say nothing about a lead.
- **Dependency graph:** the latest build has no usable edge.

**The level.** This report read the level from the same store, because the numbers block covers only changes. It ran from −32.4 (2021-07-01) to 83.6 (2008-10-01), with a median of 0.0. It was above zero in 49% of the quarters. The last value, 1.7, is higher than 53% of them.

**The cycles.** The series has five tightening episodes, each near a recession or a credit event:

| Peak | Value | Event at the time |
| --- | ---: | --- |
| 1990-04-01 | 54.4 | The 1990–1991 recession and the savings and loan crisis. The series starts near this peak |
| 1998-10-01 | 36.4 | The Russian default and the failure of Long-Term Capital Management (a jump of 36.4 in one quarter) |
| 2001-01-01 | 59.6 | The 2001 recession, after the dot-com peak |
| 2008-10-01 | 83.6 | The global financial crisis. The highest value |
| 2020-07-01 | 71.2 | The COVID-19 shutdown (a jump of 41.5 in 2020-04-01, the largest change) |
| 2023-07-01 | 50.8 | The fastest Fed hikes since the 1980s and the failure of Silicon Valley Bank in March 2023 |

The largest falls came after each peak: −33.5 in 2020-10-01, −32.2 in 2021-01-01, −29.0 in 1999-01-01 and −24.6 in 2009-04-01. The events are general knowledge, and the report did not test that they caused the moves.

**2024 to 2026.** After the 2023 peak, net tightening fell to 0.0 in 2024-10-01. It rose to 18.5 in 2025-04-01, the survey after the tariff announcements of April 2025, then fell again. It was 0.0 in 2026-07-01 and 1.7 in 2026-10-01. So banks have kept their standards about the same for a year and a half.

## 5. What drives it

1. **Banks' view of the economy.** In each survey the Fed asks banks why they changed standards. The usual reasons are a less favourable outlook, a lower tolerance for risk, and worse conditions in industries. This is from general knowledge of the survey's reports, which this report did not read. So the series rises as the outlook darkens, and it is partly an opinion on the economy.
2. **Banks' own capital and funding.** A bank short of capital or deposits lends less. 2008 and 2023 both had bank failures and the series peaked.
3. **Monetary policy.** Higher rates raise banks' cost of funds and weaken borrowers. The tightening of 2022 and 2023 followed the Fed's hikes.
4. **Regulation.** New capital or liquidity rules can tighten standards with no change in the economy.

**What the series says.** Lown and Morgan (2006) find that "shocks to lending standards are significantly correlated with innovations in commercial loans" and in real output. They add that "credit standards strongly dominate loan rates in explaining variation in business loans and output". Bassett, Chosak, Driscoll and Zakrajšek (2014) take out the part of each bank's answer that loan demand and the economy explain. They find that "tightening shocks to this credit supply indicator lead to a substantial decline in output" and to "a widening of credit spreads". Chava, Gallmeyer and Park (2015) find that a measure from the survey "is a strong predictor of stock returns at a business cycle frequency". They add that "a tightening of Standards predicts lower future stock returns", in "the post-1990 data period". This report read only the three abstracts, on IDEAS/RePEc. None of them gives a sample end there. Crossref shows no retraction or correction for any of the three.

**Literature.** The project has no review of these sources. Reviews that are still open:

- **#1628:** Lown and Morgan (2006).
- **#2387:** Bassett, Chosak, Driscoll and Zakrajšek (2014), opened by this report.
- **#2388:** Chava, Gallmeyer and Park (2015), opened by this report.

Related reviews that the project has: [Expected Returns](../literature/expected-returns-ilmanen.md) (Ilmanen), on the credit premium, and [Margin-based asset pricing](../literature/margin-based-asset-pricing.md), on how limits on funding move prices.

## 6. What the project knows

Four strategies read this series, and two portfolios hold one of them. The numbers are from the records in `backtests/` on 2026-12-09. Each strategy decides with the survey as it was known at the time.

| Strategy | Rule | Net return a year | Net Sharpe | Largest loss | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `hyg-lending-standards` | Each quarter, hold HYG while net tightening fell since the survey before, else bills (2007–2026) | +4.9% | +0.58 | −10.3% | **paper trade** |
| `vwehx-lending-standards` | The same rule on the fund VWEHX (1990–2026) | +5.5% | +0.94 | −9.3% | **paper trade** |
| `crypto-lending-standards` | The same rule on BTC-USD and ETH-USD (2015–2026) | +34.7% | +0.76 | −89.1% | **candidate** |
| `kalshi-gdp-lending-standards` | After a rise of 10 points buy "no" in Kalshi's GDP markets, after a fall of 10 buy "yes" (2021–2026) | +3.1% | −0.63 | −1.8% | **rejected** |

What each one found:

- **The two high-yield rules are one family.** `vwehx-lending-standards` revises `hyg-lending-standards` (`draw-1203224943`), with two trials. Buying and holding the funds gave Sharpe ratios of +0.26 (HYG) and +0.67 (VWEHX). But the excess comes from the crises. Outside July 2007 to December 2009 the rule's Sharpe ratio and the fund's are equal (0.74 for VWEHX). From 2010 they are both +0.35 for HYG. The survey timed 2008, 2020 and 2022, but not the cycles of 1990 or 1998 to 2002. There are about five credit cycles in the sample, so the evidence is thin.
- **`crypto-lending-standards` did not beat holding the coins.** 1/N of the two coins had a Sharpe ratio of +1.01 in its record. The label `candidate` comes from the rule's own Sharpe ratio above zero. The gate was closed through 2022, when crypto fell, but also through 2023, when it rose. StepM failed, and the mean excess after costs and tax is negative.
- **`kalshi-gdp-lending-standards` had little power.** Only 65 orders filled, and the mean exposure was 0.36% against the floor of 1%. Most of the loss came from one survey, the rise of May 2025.
- **The portfolios.** `inverse-volatility-four-assets` and `hrp-long-trend-four-sleeves` each hold `hyg-lending-standards` as their bond sleeve. Both are **candidate**.

The paper [Do Bank Lending Standards Time High-Yield Bonds Over Five Credit Cycles?](../../papers/vwehx-lending-standards/README.md) covers the high-yield family. `docs/research-questions.md` quotes it.

**Earlier draws.** `draw-1203090846` led to `hyg-lending-standards`, `draw-1203224943` revised it, `draw-1208172038` led to `crypto-lending-standards` and `draw-1209064830` to `kalshi-gdp-lending-standards`. This draw, `draw-1209133042`, is the first research draw for the series.

## 7. This quarter

Known events from 2026-12-09 to the end of 2027Q1 (2027-03-31):

- **The next survey.** The Fed lists no 2027 dates, and FRED gives "Next Release Date: Not Available". By the Fed's rule, the January 2027 survey should come out on the first Monday after the FOMC meeting of 2027-01-26 to 27. That is 2027-02-01. This date is an estimate, not an announcement. FRED should date the value 2027-01-01.
- **The survey after.** It should come out after the April or May 2027 meeting, so after the end of 2027Q1.
- **FOMC meetings:** 2026-12-08 to 09, 2027-01-26 to 27 and 2027-03-16 to 17.
- **Data download.** The Fed's page says that its Data Download Program changes on 2027-03-31 and that a page is removed on 2027-07-01. FRED is our source, so this should not change the pull. Check the next pull after those dates.

This report found no notice of a change to the panel, the questions or the series on FRED.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial and splits at `data_through`. The high-yield family already holds two trials, and the same signal has been tried on four assets. A new rule on this series adds to that search.

- **Time equities with the level of tightening, not its change.** Each quarter, hold SPY while the net tightening is below its own past median, and bills otherwise. Source: Chava, Gallmeyer and Park (2015, #2388), who find that tightening predicts lower stock returns at a business-cycle horizon. Their review comes first, to take their measure and horizon, not one picked here. Refuted if the net Sharpe ratio is not above SPY's, if the largest loss is not smaller, or if the deflated Sharpe ratio fails. `data_through: 2026-10-01`.
- **Tell a cut in supply from a fall in demand.** Gate HYG only when standards tighten and banks do not report weaker demand (`DRSDCILM`). This is a rough form of the supply indicator of Bassett and others (2014, #2387). It needs the demand series registered. Refuted if it does not beat `hyg-lending-standards` on the net Sharpe ratio over the same span, counted as a third trial of that family. `data_through: 2026-10-01`.
- **Read small-firm standards.** Run the rule of `hyg-lending-standards` with `DRTSCIS`, the standards for small firms, which depend more on banks. Source: the same survey, with Lown and Morgan (2006, #1628) as the general basis. It needs `DRTSCIS` registered. Refuted if the net Sharpe ratio is not above that of `hyg-lending-standards`, or if the two gates are open in nearly the same quarters. `data_through: 2026-10-01`.
