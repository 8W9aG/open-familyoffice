---
ticker: EMR
written: 2026-12-12T04:00:00Z
quarter: 2026Q4
data_through: 2026-12-11
driver: ""
summary: >-
  The common stock of Emerson Electric, a US maker of automation equipment and software for
  plants, which bought National Instruments in 2023 and the rest of AspenTech in 2025. Our
  copy has daily bars from 1972 and every results release from 2014. Its cash field stops in
  2021 (#2782). The stock moves with the market, with a beta of about one, and most of its
  own large moves came on results days.
sources:
  - "Registry dataset yahoo-finance, series EMR (daily bars, 1972-06-01 to 2026-12-11)"
  - "Registry dataset sec-edgar, series 32604 (67 events, 2014-08-05 to 2026-11-04)"
  - "Registry dataset sec-insiders, series 32604 (Form 4 daily sums, 2006-02-09 to 2026-12-08)"
  - "Registry dataset sec-xbrl, series 32604.* (revenue, net_income, eps_diluted_q, cash, shares_outstanding and others)"
  - "Registry dataset index-history, series sp100.EMR"
  - "Registry dataset gdelt, series EMR@hourly and _all@hourly"
  - https://data.sec.gov/submissions/CIK0000032604.json
  - https://data.sec.gov/api/xbrl/companyconcept/CIK0000032604/us-gaap/CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents.json
  - https://www.sec.gov/Archives/edgar/data/32604/000003260426000054/emr-20260930.htm
  - https://www.sec.gov/Archives/edgar/data/32604/000003260426000049/a2026q4release_ex991.htm
  - https://www.sec.gov/Archives/edgar/data/32604/000003260426000047/emr-20261013.htm
  - https://www.sec.gov/Archives/edgar/data/32604/000003260426000059/emr-20261211.htm
  - https://www.sec.gov/Archives/edgar/data/32604/000003260425000091/emr-20251113.htm
  - https://www.sec.gov/Archives/edgar/data/32604/000003260426000034/emr-20260505.htm
  - https://www.sec.gov/Archives/edgar/data/32604/000003260426000017/emr-20260203.htm
  - https://www.sec.gov/Archives/edgar/data/32604/000114036126043442/ef20085458_8k.htm
  - https://www.sec.gov/Archives/edgar/data/32604/000114036126043782/ef20085543_8k.htm
  - "Lakonishok, J., & Lee, I. (2001). Are insider trades informative? Review of Financial Studies, 14(1), 79-111."
  - "Ikenberry, D., Lakonishok, J., & Vermaelen, T. (1995). Market underreaction to open market share repurchases. Journal of Financial Economics, 39(2-3), 181-208."
---

## 1. What it is

`EMR` is the common stock of Emerson Electric Co., a maker of automation equipment and software. Emerson was incorporated in Missouri in 1890, and its offices are in St. Louis (the 10-K for the year to 2026-09-30). The stock trades on the New York Stock Exchange and on NYSE Texas (the 8-K of 2026-10-13). The 10-K gives 548.6 million shares outstanding on 2026-10-31. At the close of $154.38 on 2026-12-11, that count is worth about $84.7 billion. Its fiscal year ends on 30 September.

**Business.** Each fact in this part comes from the 10-K for the year to 2026-09-30, or from the results release of 2026-11-04.

- Emerson sells control systems, software, sensors, valves and tools to process industries (power, chemicals, energy), hybrid industries (life sciences) and discrete industries. From fiscal 2026 it reports five segments in three groups.

| Group, year to 2026-09-30 | Segments | Sales | Change from a year before | Adjusted EBITA margin |
| --- | --- | ---: | ---: | ---: |
| Software & Systems | Control Systems & Software, Test & Measurement | $6.31 billion | +8% | 31.2% |
| Intelligent Devices | Sensors, Final Control | $10.50 billion | +4% | 27.8% |
| Safety & Productivity | Safety & Productivity | $2.17 billion | +3% | 21.7% |
| **Total** | | **$18.98 billion** | **+5%** | **28.2%** (segments) |

- Emerson bought National Instruments (now Test & Measurement) for an equity value of $8.2 billion on 2023-10-11. It bought the shares of AspenTech that it did not own for about $7.2 billion on 2025-03-12.
- Diluted earnings per share were $4.79 in fiscal 2026, against $3.99 a year before. The company's adjusted measure was $6.59, against $6.01. Free cash flow was $3.54 billion.
- The order backlog was $9.6 billion on 2026-09-30, against $8.6 billion a year before. Underlying orders rose 14% in the fourth quarter.
- Long-term debt was $7.51 billion and short-term borrowings $4.67 billion on 2026-09-30, against equity of $20.74 billion (`sec-xbrl`). Emerson had about 70,000 employees.
- **Pension accounting.** From fiscal 2026, Emerson puts actuarial gains and losses on its pension plans into earnings each fourth quarter (mark-to-market). Before, it spread them over later years. It recast its results for 2024, 2025 and the first nine months of 2026 (the 8-K of 2026-10-13). The change was small for 2026: $0.01 a share over nine months.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 2.72 million shares, or about $403 million (`yahoo-finance`). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $154.38 a share, that is about 0.32 basis points. The registry gives `EMR` a quoted spread of 1.92 bp from 2013, from the SEC's market data (`registry/tickers/EMR.yaml`). Emerson also has euro bonds listed on the NYSE (`EMR 29`, `EMR 31A`, `EMR 37`). They are not this stock.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** `open_familyoffice/withholding/` withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE). Emerson raised the quarterly dividend by 7%, to $0.595, payable on 2026-12-10 (the results release of 2026-11-04). That is $2.38 a year, about 1.5% at $154.38.

## 2. Who runs it

Each role and earlier job below comes from the 10-K for the year to 2026-09-30 and the proxy statement of 2026-12-11. The text names any 8-K that it uses. Our copy of `sec-edgar` holds no Item 5.02 events, so each change of officer comes from EDGAR's own list of Emerson's 8-Ks.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| President and chief executive | Surendralal (Lal) L. Karsanbhai | February 2021 | Promoted. At Emerson from 1995 |
| Chief financial officer, and chief accounting officer | Michael J. Baughman | May 2023 | Promoted. Chief accounting officer from 2018, hired from Baxter in 2017 |
| Chief operating officer | Ram R. Krishnan | February 2021 | Promoted. President of Final Control from 2017 |
| Independent chair of the board | James S. Turley | Director from 2013 | Elected chair by the board. The board split the two roles in 2021 |

**Lal Karsanbhai** (57) has been chief executive since February 2021 and president since March 2021. He joined Emerson in 1995. He ran Automation Solutions from October 2018 to January 2021, and Measurement & Analytical from 2016 to 2018. Before that, he ran Network Power in Europe, the Middle East and Africa. He was vice president of planning from 2012 to 2014. He is a director of Merck & Co. and chair of the Federal Reserve Bank of St. Louis (the proxy). Under him, Emerson bought National Instruments and the rest of AspenTech (section 1). The proxy gives his total pay for fiscal 2026 as $34.05 million, 616 times the median employee's. Most of that is a special award of 350,000 stock options, granted on 2025-11-13 in five tranches. Their exercise prices run from $128.46, the close on that day, to $256.92, twice that close (the 8-K of 2025-11-14). Ram Krishnan received the same award. At the meeting of 2026-02-03, holders gave 378.0 million votes for the officers' pay and 41.3 million against (the 8-K of 2026-02-06). This report read no source that names a restatement or enforcement action in his record.

**Michael Baughman** (61) became chief financial officer in May 2023. He was chief accounting officer from February 2018, and keeps that job. He joined Emerson as vice president and controller in October 2017. Before that, he was a vice president of finance at Baxter International from 2013 to 2017.

**Ram Krishnan** (55) became chief operating officer in February 2021. He was president of Final Control from November 2017, its chief operating officer in 2017, and president of Flow Solutions from 2016.

**James Turley** (71) has been a director since 2013 and is the independent chair. He was chairman and chief executive of Ernst & Young from 2001 to 2013-06-30 (the proxy). The proxy names him as a director of Citigroup, now or before.

**Other officers and changes:**

- Rudy Sengupta became chief technology and AI officer in August 2026. He came to Emerson with National Instruments (the 10-K).
- Peter Zornio, chief technology officer from December 2022, retires on 2026-12-31 (the 10-K).
- Michael Tang has been chief legal officer since January 2024. He came from Agilent Technologies, where he was general counsel (the 10-K).
- Jennifer G. Newstead, general counsel of Apple, joined the board on 2026-08-03 (the 8-K of 2026-05-05).
- The board is classified. A proposal to declassify it got 415.2 million votes for and 5.7 million against on 2026-02-03. It needed 85% of all shares, so it failed (the 8-K of 2026-02-06). The proxy says that management plans to put it to holders again at the meeting of 2028.

**Insiders' trades.** Our copy of `sec-insiders` holds daily sums of Form 4 filings, not names. So this report can't say which person bought or sold. The sums from 2006 to 2026-12-08:

- Sales were from $1 million to $11 million a year. In 2026 they were $9.84 million, on 8 days with sales. The largest was $2.94 million on 2026-11-16, in one officer's filing.
- Buys on the open market were rare. There were none from 2024 to 2026-12-08. The last were in November 2023: $0.98 million on 2023-11-13 by three directors, and $0.88 million on 2023-11-20. They came after the results day of 2023-11-07, when the stock fell 7.41%.
- The store has buys of $50.0 million on 2020-07-21, in two directors' filings, for 1,000,000 shares. That is 20 times any other day's buys. This report did not check the filings, so this may be an error in a filing or in the parse.
- Many filings have no value, such as 11 on 2026-11-04 and 11 on 2026-11-06. They are grants and other filings, not trades in the market.

## 3. The data

The price source is `yahoo-finance`, symbol `EMR`: 13,747 daily bars from 1972-06-01 to 2026-12-11. Five more datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, adjusted for splits and dividends | One bar of no volume, on 1975-04-11 |
| `sec-edgar` | Corporate events and results releases (8-K Item 2.02) | Starts in 2014. No Item 5.02 events |
| `sec-xbrl` | Fundamentals as filed | `cash` stops at 2021-12-31 (#2782) |
| `sec-insiders` | Daily sums of insiders' Form 4 trades | No names, so no person's history |
| `index-history` | S&P 100 membership | A member from 2012-09-23 in our copy |
| `gdelt` | News mentions and emotions | From 2023Q1. Thin: 83 mentions in 2026Q4 |

- **Results releases:** `sec-edgar` holds 62 Item 2.02 8-Ks, from 2014-08-05 to 2026-11-04. Two are not quarterly results: the recast of segments on 2025-11-20 and the recast for pension accounting on 2026-10-13. So this copy is more complete than for `CHTR` (#2722).
- **Timing of results:** most releases came before the open, between 10:30 and 12:30 UTC. The releases for fiscal 2026's first three quarters came after the close, at about 20:05 to 21:05 UTC. They came on 2026-02-03, 2026-05-05 and 2026-08-04, so the next session took them. The release of 2026-11-04 came before the open again. The field `8-K 2.02 close` gives the session that took each one.
- **Cash (#2782):** `sec-xbrl` reads cash from one tag, which Emerson stopped using after 2021. SEC company facts give $1.806 billion on 2026-09-30 under another tag. A rule that takes the latest value sees $4.726 billion, the value of 2021-12-31. 39 of 169 `cash` series in the local store have the same fault. `greenwald-epv-sp100` reads `cash`.
- **The pension change:** the recast of 2026-10-13 is in an 8-K exhibit, not a new 10-K or 10-Q. So `sec-xbrl` holds the old values for the quarters before fiscal 2026's fourth quarter. The difference is $0.01 a share or less in each quarter.
- **Splits and dividends:** the adjusted close shows 218 dividends. This report did not count the splits.
- **Gaps:** none longer than 7 days. The longest is from 2001-09-10 to 2001-09-17, when the US exchanges closed after the attacks of 11 September.
- **Index membership:** `index-history` shows `EMR` out of the S&P 100 on its first page (2008-12-02) and in it from 2012-09-23 to now. This report did not check the earlier status.
- **News:** `registry/datasets/gdelt.yaml` gives no alias for `EMR`. So `gdelt` counts an article only when an organisation in it, cleaned, equals the registered name `Emerson Electric`. Articles that name only "Emerson" are not counted. The counts fell from 981 in 2023Q2 to 83 in 2026Q4.
- **Survivorship:** `EMR` is in the registry because it is an S&P 100 member.

**What our copy cannot show, and better sources:**

- **Cash under the newer tag** (EDGAR XBRL, free, high): #2782.
- **Orders and backlog each quarter** (the company's releases, free, high): underlying orders are the first number in each release. Our copy has no series of them.
- **Names on Form 4** (`sec-insiders`' source files, free, medium): to give each officer's trades, and to check the buys of 2020-07-21.
- **Officers' changes** (8-K Item 5.02 in EDGAR, free, medium): our copy of `sec-edgar` reads none.
- **Analysts' consensus** (paid, medium): the project's earnings surprise is a proxy from past earnings.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py EMR` through 2026-12-11. They describe the past and test nothing.

- **Return and risk:** the stock returned 10.23% a year, at a volatility of 26.61%. Its Sharpe ratio over bills was 0.33 ± 0.14.
- **Largest loss:** 58.30%, from 1973-10-16 to 1974-10-04. The recovery took 2,355 days from that low, into 1981.
- **Shape:** the skew is −0.01 and the kurtosis 11.45, against 3 for a normal distribution. The tail exponents are 2.76 ± 0.11 for losses and 2.95 ± 0.11 for gains, so both tails are heavy.
- **Autocorrelation:** returns show a little at lags 1, 5 and 21 (−0.022, −0.029 and −0.017, standard error 0.009). Those at lags 1 and 5 are two to three standard errors from zero, but small. Absolute returns show much (0.222, 0.181 and 0.135), so volatility clusters.
- **Calendar:** Tuesday has the highest daily mean (+0.107% ± 0.032%) and Monday the lowest (+0.031% ± 0.035%). November has the highest monthly mean (+0.212% ± 0.054%) and September the lowest (−0.024% ± 0.047%). These are the extremes of 17 means, so chance alone gives some large values.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. The daily mean was +0.092% ± 0.027% in condition 1 and +0.078% ± 0.032% in condition 2. It was −0.035% ± 0.052% in condition 3 and +0.024% ± 0.045% in condition 4. The daily standard deviation rose from 1.433% to 2.019%.
- **Benchmarks:** the correlation with SPY is 0.679, with a beta of 1.02 ± 0.02. So most of `EMR`'s risk is the market's. With AGG it is −0.040, with GLD 0.077 (beta 0.12 ± 0.04), and with BTC-USD 0.153.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst and the ten best days of the series. A results day is the session that took an Item 2.02 8-K in `sec-edgar`, which starts in 2014. Earlier days are "not checked" unless the market moved as much. "no data" means that SPY has no bar on that day.

| Date | EMR | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2020-03-09 | −18.96% | −7.81% | The Covid crash |
| 1987-10-19 | −15.93% | no data | The crash of October 1987 |
| 2008-12-01 | −15.02% | −8.86% | The financial crisis. The market fell too |
| 2001-07-11 | −13.81% | +0.10% | Not checked |
| 2020-03-23 | −13.63% | −2.56% | The Covid crash |
| 2020-03-18 | −13.24% | −5.06% | The Covid crash |
| 1974-08-22 | −12.00% | no data | Not checked |
| 2020-03-12 | −11.43% | −9.57% | The Covid crash |
| 2008-10-15 | −11.40% | −9.84% | The financial crisis. The market fell too |
| 1974-08-21 | −10.31% | no data | Not checked |
| 2020-03-24 | +16.33% | +9.06% | The Covid crash. The market rose too |
| 2008-10-13 | +15.40% | +14.52% | The financial crisis. The market rose too |
| 2008-11-13 | +14.88% | +6.23% | The financial crisis |
| 1973-12-27 | +12.05% | no data | Not checked |
| 2020-03-19 | +11.86% | +0.21% | The Covid crash |
| 1987-10-21 | +11.11% | no data | After the crash of October 1987 |
| 2025-04-09 | +10.92% | +10.50% | Not checked. The market rose as much |
| 2024-02-07 | +10.43% | +0.83% | Results for the quarter to 2023-12-31 |
| 2008-11-04 | +10.14% | +3.40% | Not checked |
| 1974-12-09 | +10.11% | no data | Not checked |

Most of the twenty days are days when the market moved too, in 1974, 1987, 2008 and 2020. The beta of about one shows the same thing. **Results days** are where the stock's own moves are largest. On the 62 sessions that took an Item 2.02 8-K, the mean absolute return less SPY's was 2.44%, against 0.86% on all days from 2014. The largest were +9.59% less SPY on 2024-02-07, and −7.70% on 2023-11-07 and −6.98% on 2024-08-07. These numbers describe the past and test nothing.

**2026.** The stock closed at $132.72 on 2025-12-31 and at $154.38 on 2026-12-11, a total return of +18.1%, against +4.2% for SPY. Its low close of the year was $123.30 on 2026-03-30, and its high $170.74 on 2026-10-29, the highest close in the series. It gained 8.7% from 2026-06-30 to 2026-09-30, against 2.4% for SPY. The total return was +8.9% in 2025, against +17.7% for SPY.

## 5. What drives it

1. **Industrial investment.** Emerson sells to plants in power, chemicals, energy and life sciences. About 70% of its $9.6 billion backlog becomes sales in the next 12 months (the 10-K). Underlying orders rose 14% in the fourth quarter, with "long-cycle project activity in our growth verticals" (the results release of 2026-11-04). When customers delay projects, orders fall first.
2. **Software.** Control Systems & Software (with AspenTech) and Test & Measurement (National Instruments) make up Software & Systems, the group with the highest margin. The 10-K names the timing of software renewals as a cost of about 1% of fiscal 2026 sales growth.
3. **Prices.** Underlying sales rose 4% in fiscal 2026, on 3% higher prices and 1% higher volume (the 10-K).
4. **Debt and cash returned.** Interest expense rose from $175 million in 2024 to $334 million in 2026, after the borrowing for AspenTech (the 10-K). The outlook for fiscal 2027 returns about $3.8 billion: $2.5 billion of buybacks and $1.3 billion of dividends. Of the buybacks, $1.5 billion come in the first quarter. Emerson bought 7.2 million shares in fiscal 2026. It sold €750 million of 4.000% notes due 2032 on 2026-11-13 (the 8-Ks of 2026-11-12 and 2026-11-13).
5. **The outlook.** For fiscal 2027, Emerson expects net sales growth of about 5% (the results release of 2026-11-04). It expects diluted earnings per share of about $5.70, and about $7.25 adjusted.
6. **The market.** The beta to SPY is 1.02 (section 4). Most of the largest moves came on days when the market moved as much.

**Literature.** Reviews that the project has:

- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it. Our copy holds Emerson's results days from 2014.
- [Event studies](../literature/event-studies.md): the method for a price response around an event, which needs the event's time. Emerson changed the time of its releases in 2026 (section 3).
- [In search of attention](../literature/in-search-of-attention.md): attention moves prices for a short time. `sp100-attention` reads it for `EMR`.
- [Lazy prices](../literature/lazy-prices.md): firms whose 10-K text changes earn less. `sec-text` holds the measures for Emerson's filings.

Papers with open issues and no review yet:

- **#910:** Lakonishok and Lee (2001) study whether insiders' trades predict returns.
- **#1368:** Ikenberry, Lakonishok and Vermaelen (1995) find that the market underreacts to announcements of buybacks in the market.

## 6. What the project knows

35 strategies have `EMR` in their universe. None trades it alone, so no verdict below is about `EMR` itself. Each holds S&P 100 members as known at the time, and `index-history` shows `EMR` as a member from 2012-09-23. No portfolio names `EMR`. The table gives the net results in `backtests/`, against equal weights in the same universe (1/N) where the record has them.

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

- **The results-day rules** (`pead-sp100-sue`, `pead-sp100-next-announcement`) enter at `8-K 2.02 close`. Our copy has Emerson's results days from 2014, so these rules saw `EMR`'s largest own moves. The two recasts of 2025-11-20 and 2026-10-13 are Item 2.02 events too. So a rule that reads every Item 2.02 event counts them as results days.
- **`greenwald-epv-sp100`** reads `cash`, which stops at 2021-12-31 for Emerson (#2782).
- **The emotion and HAR strategies** start in 2023. They read `gdelt`, which has few mentions of Emerson (section 3).

**Earlier draws.** No earlier draw names `EMR`. `draw-1212024104`, this one, is its first research draw. No other maker of industrial equipment has a report.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-11. Each 8-K's time comes from EDGAR's list. The returns come from `scripts/ticker_news.py`, against SPY.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-13 | The change to mark-to-market pension accounting, with recast results (8-K Item 2.02, accepted 10:57 UTC) | Before the open | +0.64% | +0.65% |
| 2026-11-04 | Results for fiscal 2026, the outlook for fiscal 2027 and a 7% higher dividend (8-K Item 2.02, accepted 11:53 UTC) | Before the open | +2.43% | +0.78% |
| 2026-11-05 | No filing. SPY fell 4.41% | — | −4.59% | −0.18% |
| 2026-11-10 | The 10-K for fiscal 2026 (accepted 21:27 UTC on 2026-11-09) | After the close, so the next session took it | −1.17% | −0.80% |
| 2026-11-13 | The pricing of €750 million of notes due 2032 (8-K, accepted 21:23 UTC on 2026-11-12) | After the close, so the next session took it | +0.03% | +0.40% |
| 2026-12-01 | No filing. This report found no source for the cause | During the session | +4.60% | +3.76% |
| 2026-12-10 | No filing. This report found no source for the cause | During the session | −5.34% | −2.41% |

- **The results** (the release of 2026-11-04): fourth-quarter sales were $5.20 billion, 7% more than a year before, and underlying orders rose 14%. Adjusted earnings per share were $1.86, against $1.62. For the first quarter of fiscal 2027, Emerson guided to adjusted earnings per share of $1.58 to $1.62 and about $1.5 billion of buybacks. The stock rose 2.43% that day.
- **The market** moved much in November: SPY fell 4.41% on 2026-11-05 and 3.64% on 2026-11-20, and rose 4.71% on 2026-11-23. `EMR` moved about as much on those days, as its beta says.
- **The price** closed at $155.10 on 2026-09-30, at its highest close of $170.74 on 2026-10-29, and at $154.38 on 2026-12-11. So the quarter's total return was −0.1%, against −7.5% for SPY.
- **Insiders** sold $2.94 million of shares on 2026-11-16, in one officer's filing, after the close. They bought none.
- **The proxy statement** for the meeting of 2027-02-02 came on 2026-12-11 at 21:05 UTC, after the close. So the first session to take it is after `data_through`.

**News and emotions.** `gdelt` gives 83 mentions in 33 days of 2026Q4, to 2026-12-07. Its share is 0.2 per 10,000 articles, the same as 2026Q1 to 2026Q3, and below 0.8 in 2023Q1, the highest of its 16 quarters. Sadness is 6.42 words per 1,000, the highest of the 16 quarters, against 4.33 to 5.63 before. Anticipation is 0.96, also the highest, against 0.29 to 0.73. Fear is 2.26, against 1.02 to 3.35. The busiest days were 2026-11-05 (8 mentions), 2026-10-30, 2026-11-02 and 2026-11-04 (7 each), and 2026-10-27 (5). 2026-11-04 is the results day and 2026-11-05 the day after. On 2026-10-30 the stock fell 3.40% and SPY 1.77%. On 2026-10-27 it rose 2.83%. This report found no event in our data for those two days. The counts are very thin, about 2.5 a day, so the emotions of the quarter rest on few articles.

### Ahead

Known events from 2026-12-12 to the end of 2027Q1 (2027-03-31):

- **Results for the quarter to 2026-12-31:** this report found no announced date. In EDGAR's list, the results for the December quarter came on 2025-02-05 (before the open) and 2026-02-03 (after the close). So they may come in early February 2027. The guidance is in the bullet above.
- **The annual meeting** is on 2027-02-02, online, for holders of record on 2026-11-24 (the proxy). Holders vote on four directors, the officers' pay, KPMG as auditor, and the plan that pays part of directors' retainer in stock.
- **Officers:** Peter Zornio retires on 2026-12-31 (the 10-K).
- **The dividend:** in 2026, the stock went ex-dividend on 2026-02-13, 2026-05-15, 2026-08-14 and 2026-11-13 (`yahoo-finance`). So the next may be in mid-February 2027.
- **Data:** #2782 may change `greenwald-epv-sp100`'s inputs for `EMR`, and so its record.

**Company risk.** This report found no announced split, merger or spin-off, and no sign of a delisting risk.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`.

- **Hold the S&P 100 members whose directors buy after a results-day fall.** On each results day where a member falls more than 5% less SPY, look at its `sec-insiders` series for the next 15 sessions. When directors or officers buy on the open market on at least two days, hold the member in equal shares for six months. Emerson's insiders bought $1.86 million in the nine sessions after the −7.70% less SPY of 2023-11-07. The stock then rose 10.43% on its next results day. That is one case, picked with hindsight. Source: Lakonishok and Lee (2001, #910). It is a trial in the family of `insider-open-market-buyers`. Refuted if the net excess return over 1/N in the S&P 100 is not positive after costs, or if the DSR is under 0.95. `data_through: 2026-12-11`.
- **Hold the S&P 100 members that guide to large buybacks.** From each results release, read the buybacks that the company plans for the next year, over its market value on the day. Hold the top decile in equal shares for twelve months. Emerson guided to $2.5 billion, about 3% of its value, on 2026-11-04. The market may underreact to the plan, as it does to announcements of buybacks. Source: Ikenberry, Lakonishok and Vermaelen (1995, #1368). It needs a field for planned buybacks, which no registered dataset has. Refuted if the net excess return over 1/N is not positive after costs, or if the DSR is under 0.95. `data_through: 2026-12-11`.
- **Read the session that took the news when a company changes the time of its releases.** Emerson moved its releases from before the open to after the close for three quarters of fiscal 2026, then back. Find each S&P 100 member whose Item 2.02 times move from one side of the session to the other. Test whether `pead-sp100-sue`'s return on those events differs from its return on the others. A rule that reads the filing day in place of `8-K 2.02 close` takes the wrong session for them. Source: [event studies](../literature/event-studies.md). Refuted if the mean difference is within two standard errors of zero. `data_through: 2026-12-11`.
