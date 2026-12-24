---
ticker: MCD
written: 2026-12-10T00:49:00Z
quarter: 2026Q4
data_through: 2026-12-09
driver: ""
summary: >-
  The stock of McDonald's, the largest restaurant company in the world. Our copy has daily
  bars from 1966, but Yahoo misses two splits, which show as false falls of about 50% in
  1968 and 1969. From 2016 its book equity is negative, so ratios to it break.
sources:
  - https://www.sec.gov/Archives/edgar/data/63908/000006390826000080/exhibit991-9302026.htm
  - https://www.sec.gov/Archives/edgar/data/63908/000006390826000083/mcd-20260930.htm
  - https://www.sec.gov/Archives/edgar/data/63908/000006390826000076/exhibit991-investorupdate2.htm
  - https://www.sec.gov/Archives/edgar/data/63908/000006390826000067/exhibit991-6302026.htm
  - https://www.sec.gov/Archives/edgar/data/0000063908/000006390826000048/exhibit991-33126xq1.htm
  - https://www.sec.gov/Archives/edgar/data/63908/0000063908-99-000007.txt
  - https://mcdonalds.mediaroom.com/2026-09-17-McDONALDS-MARKS-50-CONSECUTIVE-YEARS-OF-DIVIDEND-INCREASES,-JOINING-THE-RANKS-OF-DIVIDEND-KINGS
  - https://corporate.mcdonalds.com/corpmcd/investors/stock-information.html
  - https://www.cnbc.com/2026/11/04/mcdonalds-is-about-to-report-earnings-heres-what-to-expect.html
  - https://www.cnbc.com/2026/05/07/mcdonalds-mcd-q1-2026-earnings.html
  - https://finance.yahoo.com/markets/stocks/article/why-mcdonalds-stock-is-at-nearly-2-year-lows-145439928.html
  - https://247wallst.com/investing/2026/09/23/mcdonalds-falls-4-as-investor-day-sets-8-5b-franchisee-support-plan-wendys-dips-yum-brands-holds-steady/
  - https://www.earningswhispers.com/stocks/MCD
  - https://money.cnn.com/2015/10/22/investing/mcdonalds-earnings/index.html
  - https://www.cnbc.com/2018/10/23/mcdonalds-earnings-q3-2018.html
  - https://www.sec.gov/Archives/edgar/data/63908/000006390808000020/form8kaugust82008.htm
  - https://www.cnbc.com/2020/03/16/mcdonalds-asks-us-franchisees-to-close-dining-rooms-amid-coronavirus-outbreak.html
  - "Frazzini, A., & Lamont, O. (2007). The Earnings Announcement Premium and Trading Volume. NBER Working Paper 13090."
  - "Hartzmark, S. M., & Solomon, D. H. (2013). The dividend month premium. Journal of Financial Economics, 108(3), 640-660."
---

## 1. What it is

`MCD` is the common stock of McDonald's Corporation, the largest restaurant company in the world. It trades on the NYSE. The 10-Q gives 705,784,744 shares on 2026-09-30. At the close of $282.30 on 2026-12-09, that count is worth about $199 billion. `MCD` is in the S&P 500, the S&P 100 and the Dow Jones Industrial Average, which it joined on 1985-10-30.

**Business.** McDonald's owns few of its restaurants. On 2026-09-30 it had 46,554 restaurants, and franchisees ran 44,630 of them (about 95%). The company owns or leases much of the land and buildings, and it charges franchisees rent and royalties. In the quarter to 2026-09-30, franchised revenue was $4,487 million, 62.7% of total revenue. It was $2,805 million of rent, $1,662 million of royalties and $21 million of initial fees. So the company's revenue follows its franchisees' sales, and its margin is much higher than a restaurant's.

| Quarter to 2026-09-30 | Value | A year before |
| --- | ---: | ---: |
| Revenue | $7,157 million | $7,078 million |
| Operating income | $3,595 million | $3,357 million |
| Diluted EPS, GAAP | $3.51 | $3.18 |
| Diluted EPS, adjusted | $3.57 | $3.22 |
| Global comparable sales | +1.5% | +3.6% |
| U.S. comparable sales | −0.2% | +2.4% |
| International Operated Markets comparable sales | +1.4% | +4.3% |
| International Developmental Licensed Markets comparable sales | +4.2% | +4.7% |

