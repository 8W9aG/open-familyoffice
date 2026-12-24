---
ticker: DIS
written: 2026-12-14T05:30:00Z
quarter: 2026Q4
data_through: 2026-12-11
driver: ""
summary: >-
  The common stock of The Walt Disney Company, whose theme parks, cruises and resorts now earn
  more than half of its segment operating income, beside its studios, streaming and ESPN. The
  stock is up 25.5% this quarter while SPY fell, under a chief executive who took over on
  2026-03-18. Our copy has its results days from 2012, but no dividends a share after 2018, so a
  rule that reads dividends from the filings sees Disney wrongly.
sources:
  - "Registry dataset yahoo-finance, series DIS (daily bars, dividends and splits, 1962-01-02 to 2026-12-11), and series SPY"
  - "Registry dataset sec-text, the 10-K for the fiscal year to 2026-10-03 of CIK 1744489, accepted 2026-11-17 (accession 0001744489-26-000066): Item 1, Information About Our Executive Officers, Item 5, Item 7, Notes 4, 11 and 14, and the signatures"
  - "Registry dataset sec-text, the 10-K for the fiscal year to 2025-09-27 of CIK 1744489, accepted 2025-11-13 (accession 0001744489-25-000155): executive officers"
  - "Registry dataset sec-text, the 10-Qs of CIK 1744489 accepted 2026-02-02, 2026-05-06 and 2026-08-05 (accessions 0001744489-26-000019, -000037 and -000057): legal matters"
  - "Registry dataset sec-text, the 10-K/A of CIK 1744489 accepted 2023-01-24 (accession 0001193125-23-014219): the directors' biographies"
  - "Registry dataset sec-edgar, series 1001039@..2019-03-19 and 1744489@2019-03-20.. (55 Item 2.02 events, 2012-05-08 to 2026-11-17)"
  - "Registry dataset sec-insiders, series 1001039@..2019-03-19 and 1744489@2019-03-20.. (Form 4 daily sums, 2006-01-04 to 2026-12-08)"
  - "Registry dataset sec-xbrl, series 1001039@..2018-12-29.* and 1744489@2018-12-30..* (revenue, net_income, eps_diluted, eps_diluted_q, equity, long_term_debt, cash, operating_cash_flow, capex, dividends_per_share, shares_outstanding)"
  - "Registry dataset index-history, series sp100.DIS"
  - "Registry dataset gdelt, series DIS@hourly and _all@hourly"
  - registry/tickers/DIS.yaml
  - "backtests/*.json for the units in section 6"
  - papers/market-psychology/README.md
  - docs/literature/post-earnings-drift.md
  - docs/literature/event-studies.md
  - docs/literature/in-search-of-attention.md
  - docs/literature/tetlock-media-sentiment.md
  - docs/literature/lazy-prices.md
  - docs/literature/quality-minus-junk.md
  - "Lakonishok, J., & Lee, I. (2001). Are insider trades informative? Review of Financial Studies, 14(1), 79-111."
  - "Cohen, L., Malloy, C., & Pomorski, L. (2012). Decoding inside information. Journal of Finance, 67(3), 1009-1043."
  - "Huson, M. R., Malatesta, P. H., & Parrino, R. (2004). Managerial succession and firm performance. Journal of Financial Economics, 74(2), 237-275."
---

## 1. What it is

`DIS` is the common stock of The Walt Disney Company (SEC CIK 1744489). It trades on the New York Stock Exchange in US dollars (the 10-K for fiscal 2026, Item 5). The 10-K gives 1,708,029,668 shares outstanding on 2026-11-11. At the close of $131.70 on 2026-12-11, that count is worth about $225 billion.

