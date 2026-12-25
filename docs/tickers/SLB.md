---
ticker: SLB
written: 2026-12-12T09:30:00Z
quarter: 2026Q4
data_through: 2026-12-11
driver: ""
summary: >-
  The common stock of SLB, formerly Schlumberger, an oilfield service company that sells drilling, evaluation and production services and equipment to oil
  and gas producers. Our copy has daily bars from 1981, the text of its 10-K and 10-Q filings,
  and insiders' trades from 2006, but its results releases start only in October 2025 and
  several of its fundamentals stop years ago. The stock moves with oil producers' spending
  more than with the oil price from day to day, and it is still far below its high of
  June 2014.
sources:
  - "Registry dataset yahoo-finance, series SLB (daily bars, 1981-12-31 to 2026-12-11), and series CL=F, HAL, XOM and SPY"
  - "Registry dataset sec-text, the 10-K for 2025 of CIK 87347, accepted 2026-01-23 (accession 0001193125-26-021017): Item 1, Information About Our Executive Officers, Item 5, and the signatures"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-09-30 of CIK 87347, accepted 2026-10-28 (accession 0001193125-26-435577)"
  - "Registry dataset sec-text, the 10-K for 2024 of CIK 87347, accepted 2025-01-22 (accession 0000950170-25-007638)"
  - "Registry dataset sec-text, the 10-K for 2023 of CIK 87347, accepted 2024-01-24 (accession 0000950170-24-006884): the signatures"
  - "Registry dataset sec-text, the 10-K for 2022 of CIK 87347, accepted 2023-01-25 (accession 0001564590-23-000762): the signatures"
  - "Registry dataset sec-text, the 10-K for 2020 of CIK 87347, accepted 2021-01-27 (accession 0001564590-21-002477): executive officers"
  - "Registry dataset sec-text, the 10-K for 2019 of CIK 87347, accepted 2020-01-22 (accession 0001564590-20-001578): executive officers"
  - "Registry dataset sec-text, the 10-K for 2018 of CIK 87347, accepted 2019-01-23 (accession 0001564590-19-000928): executive officers"
  - "Registry dataset sec-edgar, series 87347 (name changes, 8-K Item 2.01 and Item 2.02, 2002-08-09 to 2026-10-23)"
  - "Registry dataset sec-insiders, series 87347 (Form 4 daily sums, 2006-01-11 to 2026-12-02)"
  - "Registry dataset sec-xbrl, series 87347.* (revenue, net_income, eps_diluted_q, shares_outstanding, long_term_debt, equity, cash, cogs and others)"
  - "Registry dataset index-history, series sp100.SLB"
  - "Registry dataset gdelt, series SLB@hourly and _all@hourly"
  - "Driesprong, G., Jacobsen, B., & Maat, B. (2008). Striking oil: Another puzzle? Journal of Financial Economics, 89(2), 307-327."
  - "Lakonishok, J., & Lee, I. (2001). Are insider trades informative? Review of Financial Studies, 14(1), 79-111."
---

## 1. What it is

`SLB` is the common stock of SLB Limited (SLB N.V.), the listed parent of the SLB companies. The 10-K for 2025 says that the company, "formerly known as Schlumberger", was founded in 1926. It is incorporated in Curaçao, and it has executive offices in Paris, Houston and The Hague. It changed its brand name to SLB in 2022, and the legal name of its parent in 2025. `sec-edgar` records name changes on 2002-08-09, 2016-10-03 and 2025-09-12. The stock trades on the New York Stock Exchange (`registry/tickers/SLB.yaml`). `sec-xbrl` gives 1,476,029,613 shares outstanding at 2026-09-30. At the close of $44.11 on 2026-12-11, that count is worth about $65 billion.

**Business.** All facts in this part come from the 10-K for 2025 or the 10-Q for the quarter to 2026-09-30, unless the text names another source.

- SLB sells technology and services to companies that explore for and produce oil and gas. It works in more than 100 countries, with about 109,000 people (the 10-K).
- It reports four divisions and a group of other businesses. In the first nine months of 2026, their revenues were:

