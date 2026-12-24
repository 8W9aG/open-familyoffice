---
ticker: ALL
written: 2026-12-14T09:45:00Z
quarter: 2026Q4
data_through: 2026-12-11
driver: ""
summary: >-
  The common stock of The Allstate Corporation, the third largest personal property and casualty
  insurer in the US, whose results turn on auto claims and on storms. The stock is up 13.2% this
  quarter while SPY fell, after a third quarter with $1.65 billion of catastrophe losses. Our
  copy has its results days only from 2018, and `index-history` has it out of the S&P 100 since
  2021, so most S&P 100 rules could not hold it after that.
sources:
  - "Registry dataset yahoo-finance, series ALL (daily bars, 1993-06-03 to 2026-12-11), and series SPY"
  - "Registry dataset sec-text, the 10-K for the year to 2025-12-31 of CIK 899051, accepted 2026-02-20 (accession 0000899051-26-000031): Item 1, Information about our Executive Officers, Item 5, Item 7 and the signatures"
  - "Registry dataset sec-text, the 10-Qs of CIK 899051 accepted 2026-04-29, 2026-08-05 and 2026-11-04 (accessions 0000899051-26-000075, -000118 and -000157): MD&A, Item 2, Item 5 and the notes on contingencies"
  - "Registry dataset sec-edgar, series 899051 (43 Item 2.02 events, 2018-05-01 to 2026-11-04)"
  - "Registry dataset sec-insiders, series 899051 (Form 4 daily sums, 2006-01-04 to 2026-12-10)"
  - "Registry dataset sec-xbrl, series 899051.* (revenue, net_income, eps_diluted, dividends_per_share, operating_cash_flow, equity, long_term_debt, shares_outstanding)"
  - "Registry dataset index-history, series sp100.ALL"
  - "Registry dataset gdelt, series ALL@hourly and _all@hourly"
  - registry/tickers/ALL.yaml
  - "backtests/*.json for the units in section 6"
  - docs/literature/post-earnings-drift.md
  - docs/literature/event-studies.md
  - docs/literature/buffett-letters.md
  - docs/literature/buffetts-alpha.md
  - docs/literature/noaa.md
  - docs/literature/quality-minus-junk.md
  - "Ikenberry, D., Lakonishok, J., & Vermaelen, T. (1995). Market underreaction to open market share repurchases. Journal of Financial Economics, 39(2-3), 181-208."
  - "Lakonishok, J., & Lee, I. (2001). Are insider trades informative? Review of Financial Studies, 14(1), 79-111."
  - "Cohen, L., Malloy, C., & Pomorski, L. (2012). Decoding inside information. Journal of Finance, 67(3), 1009-1043."
  - "Huson, M. R., Malatesta, P. H., & Parrino, R. (2004). Managerial succession and firm performance. Journal of Financial Economics, 74(2), 237-275."
---

## 1. What it is

`ALL` is the common stock of The Allstate Corporation (SEC CIK 899051). It trades on the New York Stock Exchange in US dollars, and is also listed on NYSE Texas (the 10-K for 2025, Item 5). The 10-Q for the third quarter of 2026 gives 247.4 million shares outstanding on 2026-10-19 (`sec-xbrl`). At the close of $251.04 on 2026-12-11, that count is worth about $62 billion.

An unattended run wrote this report. It read the project's registered datasets, the text of Allstate's 10-K and 10-Q filings in the Volume's `sec-text` copy, the `backtests/` records and `docs/literature/`. It fetched no web page. `registry/tickers/ALL.yaml` does not list `sec-text` as a source of `ALL`. But the Volume holds 111 of Allstate's filings from 1999 on, because `lazy-prices-sp100` reads them. The facts about the business come from two filings, unless the text names another source. They are the 10-K for 2025, accepted 2026-02-20, and the 10-Q for the third quarter of 2026, accepted 2026-11-04.

**Business.** The 10-K calls Allstate the "3rd largest personal property and casualty insurer in the United States", by 2024 statutory premiums written. It had 211 million policies in force, 53,000 employees and an investment portfolio of $83.24 billion at the end of 2025. It has four reportable segments:

| Segment | What it holds (the 10-K) |
| --- | --- |
| Allstate Protection | Private passenger auto, homeowners, other personal lines and commercial insurance, under the Allstate, National General, Direct Auto and Answer Financial brands. 93.9% of the premiums and contract charges of 2025 |
| Run-off Property-Liability | Policies written from the 1960s to the mid-1980s, with asbestos, environmental and other claims |
| Protection Services | Protection plans for consumer products, roadside assistance, dealer services, identity protection, and Arity's telematics data |
| Corporate | The holding company and some non-insurance work |

- **Distribution:** over 27,400 exclusive agents and licensed sales staff, and about 58,700 independent agent locations. About 2,200 sales staff work in contact centres and online (the 10-K).
- **Sales of businesses.** Allstate sold its life businesses in 2021. Allstate Life Insurance Company of New York went to Wilton Reassurance. Allstate Life Insurance Company and Allstate Assurance Company went to Everlake (the 10-Q, contingencies). It sold its employer voluntary benefits and group health businesses in 2025. Their gains are in the results of 2025 (the 10-Q, MD&A).

**Results, as filed.** `sec-xbrl` gives these yearly values. The figure that `sec-xbrl` calls revenue is total revenues.

| Year | Revenue | Net income | Diluted EPS | Operating cash flow | Dividends a share |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2019 | $41,541 million | $4,847 million | $14.03 | $5,129 million | $2.00 |
| 2020 | $41,909 million | $5,576 million | $17.31 | $5,491 million | $2.16 |
| 2021 | $50,601 million | $1,614 million | $5.01 | $5,116 million | $3.24 |
| 2022 | $51,411 million | −$1,289 million | −$5.14 | $5,121 million | $3.40 |
| 2023 | $57,094 million | −$188 million | −$1.20 | $4,228 million | $3.56 |
| 2024 | $64,106 million | $4,667 million | $16.99 | $8,931 million | $3.68 |
| 2025 | $67,685 million | $10,282 million | $38.06 | $10,110 million | $4.00 |

So Allstate lost money in 2022 and 2023, and earned more in 2025 than in any year of the table. At 2026-09-30, Allstate shareholders' equity was $32.31 billion and long-term debt $7.49 billion (`sec-xbrl`). Book value a diluted common share was $120.23, up 25.3% in a year. The return on average common equity over the 12 months to 2026-09-30 was 41.3% (the 10-Q).

**Payouts.** Allstate paid $1.00 a share on 2026-01-02, then $1.08 on 2026-04-01, 2026-07-01 and 2026-10-01. At $251.04, $4.32 a year is about 1.7%. On 2026-02-04 the board authorised $4.00 billion of buybacks, to be complete by 2028-02-29. In the first nine months of 2026, Allstate bought back 13 million shares, 4.9% of the count at the end of 2025, for $2.91 billion. $1.35 billion of the authorisation was left at 2026-09-30 (the 10-Q). The share count fell from 261.7 million on 2025-10-20 to 247.4 million on 2026-10-19 (`sec-xbrl`).

**Ratings.** At 2025-12-31, the holding company's senior debt was rated A3 by Moody's, BBB+ by S&P Global Ratings and a- by A.M. Best. Allstate Insurance Company's financial strength was rated Aa3, A+ and A+ (the 10-K, Item 7).

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 1.51 million shares, or about $354 million (`yahoo-finance`). The median daily range was 2.1% of the close. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum: about 0.2 basis points at $251.04. The registry gives `ALL` a quoted spread of 2.17 basis points since 2013, from the SEC's market data (`registry/tickers/ALL.yaml`). The 10-K gives 51,225 holders of record on 2026-01-30.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE) (`open_familyoffice/withholding/`). At a yield near 1.7%, 30% withholding costs about 0.5% a year.

## 2. Who runs it

Each role and earlier job below comes from the 10-K for 2025, "Information about our Executive Officers", which gives the officers as of 2026-02-01. Our copy of `sec-edgar` for `ALL` holds no Item 5.02 event. This report read no proxy statement. So it gives no pay, and no day on which Allstate announced a change.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| Chief executive | Thomas J. Wilson | January 2007 | Promoted. President from June 2005 |
| Chair of the board | Thomas J. Wilson | May 2008 | The same person. Richard T. Hume signs the 10-K as lead director |
| Chief financial officer | John E. Dugenske | October 2025 | Promoted. President, Investments and Corporate Strategy of Allstate Insurance Company from September 2022 |
| Chief operating officer | Mario Rizzo | October 2025 | Promoted. Chief financial officer from January 2018 to September 2022 |

