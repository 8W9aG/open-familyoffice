---
ticker: PFE
written: 2026-12-12T16:45:00Z
quarter: 2026Q4
data_through: 2026-12-11
driver: ""
summary: >-
  The common stock of Pfizer, a large drug and vaccine company whose daily bars start in 1972.
  Its revenue rose with its Covid-19 products in 2021 and 2022 and fell back after them, and the
  stock is still about 40% below its high of December 2021, with a dividend that is now larger
  than its earnings. Our copy has its 10-K and 10-Q text and its insiders' trades, but no results
  releases, so a rule that trades on results days cannot see Pfizer.
sources:
  - "Registry dataset yahoo-finance, series PFE (daily bars, dividends and splits, 1972-06-01 to 2026-12-11), and series SPY, MRK, BMY, JNJ, LLY and ABBV"
  - "Registry dataset sec-text, the 10-K for 2025 of CIK 78003, accepted 2026-02-26 (accession 0000078003-26-000026): Item 1, Information About Our Executive Officers, Item 5, Note 2 and the signatures"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-09-27 of CIK 78003, accepted 2026-11-03 (accession 0000078003-26-000127): the cover, MD&A and Note 2"
  - "Registry dataset sec-text, the 10-K for 2021 of CIK 78003, accepted 2022-02-24 (accession 0000078003-22-000027): executive officers"
  - "Registry dataset sec-text, the 10-K for 2020 of CIK 78003, accepted 2021-02-25 (accession 0000078003-21-000038): Item 1 and the notes on the Upjohn spin-off"
  - "Registry dataset sec-text, the 10-K for 2019 of CIK 78003, accepted 2020-02-27 (accession 0000078003-20-000014): executive officers"
  - "Registry dataset sec-text, the 10-K for 2018 of CIK 78003, accepted 2019-02-28 (accession 0000078003-19-000015): executive officers and the signatures"
  - "Registry dataset sec-text, the 10-K for 2017 of CIK 78003, accepted 2018-02-22 (accession 0000078003-18-000027): executive officers"
  - "Registry dataset sec-text, the 10-K for 2008 of CIK 78003, accepted 2009-02-27 (accession 0001193125-09-040568): the Wyeth merger agreement"
  - "Registry dataset sec-edgar, series 78003 (one Form 25-NSE and three name-change bars)"
  - "Registry dataset sec-insiders, series 78003 (Form 4 daily sums, 2006-01-04 to 2026-12-01)"
  - "Registry dataset sec-xbrl, series 78003.* (revenue, net_income, eps_diluted, eps_diluted_q, equity, long_term_debt, cash, cogs, dividends_per_share, shares_outstanding and others)"
  - "Registry dataset index-history, series sp100.PFE"
  - "Registry dataset gdelt, series PFE@hourly and _all@hourly"
  - registry/tickers/PFE.yaml
  - "backtests/*.json for the units in section 6"
  - papers/market-psychology/README.md
  - docs/literature/post-earnings-drift.md
  - docs/literature/event-studies.md
  - docs/literature/betting-against-beta.md
  - docs/literature/quality-minus-junk.md
  - docs/literature/biopharmcatalyst.md
  - docs/literature/spinoff-returns.md
  - docs/literature/in-search-of-attention.md
  - "Lakonishok, J., & Lee, I. (2001). Are insider trades informative? Review of Financial Studies, 14(1), 79-111."
  - "Cohen, L., Malloy, C., & Pomorski, L. (2012). Decoding inside information. Journal of Finance, 67(3), 1009-1043."
  - "Hartzmark, S. M., & Solomon, D. H. (2013). The dividend month premium. Journal of Financial Economics, 109(3), 640-660."
---

## 1. What it is

`PFE` is the common stock of Pfizer Inc. (SEC CIK 78003), incorporated in Delaware, with its head office at 66 Hudson Boulevard East, New York (the 10-Q for the quarter to 2026-09-27). It trades on the NYSE in US dollars (`registry/tickers/PFE.yaml`). The 10-Q gives 5,699,853,733 shares outstanding on 2026-10-28. At the close of $27.82 on 2026-12-11, that count is worth about $159 billion.

An unattended run wrote this report. It read the project's registered datasets, the text of Pfizer's 10-K and 10-Q filings in `sec-text`, the `backtests/` records and `docs/literature/`. It fetched no web page. All facts about the business come from the 10-K for 2025 or the 10-Q for the quarter to 2026-09-27, unless the text names another source.

**Business.**

- The 10-K calls Pfizer "a research-based, global biopharmaceutical company". It had about 75,000 people on its staff at 2025-12-31. From 2026 it has two operating segments, Biopharma and Pfizer CentreOne (PC1), a contract manufacturer. Biopharma is the only reportable segment.
- In the nine months to 2026-09-27, revenue was $46.1 billion, 2% more than a year before. Without Comirnaty and Paxlovid, its Covid-19 vaccine and treatment, revenue grew 7% operationally (the 10-Q).
- The 10-Q names these products, with their revenue in the third quarter of 2026 and the operational change from a year before:

| Product | What it is (the 10-K and 10-Q) | Revenue, quarter to 2026-09-27 | Change |
| --- | --- | ---: | ---: |
| Vyndaqel family | Tafamidis, for a cardiomyopathy and a polyneuropathy | $1,773 million | +12% |
| Prevnar family | Vaccines for children and adults (Prevnar 20 and 13) | $1,564 million | −10% |
| Ibrance | A breast cancer medicine | $1,082 million | +3% |
| Comirnaty | Covid-19 vaccine | $808 million | −29% |
| Padcev | A bladder cancer medicine, from Seagen | $720 million | +55% |
| Nurtec ODT/Vydura | A migraine medicine | $547 million | +33% |
| Xtandi | A prostate cancer medicine, shared with Astellas | $541 million | −6% |
| Paxlovid | Covid-19 oral treatment | $449 million | −63% |
| Lorbrena | A lung cancer medicine | $387 million | +43% |
| Abrysvo | An RSV vaccine | $303 million | +9% |

- Eliquis, an anticoagulant developed with Bristol Myers Squibb, is shared with BMS: profits and losses are split equally in most markets (the 10-K). The 10-Q names it first among the products that grew.
- **Purchases.** Pfizer bought Seagen, a cancer biotechnology company, on 2023-12-14 for $229 a share in cash, $44.2 billion in all (the 10-K for 2025, Note 2). It bought Metsera, a clinical-stage company in obesity medicines, on 2025-11-13. It paid $65.60 a share in cash, plus contingent value rights of up to $20.65 a share on three milestones. The fair value of the price was $8.0 billion (the 10-Q, Note 2). On 2026-03-31 it sold its 11.7% stake in ViiV Healthcare for $1.875 billion (the 10-Q).
- **A spin-off.** On 2020-11-16, Pfizer spun off its Upjohn business, which combined with Mylan to form Viatris. Each Pfizer share received about 0.124079 Viatris shares (the 10-K for 2020). In 2019, its consumer healthcare business joined GSK's in a joint venture (the 10-K for 2020).
- **Patents.** The 10-Q says that Pfizer expects "a significant reduction of revenue" from the loss of patents and exclusivity from 2026 to 2030. It expects such losses to cut revenue by about $1.1 billion in 2026.
- **US prices and tariffs.** A Medicare price negotiated by the government took effect for Eliquis on 2026-01-01. Negotiated prices for Ibrance and Xtandi take effect in 2027. Pfizer reached binding agreements with the US government on drug prices and US manufacturing. Under them, the Section 232 tariff on imported patented medicines is zero for Pfizer's products until 2029-01-20 (the 10-Q).

**Results, as filed.** `sec-xbrl` gives these yearly values:

| Year | Revenue | Net income | Diluted EPS | Operating cash flow | Dividends a share |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2019 | $40,905 million | $16,026 million | $2.82 | $12,588 million | $1.46 |
| 2020 | $41,651 million | $9,159 million | $1.63 | $14,403 million | $1.53 |
| 2021 | $81,288 million | $21,979 million | $3.85 | $32,580 million | $1.57 |
| 2022 | $101,175 million | $31,372 million | $5.47 | $29,267 million | $1.61 |
| 2023 | $59,553 million | $2,119 million | $0.37 | $8,700 million | $1.65 |
| 2024 | $63,627 million | $8,031 million | $1.41 | $12,744 million | $1.69 |
| 2025 | $62,579 million | $7,771 million | $1.36 | $11,704 million | $1.72 |

Quarterly diluted EPS was $0.47, −$0.04 and $0.56 for the first three quarters of 2026. The 10-Q names the causes of the loss of the second quarter. They are impairments of intangible assets, legal charges and a rise in the fair value of contingent payments. At 2026-09-27, stockholders' equity was $89.0 billion, long-term debt $60.0 billion and cash $1.8 billion. Moody's rates the long-term debt A2 and S&P A, both with a stable outlook (the 10-Q).

**Payouts.** The board declared a dividend of $0.43 a share in October 2026, payable on 2026-12-07 (the 10-Q). Four payments of $0.43 are $1.72 a year, about 6.2% at $27.82. The dividend was more than diluted EPS in 2023, 2024 and 2025. The store's quarterly dividend rose by one cent each January from 2022 to 2025, to $0.43, but the January 2026 payment stayed at $0.43. Pfizer bought back no stock in the first nine months of 2026, and $3.3 billion of its authorisation is left. The 10-Q says that it expects "leverage to remain around current levels, or modestly higher" while its patents expire.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 35.8 million shares, or about $978 million (`yahoo-finance`). The median daily range was 1.8% of the close. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum: about 1.8 basis points at $27.82. The registry gives `PFE` a quoted spread of 3.47 basis points since 2013, from the SEC's market data (`registry/tickers/PFE.yaml`). The 10-K gives 106,369 holders of record on 2026-02-19.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE) (`open_familyoffice/withholding/`). At a yield near 6%, the withholding matters more for `PFE` than for most members.

