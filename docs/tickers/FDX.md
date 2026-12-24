---
ticker: FDX
written: 2026-12-09T05:40:00Z
quarter: 2026Q4
data_through: 2026-12-08
driver: ""
summary: >-
  The stock of FedEx, a US carrier of parcels and air freight. Our copy has daily bars
  from 1978, but the store shows the FedEx Freight spin-off of 2026-06-01 as a false
  split. A growth rate that crosses that date compares two different companies. No
  strategy trades it alone.
sources:
  - https://www.sec.gov/Archives/edgar/data/1048911/000104891126000128/fdx-earningsreleasety2026q3.htm
  - https://www.sec.gov/Archives/edgar/data/1048911/000104891126000131/fdx-20260930.htm
  - https://www.sec.gov/Archives/edgar/data/1048911/000104891126000108/fedexrecastexhibit991.htm
  - https://www.sec.gov/Archives/edgar/data/1048911/000110465926134827/tm2631206d1_8k.htm
  - https://www.sec.gov/Archives/edgar/data/1048911/000110465926118604/tm2628225d1_8k.htm
  - https://www.sec.gov/Archives/edgar/data/1048911/000110465926124508/tm2629226d1_8k.htm
  - https://www.sec.gov/Archives/edgar/data/1048911/000110465926082672/tm2620197d1_8k.htm
  - https://data.sec.gov/submissions/CIK0001048911.json
  - https://www.nasdaq.com/press-release/fedex-completes-spin-fedex-freight-2026-06-01
  - https://www.ccjdigital.com/business/article/15826430/fedex-completes-freight-spinoff
  - https://www.bloomberg.com/news/articles/2022-09-15/fedex-pulls-annual-forecast-as-preliminary-results-disappoint
  - https://www.cnbc.com/2022/06/14/fedex-raises-dividend-by-over-50percent-adds-two-directors-to-board.html
  - https://www.kiplinger.com/investing/stocks/fedex-stock-soars-on-big-earnings-beat-what-to-know
  - https://ca.investing.com/equities/fedex-corp-earnings
  - "Cohen, L., & Frazzini, A. (2008). Economic Links and Predictable Returns. Journal of Finance, 63(4), 1977-2011."
---

## 1. What it is

`FDX` is the common stock of FedEx Corporation, a US carrier of parcels and air freight. It trades on the NYSE. The 10-Q gives 234,199,353 shares on 2026-10-26. At the close of $308.09 on 2026-12-08, that count is worth about $72.2 billion.

**Two changes in 2026.** These change what the symbol is, so read them before any number below.

- **The FedEx Freight spin-off, 2026-06-01.** FedEx put its trucking business (less-than-truckload freight) into a new company, FedEx Freight (`FDXF` on the NYSE). Holders of record on 2026-05-15 received one `FDXF` share for every two `FDX` shares. FedEx gave out 80.1% of FedEx Freight and kept 19.9%. Search extracts say that FedEx plans to dispose of that stake within 24 months. The stake was worth $3.3 billion on 2026-09-30, after a loss of $1.2 billion in the quarter. FedEx Freight paid FedEx a dividend of about $4.1 billion. FedEx used it, with cash, to buy back about $4.9 billion of its own bonds.
- **A new fiscal year.** The fiscal year ended on 31 May. From 2026-06-01 it ends on 31 December. FedEx reports the seven months from June to December 2026 as a transition period. Calendar 2027 is its first full year on the new basis. FedEx also sold FedEx Supply Chain to CMA CGM for about $1.4 billion on 2026-10-01.

**Business.** After the spin-off, FedEx has two segments. The table gives the quarter to 2026-09-30, from continuing operations.

| Segment, quarter to 2026-09-30 | Revenue | Change from a year before | Operating income | Margin |
| --- | ---: | ---: | ---: | ---: |
| Express U.S. Domestic | $14.71 billion | +10% | $946 million | 6.4% |
| Express International | $7.47 billion | +17% | $220 million | 2.9% |
| Corporate, other and eliminations | $0.68 billion | 0% | −$99 million | — |
| **Total** | **$22.86 billion** | **+12%** | **$1.07 billion** | **4.7%** |