By segment, revenue in the quarter was $2,785 million in the U.S. (39%). It was $3,663 million in the International Operated Markets (51%), and $709 million in the Developmental Licensed Markets and Corporate (10%).

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 4.06 million shares, or $1.14 billion. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $282.30 a share, $0.005 is about 0.18 basis points. The registry gives `MCD` a quoted spread of 1.36 bp from 2013, from the SEC's market data (`registry/tickers/MCD.yaml`). The model's default borrow fee is 0.20% a year.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE). The dividend is $1.93 a quarter from December 2026, against $1.86 before. That is $7.72 a year, about 2.7% at $282.30. September 2026 was the 50th year in a row that McDonald's raised its dividend.

## 2. Who runs it

Not yet researched, see #2434. The next renewal of this report fills in this section.

## 3. The data

The price source is `yahoo-finance`, symbol `MCD`: 15,209 daily bars from 1966-07-05 to 2026-12-09. Four more datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, splits and dividends | Misses two splits (below), and has no quotes |
| `sec-edgar` | Earnings releases (8-K Item 2.02) | Our copy has 41 events, from 2017-04-25 to 2026-11-04 |
| `sec-xbrl` | Fundamentals as filed, with each restatement | Starts in 2006 to 2008, with no December quarter for quarterly EPS |
| `index-history` | S&P 100 membership | Starts in December 2008, and can lag the index by weeks |
| `sec-insiders` | Daily sums of insider trades on Form 4 | This report did not read it |

- **Two splits are missing, and they break the profile.** McDonald's split its shares two for one in May 1968 and in June 1969 (the company's stock information page, as a search extract quoted it). Yahoo records none of them. Its first split is the 3-for-2 of 1971-06-14, and it has nine in all. The company's own count is twelve to 1999: its 8-K of 1999 calls that year's split the twelfth since 1965. With the 3-for-2 split of April 1966, which came before the first bar, the two missing splits make up the twelve. So the store shows a fall of 50.72% on 1968-05-21 and of 50.10% on 1969-06-13. `actions.suspect_splits` flags both days. The profile in section 4 reads them as losses. Its largest loss (77.41%, 1968 to 1969), its skew (−2.72) and its kurtosis (87.64) come mostly from these two bars. Section 4 gives the numbers after 1970 as well.
- **Gaps:** none is longer than 7 days. The longest is from 2001-09-10 to 2001-09-17, when the US exchanges closed after the attacks of 11 September.
- **Dividends:** the store has 180. One, of $0.001235, is on 1968-05-24. The next is on 1976-05-10. This report did not check the 1968 entry. The last is $1.93 on 2026-12-01, the ex-date. The pay date is 2026-12-15, which Yahoo does not give.
- **Earnings events:** `sec-edgar` has Item 2.02 events from 2017-04-25. Each has a time: McDonald's releases results before the market opens (12:01 UTC on 2026-11-04), so the same session shows the reaction. A rule that trades on results dates cannot use this copy before 2017.
- **Fundamentals:** `sec-xbrl` has quarterly diluted EPS for March, June and September quarters only. The December quarter is in the 10-K as part of a year, so a quarterly series has a hole each year. **Book equity is negative.** Total equity was below zero in 46 of 79 quarter ends, from 2016-09-30 on. It was −$5.18 billion on 2024-09-30 and −$0.34 billion on 2026-09-30. Long-term debt was $39.8 billion. McDonald's borrowed to buy back shares and pay dividends. A rule that divides by book equity (book-to-market, return on equity, a Graham test of book value) gets a negative or huge number for `MCD`.
- **Index membership:** `index-history` shows `MCD` in the S&P 100 from its first page (2008-12-02) to now, with no change.
- **News:** the GDELT emotion series could not match McDonald's under its first name. Its alias `mcdonalds` was added in #2007, and its back-fill is tracked apart. So the emotion strategies leave `MCD` out (section 6).
- **Survivorship:** `MCD` is in the registry because it is an S&P 100 member.

**What our copy cannot show, and better sources:**