## 2. Who runs it

Each role and earlier job below comes from the 10-K for 2025, accepted 2026-02-26, unless the text names an earlier 10-K. Its table is "Information About Our Executive Officers". Our copy of `sec-edgar` has no 8-K Item 5.02 events for Pfizer, and this report read no proxy statement. So it gives no pay and no exact day for a change of officer.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| Chief executive | Albert Bourla | January 2019 | Promoted. Chief operating officer in 2018 |
| Chair of the board | Albert Bourla | January 2020 | Promoted. The roles of chair and chief executive are joined |
| Chief financial officer | David M. Denton | May 2022 | Hired from outside. Chief financial officer of Lowe's before |

**Albert Bourla** (64 in the 10-K) became chief executive in January 2019 and chair in January 2020. He has been a director since February 2018. The 10-K for 2018 gives his earlier jobs. He was an area president of Pfizer Animal Health from 2005 to 2010. He was president of the Established Products business from December 2010 to December 2013. He was group president of the Global Innovative Pharma business in 2016, and of Pfizer Innovative Health from June 2016 to December 2017. He was chief operating officer in 2018. He followed Ian C. Read, whom the 10-K for 2017 names as chief executive from December 2010 and chair from December 2011. Read signed the 10-K for 2018 as executive chairman, and the 10-K for 2019 names Bourla as chair from January 2020. The stock's total return was −6.9% in 2019 and +3.1% in 2020. It was +66.7% in 2021, −10.4% in 2022, −41.2% in 2023, −2.2% in 2024, +0.7% in 2025 and +19.2% in 2026 to 2026-12-11 (section 4). A history written today knows how those years ended (*Hindsight caution*). This report read no source that names a restatement, an enforcement action or a lawsuit against him.

**David M. Denton** (60) became chief financial officer and executive vice president in May 2022. He was chief financial officer of Lowe's Companies from November 2018 to April 2022, and of CVS Health from January 2010 to November 2018. He was a director of Haleon plc from March 2023 to December 2024. He followed Frank A. D'Amelio, whom the 10-K for 2021 names as chief financial officer from September 2007. D'Amelio came from Alcatel-Lucent (the 10-K for 2018). This report read no source on how Lowe's or CVS did under Denton.

**Other officers** in the 10-K for 2025:

- Chris Boshoff, chief scientific officer and president of research and development from January 2025. He was chief oncology officer before.
- Andrew Baum, chief strategy and innovation officer from 2024, hired from outside. He was head of global healthcare equity research at Citigroup from 2011 to 2024.
- Alexandre de Germay, chief international commercial officer from December 2023. He was chief executive of Laboratoires Majorelle from 2021 and at Sanofi from 2016 to 2021.
- Aamir Malik, chief US commercial officer from December 2023, at McKinsey before 2021.
- Douglas M. Lankler, chief legal officer from January 2025, and general counsel from December 2013.
- Lidia Fonseca (digital and technology), Michael McDermott (supply and quality) and Payal Sahni (people).

The signatures of the 10-K for 2025 name 12 other directors. Among them are Scott Gottlieb, Mortimer J. Buckley, Shantanu Narayen and James Quincey.

**Insiders' trades.** Our copy of `sec-insiders` holds daily sums of Form 4 filings, not names. So this report can't say for certain which person bought or sold. The sums from 2006-01-04 to 2026-12-01:

- Insiders sold about $354 million in all, and bought about $4.7 million. Sales were $61.8 million in 2006, $47.9 million in 2018 and $46.3 million in 2019. They fell to $7.2 million in 2022, and to less than $0.5 million a year from 2023. Our copy marks no sale as made under a Rule 10b5-1 plan.
- The two largest days of buys are both in August 2026. On 2026-08-05, two directors bought 76,863 shares for $1.96 million. That was the session after the 10-Q for the second quarter, accepted on 2026-08-04 at 11:04 UTC, before the open. On 2026-08-12, one filer who is both an officer and a director bought 38,000 shares for $1.00 million, about $26.34 a share. The 10-K names one executive officer who is a director: Bourla. So this buy is probably his. This report did not check the filing.
- Before 2026, the largest buys were $0.50 million by a director on 2020-08-10, and $0.50 million by a director on 2025-02-14.

## 3. The data