| Division | What it sells | Revenue, nine months to 2026-09-30 | Change from a year before |
| --- | --- | ---: | ---: |
| Digital | Software platforms, digital operations, exploration data | $2.0 billion | +11% |
| Reservoir Performance | Evaluation, stimulation and intervention of wells | $4.8 billion | −6% |
| Well Construction | Drilling services, measurements and fluids | $8.4 billion | −5% |
| Production Systems | Completions, artificial lift, production chemicals, subsea equipment (SLB OneSubsea) | $11.3 billion | +22% |
| All Other | Data Center Solutions, Asset Performance Solutions (APS), carbon capture | $1.5 billion | −$50 million |
| **Total** | | **$27.1 billion** | **+5%** |

- SLB bought ChampionX Corporation, a maker of production chemicals and artificial lift systems, in an all-stock deal in July 2025. It issued 141 million shares, valued at $4.9 billion (the 10-K). `sec-edgar` records the 8-K Item 2.01 on 2025-07-16. Without ChampionX, revenue in the first nine months of 2026 fell 4% from a year before. Revenue in the Middle East fell 16%, or $1.1 billion, "due to operational disruptions related to the conflict in the region" (the 10-Q).
- On 2026-08-31, SLB agreed to buy Kelvion, a maker of heat exchangers and thermal management systems. The price is about $3.4 billion in cash and $0.7 billion of assumed debt. The 10-Q says the deal strengthens Data Center Solutions, and that it is expected to close in the first half of 2027.
- `sec-xbrl` gives revenue of $36.29 billion in 2024 and $35.71 billion in 2025, and net income of $4.46 billion and $3.37 billion. Diluted earnings per share were $0.50, $0.52 and $0.49 in the first three quarters of 2026. Long-term debt was $11.15 billion and equity $26.05 billion at 2026-09-30.
- Cash and short-term investments were $3.6 billion at 2026-09-30. SLB had $5.0 billion of committed bank facilities, all unused (the 10-Q).

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 13.2 million shares, or about $669 million (`yahoo-finance`). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $44.11 a share, that is about 1.1 basis points, more than for higher-priced stocks such as `EMR`. The registry gives `SLB` a quoted spread of 9.13 bp from 2013 (`registry/tickers/SLB.yaml`). The 10-K gives 21,139 holders of record at 2025-12-31.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** `registry/tickers/SLB.yaml` names no `dividend_source`, so `open_familyoffice/withholding/` treats a USD ticker's dividends as US dividends. It withholds at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE). But SLB is incorporated in Curaçao (the 10-K). This report read no source on the tax that applies to its dividends, so the model's rates may be wrong for `SLB`. In January 2026, SLB raised its quarterly dividend by 3.5%, from $0.285 to $0.295 a share (the 10-Q). That is $1.18 a year, about 2.7% at $44.11.

## 2. Who runs it

Each role and earlier job below comes from the 10-K for 2025, accepted 2026-01-23, unless the text names an earlier 10-K. Its table is "Information About Our Executive Officers". The chair comes from the 10-K's signatures. Our copy of `sec-edgar` has no 8-K Item 5.02 events for SLB, and this report read no proxy statement. So it gives no pay and no exact date for a change of chair.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| Chief executive and director | Olivier Le Peuch | August 2019 | Promoted. Chief operating officer from February 2019 |
| Executive vice president and chief financial officer | Stephane Biguet | January 2020 | Promoted. Vice president of finance from December 2017 |
| Chair of the board | James Hackett | Between 2023-01-25 and 2024-01-24 | Not given in our sources |

**Olivier Le Peuch** (62 in the 10-K) became chief executive and a director in August 2019. The 10-K for 2019 gives his earlier jobs. He was president of Completions from October 2014 to January 2017, and president of the Cameron Group from February 2017 to May 2018. He was executive vice president of Reservoir and Infrastructure from May 2018 to February 2019. He was chief operating officer from February to July 2019. He followed Paal Kibsgaard, whom the 10-K for 2018 names as chief executive from August 2011 and chair from April 2015. The stock fell 43.8% in 2020, his first full year, and rose 39.6% in 2021 and 81.2% in 2022 (section 4). A history written today knows how those years ended (*Hindsight caution*). This report read no source that names a restatement, an enforcement action or a lawsuit against him.