- **Correct split factors before 1971** (the company's stock information page, free, high): with them, the history from 1966 has no false crashes.
- **Monthly and quarterly comparable sales** (the company's releases, free, high): the main number that moves the stock on results days. McDonald's once gave it each month, as in its 8-K of 2008-08-08.
- **Analysts' consensus** (paid, medium): the 2026-11-04 rise followed an EPS beat of $3.57 against $3.38 expected. The project's earnings surprise is a proxy from past earnings.
- **Restaurant traffic data** (paid, medium): card-spend or foot-traffic panels show US visits before the results.
- **Beef and chicken prices** (USDA, free, low): they drive company-operated margins and franchisees' costs.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py MCD` through 2026-12-09. They describe the past and test nothing.

- **Return and risk:** the stock returned 13.87% a year, at a volatility of 28.80%. Its Sharpe ratio over bills was 0.45 ± 0.13.
- **Largest loss:** 77.41%, from 1968-05-07 to 1969-07-22, with a recovery of 899 days. This loss is the two missing splits of section 3, not a fall in value.
- **Shape:** the skew is −2.72 and the kurtosis 87.64, against 3 for a normal distribution. The tail exponents are 2.81 ± 0.10 for losses and 2.72 ± 0.10 for gains. The two false falls of about 50% make the skew and kurtosis.
- **The same series from 1970.** This report computed these from the store's total returns from 1970-01-01, which leaves out the two split days. They are not in the numbers block. The volatility is 26.4% a year, the skew 0.06 and the kurtosis 12.3. The largest loss is 73.6%, from 1999-11-12 to 2003-03-12. It is a real fall, in the bear market of 2000 to 2003.
- **Autocorrelation:** returns show little at lags 1, 5 and 21 (0.021, −0.005 and −0.001, standard error 0.008). Absolute returns show more (0.185, 0.150 and 0.120), so volatility clusters.
- **Calendar:** Thursday has the highest daily mean (+0.080% ± 0.031%) and Monday the lowest (+0.045% ± 0.035%). April has the highest monthly mean (+0.157% ± 0.047%) and June the lowest (−0.018% ± 0.060%). These are the extremes of 17 means, so some large values are expected by chance.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. The daily mean falls from +0.096% ± 0.022% in condition 1 to +0.009% ± 0.042% in condition 4. The daily standard deviation rises from 1.197% to 1.871%.
- **Benchmarks:** the correlation with SPY is 0.477, with a beta of 0.60 ± 0.02. With AGG it is 0.029, with GLD 0.014 and with BTC-USD 0.096. `MCD` is a low-beta stock.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst and the ten best days of the series, without the two split days. The events happened at the same time as the moves. The report did not test that they caused them. "Not checked" means that this report read no source for that day. SPY has no data before 1993.

| Date | MCD | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 1974-07-08 | −19.42% | no data | Not checked |
| 1987-10-19 | −16.62% | no data | The crash of October 1987 |
| 2020-03-16 | −15.88% | −10.94% | The Covid crash. McDonald's closed the dining rooms of its US company restaurants that day. |
| 1974-10-04 | −13.27% | no data | Not checked |
| 2002-09-17 | −12.82% | −2.29% | Not checked |
| 1974-06-26 | −12.11% | no data | Not checked |
| 1974-12-20 | −11.16% | no data | Not checked |
| 1970-03-19 | −11.05% | no data | Not checked |
| 1966-08-29 | −10.88% | no data | Not checked |
| 2000-01-26 | −10.20% | −0.79% | Not checked |
| 2020-03-24 | +18.13% | +9.06% | The market's rebound in the Covid crash. The best day of the series. |
| 1970-05-27 | +16.22% | no data | Not checked |
| 1973-12-06 | +15.92% | no data | Not checked |
| 1966-12-12 | +11.58% | no data | Not checked |
| 1998-09-08 | +10.86% | +5.37% | Not checked. The market rose too. |
| 1974-10-07 | +10.59% | no data | Not checked |
| 1987-10-21 | +10.48% | no data | The rebound after the crash |
| 2020-04-06 | +10.42% | +6.72% | Not checked. The market rose too. |
| 1974-10-09 | +10.16% | no data | Not checked |
| 1967-06-14 | +9.76% | no data | Not checked |

Many of the largest moves are in 1974, the bear market of 1973 to 1974, when the stock was young and growth stocks fell together. Since 2005 the results days matter more. Results moved the stock +8.12% on 2015-10-22 (the first US sales rise in two years, and all-day breakfast), +6.31% on 2018-10-23 and +6.53% on 2026-11-04. Results also moved it −6.62% on 2008-01-11, on a franchisee survey of weak December sales (secondary source).

**2026.** The stock reached $341.06 on 2026-02-27 and fell to $230.88 on 2026-10-07, a fall of 32%. It closed at $282.30 on 2026-12-09. The total return was +7.9% in 2025 and −5.2% in 2026 through 2026-12-09.

- US traffic fell 4.6% from a year before in the quarter to June. A news report named high prices, GLP-1 weight-loss drugs and new products that did not sell.
- On 2026-08-04, with results for the June quarter (US comparable sales +0.8%), the head of the US business was replaced.
- On 2026-09-23, at its investor day, McDonald's promised franchisees about $8.5 billion of rent relief and capital to 2036. It also gave capital spending of about $3 billion a year. The stock fell 4.81% (SPY −0.72%), its worst day since March 2020.
- On 2026-11-04, results for the September quarter beat the estimates, and US sales turned positive in September. The stock rose 6.53% (SPY +1.65%).

## 5. What drives it

1. **Franchisees' sales.** Rent and royalties are shares of franchisees' sales, so comparable sales drive revenue. In the US they rise when checks rise and fall when visits fall. In 2026 visits fell and checks rose.
2. **Price and value.** A news report named high prices among the causes of the fall in US visits in 2026. Value menus bring visits back but cost franchisees margin. The 2026-09-23 plan pays franchisees for part of that cost.
3. **The dollar.** About 61% of revenue in the September quarter came from outside the US, so a strong dollar cuts reported results.
4. **Interest rates and leverage.** McDonald's has about $40 billion of long-term debt and negative book equity. It is a stable payer, so investors compare its dividend yield of about 2.7% with bond yields.
5. **Cash returned to holders.** A $15.0 billion buyback programme runs from 2025, with about $11.2 billion left on 2026-09-30. The share count fell from 710.5 million on 2026-03-31 to 705.8 million on 2026-09-30.
6. **The market.** The beta to SPY is 0.60. In the calm conditions of section 4, the stock earned most of its mean.

**Literature.** Reviews that the project has:

- [Betting against beta](../literature/betting-against-beta.md): low-beta stocks have earned more than the CAPM predicts. `MCD`'s beta is 0.60.
- [Quality minus junk](../literature/quality-minus-junk.md): profitable, stable firms earn more. Its measures that use book equity cannot read `MCD` (section 3).
- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it.
- [Piotroski F-score](../literature/piotroski-f-score.md): its sample is high book-to-market firms. `MCD` has negative book equity and never fits it.

Papers with open issues and no review yet:

- **#1365:** Frazzini and Lamont (2007) report that stocks earn more in the months of their scheduled earnings announcements.
- **#1371:** Hartzmark and Solomon (2013) report that stocks earn more in the months when they are expected to pay a dividend.
- **#1368:** Ikenberry, Lakonishok and Vermaelen (1995) study returns after companies announce share repurchases.

## 6. What the project knows

19 strategies have `MCD` in their universe. None trades it alone, so no verdict below is about `MCD` itself. One is a paper trade, eight are candidates and ten are rejected. Each holds S&P 100 members, as known at the time, and `MCD` is a member for all of `index-history`. The table gives their net results in `backtests/`, against equal weights in the same universe (1/N) where the record has them.

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009 | 22.3% | 0.99 | 0.74 | paper trade |
| `gross-profitability-sp100` | 2010 | 14.0% | 0.76 | 0.71 | candidate |
| `sp100-attention` | 2016 | 16.0% | 0.72 | 0.68 | candidate |
| `pead-sp100-sue` | 2011 | 13.1% | 0.65 | 0.79 | candidate |
| `asset-growth-sp100` | 2010 | 13.1% | 0.64 | 0.71 | candidate |
| `insider-open-market-buyers` | 2008 | 12.8% | 0.63 | 0.76 | candidate |
| `sp100-momentum-12-1` | 2009 | 13.7% | 0.60 | 0.74 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.7% | 0.46 | 0.69 | candidate |
| `graham-defensive-eight` | 2016 | 17.4% | 0.73 | 0.67 | **rejected** |
| `graham-defensive-count` | 2016 | 15.1% | 0.68 | 0.67 | **rejected** |
| `graham-record-yield-momentum` | 2016 | 11.0% | 0.55 | 0.67 | **rejected** |
| `insider-net-buyers` | 2008 | 9.2% | 0.42 | 0.76 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.21 | 0.76 | **rejected** |
| `pead-sp100-next-announcement` | 2011 | 1.0% | 0.09 | 0.78 | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.04 | 0.67 | **rejected** |
| `lazy-prices-sp100` | 2009 | −0.4% | −0.35 | 0.75 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.9% | −0.33 | none | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |
| `sp100-weekly-reversal` | 2008 | −45.0% | −3.59 | none | **rejected** |

- **Rules that read book equity:** the Graham, Piotroski and EPV strategies read fundamentals from `sec-xbrl`. From 2016, `MCD`'s book equity is negative (section 3). Their records do not show how each rule ranked or screened `MCD` then.
- **`pead-sp100-sue`** trades on results dates, which our copy has for `MCD` from 2017. Its surprise needs a December quarter, which `sec-xbrl` gives only as a year.
- **The emotion strategies** (`emotion-<name>-jump-5d` and `-21d`) and the HAR strategies leave `MCD` out. The emotion universe drops the seven tickers of #2007, `MCD` among them, whose GDELT back-fill is tracked apart.

**Portfolios.** Two hold one of these strategies. `equities-quarterly-invvol` holds `graham-defensive` and is a candidate. `equities-daily-four-rules-hrp` holds `pead-sp100-sue` and is **rejected**.

**Earlier draws.** No earlier draw names `MCD`. `draw-1210004403`, this one, is its first research draw. No other restaurant company has a report.

## 7. This quarter

Known events from 2026-12-10 to the end of 2027Q1 (2027-03-31):

- **2026-12-15, dividend paid:** $1.93 a share, declared on 2026-09-17, record and ex-date 2026-12-01.
- **The March dividend:** this report found no declaration. The last March ex-date was 2026-03-03, so one may come in early March 2027.
- **Results for the quarter to December 2026:** this report found no announced date. Estimates from third parties run from 2027-02-03 to 2027-02-10. Last year's came on 2026-02-11, before the market opened. McDonald's may give its outlook for 2027 with them, after the investor day's targets to 2030.
- **The franchisee plan:** the "Make It Golden" programme began on 2026-10-05. The September quarter's US sales were the first sign of the value moves. The December quarter is the first full quarter with them.
- **Management:** the former head of the US business stays as an adviser until early 2027. The chief executive and the finance chief are unchanged.
- **Debt:** McDonald's filed a prospectus supplement for new notes on 2026-11-10. This report did not read it.

**Company risk.** This report found no announced split, merger or spin-off, and no sign of a delisting risk. The notes to the 10-Q, with their legal cases, were not read.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`.

- **Hold the S&P 100 members with results due this month.** At each month's start, hold in equal shares the members whose results came in the same month a year before. `sec-edgar` gives each member's Item 2.02 dates. `MCD`'s come in February, May, August and November each year. In a month with no such member, hold bills. Investors take on news risk at a known date, and demand a premium for it. Source: Frazzini and Lamont (2007, #1365). Our copy of the dates starts in 2017, so the test is short. Refuted if the held stocks' mean excess return over 1/N in the S&P 100 is not positive after costs. Also refuted if the DSR is under 0.95. `data_through: 2026-12-09`.
- **Hold the S&P 100 members due to go ex-dividend this month.** At each month's start, hold in equal shares the members that went ex-dividend in the same month a year before. For `MCD`, those months are March, June, September and December. Investors who want income buy before the dividend and push prices up. Source: Hartzmark and Solomon (2013, #1371). The rule needs only `yahoo-finance` dividends. Refuted if the mean excess return over 1/N in the S&P 100 is not positive after costs. Also refuted if the excess comes all from the dividend itself and not from the price. `data_through: 2026-12-09`.
- **Hold the S&P 100 members whose share count fell most.** Each quarter, rank members by the change in `sec-xbrl` shares outstanding over four quarters, as known then. Hold the fifth whose count fell most, in equal shares, for a quarter. Firms that buy back steadily, like McDonald's, signal that they think their stock is cheap, and the market is slow to believe them. Source: Ikenberry, Lakonishok and Vermaelen (1995, #1368). Share counts are clean where book equity is not (section 3). Refuted if the net Sharpe ratio does not beat 1/N in the S&P 100, or if the DSR is under 0.95. `data_through: 2026-12-09`.