Diluted earnings per share were $1.21 under GAAP and $3.74 on the company's adjusted measure, against $2.73 and $2.93 a year before. The loss on the Freight stake ($5.18 a share) made most of the difference. A gain on the bonds bought back went the other way.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 1.75 million shares, or $522 million. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $308.09 a share, $0.005 is about 0.16 basis points. The registry has no quoted spread for `FDX`, so the harness estimates one from daily ranges. The model's default borrow fee is 0.20% a year. FedEx also has euro bonds listed on the NYSE (`FDX 27`, `FDX 29A` and others). They are not this stock.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate. FedEx described the spin-off as tax free.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE). The dividend has been $1.22 a quarter since the spin-off, against $1.45 before it. That is $4.88 a year, about 1.6% at $308.09.

## 2. Who runs it

Not yet researched, see #2434. The next renewal of this report fills in this section.

## 3. The data

The price source is `yahoo-finance`, symbol `FDX`: 12,266 daily bars from 1978-04-12 to 2026-12-08. Four more datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, splits and dividends | No quotes, and no delisted companies |
| `sec-edgar` | Events from filings, such as earnings releases (8-K Item 2.02) | For FedEx, our copy has Item 2.02 events only from 2026-06-23 |
| `sec-xbrl` | Fundamentals as filed, with each restatement | Starts in 2008, and the fiscal-year change mixes quarter ends |
| `index-history` | S&P 100 membership | Starts in December 2008, and can lag the index by weeks |
| `sec-insiders` | Daily sums of insider trades on Form 4 | Drops each insider's own history |

- **Gaps:** none is longer than 7 days. The longest is from 2001-09-10 to 2001-09-17, when the US exchanges closed after the attacks of 11 September.
- **The store shows the spin-off as a split.** It has a split of 1.241 on 2026-06-01, the day of the spin-off. It is not a split: FedEx divided no share. The factor keeps the total return close to what a holder earned, with the `FDXF` shares included. But the store divides each price and dividend before that date by 1.241. So the store shows the old dividend of $1.45 as $1.168, and the close of the last 252 bars' low, on 2025-12-09, as $221.70. A rule that reads share counts sees a false split. A rule that reads dividend growth sees a dividend that went up from $1.168 to $1.22, when FedEx in fact cut it from $1.45.
- **Other splits:** five, each two for one, from 1978-09-26 to 1999-05-07.
- **Dividends:** the store has 98, the first on 2002-06-13.
- **Earnings events:** `sec-edgar` has Item 2.02 events on 2026-06-23, 2026-07-21 and 2026-10-28 (two filings). The one on 2026-07-21 recast past results for the spin-off and the new segments, and is not a quarterly report. The store has no earlier Item 2.02 event for FedEx. So a rule that trades on results dates cannot use this copy for FedEx before mid-2026. The other events are Form 25 notices for bonds that left the exchange, which are not about the stock.
- **The fiscal-year change in `sec-xbrl`:** the quarterly diluted EPS series has quarters to 2025-11-30 and 2026-02-28, then one to 2026-09-30. It also has a recast quarter to 2025-09-30, filed on 2026-10-28, beside the old quarter to 2025-08-31. The annual revenue to 2026-05-31 ($94.7 billion) includes FedEx Freight. A growth rate that crosses 2026-06-01 compares two different companies, as with `HPQ` in 2015.
- **Index membership:** `index-history` shows `FDX` in the S&P 100 from its first page (2008-12-02) to now, with no change.
- **Timing:** FedEx releases results after the close, so the next session shows the reaction.
- **Survivorship:** `FDX` is in the registry because it is an S&P 100 member. Members that were bought or failed are often missing.

**What our copy cannot show, and better sources:**