**Stephane Biguet** (57) became chief financial officer in January 2020. The 10-K for 2020 gives his earlier jobs. He was controller from November 2013 to December 2016, and treasurer from December 2016 to November 2017. He was vice president of finance from December 2017. He followed Simon Ayat, whom the 10-K for 2019 names as chief financial officer from March 2007.

**James Hackett** is the chair of the board. The signatures of the 10-K for 2022, accepted 2023-01-25, name Mark G. Papa as chair. Those of the 10-K for 2023, accepted 2024-01-24, and of each 10-K since, name Hackett. The 10-K for 2025 lists him among the directors as "President, Tessellation Services". This report read no source on his earlier jobs.

**Other officers** in the 10-K for 2025:

- Abdellah Merad, executive vice president of Core Services and Equipment from April 2022.
- Demosthenis Pafitis, chief technology officer from February 2020.
- Dianne Ralston, chief legal officer from December 2020 and secretary from April 2021. The 10-K for 2024 says she was chief legal officer of TechnipFMC from 2017 to 2020, so she was hired from outside.
- Steve Gassen, executive vice president of Geographies from May 2025. The 10-K for 2024 named Khaled Al Mogharbel in that job, from July 2020.
- Agnieszka Kmieciak, chief people officer from August 2025, hired from outside. She was at TotalEnergies from 2021 to 2024, and at TechnipFMC before.
- Howard Guild, chief accounting officer from July 2005.

**Insiders' trades.** Our copy of `sec-insiders` holds daily sums of Form 4 filings, not names. So this report can't say for certain which person bought or sold. The sums from 2006 to 2026-12-02:

- Insiders sold every year. Sales were $193.5 million in 2006 and fell to $2.3 million in 2020. They were $27.9 million in 2023, $27.7 million in 2024, $21.7 million in 2025 and $27.3 million in 2026 to 2026-12-02, on 18 days.
- From 2026-01-28, one filer who is both an officer and a director sold 25,000 shares in most months, under a Rule 10b5-1 plan. The 10-K for 2025 names one person who is both an executive officer and a director: Le Peuch. So these sales are probably his. This report did not check the filings.
- The largest day of 2026 was 2026-01-27: $7.80 million, in 8 filings by 7 officers and 2 directors, none under a plan. It came two sessions after the results day of 2026-01-23.
- Open-market buys were small and rare. The largest years were 2018 ($3.04 million on five days, in a year when the stock fell 44.7%) and 2015 ($1.63 million). In 2020 there were five days of buys, for $0.95 million. Since 2021 there were only $44,637 on 2022-01-21 and $5,038 on 2023-10-26.

## 3. The data

The price source is `yahoo-finance`, symbol `SLB`: 11,328 daily bars from 1981-12-31 to 2026-12-11. Five more datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, adjusted for splits and dividends | No quotes |
| `sec-edgar` | Name changes and 8-K events | Item 2.02 results only from 2025-10-17 (below) |
| `sec-xbrl` | Fundamentals as filed | Several fields stop years ago (below) |
| `sec-text` | The text of SLB's 10-K and 10-Q filings, from 2002 to 2026-10-28, with measures for 98 of them | No 8-K or proxy text |
| `sec-insiders` | Daily sums of insiders' Form 4 trades | No names, so no person's history |
| `index-history` | S&P 100 membership | A member from 2008-12-02 to 2021-03-22 in our copy |
| `gdelt` | News mentions and emotions | Very thin: 47 mentions since 2023 (below) |