The present company is a holding company. It took over the old Walt Disney Co (CIK 1001039, now TWDC Enterprises 18) on 2019-03-20, when it bought 21st Century Fox (`registry/tickers/DIS.yaml`, #2558). So the registry reads the old CIK's filings up to that day and the new CIK's after it.

An unattended run wrote this report. It read the project's registered datasets, the text of Disney's 10-K and 10-Q filings in `sec-text`, the `backtests/` records and `docs/literature/`. It fetched no web page. All facts about the business come from the 10-K for the fiscal year to 2026-10-03, accepted 2026-11-17, unless the text names another source.

**Business.** The 10-K calls Disney "a diversified worldwide entertainment company with operations in three segments: Entertainment, Sports and Experiences". It had about 234,000 people on its staff at the end of fiscal 2026, about 173,000 of them in the US.

| Segment | What it holds (the 10-K) | Segment operating income, fiscal 2026 | Fiscal 2025 |
| --- | --- | ---: | ---: |
| Entertainment | Disney+ and Hulu. Hulu Live TV and Fubo. Film and series production and sales. ABC and the Disney, Freeform, FX and National Geographic channels | $5,443 million | $4,674 million |
| Sports | ESPN's channels and its streaming plans, ESPN Select and ESPN Unlimited. NFL Network and the linear feed of NFL RedZone. MLB.tv | $3,094 million | $2,882 million |
| Experiences | Theme parks and resorts, cruises, the vacation club, and the licensing of its characters for consumer goods | $11,191 million | $9,995 million |

- So Experiences earned about 57% of the three segments' $19.7 billion of operating income in fiscal 2026.
- The entities in Sports are generally 72% owned by Disney. National Geographic is 73% owned.
- **Deals.** On 2025-10-29 Disney combined Hulu Live TV with FuboTV and took about 70% of FuboTV, a listed company. The fair value of FuboTV was $1.3 billion (Note 4). Fubo added about $1.4 billion of revenue in fiscal 2026. On 2026-09-30, Disney sold its 50% stake in A+E Global Media to an affiliate of Hearst for about $1.3 billion in cash. It had written down that stake by $1,012 million in the year. Disney's Star India business joined Reliance's media business in a joint venture on 2024-11-14. Reliance has an effective 56% share of it (Note 4).
- From its fiscal 2027 reports, Merchandise Licensing and Publishing moves from Experiences to Entertainment.

**Results, as filed.** Disney's fiscal year ends on the Saturday nearest the end of September. Fiscal 2026 had 53 weeks and fiscal 2025 had 52 (the 10-K). `sec-xbrl` gives these yearly values:

| Fiscal year | Revenue | Net income | Diluted EPS | Operating cash flow | Capital spending |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2019 | $69,607 million | $11,054 million | $6.64 | $5,984 million | $4,876 million |
| 2020 | $65,388 million | −$2,864 million | −$1.58 | $7,616 million | $4,022 million |
| 2021 | $67,418 million | $1,995 million | $1.09 | $5,566 million | $3,578 million |
| 2022 | $82,722 million | $3,145 million | $1.72 | $6,002 million | $4,943 million |
| 2023 | $88,898 million | $2,354 million | $1.29 | $9,866 million | $4,969 million |
| 2024 | $91,361 million | $4,972 million | $2.72 | $13,971 million | $5,412 million |
| 2025 | $94,425 million | $12,404 million | $6.85 | $18,101 million | $8,024 million |
| 2026 | $102,344 million | $9,899 million | $5.63 | $19,270 million | $8,698 million |

The 10-K explains the fall in EPS in fiscal 2026. Fiscal 2025 had tax benefits from a change in Hulu's US tax classification and from a tax matter. At 2026-10-03, equity was $111.6 billion, long-term debt $37.1 billion and cash $6.7 billion (`sec-xbrl`).

**Payouts.** Disney paid no dividend from 2020 to 2023: `yahoo-finance` has a payment on 2019-12-13 and the next on 2023-12-08. Payments were $0.30 in 2023, $0.45 and $0.50 in 2024, $0.50 and $0.75 in 2025, and $0.75 on 2026-06-30. On 2026-11-17 the board declared $2.00 a share, payable as $1.00 on 2027-01-22 and $1.00 on 2027-07-13. That is about 1.5% at $131.70. Disney bought back 86 million shares for $9.0 billion in fiscal 2026, against 32 million for $3.5 billion in fiscal 2025. It targets $9 billion of buybacks in fiscal 2027. Its authorisation still covers about 254 million shares (the 10-K, Note 11 and Item 7). The share count fell from 1,807.8 million on 2025-01-29 to 1,708.0 million on 2026-11-11 (`sec-xbrl`).

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 9.14 million shares, or about $962 million (`yahoo-finance`). The median daily range was 1.9% of the close. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum: about 0.4 basis points at $131.70. The registry gives `DIS` a quoted spread of 1.68 basis points since 2013, from the SEC's market data (`registry/tickers/DIS.yaml`). The 10-K gives about 674,000 holders of record on 2026-10-03.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE) (`open_familyoffice/withholding/`). At a yield near 1.5%, the withholding matters little.

## 2. Who runs it

Each role and earlier job below comes from the 10-K for fiscal 2026, unless the text names another filing. Its table is "Information About Our Executive Officers". Our copy of `sec-edgar` holds only Item 2.02 events for Disney, no Item 5.02. This report read no proxy statement. So it gives no pay, and no day on which Disney announced a change.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| Chief executive | Joshua W. D'Amaro | 2026-03-18 | Promoted. Chairman of the Experiences segment from 2020 |
| Chief financial officer | Hugh F. Johnston | 2023-12-04 | Hired from outside. Chief financial officer of PepsiCo before |
| Chair of the board | James P. Gorman | Not given in our sources | A director. The 10-K's signatures name him chairman |
| President and chief creative officer | Dana M. Walden | 2026-03-18 | Promoted. Co-chairman of the Entertainment segment from 2023 |

**Joshua D'Amaro** (55 in the 10-K) became chief executive on 2026-03-18, and joined the board on the same day. He was chairman of the Experiences segment from 2020. Its segment operating income grew to $11,191 million in fiscal 2026, the largest of the three (section 1). He followed Robert A. Iger, who signs the 10-K as a director. The stock's total return was +32.3% from the close of 2026-03-17 to 2026-12-11, against +6.0% for SPY (`yahoo-finance`). A history written today knows how this period went so far (*Hindsight caution*). This report read no source that names a restatement, an enforcement action or a lawsuit against him.

**Robert Iger** was chief executive from September 2005 to February 2020, and chair from 2012 to 2021. He was executive chairman from February 2020 to December 2021 (the 10-K for fiscal 2025). He came back as chief executive on 2022-11-20, after Robert Chapek, whom the 10-Ks name as a former chief executive (Note 14). The 10-K/A of 2023 lists his earlier jobs. He was president and chief operating officer of ABC from 1994, then chairman of ABC Group. He was president and chief operating officer of Disney from 2000. It credits him with the purchases of Pixar, Marvel, Lucasfilm and 21st Century Fox. He was a director of Apple from 2011 to 2019. The stock's total return was:

| Period | Chief executive | DIS | SPY |
| --- | --- | ---: | ---: |
| 2005-09-30 to 2020-02-28 | Iger | +500.5% | +221.3% |
| 2020-02-28 to 2022-11-18 | Chapek | −22.0% | +39.6% |
| 2022-11-18 to 2026-03-17 | Iger | +11.8% | +77.0% |
| 2026-03-17 to 2026-12-11 | D'Amaro | +32.3% | +6.0% |

The 10-Ks give months, not days, for the changes of 2005 and 2020, so those rows start and end at month ends near them. The stock rose 6.30% on 2022-11-21, the first session after Iger's return, against SPY's −0.36%.

**A lawsuit.** A securities class action filed on 2023-05-12 names the company, Chapek, the former chief financial officer Christine M. McCarthy and Kareem Daniel. Its complaint of 2023-11-06 adds Iger. It says that they concealed the true costs and subscriber growth of Disney+. The court dismissed one claim against Iger. A hearing on class certification was set for 2026-12-08, and the trial for 2027-11-16. Union Asset Management and GIC filed a suit on the same claims on 2025-12-08, now stayed (the 10-K, Note 14). The 10-K says that Disney "cannot reasonably estimate the amount of any possible loss".

**Hugh Johnston** (65) became chief financial officer on 2023-12-04. He was chief financial officer of PepsiCo from 2010 and its vice chairman from 2015 to November 2023. He joined PepsiCo in 1987, left for Merck in 1999, and came back in 2002 (the 10-K for fiscal 2025). He is a director of Microsoft, from 2017, and of HCA Healthcare, from 2021. This report read no source on how PepsiCo did under him.

**James Gorman** signs the 10-K as chairman of the board. The 10-K gives no date for that role and no biography. This report read no source on his earlier jobs.

**Other officers** in the 10-K for fiscal 2026:

- Dana M. Walden, president and chief creative officer from 2026-03-18. She was co-chairman of Entertainment from 2023, and chairman of Disney Television Studios and ABC Entertainment from 2019.
- Horacio E. Gutierrez, chief legal and global affairs officer from 2025-11-04, general counsel from 2022-02-01. He was at Spotify before, from 2016.
- Sonia L. Coleman, chief people officer from 2025-09-27.
- Paul M. Roeder, chief communications officer from 2026-03-19. He followed Kristina K. Schake, whom the 10-K for fiscal 2025 names in that job.

The signatures name eleven directors other than D'Amaro: Mary T. Barra, Amy L. Chang, D. Jeremy Darroch, Carolyn N. Everson, Michael B.G. Froman, Gorman, Iger, Maria Elena Lagomasino, Calvin R. McDonald, Derica W. Rice and Jeffrey E. Williams.

**Insiders' trades.** Our copy of `sec-insiders` holds daily sums of Form 4 filings, not names. So this report can't say for certain which person bought or sold. The sums from 2006-01-04 to 2026-12-08:

- Insiders sold about $1.43 billion in all, and bought about $6.6 million. The largest year of sales was 2021, with $394.2 million. On 2021-06-03, filings by two directors, one also an officer, sold $100.2 million. The 10-K for fiscal 2025 makes Iger executive chairman and a director in 2021, so this sale may be his. This report did not check the filing.
- From 2022, sales were small. They were $8.2 million in 2022, $8.3 million in 2023 and $46.1 million in 2024. They were $0.7 million in 2025 and $48.3 million in 2026 to 2026-12-08.
- The largest buys came after falls. On 2024-05-09, filings by a director and an officer bought $2.12 million and sold $0.47 million. That was two sessions after the results day of 2024-05-07, when the stock fell 9.51%. A director bought $1.00 million on 2024-08-09, and a director bought $2.01 million on 2025-12-15. Before 2024, no day of buys passed $0.32 million.
- In the quarter from 2026-10-01, insiders sold on nine days. On seven of them, a filing was marked as made under a Rule 10b5-1 plan. The largest day was 2026-11-20, three sessions after the results: three filings, one by an officer and director, sold 329,116 shares for $40.4 million. One of the three is marked as made under a plan. They were known at 22:43 UTC, after the close. The 10-K names one officer who is a director, D'Amaro, but the three filings may come from different people. No insider bought in the quarter.

## 3. The data

The price source is `yahoo-finance`, symbol `DIS`: 16,346 daily bars from 1962-01-02 to 2026-12-11. Five more datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, dividends and splits | No quotes. A split factor of 1.0137 on 2007-06-13 (below) |
| `sec-edgar` | 8-K Item 2.02 results days | None from 2019-03-20 to 2020-05-04 (below) |
| `sec-xbrl` | Fundamentals as filed | No dividends a share after fiscal 2018 (#3013) |
| `sec-text` | 10-K and 10-Q text of the new CIK, with measures from 2020-05-05 | No 8-K or proxy text. No measures for the old CIK |
| `sec-insiders` | Daily sums of insiders' Form 4 trades | No names, so no person's history |
| `index-history` | S&P 100 membership | One record: a member from 2008-12-02 |
| `gdelt` | News mentions and emotions, from 2023 | Matches the name "walt disney" only |

- **Results days.** `sec-edgar` holds 55 Item 2.02 events: 28 from the old CIK, from 2012-05-08 to 2019-02-05, and 27 from the new one, from 2020-05-05 to 2026-11-17. So four quarters around the change of CIK are missing. #2762, the fetcher that reads only the newest submissions page, may be the cause. This report did not check. Up to 2024-02-07 each release but one came after the close, between 20:00 and 21:30 UTC, so the next session took it. The exception came at 12:04 UTC on 2015-05-05, before the open. From 2024-05-07 each came before the open, between 10:30 and 11:45 UTC, so the same session took it. A rule that maps a release to its session must read the time, as `8-K 2.02 close` does.
- **No dividends a share after 2018 (#3013).** `sec-xbrl`'s `dividends_per_share` ends at the fiscal year to 2018-09-29. The new CIK's series is empty, though Disney paid again from 2023-12-08. So the Graham rules read a stale series for `DIS` (section 6).
- **Splits.** `yahoo-finance` records splits of 2, 2, 2, 4, 4 and 3 between 1967 and 1998, and a stock dividend of 1.03 in 1962. The adjusted closes show no false jumps on those days. The factor of 1.0137 on 2007-06-13 is not a whole split. This report has no source on what it records.
- **The change of CIK.** `sec-xbrl` reads the old CIK up to periods ending 2018-12-29, and the new one after. Revenue for fiscal 2019 is $69,607 million, known only from 2020-11-26, so a rule that reads it before then sees the fiscal 2018 figure. `sec-edgar` has false `name change` bars on 2018-06-27 and 2018-06-28 in the new CIK's unwindowed series. The windowed series that the registry reads leave them out.
- **Gaps:** none longer than 7 days. The longest is 2001-09-10 to 2001-09-17, when the market closed after the attacks of 2001-09-11.
- **News:** `gdelt` counts an article when an organisation in it, cleaned, equals `walt disney`. `registry/tickers/DIS.yaml` gives no aliases, so articles that name only "Disney", "ESPN" or "Disney+" are not counted. The series starts in 2023Q1.
- **Survivorship:** `DIS` is in the registry because it is an S&P 100 member. `index-history` has it as a member from 2008-12-02, its first page, to now.

**What our copy cannot show, and better sources:**

- **Dividends a share as filed** (EDGAR XBRL, free, high): #3013.
- **The four missing results days of 2019 and 2020** (EDGAR, free, medium): #2762.
- **Segment results each quarter** (the 10-Qs, free, high): Experiences earns most of the income (section 1), but `sec-xbrl` holds only company totals.
- **Subscribers to Disney+ and Hulu** (the company's releases, free, medium): the class action is about them (section 2).
- **Names on Form 4** (`sec-insiders`' source files, free, medium): to give each officer's trades.
- **8-K Item 5.02 and proxy text** (EDGAR, free, medium): for the days of changes of officer and for pay.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py DIS` through 2026-12-11, unless the text says this report computed them from `yahoo-finance`. They describe the past and test nothing.

- **Return and risk:** the stock returned 12.68% a year, at a volatility of 31.34%. Its Sharpe ratio over bills was 0.39 ± 0.12.
- **Largest loss:** 85.66%, from 1973-01-19 to 1974-12-17, in the bear market of 1973 and 1974. It recovered 4,021 days later, in late 1985.
- **Shape:** the skew is 0.00 and the kurtosis 12.34, against 3 for a normal distribution. The tail exponents are 2.88 ± 0.10 for losses and 2.85 ± 0.10 for gains, so both tails are heavy, and about equal.
- **Autocorrelation:** returns show little at lags 1, 5 and 21 (0.025, −0.002 and −0.001, standard error 0.008). The lag-1 value is three standard errors from zero, but small. Absolute returns show 0.218, 0.169 and 0.120, so volatility clusters.
- **Calendar:** Wednesday has the highest daily mean (+0.147% ± 0.035%) and Monday the lowest (−0.001% ± 0.039%). January has the highest monthly mean (+0.215% ± 0.057%) and September the lowest (−0.098% ± 0.052%). These are the extremes of 17 means, so chance alone gives some large values.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. The daily mean was +0.120% ± 0.029% in condition 1, +0.050% ± 0.032% in condition 2, −0.050% ± 0.062% in condition 3 and +0.015% ± 0.051% in condition 4. The daily standard deviation rose from 1.56% to 2.27%.
- **Benchmarks:** the correlation with SPY is 0.619, with a beta of 1.00 ± 0.02. With AGG it is 0.008, with GLD 0.026 and with BTC-USD 0.188.
- **Dependency graph:** the latest build has no usable edge.

**Results days** (computed by this report from `sec-edgar` and `yahoo-finance`). On the 55 sessions that took a results release, the mean absolute return less SPY's was 3.82%. On the other sessions from 2012-05 it was 0.81%. The largest returns, before SPY is taken off, were −13.2% on 2022-11-09, +11.5% on 2024-02-08, +10.8% on 2025-05-07, −9.5% on 2024-05-07 and −9.2% on 2015-08-05. In 2025 and 2026 they were −2.4%, +10.8%, −2.7%, −7.7%, −7.4%, +7.5%, +3.6% and −1.5%. So for `DIS` the results day is the largest scheduled risk.

**The largest moves.** "Not checked" means that this report read no source for that day.

| Date | DIS | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 1987-10-19 | −29.1% | no data | The crash of October 1987 |
| 1983-11-10 | −19.6% | no data | Not checked |
| 2001-09-17 | −18.4% | −5.2% | The first session after the attacks of 2001-09-11 |
| 2000-11-09 | −15.6% | −0.4% | Not checked |
| 2022-11-09 | −13.2% | −2.1% | The results of 2022-11-08, after the close. Eleven days before Iger's return (section 2) |
| 2020-03-12 | −13.0% | −9.6% | The Covid crash. The market fell too |
| 1987-10-21 | +19.1% | no data | The rebound after the crash |
| 2008-10-13 | +16.0% | +14.5% | A market rally in the crisis of 2008 |
| 2020-03-24 | +14.4% | +9.1% | A market rally in the Covid crash |
| 2020-12-11 | +13.6% | −0.1% | No results release. Not checked |

**The years since 2015.** The total returns were +12.9% in 2015, +0.7% in 2016, +4.8% in 2017, +3.6% in 2018, +33.5% in 2019 and +25.3% in 2020. They were −14.5% in 2021, −43.9% in 2022, +4.3% in 2023, +24.4% in 2024, +3.3% in 2025 and +16.6% in 2026 to 2026-12-11. The highest close since 2020 was $201.91 on 2021-03-08. The lowest after it was $79.32 on 2023-10-04. The close of $131.70 on 2026-12-11 is still about 35% below the high of 2021.

**2026.** The stock closed at $113.77 on 2025-12-31. It fell 7.40% on the results day of 2026-02-02. It reached its low close of the year, $92.42, on 2026-03-27, nine days after D'Amaro took over. It rose 7.54% on the results day of 2026-05-06. It closed at $104.90 on 2026-09-30, and rose to its high close of the year, $133.17, on 2026-12-09.

## 5. What drives it

1. **The parks.** Experiences earned 57% of segment operating income in fiscal 2026, and its income grew 12% (section 1). Visits to parks and cruises are spending that households can put off, so a weak consumer economy hurts them. The 10-K names higher prices of tickets as the main cause of the growth in admissions revenue.
2. **Streaming against the old channels.** Disney+ and Hulu earn subscription fees and advertising. The cable channels earn affiliate fees from distributors, whose subscribers fall. Entertainment's income grew 16% in fiscal 2026 on fees and content sales (the 10-K). The class action is about Disney+'s costs and growth (section 2).
3. **Sports rights.** ESPN pays for the rights to the NFL, the NBA, college football and others (the 10-K, Note 14). Their cost against the fees and advertising that they bring sets Sports' income.
4. **Films.** The 10-K's results name content sales among the causes of the growth in Entertainment. One film can move a quarter, but our data has no box-office series.
5. **The return of capital.** Disney paid no dividend from 2020 to 2023. It now pays $2.00 a year and buys back about $9 billion a year (section 1). At the present price, $9 billion buys about 4% of the shares a year.
6. **The market.** The beta to SPY is 1.00, and the correlation 0.62. In 2026Q4 the stock rose 25.5% while SPY fell 7.5% (section 7), so its own risk is large.

**Literature.** Reviews that the project has:

- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it. Our copy has 55 of Disney's results days (section 3).
- [Event studies](../literature/event-studies.md): the method to measure a return around a dated event, such as the change of chief executive on 2022-11-20.
- [In search of attention](../literature/in-search-of-attention.md): attention measures predict short-term returns. Disney's share of `gdelt`'s articles fell from 13.4 per 10,000 in 2023Q2 to 5.8 in 2026Q3 (section 7).
- [Tetlock's media sentiment](../literature/tetlock-media-sentiment.md): negative words in the news predict lower returns that reverse.
- [Lazy prices](../literature/lazy-prices.md): firms whose 10-K text changes much from the year before do worse. `sec-text` gives Disney's similarity measures from 2020-05-05.
- [Quality minus junk](../literature/quality-minus-junk.md): profitable, stable, growing firms earn more. Disney's net income fell from $11.1 billion in fiscal 2019 to a loss in 2020, and rose to $12.4 billion in 2025.

Papers with open issues and no review yet:

- **#910:** Lakonishok and Lee (2001) study whether insiders' trades predict returns.
- **#911:** Cohen, Malloy and Pomorski (2012) split insiders' trades into routine and opportunistic ones, and find that only the opportunistic ones predict returns.
- **#2618:** Huson, Malatesta and Parrino (2004) study how firms do after a change of chief executive, and whether the successor came from inside or outside.

## 6. What the project knows

39 strategies have `DIS` in their universe. None trades it alone, so no verdict below is about `DIS` itself. Most hold S&P 100 members as known at the time, and our copy has `DIS` as a member over the whole span (section 3). The HAR and emotion strategies list their tickers. This report did not check how often each held `DIS`. The table gives the net results in `backtests/`, against buy and hold of the same universe where the record has it.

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
| `har-news-hold-vol-managed-open-wide` | 2024 | 12.5% | 0.76 | 0.85 | **rejected** |
| `graham-defensive-count` | 2016 | 14.9% | 0.76 | 0.92 | **rejected** |
| `emotion-disgust-jump-21d` | 2023 | 12.8% | 0.64 | 0.86 | **rejected** |
| `graham-record-yield-momentum` | 2016 | 10.7% | 0.61 | 0.92 | **rejected** |
| `emotion-sadness-jump-21d` | 2023 | 11.3% | 0.51 | 0.86 | **rejected** |
| `emotion-surprise-jump-21d` | 2023 | 10.7% | 0.49 | 0.86 | **rejected** |
| `insider-net-buyers` | 2008 | 8.9% | 0.43 | 0.99 | **rejected** |
| `emotion-fear-jump-21d` | 2023 | 9.4% | 0.39 | 0.86 | **rejected** |
| `har-news-hold-vol-managed-open` | 2024 | 7.9% | 0.39 | 0.85 | **rejected** |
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

- **The results-day rules** (`pead-sp100-sue`, `pead-sp100-next-announcement`) read `8-K 2.02`. They see 55 of Disney's results days, but not the four of 2019 and early 2020 (section 3).
- **The Graham rules** (`graham-defensive`, `graham-defensive-count`, `graham-defensive-eight`, `graham-record-yield-momentum`) test for a dividend in each year with `filed(dividends_per_share)`. Disney's series ends in 2018 (#3013). The records do not show how each rule scored `DIS`.
- **The insider strategies:** `insider-open-market-buyers` and `insider-net-buyers` read `sec-insiders`. Disney's insiders bought more than $1 million on a day only three times, all from 2024 (section 2).
- **The emotion strategies:** `papers/market-psychology/README.md` puts `DIS` third among the members for disgust in GDELT's news (0.45 words per 1,000), after NFLX and AIG. Films and series about crime and horror may supply those words. This report did not check.

**Earlier draws.** No earlier draw names `DIS`. `draw-1214052438`, this one, is its first research draw. Of its media peers, [CHTR](CHTR.md) has a report.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-11. In unattended mode, this report read only the project's datasets, so it gives the events that they hold. The returns come from `scripts/ticker_news.py`, against SPY.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-01 | The first session after the sale of the A+E stake on 2026-09-30 (the 10-K). No other event in our data | — | −3.40% | −3.58% |
| 2026-10-22 | No company event in our data. A busy news day (below) | — | +1.16% | +2.34% |
| 2026-11-17 | Results for fiscal 2026 (8-K Item 2.02, 11:30 UTC), the 10-K (11:32 UTC), the $2.00 dividend and the $9 billion buyback target | Before the open, so the same session | −1.48% | −0.47% |
| 2026-11-18 | No company event in our data | — | +4.63% | +4.94% |
| 2026-11-23 | Form 4s for $40.4 million of insiders' sales, known at 22:43 UTC on 2026-11-20 | After the close, so the next session | +1.94% | −2.77% |
| 2026-12-02 | Seven Form 4s, with $0.3 million of sales | — | +0.28% | +0.31% |
| 2026-12-08 | The hearing on class certification that the 10-K had set for this day (section 2) | Known in advance | +0.10% | −0.35% |

- **The year's results** (from the 10-K): revenue rose 8% to $102.3 billion, with the help of a 53rd week and of Fubo. Experiences' income grew 12%, Entertainment's 16% and Sports' 7%. Diluted EPS fell to $5.63, against $6.85 with fiscal 2025's tax benefits. The store has no results release, so this report gives the 10-K's figures, which the market had at the same time.
- **The stock** closed at $104.90 on 2026-09-30 and at $131.70 on 2026-12-11, up 25.5%, while SPY fell 7.5%. The rise came over many sessions. No session of the quarter moved more than 5%, and the results day moved only −1.48%. Our data names no cause for the rise.
- **Insiders** sold on nine days and bought on none (section 2).

**News and emotions.** `gdelt` gives 4,376 mentions of "walt disney" in 2026Q4 to 2026-12-08, so its numbers cover 69 days of the quarter. Its share is 6.7 per 10,000 articles, against 5.8 in 2026Q3, 6.9 in 2025Q4 and 13.4 in 2023Q2. So the news names Disney less than in 2023, with a small rise this quarter. Anger (5.61) and fear (2.80) are lower than in any quarter of 2025. Disgust (0.26) is the lowest of the series. Joy (1.15) is near its high. The busiest days were 2026-12-08 (415 mentions), 2026-12-02 (336), 2026-10-22 (310), 2026-11-26 (199) and 2026-10-16 (157). The first is the day of the hearing, but this report read no article to say what the news was. The results day was not among the five. The name match is narrow (section 3), so these counts miss many articles about Disney's brands.

### Ahead

Known events from 2026-12-12 to the end of 2027Q1 (2027-03-31). This run read no announcement, so each date below is a date that a filing gives, or a pattern of the store's past dates.

- **The dividend:** $1.00 a share is payable on 2027-01-22 (the 10-K). `yahoo-finance` puts the last two ex-dates on 2025-12-15 and 2026-06-30, so the ex-date of the January payment probably falls in December 2026 or January 2027. The store has no record of it yet.
- **Results for the first quarter of fiscal 2027:** the last two first-quarter releases came on 2025-02-05 and 2026-02-02, before the open (`sec-edgar`). So the next will probably come in early February 2027, before the open.
- **The reporting change:** from fiscal 2027, Merchandise Licensing and Publishing move from Experiences to Entertainment (the 10-K). So the first quarter's segment figures will not compare directly with the past.
- **The lawsuit:** the court's decision on class certification may come in the window. The trial is set for 2027-11-16, after it (the 10-K).
- **The annual meeting:** the 10-K takes Part III from the proxy for the 2027 meeting. The store has no date for it.
- **Index:** `DIS` is an S&P 100 member as `index-history` knows it.
- **Data:** #3013 may restore dividends a share, and #2762 may add the four missing results days.

**Company risk.** The store shows no announced split, merger of Disney itself or spin-off, and no sign of a delisting risk. The 10-K's Note 14 lists the securities suits and ten derivative complaints. This report did not read the derivative complaints in full.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`. One company gives too few events to test, so each idea uses many stocks.

- **Drift after a large results-day move.** Disney's results days move the stock, less SPY, about five times as much as other days (section 4). This report did not check what followed them. Rule: on each S&P 100 member's results session (`8-K 2.02 close`), take the return less SPY's. If it is more than 5% either way, hold the stock in that direction for 20 sessions, in equal shares. Source: [post-earnings drift](../literature/post-earnings-drift.md), with the session's return as the surprise. It is a trial in the family of `pead-sp100-sue`. Refuted if the mean net return over 20 sessions is not positive with a t-statistic over 2, or if the DSR is under 0.95. `data_through: 2026-12-11`.
- **Buy after a chief executive promoted from inside.** Disney's chief executive changed in 2020, 2022 and 2026, and the stock did very differently after each (section 2). Rule: from the "executive officers" table of each S&P 100 member's 10-K in `sec-text`, find each new chief executive. Keep those that were officers of the same firm before. Hold each in equal shares for 12 months from the 10-K's acceptance. Source: Huson, Malatesta and Parrino (2004, #2618), who study firms' results after a change of chief executive, by where the successor came from. Refuted if the net excess return over equal weights of the members is not positive after costs, or if the DSR is under 0.95. `data_through: 2026-12-11`.
- **Avoid members after a large sale by an officer outside a plan.** Disney's largest sale of the quarter, $40.4 million, came three sessions after the results. Only one of its three filings names a Rule 10b5-1 plan (section 2). Rule: each day, find the S&P 100 members where filings by an officer sold more than $10 million of shares outside a plan. Exclude them for three months from an equal-weight portfolio of the members. Source: Cohen, Malloy and Pomorski (2012, #911), and Lakonishok and Lee (2001, #910). It is a trial in the family of `insider-net-buyers`. Refuted if the portfolio does not beat equal weights of the members after costs, or if the DSR is under 0.95. `data_through: 2026-12-11`.