**Thomas Wilson** (68 in the 10-K) is chair, president and chief executive. He was president from June 2005 to January 2015 and again from February 2018, chief executive from January 2007, and chair from May 2008. He has run Allstate for about 20 years. The stock's total return over his time as chief executive was:

| Period | ALL | SPY |
| --- | ---: | ---: |
| 2006-12-29 to 2009-03-09 | −76.7% | −49.8% |
| 2009-03-09 to 2026-12-11 | +2,577% | +1,323% |
| 2006-12-29 to 2026-12-11 | +522% | +614% |

The 10-K gives months, not days, so the table starts at the last close of 2006. A history written today knows how each part went (*Hindsight caution*). The 10-K and 10-Qs that this report read name no restatement, enforcement action or lawsuit against him.

**John Dugenske** (59) became chief financial officer in October 2025. He has run Allstate's investments since 2018. He was chief investment and corporate strategy officer from January 2018, and president, Investments and Financial Products from January 2020. He became president, Investments and Corporate Strategy in September 2022. He followed **Jesse E. Merten** (51), chief financial officer from September 2022 to October 2025, who now runs Property-Liability. Merten adopted a Rule 10b5-1 plan on 2026-09-23 to sell up to 10,555 shares, to expire on 2027-04-14 (the 10-Q, Item 5).

**Other officers** in the 10-K:

- Elizabeth Brady: marketing, customers and communications, from 2020.
- Andréa Carter: human resources, from May 2025. She came from Global Payments.
- Christine DeBiase: chief legal officer and general counsel, from January 2023. She came from Brighthouse Financial.
- Eric Ferren: controller and chief accounting officer, from May 2024.
- Suren Gupta: Protection Products and Enterprise Services.
- Zulfikar Jeevanjee: chief information officer, from October 2022. He came from CVS Health.
- Mark Prindiville: chief risk officer, from May 2020.

So the changes of October 2025 moved three officers between jobs. None came from outside.

The signatures name eleven directors other than Wilson: Donald E. Brown, Kermit R. Crawford, Richard T. Hume, Margaret M. Keane, Siddharth N. Mehta, Maria R. Morris, Jacques P. Perold, Andrea Redmond, Judith A. Sprieser, Perry M. Traquina and Monica J. Turner, with Hume as lead director.

**Insiders' trades.** Our copy of `sec-insiders` holds daily sums of Form 4 filings, not names. So this report can't say for certain which person bought or sold. The sums from 2006-01-04 to 2026-12-10:

- Insiders sold about $865 million in all, and bought about $3.5 million. No filing reports a buy after 2015. The largest buy was $1.52 million by a director on 2006-09-22. The last was $0.67 million on 2015-06-24.
- Sales grew in the last three years: $85.0 million in 2024, $103.7 million in 2025 and $113.6 million in 2026 to 2026-12-10. The largest day was 2020-05-12, when two filings, by an officer and director and an officer, sold $66.8 million.
- **This quarter.** On 2026-11-10, two filings by officers, one also a director, sold $18.7 million, known at 22:20 UTC, after the close. On 2026-11-12, one filing by an officer and director sold 130,917 shares for $34.0 million, known at 22:41 UTC, after the close. Neither day has a filing marked as made under a Rule 10b5-1 plan. The 10-K names one officer who is also a director, Wilson, so the sale of 2026-11-12 is probably his. This report did not check the filing. In the third quarter, filings sold $8.9 million on 2026-08-11 and $14.9 million on 2026-08-12, after the results of 2026-08-05.

## 3. The data

The price source is `yahoo-finance`, symbol `ALL`: 8,440 daily bars from 1993-06-03 to 2026-12-11. Five more datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars | No quotes |
| `sec-edgar` | 8-K events, with Item 2.02 results days | Item 2.02 only from 2018-05-01. No Item 5.02 |
| `sec-xbrl` | Fundamentals as filed | Total revenues, not premiums. No catastrophe losses |
| `sec-text` | 10-K and 10-Q text and measures | Not listed in `registry/tickers/ALL.yaml` |
| `sec-insiders` | Daily sums of insiders' Form 4 trades | No names |
| `index-history` | S&P 100 membership | A member from 2008-12-02 to 2021-03-22 only |
| `gdelt` | News mentions and emotions, from 2023 | Few mentions: about 0.2 to 0.6 per 10,000 articles |