- **Results releases start late.** `sec-edgar` holds five Item 2.02 8-Ks for SLB: 2025-10-17, 2026-01-23, 2026-04-24, 2026-07-24 and 2026-10-23. EMR's copy goes back to 2014. So a rule that reads `8-K 2.02` sees no SLB results before October 2025. Each of the five was accepted between 11:00 and 12:10 UTC, before the open, so `8-K 2.02 close` gives the same day's session. That agrees with the price: the moves came on the filing days (section 7).
- **Fundamentals that stop.** In `sec-xbrl`, `cash` stops at 2015-09-30, `short_term_debt` at 2016-12-31, `cogs` at 2017-12-31 and `operating_income` at 2023-12-31. `dividends_per_share` holds only 2007 to 2010. A rule that takes the latest value reads these old values. `cash` is the fault of #2782, a change of tag. `cogs` for service companies is #1886, which names HAL, a peer of SLB. So `gross-profitability-sp100` and `piotroski-f-score-sp100` read a cost from 2017 for `SLB` until it left the index in 2021, and `greenwald-epv-sp100` reads cash from 2015.
- **Index membership.** `index-history` holds two records for `SLB`: a member on 2008-12-02, and not a member from 2021-03-22. This report did not check the date against the index provider. So the strategies that hold S&P 100 members as known at the time hold `SLB` only from 2008 to March 2021 (section 6).
- **News.** `registry/datasets/gdelt.yaml` gives no alias for `SLB`. So `gdelt` counts an article only when an organisation in it, cleaned, equals `slb`. Articles that name "Schlumberger" are not counted. The series has 47 mentions in all, from 2023Q3 to 2026-11-07.
- **Splits and dividends:** the store's adjusted close carries them. This report did not check the split factors against the company's records. The close of $13.97 on 1981-12-31 has an adjusted close of $4.88.
- **Gaps:** none longer than 7 days. The longest is from 2001-09-10 to 2001-09-17, when the US exchanges closed.
- **Survivorship:** `SLB` is in the registry because it is in the S&P 100 universe of the project's strategies.

**What our copy cannot show, and better sources:**