The price source is `yahoo-finance`, symbol `PFE`: 13,747 daily bars from 1972-06-01 to 2026-12-11. Five more datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, dividends and splits | No quotes. The Viatris spin-off is a split factor (below) |
| `sec-edgar` | 8-K events and forms | No Item 2.02 results at all (below) |
| `sec-xbrl` | Fundamentals as filed | Gaps and restated years (below) |
| `sec-text` | The text of Pfizer's 10-K and 10-Q filings from 2000, with measures for 100 of them | No 8-K or proxy text |
| `sec-insiders` | Daily sums of insiders' Form 4 trades | No names, so no person's history |
| `index-history` | S&P 100 membership | One record: a member from 2008-12-02 |
| `gdelt` | News mentions and emotions, from 2023 | Matches the name "pfizer" only |

- **No results days.** `sec-edgar` holds four events for Pfizer: a Form 25-NSE on 2022-03-07 and three `name change` bars. It holds no 8-K Item 2.02. So a rule that reads `8-K 2.02` never sees a Pfizer results day. #2762 is the fault: the fetcher reads only the newest submissions page. The 10-Q acceptance times in `sec-text` give a proxy. From August 2025, each 10-Q was accepted before the open, between 11:00 and 13:20 UTC. This report did not check whether the results release came on the same day.
- **False name changes.** The three `name change` bars are dated 2026-11-16 and 2026-12-01 (twice), and three different pulls saw them. The 10-Q of 2026-11-03 still names "PFIZER INC.". The fetcher reads the end date of EDGAR's newest former name, and that date moves forward with each pull. 17 of the store's 176 companies have such bars (#2851). No strategy reads them.
- **The spin-off as a split.** `yahoo-finance` records a "split" of 1.054 on 2020-11-17, the session after the Upjohn spin-off (section 1). So the adjusted close carries the value of the Viatris shares, but the store has no record that names the distribution. A rule that reads splits sees a split.
- **Fundamentals with gaps.** `sec-xbrl` has no yearly revenue for 2014 or 2015. Revenue for 2018 is $40,825 million, known only from 2021-02-26: the restated figure without Upjohn and consumer healthcare. The figure for 2017 is $52,546 million, which includes them. So revenue appears to fall 22% in 2018 when the business did not shrink that much. `preferred_stock` stops at 2023-12-31. From 2021-12-31, `short_term_investments` holds only the debt securities available for sale, because Pfizer no longer tags the total (#5132). `cogs` jumps from $8,484 million in 2020 to $30,821 million in 2021, with the Covid-19 products. Net income, operating cash flow and capex are yearly only.
- **Index membership.** `index-history` has `PFE` as a member from 2008-12-02, its first page, to now. So the strategies that hold members as known at the time can hold `PFE` over their whole span.
- **Splits and dividends:** the store has splits of 2 for 1 in 1983, 1991, 1995 and 1997, and 3 for 1 in 1999. It has 218 dividends, the last of $0.43 on 2026-11-06, the ex-date.
- **Gaps:** none longer than 7 days. The longest is from 2001-09-10 to 2001-09-17, when the US exchanges closed.
- **News.** `registry/datasets/gdelt.yaml` gives no alias for `PFE`. So `gdelt` counts an article when an organisation in it, cleaned, equals `pfizer`. With thousands of mentions each quarter, the series is thick enough to read (section 7).
- **Survivorship:** `PFE` is in the registry because it is in the S&P 100 universe of the project's strategies.

**What our copy cannot show, and better sources:**

- **Results releases** (EDGAR 8-K Item 2.02, free, high, #2762): the results-day rules can't trade Pfizer without them.
- **The table of patent expiry years** (the 10-K's Item 1, free, high): the text in `sec-text` loses the table. A calendar of each product's loss of exclusivity would date the revenue losses that the 10-Q expects.
- **A point-in-time calendar of drug approvals and trial results** (openFDA and ClinicalTrials.gov, free, medium). The [BioPharmCatalyst review](../literature/biopharmcatalyst.md) found that the free sources cannot give past calendars.
- **Names on Form 4** (`sec-insiders`' source files, free, medium): to give each officer's trades and check the buy of 2026-08-12.
- **Analysts' consensus** (paid, medium): the project's earnings surprise is a proxy from past earnings.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py PFE` through 2026-12-11, unless the text says this report computed them from `yahoo-finance`. They describe the past and test nothing.

- **Return and risk:** the stock returned 10.21% a year, at a volatility of 27.31%. Its Sharpe ratio over bills was 0.33 ± 0.14.
- **Largest loss:** 69.21%, from 1999-04-12 to 2009-03-02. It recovered 1,717 days later, in late 2013.
- **Shape:** the skew is 0.03 and the kurtosis 6.78, against 3 for a normal distribution. The tail exponents are 2.92 ± 0.11 for losses and 3.09 ± 0.12 for gains, so both tails are heavy, and about equal.
- **Autocorrelation:** returns show almost none at lags 1, 5 and 21 (0.008, −0.009 and −0.018, standard error 0.009). Absolute returns show 0.180, 0.160 and 0.102, so volatility clusters.
- **Calendar:** Wednesday has the highest daily mean (+0.111% ± 0.032%) and Thursday the lowest (−0.010% ± 0.032%). November has the highest monthly mean (+0.156% ± 0.054%) and January the lowest (−0.007% ± 0.053%). These are the extremes of 17 means, so chance alone gives some large values.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. The daily mean was +0.096% ± 0.026% in condition 1, +0.028% ± 0.028% in condition 2, +0.012% ± 0.055% in condition 3 and +0.042% ± 0.045% in condition 4. The daily standard deviation rose from 1.41% to 2.01%. Unlike `ABBV`, the stock's mean stayed positive in the turbulent conditions.
- **Benchmarks:** the correlation with SPY is 0.506, with a beta of 0.72 ± 0.02. With AGG it is 0.009, with GLD 0.024 and with BTC-USD 0.068. `PFE` is a low-beta stock.
- **Peers** (computed by this report from daily total returns, from 1972): the correlation with `MRK` is 0.511, with `JNJ` 0.492, with `BMY` 0.485 and with `LLY` 0.467. With `ABBV` it is 0.441 from 2013. In 2026 the highest is with `BMY` (0.618), its partner on Eliquis.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst and the ten best days of the series, from the store's total returns. "Not checked" means that this report read no source for that day. Pfizer's 10-Ks up to the one for 2018 put their financial review in an exhibit, such as the "2018 Financial Report" (Exhibit 13). `sec-text` doesn't hold the exhibits. So the store says little about the reasons for the older moves.

| Date | PFE | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 1987-10-19 | −17.30% | no data | The crash of October 1987 |
| 1987-10-26 | −11.76% | no data | The week after the crash |
| 2004-12-17 | −11.15% | −0.66% | Not checked |
| 2006-12-04 | −10.62% | +0.76% | Not checked |
| 2002-07-15 | −10.62% | +0.53% | Not checked |
| 2009-01-26 | −10.32% | +0.69% | Pfizer announced its agreement to buy Wyeth for $68 billion in cash and stock (the 10-K for 2008) |
| 1999-04-15 | −10.11% | −0.38% | Not checked. Three days after the peak before the largest loss |
| 2005-10-20 | −8.64% | −1.76% | Not checked |
| 2008-10-09 | −8.52% | −6.98% | Not checked. The market fell too |
| 1998-08-31 | −8.49% | −7.13% | Not checked. The market fell too |
| 2021-11-05 | +10.86% | +0.35% | Not checked |
| 1987-10-21 | +10.24% | no data | The rebound after the crash |
| 2008-10-13 | +10.17% | +14.52% | Not checked. The market rose more |
| 1998-10-14 | +9.71% | +0.94% | Not checked |
| 2009-03-12 | +9.62% | +3.94% | Not checked. Ten days after the low of the largest loss |
| 2020-03-13 | +8.96% | +8.55% | A market rally in the Covid crash |
| 1987-10-27 | +8.89% | no data | Not checked |
| 2008-10-28 | +8.72% | +11.69% | Not checked. The market rose more |
| 2008-11-21 | +8.44% | +5.39% | Not checked. The market rose too |
| 1988-01-05 | +8.23% | no data | Not checked |

Six of the worst ten days came with a move in SPY of less than 2%, so they were about the company. Of the seven best days with SPY data, five came with a market rally.

**The years since 2019.** The total returns were −6.9% in 2019 and +3.1% in 2020. They were +66.7% in 2021, when Covid-19 products doubled revenue (section 1), then −10.4% in 2022 and −41.2% in 2023, as that revenue fell. They were −2.2% in 2024, +0.7% in 2025 and +19.2% in 2026 to 2026-12-11. The highest close of the series, by total return, was on 2021-12-16, at $61.25 before dividends. The lowest close since 2023 was $21.59 on 2025-04-10. On a total return basis, the close of 2026-12-11 is about 40% below the high of 2021.

**2026.** The stock closed at $24.90 on 2025-12-31 and at $28.08 at the end of March. It fell to its low close of the year, $23.67, on 2026-06-25, and closed at $24.08 at the end of June. It rose to $28.52 at the end of September and to its high close of the year, $30.79, on 2026-11-04. Then it fell to $27.82 by 2026-12-11. No day of 2026 moved more than 4%. The largest were +3.92% on 2026-02-04, +3.87% on 2026-11-24 and −3.34% on 2026-02-03.

## 5. What drives it

1. **Patents.** A drug company sells a product at a high margin while its patent lasts. The 10-Q expects a large loss of revenue from expiries from 2026 to 2030, faster over the next few years. So the market prices `PFE` on how far new products and purchases replace the old ones. Seagen (2023) added Padcev and other cancer medicines, and Metsera (2025) added obesity candidates (section 1).
2. **The Covid-19 cycle.** Comirnaty and Paxlovid lifted revenue to $101 billion in 2022, and their fall took it to $60 billion in 2023 (section 1). Their revenue in the first nine months of 2026 was $2.0 billion, so their weight is now small. The 10-Q says that the US will end the emergency use declarations for Covid-19 medicines on 2027-06-29.
3. **US drug prices.** The US is Pfizer's largest market. Medicare's negotiated prices apply to Eliquis from 2026, and to Ibrance and Xtandi from 2027. A 340B pilot is planned from January 2027. These, and the agreements on prices and tariffs, set what Pfizer earns there (the 10-Q).
4. **The dividend.** At about 6.2%, the yield is high, and the dividend was more than diluted EPS from 2023 to 2025 (section 1). So the stock may trade in part as an income stock, which a rise in bond yields can hurt. This report did not test that. The 10-Q names "maintaining and, over the long term, growing our dividend" as one of three aims of its capital. Pfizer bought back no stock in 2026.
5. **The market.** The beta to SPY is 0.72. The stock's own risk is larger than its market risk.

**Literature.** Reviews that the project has:

- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it. Our copy has no Pfizer results days (section 3).
- [Event studies](../literature/event-studies.md): the method to measure a return around a dated event, such as the Wyeth announcement of 2009-01-26.
- [Betting against beta](../literature/betting-against-beta.md): low-beta stocks have earned more than the CAPM predicts. `PFE`'s beta is 0.72, and its Sharpe ratio is 0.33.
- [Quality minus junk](../literature/quality-minus-junk.md): profitable, stable, growing firms earn more. Pfizer's net income fell from $31.4 billion in 2022 to $2.1 billion in 2023.
- [Spin-off returns](../literature/spinoff-returns.md): the parent and the spun-off company after a spin-off, as with Viatris in 2020.
- [BioPharmCatalyst](../literature/biopharmcatalyst.md): large moves in drug stocks come on the days of approvals and trial results, but the free sources give no past calendar.
- [In search of attention](../literature/in-search-of-attention.md): attention measures predict short-term returns. Pfizer's share of `gdelt`'s articles fell from 14.0 per 10,000 in 2023Q1 to 3.8 in 2026Q4 (section 7).

Papers with open issues and no review yet:

- **#910:** Lakonishok and Lee (2001) study whether insiders' trades predict returns.
- **#911:** Cohen, Malloy and Pomorski (2012) split insiders' trades into routine and opportunistic ones, and find that only the opportunistic ones predict returns.
- **#1371:** Hartzmark and Solomon (2013), on the higher returns of stocks in the months when they are expected to pay a dividend.

## 6. What the project knows

38 strategies have `PFE` in their universe. None trades it alone, so no verdict below is about `PFE` itself. Most hold S&P 100 members as known at the time, and our copy has `PFE` as a member over the whole span (section 3). The HAR and emotion strategies list their tickers. This report did not check how often each held `PFE`. The table gives the net results in `backtests/`, against buy and hold of the same universe in equal shares where the record has it.

| Strategy | Start | Net return a year | Net Sharpe | Buy and hold Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009 | 22.1% | 1.02 | 0.97 | paper trade |
| `pead-sp100-sue` | 2011 | 15.6% | 0.82 | 1.02 | candidate |
| `sp100-attention` | 2016 | 15.6% | 0.79 | 0.94 | candidate |
| `gross-profitability-sp100` | 2010 | 13.4% | 0.79 | 0.94 | candidate |
| `asset-growth-sp100` | 2010 | 13.3% | 0.70 | 0.94 | candidate |
| `insider-open-market-buyers` | 2008 | 12.8% | 0.68 | 0.99 | candidate |
| `sp100-attention-spike-skip` | 2016 | 11.8% | 0.68 | 0.94 | candidate |
| `sp100-momentum-12-1` | 2009 | 13.6% | 0.64 | 0.97 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.7% | 0.45 | 0.92 | candidate |
| `graham-defensive-eight` | 2016 | 16.8% | 0.80 | 0.92 | **rejected** |
| `graham-defensive-count` | 2016 | 14.9% | 0.76 | 0.92 | **rejected** |
| `emotion-disgust-jump-21d` | 2023 | 12.8% | 0.64 | 0.86 | **rejected** |
| `graham-record-yield-momentum` | 2016 | 10.7% | 0.61 | 0.92 | **rejected** |
| `emotion-sadness-jump-21d` | 2023 | 11.3% | 0.51 | 0.86 | **rejected** |
| `emotion-surprise-jump-21d` | 2023 | 10.7% | 0.49 | 0.86 | **rejected** |
| `insider-net-buyers` | 2008 | 8.9% | 0.43 | 0.99 | **rejected** |
| `har-news-hold-vol-managed-open` | 2024 | 7.9% | 0.39 | 0.85 | **rejected** |
| `emotion-fear-jump-21d` | 2023 | 9.4% | 0.39 | 0.86 | **rejected** |
| `har-hold-vol-managed-open` | 2024 | 7.8% | 0.38 | 0.85 | **rejected** |
| `emotion-anger-jump-5d` | 2023 | 9.0% | 0.36 | 0.94 | **rejected** |
| `har-news-vol-managed-open` | 2024 | 7.5% | 0.35 | 0.85 | **rejected** |
| `har-vol-managed-open` | 2024 | 7.5% | 0.34 | 0.85 | **rejected** |
| `emotion-sadness-jump-5d` | 2023 | 8.9% | 0.34 | 0.94 | **rejected** |
| `emotion-anger-jump-21d` | 2023 | 7.9% | 0.29 | 0.86 | **rejected** |
| `emotion-disgust-jump-5d` | 2023 | 7.0% | 0.25 | 0.94 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.17 | 1.00 | **rejected** |
| `pead-sp100-next-announcement` | 2011 | 1.9% | 0.14 | 1.01 | **rejected** |
| `emotion-fear-jump-5d` | 2023 | 4.7% | 0.08 | 0.94 | **rejected** |
| `emotion-surprise-jump-5d` | 2023 | 4.6% | 0.07 | 0.94 | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.05 | 0.92 | **rejected** |
| `lazy-prices-sp100` | 2009 | 0.3% | −0.22 | 0.98 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.7% | −0.32 | none | **rejected** |
| `emotion-anticipation-jump-21d` | 2023 | −18.0% | −1.70 | 0.86 | **rejected** |
| `emotion-joy-jump-21d` | 2023 | −18.4% | −1.74 | 0.86 | **rejected** |
| `emotion-joy-jump-5d` | 2023 | −25.0% | −2.23 | 0.94 | **rejected** |
| `emotion-anticipation-jump-5d` | 2023 | −25.4% | −2.25 | 0.94 | **rejected** |
| `sp100-weekly-reversal` | 2008 | −45.3% | −3.71 | none | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |

- **The results-day rules** (`pead-sp100-sue`, `pead-sp100-next-announcement`) read `8-K 2.02`, which our copy doesn't have for Pfizer (section 3). So they never trade `PFE`.
- **Rules that read revenue:** `sec-xbrl` restates 2018 revenue without Upjohn and has no revenue for 2014 and 2015 (section 3). A rule that reads the growth in revenue, or the Graham and Piotroski tests, can read a false fall for `PFE` around 2018. The records do not show how each rule ranked `PFE` then.
- **The insider strategies:** `insider-open-market-buyers` and `insider-net-buyers` read `sec-insiders`. Pfizer's insiders sold far more than they bought until 2022, and bought $2.96 million in August 2026 (section 2).
- **The emotion strategies:** `papers/market-psychology/README.md` puts `PFE` second among the members for fear in GDELT's news (4.22 words per 1,000), through its coverage of disease. That is a fault of the word list, not investors' fear.

**Earlier draws.** No earlier draw names `PFE`. `draw-1212162938`, this one, is its first research draw. Of its peers, only [ABBV](ABBV.md) has a report.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-11. In unattended mode, this report read only the project's datasets, so it gives the events that they hold. The returns come from `scripts/ticker_news.py`, against SPY.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-14 | No company event in our data | — | +2.96% | +4.04% |
| 2026-11-03 | The 10-Q for the quarter to 2026-09-27 (accepted 13:19 UTC) | Before the open, so the same session | −2.18% | −2.48% |
| 2026-11-05 | No company event in our data. The market fell | — | −2.96% | +1.45% |
| 2026-11-06 | Ex-dividend date of the $0.43 dividend, declared in October | Known in advance | −0.20% | −0.51% |
| 2026-11-24 | No company event in our data | — | +3.87% | +4.35% |

- **The quarter's results** (from the 10-Q): revenue was $16.6 billion, flat against a year before. Without Comirnaty and Paxlovid it grew 7% operationally. Padcev grew 55%, Lorbrena 43% and Nurtec 33%. Paxlovid fell 63%, Comirnaty 29% and the Prevnar family 10%. Diluted EPS was $0.56 (`sec-xbrl`). In the third quarter, Pfizer announced $1.0 billion more of cost savings, for about $2.0 billion of one-time costs. It also announced $1.5 billion of manufacturing savings, for about $4.0 billion. Both come from 2027 to 2029. The store has no results release, so this report can't say whether the session of 2026-11-03 took the results or only the 10-Q (section 3).
- **Insiders** made no trade in the quarter. The two filings in the store, on 2026-11-16 and 2026-12-01, report no buy and no sale.
- **The stock** closed at $28.52 on 2026-09-30 and at $27.82 on 2026-12-11, a total return of about −1.0% with the dividend. Its high close of the quarter, and of the year, was $30.79 on 2026-11-04, the session after the 10-Q. Its low close of the quarter was $27.40 on 2026-11-20.

**News and emotions.** `gdelt` gives 2,421 mentions of Pfizer in 2026Q4 to 2026-12-07, so its numbers cover 68 days of the quarter. Its share is 3.8 per 10,000 articles, against 5.2 in 2026Q3, 8.0 in 2025Q4 and 14.0 in 2023Q1. So the news writes about Pfizer less each year, with a rise in the second half of 2025. The emotion scores of the quarter are near the ticker's earlier quarters. Fear (3.77) is lower than in any quarter of 2025, and sadness (7.27) is the lowest of the series. Anger (3.96) is far below the 6.17 of 2026Q2. The busiest days were 2026-11-12 (153 mentions, −2.11%, against SPY's −0.36%), 2026-10-02 (116, −1.14%), 2026-11-17 (100, −1.35%), 2026-11-13 (73, +0.21%) and 2026-10-20 (70, +2.28%). Our data holds no company event on any of these days, so this report can't say what the news was.

### Ahead

Known events from 2026-12-12 to the end of 2027Q1 (2027-03-31). This run read no announcement, so each date below is a pattern of the store's past dates or a date that a filing gives.

- **The dividend:** the January ex-dates were 2025-01-24 and 2026-01-23 (`yahoo-finance`). So the next will probably come in late January 2027. The dividend rose by one cent each January from 2022 to 2025, but not in January 2026. The store has no declaration of the next one.
- **Results for 2026 and the 10-K:** the last two 10-Ks were accepted on 2025-02-27 and 2026-02-26. The store has no results release to date them (section 3).
- **US prices:** Medicare's negotiated prices for Ibrance and Xtandi take effect in 2027. The 340B pilot, which is to include Eliquis, Ibrance and Xtandi, is expected to start in January 2027 and is in litigation (the 10-Q).
- **Covid-19:** the US emergency use declarations end on 2027-06-29, after this window (the 10-Q).
- **Metsera:** the contingent value rights pay up to $20.65 a share on three milestones (the 10-Q). They are the start of a Phase 3 trial of a combination, and two FDA approvals. The store does not say when they may come.
- **Index:** `PFE` is an S&P 100 member as `index-history` knows it.
- **Data:** #2762 may add Pfizer's results days, and #2851 may remove its false name changes.

**Company risk.** The store shows no announced split, merger of Pfizer itself or spin-off, and no sign of a delisting risk. The 10-K's Note 16A lists many legal cases, such as patent cases and product cases. This report did not read them in full.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`. One company gives too few events to test, so each idea uses many stocks.

- **Buy after a chief executive's first open-market buy in years.** Pfizer's insiders sold far more than they bought from 2006 to 2022 and bought little after. Then an officer-director, probably the chief executive, bought $1.0 million on 2026-08-12 (section 2). Rule: at each day, find the S&P 100 members where one officer-director bought more than $250,000 of shares in the open market. Keep those with no such buy in the three years before. Hold each in equal shares for six months. Source: Cohen, Malloy and Pomorski (2012, #911), and Lakonishok and Lee (2001, #910). The first find that only insiders' trades that break their routine predict returns. It is a trial in the family of `insider-open-market-buyers`. Refuted if the net excess return over equal weights of the members is not positive after costs, or if the DSR is under 0.95. `data_through: 2026-12-11`.
- **Hold members in the month of their expected dividend.** Pfizer's ex-dates come in the same months each year: late January, early May, late July and early November (section 7). Rule: each month, hold in equal shares the S&P 100 members that went ex-dividend in the same month a year before. Source: Hartzmark and Solomon (2013, #1371). Refuted if it does not beat equal weights of the members after costs and the tax on dividends (`open_familyoffice/costs/tax.py`). Also refuted if the DSR is under 0.95. `data_through: 2026-12-11`.
- **Drift after a 10-Q day of a large drug company.** Our copy has no results days for Pfizer, but `sec-text` gives each 10-Q's acceptance time (section 3). Rule: on each 10-Q accepted before the open by `PFE`, `MRK`, `BMY`, `JNJ`, `LLY` or `ABBV`, take the session's return less SPY's. If it is more than 2% either way, hold the stock in that direction for 20 sessions. Source: [post-earnings drift](../literature/post-earnings-drift.md), with the 10-Q as a proxy for the results date. Refuted if the mean net return over 20 sessions is not positive with a t-statistic over 2, or if the DSR is under 0.95. `data_through: 2026-12-11`.