- **Results days.** `sec-edgar` holds 43 Item 2.02 events, from 2018-05-01 to 2026-11-04. It has none before 2018, though Allstate has filed since the 1990s. #2762, the fetcher that reads only the newest submissions page, may be the cause. This report did not check. Each regular release came after the close, between 20:15 and 23:15 UTC, so the next session took it. From 2022-04-21 to 2024-04-18 Allstate filed nine more Item 2.02 events, each about two weeks before a regular release. Five of these came before the open, at 11:45 to 13:00 UTC. This report did not read their text, so it can't say what they held. A rule that reads `8-K 2.02` as a results day counts them as results days too.
- **Membership.** `index-history` has `ALL` in the S&P 100 from 2008-12-02, its first page, to 2021-03-22. So a rule that holds members as known then can hold `ALL` only in that span. This report has no other source on the change of 2021.
- **Fundamentals.** `sec-xbrl` holds company totals. An insurer's results turn on its premiums earned, its loss ratio and its catastrophe losses, which `sec-xbrl` does not hold. The 10-Q text gives them each quarter.
- **Adjustments.** The adjusted closes take off dividends. The close of 1993-06-03 is $14.69, with an adjusted close of $6.80.
- **Gaps:** none longer than 7 days. The longest is 2001-09-10 to 2001-09-17, when the market closed after the attacks of 2001-09-11.
- **News:** `gdelt` counts an article when an organisation in it, cleaned, equals `allstate`. `registry/tickers/ALL.yaml` gives no aliases. National General and Arity are not counted. The series starts in 2023Q1.

**What our copy cannot show, and better sources:**