- **`FDXF` prices** (free, high): the registry has no ticker for FedEx Freight. A holder of `FDX` before June 2026 now holds both. The 19.9% stake also ties FedEx's reported earnings to `FDXF`'s price until FedEx sells it.
- **Earlier results dates** (SEC EDGAR full-text search or the company's releases, free, high): the project's earnings rules need the dates that our copy is missing.
- **Parcel volumes and prices** (FedEx's statistical books, free, medium): average daily packages and revenue per package, by segment.
- **Analysts' consensus** (paid, medium): the project's earnings surprise is a proxy from past earnings.
- **Fuel prices** (FRED, free, medium): jet fuel and diesel drive surcharges and costs. The registry has oil series, not jet fuel.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py FDX` through 2026-12-08. They describe the past and test nothing.

- **Return and risk:** the stock returned 13.67% a year, at a volatility of 33.72%. Its Sharpe ratio over bills was 0.42 ± 0.14.
- **Largest loss:** 71.31%, from 2007-02-23 to 2009-03-09. The recovery took 1,655 days from that low, into 2013.
- **Shape:** the skew is 0.04 and the kurtosis 8.69, against 3 for a normal distribution. The tail exponents are 2.82 ± 0.11 for losses and 2.77 ± 0.11 for gains. Both tails are heavy, and about equally so.
- **Autocorrelation:** returns show little at lags 1, 5 and 21 (0.038, −0.005 and 0.002, standard error 0.009). The value at lag 1 is about four standard errors from zero, but it is small. Absolute returns show more (0.172, 0.129 and 0.092), so volatility clusters.
- **Calendar:** Thursday has the highest daily mean (+0.154% ± 0.044%) and Monday the lowest (−0.010% ± 0.046%). November has the highest monthly mean (+0.205% ± 0.067%) and April the lowest (−0.001% ± 0.065%). These are the extremes of 17 means, so some large values are expected by chance.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. The daily mean was +0.125% ± 0.030% in condition 1, and from +0.032% to +0.048% in the other three, with standard errors of 0.037% to 0.066%. The daily standard deviation rose from 1.642% to 2.389%.
- **Benchmarks:** the correlation with SPY is 0.565, with a beta of 0.97 ± 0.02. With AGG it is −0.059, with GLD −0.005 and with BTC-USD 0.119.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst and the ten best days of the series. The events happened at the same time as the moves. The report did not test that they caused them. "Not checked" means that this report read no source for that day.

| Date | FDX | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2022-09-16 | −21.40% | −0.76% | FedEx withdrew its forecast the evening before, on a fall in world demand (search extract). The largest one-day fall since at least 1980. UPS fell 6.8% the same day. |
| 1987-10-19 | −16.40% | no data | The crash of October 1987 |
| 2024-09-20 | −15.23% | −0.17% | Not checked |
| 2020-03-16 | −15.14% | −10.94% | The Covid crash |
| 2008-12-09 | −14.48% | −1.65% | Not checked |
| 2002-06-25 | −14.32% | −2.24% | Not checked |
| 2019-09-18 | −12.92% | +0.06% | Not checked |
| 2020-03-12 | −12.62% | −9.57% | The Covid crash |
| 1978-10-26 | −12.50% | no data | Not checked |
| 1999-09-16 | −12.45% | +0.39% | Not checked |
| 2024-06-26 | +15.53% | +0.12% | The day after results for the year to May 2024. Earnings were above the estimates, with a forecast of $20 to $22 a share for fiscal 2025 (search extract). |
| 1978-11-01 | +15.00% | no data | Not checked |
| 1986-09-29 | +14.86% | no data | Not checked |
| 2022-06-14 | +14.41% | −0.30% | FedEx raised the dividend by 53%, to $1.15, and added two directors in an agreement with D. E. Shaw (search extract) |
| 1993-07-14 | +13.87% | +0.35% | Not checked |
| 2020-03-19 | +12.04% | +0.21% | Not checked |
| 2016-03-17 | +11.83% | +0.63% | Not checked |
| 2020-07-01 | +11.72% | +0.70% | Not checked |
| 2002-09-19 | +11.59% | −2.59% | Not checked |
| 2000-01-06 | +11.34% | −1.61% | Not checked |

Many of the dates fall in the second half of June, September, December and March. Those were the weeks of FedEx's results under the old fiscal year, but this report did not check each one. Most of these moves were much larger than SPY's on the same day, so they were about the company and not the market. The 2026 results moved the stock less: −3.51% on 2026-06-23 (SPY −1.45%), and +1.06% on the session after 2026-10-28.

The total return was +5.1% in 2025, and +33.9% in 2026 through 2026-12-08. The store divides the prices before the spin-off by 1.241. On that basis, the low of the last 252 bars was $221.70 on 2025-12-09. The high was $339.35 on 2026-08-13.

## 5. What drives it

1. **Parcel volume and price.** Package yields and volumes rose in the September quarter in both segments. FedEx raises its US parcel rates by an average of 5.9% from 2027-01-04.
2. **Costs.** FedEx expects $1.0 billion of structural cost cuts by the end of calendar 2026 from Network 2.0 and its One FedEx programme. Against them are higher rates for purchased transport, higher wages, and a new contract for the pilots of Federal Express from 2026-06-29.
3. **World trade.** Express International depends on exports. The September quarter release names the cost of changes to trade policy. After the Supreme Court struck down the IEEPA tariffs on 2026-02-20, FedEx held about $2.7 billion of tariff refunds for its customers on 2026-09-30. That cash is not FedEx's.
4. **The economy.** FedEx carries goods between businesses, so its volumes fall early in a slowdown. In September 2022 its warning came before most of the market's (section 4). The beta to SPY is 0.97.
5. **Cash returned to holders.** FedEx bought back about 6.3 million shares for $2.0 billion from June to September 2026, with $4.3 billion left in its authorisation. It plans capital spending of $3.9 billion in calendar 2026, about $1.0 billion of it on aircraft.
6. **The Freight stake.** Until FedEx disposes of it, each change in `FDXF`'s price goes through FedEx's GAAP earnings. The company's outlook for calendar 2026 shows the size: $35.30 to $35.90 a share under GAAP, against $18.00 to $18.60 adjusted.

**Literature.** Reviews that the project has:

- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it.
- [Restructuring through Spinoffs](../literature/spinoff-returns.md): the returns of spun-off firms and their parents. `FDX` is the parent of `FDXF`.
- [Simple pairs trading](../literature/simple-pairs-trading.md): its table has pairs within the transport industry, at 0.50% a month over the full sample.
- [Evidence-based technical analysis](../literature/evidence-based-technical-analysis.md): one of its rules is a 91-day breakout on the Dow Transports.

Papers with open issues and no review yet:

- **#2320:** Cohen and Frazzini (2008) report that prices are slow to include news about a firm's economic links. FedEx's warnings are news about its customers and its rival.
- **#2197** and **#2196:** Desai and Jain (1999) on firms after spin-offs, and Abarbanell, Bushee and Raedy (2003) on price pressure from funds around spin-offs.
- **#1368:** Ikenberry, Lakonishok and Vermaelen (1995) study returns after companies announce share repurchases.

## 6. What the project knows

31 strategies have `FDX` in their universe. None trades it alone, so no verdict below is about `FDX` itself. Six are candidates and 25 are rejected.

**`FDX` is in the S&P 100 for all of `index-history`.** So the 17 strategies that hold only members, as known at the time, could hold it on any date. The table gives their net results in `backtests/`, against equal weights in the same universe (1/N) where the record has them.

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `gross-profitability-sp100` | 2010 | 13.8% | 0.75 | 0.66 | candidate |
| `greenwald-epv-sp100` | 2011 | 15.9% | 0.61 | 0.64 | candidate |
| `asset-growth-sp100` | 2010 | 12.1% | 0.60 | 0.66 | candidate |
| `insider-open-market-buyers` | 2008 | 11.4% | 0.57 | 0.71 | candidate |
| `pead-sp100-sue` | 2011 | 10.7% | 0.54 | 0.74 | candidate |
| `sp100-momentum-12-1` | 2009 | 11.9% | 0.53 | 0.69 | candidate |
| `graham-defensive-eight` | 2016 | 15.0% | 0.65 | 0.61 | **rejected** |
| `graham-defensive-count` | 2016 | 13.1% | 0.60 | 0.61 | **rejected** |
| `graham-record-yield-momentum` | 2016 | 10.2% | 0.50 | 0.61 | **rejected** |
| `insider-net-buyers` | 2008 | 7.1% | 0.34 | 0.71 | **rejected** |
| `graham-defensive` | 2016 | 5.8% | 0.26 | 0.61 | **rejected** |
| `sp100-attention` | 2016 | 0.9% | 0.02 | 0.62 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | −0.4% | −0.02 | 0.71 | **rejected** |
| `har-vol-managed-open` | 2024 | 2.8% | −0.11 | none | **rejected** |
| `har-news-vol-managed-open` | 2024 | 2.4% | −0.15 | none | **rejected** |
| `lazy-prices-sp100` | 2009 | −1.6% | −0.60 | 0.71 | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |

- **The candidates:** only `gross-profitability-sp100` has a higher Sharpe ratio than 1/N.
- **Rules that read fundamentals or dividends:** the Graham, Piotroski, asset-growth and EPV strategies read FedEx's figures across the spin-off. They also read across the fiscal-year change of section 3. Their records do not show if that changed what they held.
- **`pead-sp100-sue`** trades on results dates. For FedEx, our copy of those dates starts only in June 2026.
- **The emotion strategies:** the other 14 are `emotion-<name>-jump-5d` and `emotion-<name>-jump-21d`, for anger, anticipation, disgust, fear, joy, sadness and surprise. They trade jumps in the emotion of a stock's news, from 2023, with no membership test. All are **rejected**, with net Sharpe ratios from −4.70 to +0.23.

**Portfolios.** Two hold one of these strategies. `equities-quarterly-invvol` holds `graham-defensive` and is a candidate. `equities-daily-four-rules-hrp` holds `pead-sp100-sue` and is **rejected**.

**Earlier draws.** No earlier draw names `FDX`. `draw-1209044652`, this one, is its first research draw. `UPS`, its rival, is in the registry and in the same 31 universes. It has no report.

## 7. This quarter

Known events from 2026-12-09 to the end of 2027Q1 (2027-03-31):

- **The December dividend:** this report found no declaration. The last was $1.22 a share, declared on 2026-08-21 with a record date of 2026-09-14. Last year's December dividend went ex on 2025-12-15, so one may come in mid-December. The store's next bar would show it.
- **2026-11-30, new finance chief:** Jamere Jackson, from AutoZone, took over from the interim chief financial officer, Claude Russ.
- **2027-01-04, rate increase:** US parcel rates go up by an average of 5.9%.
- **2027-01-06, bond redemption:** FedEx redeems all €1.25 billion of its 1.625% notes due 2027 (`FDX 27`).
- **Results for the quarter to December 2026, and for the transition period:** this report found no announced date. Under the old fiscal year, results came in mid-December. Under the new one, the quarter ends on 2026-12-31. Investing.com lists 2027-02-02 (search extract). One site lists 2026-12-16 for a "Q2 2027" report, which looks like the old calendar. FedEx files a transition report on Form 10-K for June to December 2026. The outlook for calendar 2026 is $18.00 to $18.60 a share adjusted.
- **The Freight stake:** FedEx can sell or give out its 19.9% of `FDXF` at any time within the 24 months from June 2026. This report found no date.
- **Annual meeting:** the new director's term ends at the 2027 meeting. This report found no date. Under the old fiscal year, the meeting was in late September.

**Company risk.** This report found no announced split, merger or further spin-off, and no sign of a delisting risk. The notes to the 10-Q, with their legal cases, were not read.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`.

- **Follow a carrier's results into its rival.** Take the session after FedEx or UPS releases results. If the reporting stock beats SPY by more than 5%, hold the other carrier long for the next 21 sessions. If it trails SPY by more than 5%, hold the other carrier short. Otherwise hold bills. A carrier's results carry news about the parcel market that its rival may take weeks to price. Source: Cohen and Frazzini (2008, #2320), and the 2022-09-16 fall in section 4. Their links run from customers to suppliers, and this rule uses rivals, so it is an extension and not a replication. It needs results dates before 2026, which our `sec-edgar` copy lacks for FedEx (section 3). Refuted if the rival's mean excess return over SPY in the 21 sessions is not positive after costs. Also refuted if it has the other sign for the two carriers. `data_through: 2026-12-08`.
- **Hold parents for a year after a spin-off.** Buy each S&P 100 member at the first close after its 8-K Item 2.01 for a spin-off. Hold it for 252 sessions in equal shares. Funds that do not want the parent's new shape may sell it, and the parent's own business is now simpler to value. Source: [Restructuring through Spinoffs](../literature/spinoff-returns.md), and Desai and Jain (1999, #2197). `FDX` (2026), `HPQ` (2015) and others give the events. Refuted if the mean excess return over SPY is not positive after costs. The parents are survivors, which biases the result upward. So the test must say how many members it lost. `data_through: 2026-12-08`.
- **Trade the spread of FedEx and UPS.** Over each 12 months, scale the two total-return series to start at 1. In the next 6 months, open a position when the spread moves more than two standard deviations from its formation mean. Go long the cheaper and short the dearer. Close it when the spread crosses zero. Source: [Simple pairs trading](../literature/simple-pairs-trading.md). Its transport pairs earned 0.50% a month over its full sample. One pair is too few, so the test should add the other S&P 100 pairs in transport and industrials. The spin-off breaks the series on 2026-06-01. So the test must close any position open at that date. Refuted if the net return a year does not beat bills after costs and borrow fees, or if it fails StepM. `data_through: 2026-12-08`.