- **Results releases before October 2025** (EDGAR 8-K Item 2.02 or the company's releases, free, high): the results-day rules see no SLB results before then.
- **Fundamentals under newer tags** (EDGAR XBRL, free, high): `cash` (#2782) and `cogs` (#1886).
- **Oilfield activity** (rig counts, free, high): drilling activity drives Well Construction and Reservoir Performance. No registered dataset holds it.
- **Producers' spending plans** (company filings, free, medium): SLB's revenue follows its customers' capital spending (the 10-K's risk factors).
- **Names on Form 4** (`sec-insiders`' source files, free, medium): to give each officer's trades and check the planned sales of section 2.
- **News under the old name** (an alias `schlumberger` in `gdelt`, free, medium): most of the stock's history is under that name.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py SLB` through 2026-12-11, unless the text says this report computed them from `yahoo-finance`. They describe the past and test nothing.

- **Return and risk:** the stock returned 5.01% a year, at a volatility of 36.10%. Its Sharpe ratio over bills was 0.21 ± 0.15.
- **Largest loss:** 87.64%, from the high close of $117.95 on 2014-06-30 to $12.05 on 2020-03-18. It has not recovered: the close on 2026-12-11 is $44.11.
- **Shape:** the skew is −0.12 and the kurtosis 10.29, against 3 for a normal distribution. The tail exponents are 2.99 ± 0.13 for losses and 3.07 ± 0.13 for gains, so both tails are heavy.
- **Autocorrelation:** returns show a little at lags 1 and 5 (−0.023 each, standard error 0.009), and none at lag 21. Absolute returns show much (0.208, 0.206 and 0.152), so volatility clusters.
- **Calendar:** Friday has the highest daily mean (+0.098% ± 0.046%) and Monday the lowest (−0.006% ± 0.054%). April has the highest monthly mean (+0.198% ± 0.075%) and September the lowest (−0.085% ± 0.072%). These are the extremes of 17 means, so chance alone gives some large values.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. The daily mean was +0.114% ± 0.036% in condition 1, +0.052% ± 0.044% in condition 2, −0.081% ± 0.068% in condition 3 and +0.022% ± 0.059% in condition 4. The daily standard deviation rose from 1.97% to 2.61%.
- **Benchmarks:** the correlation with SPY is 0.522, with a beta of 1.05 ± 0.03. With AGG it is −0.055, with GLD 0.144 (beta 0.30 ± 0.05), and with BTC-USD 0.121.
- **Peers and oil** (computed by this report from daily returns): the correlation with `HAL`, another oilfield service company, is 0.761 from 1982, and 0.752 in 2026. With `XOM`, a producer, it is 0.627 from 1982. With crude oil futures (`CL`, from 2000) it is 0.440. In 2026 it was 0.009 over 238 days: the stock did not move with oil from day to day this year.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst and the ten best days of the series. The oil column is `CL`'s return on the same day, where our copy has it (from 2000-08-23). "Not checked" means that this report read no source for that day.

| Date | SLB | SPY | Oil | Event at the time |
| --- | ---: | ---: | ---: | --- |
| 2020-03-09 | −27.42% | −7.81% | −24.59% | The Covid crash. Oil fell almost as much |
| 1987-10-19 | −22.50% | no data | no data | The crash of October 1987 |
| 2008-10-15 | −18.40% | −9.84% | −5.20% | Not checked. The market fell too |
| 2020-03-12 | −17.03% | −9.57% | — | Not checked. The market fell too |
| 2008-12-01 | −16.72% | −8.86% | — | Not checked. The market fell too |
| 2008-11-20 | −16.28% | −7.42% | — | Not checked. The market fell too |
| 2008-09-29 | −14.27% | −7.84% | — | Not checked. The market fell too |
| 2020-03-18 | −13.93% | −5.06% | — | The low of the largest loss |
| 1998-01-22 | −12.19% | −0.89% | no data | Not checked |
| 2001-02-12 | −11.76% | +1.15% | — | Not checked |
| 2020-11-09 | +19.91% | +1.26% | +8.48% | Not checked. Oil rose too |
| 2020-03-19 | +15.10% | +0.21% | — | Not checked |
| 2008-11-13 | +14.91% | +6.23% | — | Not checked. The market rose too |
| 1987-10-20 | +14.52% | no data | no data | The day after the crash |
| 2020-03-24 | +14.19% | +9.06% | — | Not checked. The market rose too |
| 2008-11-21 | +13.64% | +5.39% | — | Not checked. The market rose too |
| 2020-04-29 | +12.69% | +2.62% | — | Not checked |
| 2025-04-09 | +12.61% | +10.50% | +4.65% | Not checked. The market rose too |
| 2009-03-23 | +12.60% | +7.18% | — | Not checked. The market rose too |
| 2020-05-18 | +12.54% | +3.05% | — | Not checked |

So the largest moves come from three crashes, 1987, 2008 and 2020, when the stock fell more than the market. Its beta near one hides a larger fall in bad markets.

**The years since 2014.** The total returns, from the adjusted close, were −16.3% in 2015, −17.4% in 2017, −44.7% in 2018 and −43.8% in 2020. They were +39.6% in 2021, +81.2% in 2022, −24.5% in 2024, +3.3% in 2025 and +16.8% in 2026 to 2026-12-11. The fall from 2014 to 2020 came with a long fall in producers' spending, which the 10-K names as the main risk to demand. This report read no source that dates that spending.

**2026.** The stock closed at $38.38 on 2025-12-31. Its low close of the year was $40.20 on 2026-01-02, and its high $60.10 on 2026-08-31, the day that SLB agreed to buy Kelvion. It fell to $48.72 by 2026-09-30, on no single large day, and to $44.11 by 2026-12-11. Oil (`CL`) closed at $57.42 on 2025-12-31, $101.38 at the end of March and $69.50 at the end of June. It closed at $90.42 at the end of September and $76.95 on 2026-12-11. The 10-Q names a conflict in the Middle East that disrupted SLB's work there. Its largest days of the year were +11.01% on 2026-07-24 and +7.08% on 2026-10-23, both results days. Its largest fall was −7.49% on 2026-03-12, when oil rose 9.72%.

## 5. What drives it

1. **Producers' spending.** The 10-K's first risk factor is about producers' spending. It says that demand for SLB's services "depends substantially on expenditures by our customers" for oil and gas reserves. Those expenditures depend on the customers' views of future oil and gas prices and on their access to capital. So the stock follows the oil price over years, not days (section 4).
2. **The oil price, with a lag.** A rise in oil prices raises producers' cash flow before it raises their spending. The daily correlation with oil is 0.44 over 26 years, but near zero in 2026. In 2026, the Middle East conflict raised oil prices and also stopped SLB's work in the region (the 10-Q).
3. **The Middle East and international work.** Revenue in the Middle East fell 16% in the first nine months of 2026 from the conflict (the 10-Q). It grew 13% in the third quarter as work recovered. The 10-Q says that the international outlook "continues to strengthen". It names deepwater work in Latin America, Europe, Africa and Asia.
4. **Acquisitions.** ChampionX added production chemicals and artificial lift (section 1). Kelvion adds heat exchangers for data centres. Data Center Solutions revenue grew 23% in the third quarter of 2026 (the 10-Q).
5. **Cash returned to holders.** SLB bought back $1.76 billion of stock in the first nine months of 2026 (the 10-Q). It has bought $7.6 billion in all of its $10 billion programme. `sec-xbrl` shares outstanding fell from 1,495,057,661 at 2026-03-31 to 1,476,029,613 at 2026-09-30. Dividends paid were $1.3 billion in the nine months.

**Literature.** Reviews that the project has:

- [Commodity futures facts](../literature/commodity-futures-facts.md): the risk and return of the commodity futures, such as crude oil, that drive SLB's customers.
- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it. For `SLB`, our copy has only five results days (section 3).
- [Event studies](../literature/event-studies.md): the method for a price response around an event, such as SLB's results days.
- [Betting against beta](../literature/betting-against-beta.md): high-beta stocks have earned less than the CAPM predicts. `SLB`'s beta is 1.05, but it fell more than the market in each crash.
- [Weekly reversal](../literature/weekly-reversal-lehmann.md): last week's losers beat last week's winners. `sp100-weekly-reversal` held `SLB` from 2008 to 2021.

Papers with open issues and no review yet:

- **#1557:** Driesprong, Jacobsen and Maat (2008) find that changes in oil prices predict stock market returns with a lag.
- **#910:** Lakonishok and Lee (2001) study whether insiders' trades predict returns.

## 6. What the project knows

35 strategies have `SLB` in their universe. None trades it alone, so no verdict below is about `SLB` itself. Most hold S&P 100 members as known at the time, and our copy has `SLB` as a member only from 2008-12-02 to 2021-03-22 (section 3). So a strategy that starts in 2016 holds `SLB` for at most five of its years. The HAR strategies start in 2024, so they never hold it. The emotion strategies read `gdelt`, where `SLB` has 47 mentions in all, so they can seldom hold it. The table gives the net results in `backtests/`, against equal weights in the same universe (1/N) where the record has them.

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009 | 22.1% | 0.98 | 0.73 | paper trade |
| `gross-profitability-sp100` | 2010 | 13.4% | 0.73 | 0.69 | candidate |
| `sp100-attention` | 2016 | 16.0% | 0.72 | 0.68 | candidate |
| `asset-growth-sp100` | 2010 | 13.3% | 0.64 | 0.69 | candidate |
| `insider-open-market-buyers` | 2008 | 12.8% | 0.63 | 0.75 | candidate |
| `sp100-momentum-12-1` | 2009 | 13.5% | 0.59 | 0.73 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.7% | 0.46 | 0.67 | candidate |
| `graham-defensive-eight` | 2016 | 16.8% | 0.71 | 0.65 | **rejected** |
| `graham-defensive-count` | 2016 | 14.8% | 0.66 | 0.65 | **rejected** |
| `emotion-disgust-jump-21d` | 2023 | 13.0% | 0.62 | none | **rejected** |
| `pead-sp100-sue` | 2011 | 11.8% | 0.61 | 0.74 | **rejected** |
| `graham-record-yield-momentum` | 2016 | 10.7% | 0.53 | 0.65 | **rejected** |
| `emotion-sadness-jump-21d` | 2023 | 11.5% | 0.51 | none | **rejected** |
| `emotion-surprise-jump-21d` | 2023 | 10.9% | 0.48 | none | **rejected** |
| `insider-net-buyers` | 2008 | 8.9% | 0.41 | 0.75 | **rejected** |
| `har-news-vol-managed-open` | 2024 | 8.2% | 0.41 | none | **rejected** |
| `har-vol-managed-open` | 2024 | 8.1% | 0.40 | none | **rejected** |
| `emotion-fear-jump-21d` | 2023 | 9.6% | 0.39 | none | **rejected** |
| `emotion-anger-jump-5d` | 2023 | 9.1% | 0.35 | none | **rejected** |
| `emotion-sadness-jump-5d` | 2023 | 9.1% | 0.35 | none | **rejected** |
| `emotion-anger-jump-21d` | 2023 | 8.0% | 0.29 | none | **rejected** |
| `emotion-disgust-jump-5d` | 2023 | 7.1% | 0.23 | none | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.18 | 0.75 | **rejected** |
| `emotion-fear-jump-5d` | 2023 | 4.8% | 0.09 | none | **rejected** |
| `emotion-surprise-jump-5d` | 2023 | 4.7% | 0.08 | none | **rejected** |
| `pead-sp100-next-announcement` | 2011 | −0.8% | 0.02 | 0.74 | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.04 | 0.65 | **rejected** |
| `lazy-prices-sp100` | 2009 | 0.3% | −0.22 | 0.74 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.7% | −0.32 | none | **rejected** |
| `emotion-anticipation-jump-21d` | 2023 | −18.1% | −1.67 | none | **rejected** |
| `emotion-joy-jump-21d` | 2023 | −18.5% | −1.70 | none | **rejected** |
| `emotion-anticipation-jump-5d` | 2023 | −25.3% | −2.14 | none | **rejected** |
| `emotion-joy-jump-5d` | 2023 | −25.2% | −2.20 | none | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |
| `sp100-weekly-reversal` | 2008 | −45.3% | −3.54 | none | **rejected** |

- **The results-day rules** (`pead-sp100-sue`, `pead-sp100-next-announcement`) read `8-K 2.02`, which for `SLB` starts in October 2025, after it left the index in our copy. So they never trade `SLB`.
- **Rules that read stale fields:** `gross-profitability-sp100` and the Piotroski strategies read `cogs` from 2017 for `SLB` from 2018 to 2021. `greenwald-epv-sp100` reads `cash` from 2015 (section 3). The records do not show how each rule ranked `SLB` then.
- **`lazy-prices-sp100`** reads `sec-text`, which holds measures for 98 of SLB's filings.

**Earlier draws.** No earlier draw names `SLB`. `draw-1212080844`, this one, is its first research draw. Reports on its market's inputs exist for crude oil positioning ([COT-CL](COT-CL.md)) and heating oil ([HO](HO.md)). No other oilfield service company has a report.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-11. In unattended mode, this report read only the project's datasets, so it gives the events that they hold. The returns come from `scripts/ticker_news.py`, against SPY.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-23 | Results for the quarter to 2026-09-30 (8-K Item 2.02, accepted 11:04 UTC) | Before the open, so the same session | +7.08% | +7.61% |
| 2026-10-28 | The 10-Q for the quarter (accepted 15:28 UTC) | During the session | −0.61% | −0.95% |
| 2026-12-11 | No company event in our data. Oil (`CL`) fell 6.06% | — | −5.30% | −5.56% |

- **The results** (from the 10-Q): revenue was $9.4 billion, 5% more than in the second quarter, with every region growing. Middle East revenue grew 13% as work recovered. ChampionX had its highest quarterly revenue since SLB bought it. Each division's pretax margin rose from the second quarter. A non-cash charge of $187 million settled part of a pension plan. Diluted earnings per share were $0.49 (`sec-xbrl`). `HAL` rose too that day: `SLB`'s return less `HAL`'s was +1.87% (`scripts/ticker_news.py --benchmark HAL`).
- **Insiders** sold $5.57 million of shares on five days of the quarter and bought none. Three of the days were the planned sales of 25,000 shares (section 2). On 2026-10-29 and 2026-10-30, one officer's filing on each day sold $1.66 million in all, not under a plan.
- **The stock** closed at $48.72 on 2026-09-30 and at $44.11 on 2026-12-11, a loss of 9.5% with dividends. Its high close of the quarter was $54.08 on 2026-10-27. It lost 4.16% on 2026-12-10 and 5.30% on 2026-12-11. Oil fell from $90.42 to $76.95 over the quarter, after a high close of $104.12 at the end of October.

**News and emotions.** `gdelt` gives 4 mentions on 3 days of 2026Q4, to 2026-11-07, so its numbers cover 38 days of the quarter. Its share is 0.2 per 10,000 articles, against 0.1 in each earlier quarter. The series has 47 mentions in all since 2023, so its emotion scores carry almost no information. The busiest days were 2026-10-23 (2 mentions), the results day, and 2026-10-24 and 2026-11-07 (1 each). The counts are thin because the name match takes only `slb`, not `schlumberger` (section 3).

### Ahead

Known events from 2026-12-12 to the end of 2027Q1 (2027-03-31):

- **Results for the quarter to December 2026:** this report found no announced date. The results for the quarter to December 2025 came on 2026-01-23, before the open (`sec-edgar`). So they may come in the second half of January 2027, with the session on the same day.
- **The 10-K for 2026:** the last two were accepted on 2025-01-22 and 2026-01-23.
- **Dividends:** the quarterly dividend is $0.295. The last raise was announced in January 2026 (the 10-Q). This report found no declared date for the next one.
- **Kelvion:** the deal is expected to close in the first half of 2027, subject to regulatory approvals (the 10-Q).
- **Buybacks:** about $2.4 billion is left of the $10 billion programme (the 10-Q).
- **The Middle East:** the 10-Q names "near-term uncertainty in the Middle East" as a risk to the upcycle that it describes.
- **Data:** #2782 and #1886 may change the inputs of the strategies in section 6 for `SLB`.

**Company risk.** This report found no announced split, merger of SLB itself or spin-off in our data, and no sign of a delisting risk.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`.

- **Hold oilfield service stocks after oil rises, with a lag.** At each month's end, if `CL`'s return over the last three months is positive, hold `SLB`, `HAL` and `NOV` in equal shares for the next month. Otherwise hold bills. Producers raise their spending after their cash flow rises, so service companies' revenue follows oil with a lag. The market may be slow to price it. Source: Driesprong, Jacobsen and Maat (2008, #1557), who find that the stock market takes in oil news with a lag. Refuted if the net Sharpe ratio does not beat buy and hold of the same three stocks, or if the DSR is under 0.95. `data_through: 2026-12-11`.
- **Drift after a results day of an oilfield service company, against its peer.** On each results day of `SLB` or `HAL`, take the stock's return less the other's. If the gap is more than 3%, hold the leader against the laggard for 20 sessions. `SLB`'s results days of 2026-07-24 and 2026-10-23 beat `HAL` by 9.03% and 1.87% (`scripts/ticker_news.py --benchmark HAL`). Source: [post-earnings drift](../literature/post-earnings-drift.md). This needs `sec-edgar` results before October 2025 for `SLB` (section 3), so it can't be tested yet. Refuted if the mean net return over 20 sessions is not positive with a t-statistic over 2, or if the DSR is under 0.95. `data_through: 2026-12-11`.
- **Buy energy members after insiders buy into a fall.** At each day, take the energy stocks in the S&P 100 universe of the registry, such as `SLB`, `HAL`, `XOM` and `CVX`. Find those that lost more than 20% over the last 60 sessions. Keep those whose `sec-insiders` series shows open-market buys in the next 10 sessions. Hold each in equal shares for six months. `SLB`'s largest years of insiders' buys were 2018 and 2020, both years of large falls (section 2). Source: Lakonishok and Lee (2001, #910). It is a trial in the family of `insider-open-market-buyers`. Refuted if the net excess return over equal weights of the same stocks is not positive after costs, or if the DSR is under 0.95. `data_through: 2026-12-11`.