- **Results days before 2018** (EDGAR, free, high): #2762.
- **Catastrophe losses and combined ratios each quarter** (the 10-Qs, free, high): the main cause of the results' swings (section 5).
- **Storm data** (NOAA, free, medium): [NOAA](../literature/noaa.md) is a planned source with no code in the repo. It could date the large wind, hail and hurricane events before Allstate reports their losses.
- **Names on Form 4** (`sec-insiders`' source files, free, medium): to give each officer's trades.
- **8-K Item 5.02 and proxy text** (EDGAR, free, medium): for the days of changes of officer and for pay.
- **S&P 100 membership after 2021** (S&P Dow Jones Indices, paid, low): to check the change of 2021-03-22.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py ALL` through 2026-12-11, unless the text says this report computed them from `yahoo-finance`. They describe the past and test nothing.

- **Return and risk:** the stock returned 11.37% a year, at a volatility of 29.92%. Its Sharpe ratio over bills was 0.43 ± 0.17.
- **Largest loss:** 77.04%, from 2006-12-27 to 2009-03-09, in the financial crisis. It recovered 1,683 days later, in October 2013.
- **Shape:** the skew is −0.16 and the kurtosis 19.62, against 3 for a normal distribution. The tail exponents are 2.28 ± 0.11 for losses and 2.56 ± 0.12 for gains, so both tails are heavy, and the loss tail more so.
- **Autocorrelation:** returns show −0.055, −0.032 and −0.024 at lags 1, 5 and 21 (standard error 0.011). The lag-1 value is five standard errors below zero, so a day's move partly reverses the next day. Absolute returns show 0.315, 0.279 and 0.217, so volatility clusters strongly.
- **Calendar:** Friday has the highest daily mean (+0.110% ± 0.042%) and Wednesday the lowest (−0.024% ± 0.047%). April has the highest monthly mean (+0.156% ± 0.073%) and January the lowest (−0.070% ± 0.073%). These are the extremes of 17 means, so chance alone gives some large values.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. The daily mean was +0.128% ± 0.026% in condition 1, +0.064% ± 0.034% in condition 2, −0.071% ± 0.068% in condition 3 and +0.011% ± 0.060% in condition 4. The daily standard deviation rose from 1.41% to 2.45%.
- **Benchmarks:** the correlation with SPY is 0.558, with a beta of 0.90 ± 0.04. With AGG it is −0.003, with GLD −0.003 and with BTC-USD 0.071.
- **Dependency graph:** the latest build has no usable edge.

**Results days** (computed by this report from `sec-edgar` and `yahoo-finance`). On the 43 sessions that took an Item 2.02 event, the mean absolute return less SPY's was 3.27%. On the other sessions from 2018-05-02 it was 1.06%. Before SPY is taken off, the largest were −12.9% on 2022-10-20, −7.2% on 2021-11-04 and −6.4% on 2022-04-22. Next came −6.0% on 2018-11-01, −5.9% on 2023-01-19 and +5.9% on 2023-07-20. Four of those six took one of the extra releases of 2022 to 2024 (section 3). In 2025 and 2026 the returns less SPY were −0.9%, −1.3%, +6.1%, +2.8%, +5.2%, +1.3%, +4.1% and +3.5%.

**The largest moves.** "Not checked" means that this report read no source for that day.

| Date | ALL | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2008-10-08 | −21.2% | −2.5% | The financial crisis. Not checked |
| 2009-01-29 | −20.7% | −3.2% | The financial crisis. Not checked |
| 2008-11-19 | −20.4% | −6.4% | The financial crisis |
| 2020-03-18 | −14.1% | −5.1% | The Covid crash |
| 2022-10-20 | −12.9% | −0.8% | An Item 2.02 event of 2022-10-19, after the close, two weeks before the results |
| 2001-07-19 | −12.6% | +0.9% | Not checked |
| 2008-11-13 | +21.7% | +6.2% | A rally in the crisis of 2008 |
| 2008-10-13 | +19.5% | +14.5% | A market rally in the crisis of 2008 |
| 2008-11-21 | +18.9% | +5.4% | A rally in the crisis of 2008 |
| 2008-12-16 | +16.8% | +4.7% | A rally in the crisis of 2008 |

Thirteen of the 16 largest moves came from October 2008 to May 2009. Allstate held life businesses until 2021 (section 1), but this report read no filing of 2008 or 2009.

**The years since 2018.** The returns, with dividends, were −19.5% in 2018, +38.8% in 2019, −0.1% in 2020 and +9.9% in 2021. They were +18.4% in 2022, +6.4% in 2023, +40.6% in 2024, +10.1% in 2025 and +22.4% in 2026 to 2026-12-11. In 2022, the stock rose 18.4% while SPY fell 18.2%, though Allstate lost money that year. In 2023, when it lost money again, it rose 6.4% against SPY's 26.2%.

**2026.** The stock closed at $208.15 on 2025-12-31. Its low close of the year was $192.28 on 2026-01-16. It rose 5.2% less SPY on the results day of 2026-02-05 and 4.1% on that of 2026-08-06. That day's close, $275.11, is its highest ever. It closed at $221.86 on 2026-09-30, after a third quarter with large storm losses (section 7).

## 5. What drives it

1. **Auto claims against auto prices.** Allstate Protection writes 93.9% of the premiums (section 1). When the cost of claims rises faster than prices, results fall. Allstate lost money in 2022 and 2023 (section 1), but this report read no filing of those years to give the cause. The 10-Q gives the rates implemented and the loss ratios each quarter.
2. **Catastrophes.** Storms, hail, wildfires and freezes hit homeowners' results. Catastrophe losses were $1.65 billion in the third quarter of 2026, $1.09 billion more than a year before, from two large wind and hail events. Over the first nine months of 2026 they were $4.61 billion, $138 million less than in 2025. The losses of 2025 held $1.11 billion from the California wildfires (the 10-Q). These losses come in no fixed pattern, so they drive the quarter's surprise.
3. **Reserves.** A change in the estimate of past years' claims moves the results. In the third quarter of 2026, claims of the first half of 2026 cut the auto loss ratio by 1.6 points (the 10-Q).
4. **Investment income.** Net investment income was $1.18 billion in the third quarter of 2026, up $228 million, from both market-based and performance-based results (the 10-Q). The portfolio was $87.38 billion at 2026-09-30. [Buffett's letters](../literature/buffett-letters.md) and [Buffett's alpha](../literature/buffetts-alpha.md) describe how an insurer's float pays for its investments.
5. **The return of capital.** The buybacks of 2026 took 4.9% of the shares in nine months, about 6% of the company's value a year at that pace. The dividend adds about 1.7% (section 1).
6. **The market.** The beta to SPY is 0.90, and the correlation 0.56. In 2026Q4 the stock rose 13.2% while SPY fell 7.5% (section 7).

**Literature.** Reviews that the project has:

- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it. Our copy has 43 Item 2.02 events for Allstate (section 3).
- [Event studies](../literature/event-studies.md): the method to measure a return around a dated event, such as a catastrophe or a release.
- [Quality minus junk](../literature/quality-minus-junk.md): profitable, stable, growing firms earn more. Allstate's earnings swing from losses in 2022 and 2023 to a record in 2025, so it scores low on stability.
- [NOAA](../literature/noaa.md): free weather data that could date storms. No code in the repo uses it.

Papers with open issues and no review yet:

- **#1368:** Ikenberry, Lakonishok and Vermaelen (1995) find that the market underreacts to open market buybacks.
- **#910:** Lakonishok and Lee (2001) study whether insiders' trades predict returns.
- **#911:** Cohen, Malloy and Pomorski (2012) split insiders' trades into routine and opportunistic ones, and find that only the opportunistic ones predict returns.
- **#2618:** Huson, Malatesta and Parrino (2004) study how firms do after a change of chief executive.

## 6. What the project knows

40 strategies have `ALL` in their universe, and no portfolio names it. None trades it alone, so no verdict below is about `ALL` itself. Most hold S&P 100 members as known at the time, and `index-history` has `ALL` as a member only from 2008-12-02 to 2021-03-22 (section 3). So:

- The rules that test `member(sp100)` and start before 2021 could hold `ALL` only up to 2021-03-22. These are the accruals, gross profitability, asset growth, share count, momentum, PEAD, Piotroski, Graham, EPV, insider, attention, lazy prices and weekly reversal rules.
- The HAR rules start in 2024 and test membership, so they never could hold `ALL`.
- The emotion rules don't test membership, so they could hold `ALL` from 2023. This report did not check how often each held it.

The table gives the net results in `backtests/`, against buy and hold of the same universe where the record has it.

| Strategy | Start | Net return a year | Net Sharpe | Buy and hold Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009 | 22.1% | 1.02 | 0.97 | candidate |
| `share-count-shrink-sp100` | 2010 | 13.5% | 0.81 | 0.94 | candidate |
| `sp100-attention` | 2016 | 15.6% | 0.79 | 0.94 | candidate |
| `gross-profitability-sp100` | 2010 | 13.4% | 0.79 | 0.94 | candidate |
| `asset-growth-sp100` | 2010 | 13.3% | 0.70 | 0.94 | candidate |
| `insider-open-market-buyers` | 2008 | 12.8% | 0.68 | 0.99 | candidate |
| `sp100-attention-spike-skip` | 2016 | 11.8% | 0.68 | 0.94 | candidate |
| `pead-sp100-sue` | 2011 | 11.8% | 0.66 | 0.98 | candidate |
| `sp100-momentum-12-1` | 2009 | 13.6% | 0.64 | 0.97 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.7% | 0.45 | 0.92 | candidate |
| `graham-defensive-eight` | 2016 | 16.8% | 0.80 | 0.92 | **rejected** |
| `har-news-hold-vol-managed-open-wide` | 2024 | 12.4% | 0.76 | 0.85 | **rejected** |
| `graham-defensive-count` | 2016 | 14.9% | 0.76 | 0.92 | **rejected** |
| `emotion-disgust-jump-21d` | 2023 | 12.8% | 0.64 | 0.86 | **rejected** |
| `graham-record-yield-momentum` | 2016 | 10.7% | 0.61 | 0.92 | **rejected** |
| `emotion-sadness-jump-21d` | 2023 | 11.4% | 0.51 | 0.86 | **rejected** |
| `emotion-surprise-jump-21d` | 2023 | 10.7% | 0.49 | 0.86 | **rejected** |
| `insider-net-buyers` | 2008 | 8.9% | 0.43 | 0.99 | **rejected** |
| `emotion-fear-jump-21d` | 2023 | 9.4% | 0.39 | 0.86 | **rejected** |
| `har-news-hold-vol-managed-open` | 2024 | 7.9% | 0.39 | 0.85 | **rejected** |
| `har-hold-vol-managed-open` | 2024 | 7.9% | 0.38 | 0.85 | **rejected** |
| `emotion-anger-jump-5d` | 2023 | 9.0% | 0.36 | 0.94 | **rejected** |
| `har-news-vol-managed-open` | 2024 | 7.5% | 0.35 | 0.85 | **rejected** |
| `har-vol-managed-open` | 2024 | 7.5% | 0.34 | 0.85 | **rejected** |
| `emotion-sadness-jump-5d` | 2023 | 8.9% | 0.34 | 0.94 | **rejected** |
| `emotion-anger-jump-21d` | 2023 | 7.9% | 0.29 | 0.86 | **rejected** |
| `emotion-disgust-jump-5d` | 2023 | 7.0% | 0.25 | 0.94 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.17 | 1.00 | **rejected** |
| `emotion-fear-jump-5d` | 2023 | 4.7% | 0.08 | 0.94 | **rejected** |
| `emotion-surprise-jump-5d` | 2023 | 4.6% | 0.07 | 0.94 | **rejected** |
| `pead-sp100-next-announcement` | 2011 | −0.8% | 0.02 | 0.98 | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.05 | 0.92 | **rejected** |
| `lazy-prices-sp100` | 2009 | 0.3% | −0.22 | 0.98 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.7% | −0.32 | none | **rejected** |
| `emotion-anticipation-jump-21d` | 2023 | −18.0% | −1.70 | 0.86 | **rejected** |
| `emotion-joy-jump-21d` | 2023 | −18.4% | −1.74 | 0.86 | **rejected** |
| `emotion-joy-jump-5d` | 2023 | −25.0% | −2.23 | 0.94 | **rejected** |
| `emotion-anticipation-jump-5d` | 2023 | −25.4% | −2.25 | 0.94 | **rejected** |
| `sp100-weekly-reversal` | 2008 | −45.3% | −3.71 | none | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |

- **The results-day rules** (`pead-sp100-sue`, `pead-sp100-next-announcement`) read `8-K 2.02`. They see Allstate's events only from 2018 (section 3), and test membership, so they could use only the eleven events up to 2021-03-22.
- **The insider strategies:** `insider-open-market-buyers` reads buys on the open market. No Allstate insider bought after 2015 (section 2), so it never chose `ALL` on that signal after then.
- **The emotion strategies** read `gdelt`, where Allstate has few mentions (section 7). A jump in an emotion over few articles can come from one story.

**Earlier draws.** No earlier draw names `ALL`. `draw-1214094150`, this one, is its first research draw. No other insurer has a report in `docs/tickers/`.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-11. In unattended mode, this report read only the project's datasets, so it gives the events that they hold. The returns come from `scripts/ticker_news.py`, against SPY.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-16 | No company event in our data | — | +3.46% | +4.56% |
| 2026-10-22 | No company event in our data | — | +3.21% | +4.39% |
| 2026-11-05 | Results for the third quarter (8-K Item 2.02, 21:16 UTC on 2026-11-04) and the 10-Q (21:18 UTC) | After the close, so the next session | −0.87% | +3.54% |
| 2026-11-06 | No company event in our data | — | −4.47% | −4.78% |
| 2026-11-11 | Form 4s by two officers for $18.7 million of sales, known at 22:20 UTC on 2026-11-10 | After the close, so the next session | +0.41% | −0.91% |
| 2026-11-13 | A Form 4 by an officer and director for $34.0 million of sales, known at 22:41 UTC on 2026-11-12 | After the close, so the next session | +0.36% | +0.72% |
| 2026-12-11 | No company event in our data | — | −3.64% | −3.90% |

- **The quarter's results** (from the 10-Q): net income applicable to common shareholders fell $1.67 billion to $2.05 billion, against the third quarter of 2025. Catastrophe losses rose to $1.65 billion, and 2025 had a gain on the sale of group health. Total revenues rose 0.5% to $17.35 billion. Book value a diluted share rose to $120.23. The store has no text of the release, so this report gives the 10-Q's figures, which the market had at the same time.
- **The stock** closed at $221.86 on 2026-09-30 and at $251.04 on 2026-12-11, up 13.2%, while SPY fell 7.5%. On the results day, SPY fell about 4.4%, so the stock beat it by 3.5% while it fell 0.9%. Our data names no cause for the moves of 2026-10-16, 2026-10-22, 2026-11-06 and 2026-12-11.
- **Insiders** sold on 2026-11-10 and 2026-11-12, after the results, with no filing marked as made under a plan (section 2). No insider bought.
- **Dividend:** $1.08 a share, paid on 2026-10-01 (the 10-Q).

**News and emotions.** `gdelt` gives 120 mentions of "allstate" in 2026Q4 to 2026-12-08, on 45 days, so its numbers cover 69 days of the quarter. Its share is 0.3 per 10,000 articles, against 0.2 in 2026Q3 and 2025Q4, and 0.6 in 2025Q1, the highest of the series. So the news names Allstate rarely, and a few stories move each emotion. Sadness (7.71) is the highest since 2023Q4. Anger (2.76) is near its usual level, far under the 5.29 of 2026Q1. The busiest days were 2026-10-06 (22 mentions), 2026-10-05 (15), 2026-11-30 (7), 2026-11-08 (5) and 2026-10-21 (4). None of them is a day with an event in our data, and the results day was not among them. This report read no article to say what the news of 2026-10-05 and 2026-10-06 was.

### Ahead

Known events from 2026-12-12 to the end of 2027Q1 (2027-03-31). This run read no announcement, so each date below is a date that a filing gives, or a pattern of the store's past dates.

- **Debt:** $550 million of debt is due in December 2026 (the 10-Q).
- **Dividend:** the last four payments came on the first business day of January, April, July and October (the 10-Q). So the next will probably come on 2027-01-04, and the one after on 2027-04-01. The store has no record of the declaration.
- **Results for 2026:** the last two fourth-quarter releases came on 2025-02-05 and 2026-02-04, after the close (`sec-edgar`). So the next will probably come in early February 2027, after the close. The 10-K for 2025 was accepted on 2026-02-20, so the next 10-K will probably come in late February.
- **Buybacks:** $1.35 billion of the authorisation was left at 2026-09-30. At the pace of the first nine months, about $0.97 billion a quarter, it would run out in early 2027.
- **Insiders:** Merten's Rule 10b5-1 plan to sell up to 10,555 shares runs to 2027-04-14 (section 2).
- **Catastrophes:** winter storms and freezes fall in the window. The 10-Q gives a ten-year average effect of catastrophes of 10.3 points on the combined ratio for the first nine months.
- **Index:** `index-history` has `ALL` out of the S&P 100 since 2021-03-22.

**Company risk.** The store shows no announced split, merger of Allstate itself or spin-off, and no sign of a delisting risk. For the legal matters where Allstate can estimate it, the 10-Q gives a range of reasonably possible loss above the amounts accrued. The range is zero to $137 million, pre-tax.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`. One company gives too few events to test, so each idea uses many stocks.

- **Insurers after a quarter of large storm losses.** Allstate's results swing with catastrophe losses, which the market can estimate before the release from the weather (section 5). Rule: from each property and casualty insurer's 10-Q in `sec-text`, read the catastrophe losses as a share of premiums earned. Hold those whose share rose most against the same quarter a year before, for 60 sessions from the 10-Q's acceptance. The benchmark is an equal weight of the insurers. Source: [post-earnings drift](../literature/post-earnings-drift.md), with the catastrophe share in place of the surprise. Refuted if the net return less the equal weight is not positive with a t-statistic over 2, or if the DSR is under 0.95. It needs the catastrophe figure parsed from the text, and enough insurers in the registry. `data_through: 2026-12-11`.
- **Buy after large buybacks.** Allstate bought back 4.9% of its shares in nine months of 2026 (section 1). Rule: each quarter, read `sec-xbrl`'s `shares_outstanding` as known then. Hold in equal shares the 10 stocks of the universe whose count fell most over the last four quarters. Source: Ikenberry, Lakonishok and Vermaelen (1995, #1368). It is a trial in the family of `share-count-shrink-sp100`. Refuted if it does not beat equal weights of the universe after costs, or if the DSR is under 0.95. `data_through: 2026-12-11`.
- **Avoid stocks after a large sale by an officer outside a plan, after the results.** Allstate's officers sold $52.7 million in the week after the results of 2026-11-04, with no filing marked as made under a plan (section 2). Rule: each day, find the stocks of the universe where filings by an officer sold more than $10 million outside a plan. Count only sales within 10 sessions after a results day. Exclude them for three months from an equal-weight portfolio of the universe. Source: Cohen, Malloy and Pomorski (2012, #911), and Lakonishok and Lee (2001, #910). It is a trial in the family of `insider-net-buyers`. Refuted if the portfolio does not beat equal weights of the universe after costs, or if the DSR is under 0.95. `data_through: 2026-12-11`.
- **Long-tenure chief executives.** Wilson has run Allstate for about 20 years (section 2). Rule: from the "executive officers" table of each 10-K in `sec-text`, find each chief executive's start year. Hold in equal shares the stocks whose chief executive has served more than 10 years, for 12 months from the 10-K's acceptance. Source: Huson, Malatesta and Parrino (2004, #2618), who study firms' results around changes of chief executive. Refuted if the net excess return over equal weights of the universe is not positive after costs, or if the DSR is under 0.95. `data_through: 2026-12-11`.
