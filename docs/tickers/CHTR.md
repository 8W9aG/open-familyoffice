---
ticker: CHTR
written: 2026-12-11T19:00:00Z
quarter: 2026Q4
data_through: 2026-12-10
driver: ""
summary: >-
  The Class A stock of Charter Communications, the cable company behind Spectrum, which
  bought Cox Communications' cable business on 2026-08-19. The stock lost 87.55% from its
  high of 2021-09-02 to 2026-10-26, with its largest falls on results days that reported lost
  Internet customers. Then it rose 70.8% to 2026-12-10. Our copy holds only one of its 34
  results releases (#2722) and no share count after 2016 (#2723), so the rules that read
  either see `CHTR` wrongly.
sources:
  - "Registry dataset yahoo-finance, series CHTR (daily bars, 2010-01-05 to 2026-12-10)"
  - "Registry dataset sec-edgar, series 1091667 (3 events, 2009-12-15 to 2026-11-06)"
  - "Registry dataset sec-insiders, series 1091667 (Form 4 daily sums, 2006-02-07 to 2026-12-02)"
  - "Registry dataset sec-xbrl, series 1091667.* (revenue, net_income, eps_diluted_q, equity, long_term_debt, shares_outstanding)"
  - "Registry dataset index-history, series sp100.CHTR"
  - "Registry dataset gdelt, series CHTR@hourly and _all@hourly"
  - https://data.sec.gov/submissions/CIK0001091667.json
  - https://www.sec.gov/Archives/edgar/data/1091667/000109166726000073/chtr-20260930.htm
  - https://www.sec.gov/Archives/edgar/data/1091667/000109166726000072/chtrex991earningsrelease93.htm
  - https://www.sec.gov/Archives/edgar/data/1091667/000109166726000027/chtrex991earningsrelease33.htm
  - https://www.sec.gov/Archives/edgar/data/1091667/000109166726000017/chtr-20251231.htm
  - https://www.sec.gov/Archives/edgar/data/1091667/000114036126009220/ny20062718x1_def14a.htm
  - https://www.sec.gov/Archives/edgar/data/1091667/000114036126033909/ef20080687_8k.htm
  - https://www.sec.gov/Archives/edgar/data/1091667/000114036126035084/ef20081340_8k.htm
  - https://www.sec.gov/Archives/edgar/data/1091667/000114036126039336/ef20083641_8k.htm
  - https://www.sec.gov/Archives/edgar/data/1091667/000109166726000064/chtr-20261026.htm
  - https://www.sec.gov/Archives/edgar/data/1091667/000114036126006730/ef20066502_8k.htm
  - https://www.sec.gov/Archives/edgar/data/1091667/000109166725000171/chtr-20251203.htm
  - https://www.sec.gov/Archives/edgar/data/1091667/000109166726000024/chtr-20260421.htm
  - https://www.sec.gov/Archives/edgar/data/1091667/000109166726000032/chtr-20260515.htm
  - https://finance.yahoo.com/markets/stocks/articles/charter-soars-13-comcast-7-170511878.html
  - https://finance.yahoo.com/markets/stocks/articles/charter-communications-chtr-stock-7-180017476.html
  - https://www.gurufocus.com/news/9190019/charter-communications-chtr-stock-surges-11-amid-new-operating-model-announcement
  - "Lakonishok, J., & Lee, I. (2001). Are insider trades informative? Review of Financial Studies, 14(1), 79-111."
  - "Huson, M. R., Malatesta, P. H., & Parrino, R. (2004). Managerial succession and firm performance. Journal of Financial Economics, 74(2), 237-275."
---

## 1. What it is

`CHTR` is the Class A common stock of Charter Communications, Inc., which sells Internet, mobile, video and voice service under the Spectrum brand. It trades on the NASDAQ Global Select Market (the 10-Q for the quarter to 2026-09-30). Its offices are in Stamford, Connecticut (the 10-K for 2025). The 10-Q gives 114,454,220 Class A shares outstanding on 2026-09-30, with one Class B and one Class C share. At the close of $174.56 on 2026-12-10, the Class A shares are worth about $20 billion. That count leaves out the units of Charter Holdings that Advance/Newhouse and Cox Enterprises hold, which they can exchange for Class A shares (the 10-Q). `index-history` shows `CHTR` in the S&P 100 from 2017-09-05 to 2025-09-21.

**Structure.** Charter is a holding company. Its main asset is a controlling interest in Charter Communications Holdings, LLC, which owns the operating companies (the 10-Q). The Class B share carries the votes of Advance/Newhouse, and the Class C share carries the votes of Cox Enterprises' units. A preferred stock, `CHTRP` on the NASDAQ, came from the Liberty Broadband merger (below). It is not registered here.

**Business.** Each fact in this part comes from the 10-Q for the quarter to 2026-09-30, or from its results release of 2026-11-06. The text names any other source.

- Charter bought Cox Communications' residential cable business, and its commercial fiber and managed IT businesses, on 2026-08-19. It paid $4.22 billion of cash, and Charter Holdings common units worth $5.12 billion at the close of $152.47. It also paid convertible preferred units worth $5.85 billion, which pay 6.875% on $6.0 billion par. It also took on Cox's debt. The deal added more than 11 million passings and about 5.4 million residential customers.
- On the same day, it completed its merger with Liberty Broadband. It retired the 38.6 million Class A shares that Liberty Broadband held, and issued about 33.9 million to Liberty Broadband's holders. So the count fell by about 4.7 million shares (the 8-K of 2026-08-20).
- On 2026-09-30, Charter had 36.7 million customer relationships, 34.3 million Internet customers, 13.5 million mobile lines and 13.8 million video customers.
- Revenue in the quarter was $14.9 billion, 9.1% more than a year before, because of Cox. Without Cox, revenue fell by $118 million. Pro forma revenue fell 1.5%.
- Net loss attributable to Charter was $2.4 billion, or −$20.50 a diluted share, after a $6.3 billion impairment of franchises. Adjusted EBITDA was $5.9 billion.
- Legacy Charter lost 156,000 Internet customers in the quarter, and legacy Cox lost 77,000. Legacy Charter added 440,000 mobile lines.
- Its mobile service runs on Verizon's network as a mobile virtual network operator, with Charter's WiFi and CBRS spectrum (the 10-K for 2025). AT&T and Verizon offer fibre to the home in about 27% and 16% of its footprint (the 10-K for 2025).
- Net debt was 3.93 times the last twelve months' Adjusted EBITDA, without transition costs. Charter plans to bring this to 3.5 times within three years of the Cox close. `sec-xbrl` gives long-term debt of $105.1 billion and equity of $11.0 billion on 2026-09-30.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 2.30 million shares, or about $365 million (`yahoo-finance`). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $174.56 a share, that is about 0.29 basis points. The registry gives `CHTR` a quoted spread of 7.21 bp from 2013, from the SEC's market data (`registry/tickers/CHTR.yaml`).

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** none. The 10-K for 2025 says that Charter has not paid cash dividends on its common stock and does not intend to. So the withholding rates in `open_familyoffice/withholding/` do not apply.

## 2. Who runs it

Each role and earlier job below comes from the proxy statement of 2026-03-12, unless the text names an 8-K. Our copy of `sec-edgar` has no Item 5.02 events for Charter, so each change of officer below comes from EDGAR's own list of Charter's 8-Ks.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| President and chief executive | Christopher L. (Chris) Winfrey | December 2022 | Promoted. Chief operating officer from 2021, chief financial officer from 2010 |
| Interim chief financial officer | Kevin D. Howard | 2026-10-15 | Promoted for the interim. Chief accounting officer and controller from 2006 |
| Chair of the board | Alexander C. Taylor | 2026-08-19 | Named by Cox Enterprises under the Cox deal |
| Chief operating officer | Nick Jeffery | 2026-09-01 | Hired from outside. Chief executive of Frontier Communications from 2021 |

**Chris Winfrey** (50 in the proxy) joined Charter as chief financial officer in 2010. He added Spectrum Enterprise in 2019 and sales and marketing in 2021, became chief operating officer in 2021, and chief executive in December 2022. He joined the board in November 2023. Before Charter, he was chief financial officer of Unitymedia, a German cable operator, and worked at Cablecom and NTL. The board's committee approved an amended contract on 2025-12-03. It took effect on 2025-12-01 and runs to 2028-12-01. It sets a base salary of at least $2.5 million and a target bonus of 300% of salary. From 2027 it adds stock options worth at least $23 million a year (the 8-K of 2025-12-05). At the meeting of 2026-04-21, holders gave 98.0 million votes for the officers' pay and 30.3 million against (the 8-K of 2026-04-23). So he led the company through its whole fall from 2021 (section 4). The proxy names no restatement or enforcement action in his record. This report read no other source on him.

**Jessica M. Fischer** was chief financial officer from October 2021. She joined Charter as deputy treasurer in 2017 from EY's tax practice. At EY she advised Charter on its deals with Time Warner Cable and Bright House in 2016 (the proxy). On 2026-08-28 she resigned "to pursue another opportunity", to leave on 2026-10-15. The 8-K of 2026-08-31 says that her decision was not the result of any disagreement, and that the company had not changed its outlook. The company started a search.

**Kevin D. Howard** (57) joined Charter in 2002 from Arthur Andersen, where he was an auditor for nearly a decade. He became chief accounting officer and controller in 2006. He was also interim chief financial officer from 2010-08-01 to 2010-10-31 (the 8-K of 2026-08-31). For the interim, his salary is $925,000 with a target bonus of 175% (the 8-K of 2026-10-27).

**Alexander C. Taylor** became chair when the Cox deal closed, named by Cox Enterprises with Dallas Clement and Mark Greatrex. Eric L. Zinterhofer, chair before him, became the lead independent director (the 8-K of 2026-08-20). Zinterhofer (54) became a director in 2009. He founded Searchlight Capital Partners in 2010 and was a senior partner at Apollo Management from 1998 to 2010 (the proxy). This report read no source on Taylor's earlier jobs.

**Nick Jeffery** (58) was chief executive of Frontier Communications from 2021 until Verizon bought it in January 2026. Before that he was on Vodafone Group's executive committee and ran Vodafone UK. He was chief executive of Cable & Wireless from 2012 to 2013 (the 8-K of 2026-02-25). A history written today knows that Frontier was sold under him (*Hindsight caution*).

**Other officers and changes:**

- Richard J. DiGeronimo, president of product and technology from December 2022. He joined Charter in 2008 from Level 3 (the proxy).
- Jamal H. Haughton, general counsel. He joined in November 2023, and signed a new contract on 2026-05-15 (the 8-K of 2026-05-19).
- R. Adam Ray, chief commercial officer, left that job on 2026-10-12 after 21 years. He stays as an adviser to 2026-12-31 (the 8-K of 2026-10-13).
- David C. Merritt left the board on 2026-01-26, and Wade Davis joined it on 2026-01-27. John D. Markley, Martin E. Patterson and J. David Wargo left it at the Cox close.

**Insiders' trades.** Our copy of `sec-insiders` holds daily sums of Form 4 filings, not names. So this report can't say which person bought or sold. The sums from 2006 to 2026-12-02:

- The largest sales were in 2012 and 2013: $1.67 billion and $5.39 billion. They were in filings by holders of more than ten percent and by directors, such as $3.91 billion on 2013-05-03 in 14 filings. These holders were not officers.
- From 2014, sales were small, except $319.6 million in 2020, $144.2 million in 2021 and $147.4 million in 2023. In 2026 to 2026-12-02 they were $12.9 million, of which $12.7 million was on 2026-05-28 in filings that name no role.
- Buys on the open market were small and rare. In 2026, there were $1.37 million on 2026-04-28, $1.00 million on 2026-04-29 and $1.40 million on 2026-05-18. They came after the results day of 2026-04-24, when the stock fell 25.50%.
- In the quarter from 2026-10-01 there were three filings. Only one traded: a director sold 1,000 shares for $149,780 on 2026-12-02. No officer bought after the stock's low of 2026-10-26.
- A cluster of buying after a fall is a description here, not an edge. Section 8 gives the idea with its test.

## 3. The data

The price source is `yahoo-finance`, symbol `CHTR`: 4,260 daily bars from 2010-01-05 to 2026-12-10. Five more datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, adjusted for splits | Starts 2010-01-05, with 18 bars of no volume in 2010 |
| `sec-edgar` | Corporate events and results releases (8-K Item 2.02) | 3 events in all: one results release of 34 (#2722) |
| `sec-xbrl` | Fundamentals as filed | `shares_outstanding` stops at 2016-06-30 (#2723) |
| `sec-insiders` | Daily sums of insiders' Form 4 trades | No names, so no person's history |
| `index-history` | S&P 100 membership | Member from 2017-09-05 to 2025-09-21 |
| `gdelt` | News mentions and emotions | From 2023Q1. Matches the name `charter communications` |

- **Results releases are missing (#2722).** EDGAR lists 34 Item 2.02 8-Ks for Charter from 2018-10-26 to 2026-11-06. Our copy, local and on the Volume, holds only the last one. In the local cache, 30 of 176 `sec-edgar` series hold one Item 2.02 event or none. So a rule that enters at `8-K 2.02 close` never traded `CHTR` on a results day before 2026-11-06. Every one of the 34 came before the open, between 11:00 and 12:01 UTC, except 2020-07-31 (15:48 UTC, also before the close). So for `CHTR` the session that took the news is the filing day, not like Schwab (#2696).
- **No share count after 2016 (#2723).** `sec-xbrl`'s `shares_outstanding` has 22 values, from 2011-03-31 to 2016-06-30. Charter reports the count for each class of share after 2016, which the fetcher probably skips. So a rule that reads the field sees 270,927,828 shares, more than twice the 2026 count. `shares_diluted` runs to 2025-12-31.
- **Large one-time items.** The impairment of 2026-09-30 makes the quarter's diluted EPS −$20.50, after $10.66 in the quarter before (`eps_diluted_q`). A rule that reads a change in EPS sees a large surprise. Equity fell from $17.0 billion to $11.0 billion in the quarter, after the net loss and the retirement of Liberty Broadband's Charter shares.
- **The price history starts in 2010.** `sec-edgar` records a name change on 2009-12-15, and prices start on 2010-01-05 at $35.00. This report read no source on the company before that date. `sec-insiders` goes back to 2006, so its early filings come from before the price history.
- **Gaps:** none longer than 7 days. The longest is 5 days, from 2012-10-26 to 2012-10-31.
- **Dividends:** none on the common stock (section 1), so the adjusted and raw closes are equal.
- **News:** `gdelt` counts an article when an organisation in it, cleaned, equals `charter communications`. Articles that name only "Spectrum" are not counted. The series starts in 2023Q1.
- **Survivorship:** `CHTR` is in the registry because it was an S&P 100 member.

**What our copy cannot show, and better sources:**

- **The full history of results releases** (EDGAR, free, high): #2722 would give every Item 2.02 8-K.
- **Share counts for each class** (EDGAR XBRL, free, high): #2723.
- **Customer counts each quarter** (the company's releases, free, high): Internet customers gained or lost move the stock most on results days (section 4). Our copy has no series of them.
- **Names on Form 4** (`sec-insiders`' source files, free, medium): to give each officer's trades.
- **Analysts' consensus** (paid, medium): the project's earnings surprise is a proxy from past earnings.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py CHTR` through 2026-12-10. They describe the past and test nothing.

- **Return and risk:** the stock returned 9.96% a year, at a volatility of 32.80%. Its Sharpe ratio over bills was 0.41 ± 0.24.
- **Largest loss:** 87.55%, from 2021-09-02 to 2026-10-26, not yet recovered. The close fell from $821.01 to $102.18.
- **Shape:** the skew is −0.52 and the kurtosis 16.58, against 3 for a normal distribution. The tail exponents are 2.61 ± 0.18 for losses and 2.47 ± 0.17 for gains, so both tails are heavy.
- **Autocorrelation:** returns show almost none at lags 1, 5 and 21 (0.017, −0.012 and −0.011, standard error 0.015). Absolute returns show much (0.176, 0.109 and 0.069), so volatility clusters.
- **Calendar:** Tuesday has the highest daily mean (+0.130% ± 0.065%) and Monday the lowest (−0.069% ± 0.070%). November has the highest monthly mean (+0.218% ± 0.120%), and September the lowest (−0.225% ± 0.102%). These are the extremes of 17 means, so chance alone gives some large values.
- **Market conditions:** in condition 1 (calm) the daily mean is +0.146% ± 0.035%, with a standard deviation of 1.59%. In condition 3, 34 days, it is −1.398% ± 0.498%, with a standard deviation of 2.91%.
- **Benchmarks:** the correlation with SPY is 0.407, with a beta of 0.78 ± 0.03. So most of `CHTR`'s risk is its own. With AGG it is 0.069 (beta 0.48 ± 0.14), with GLD 0.009, and with BTC-USD 0.097.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst and the ten best days of the series. A results day is a day with an Item 2.02 8-K in EDGAR's list. EDGAR's list goes back to 2018-07, so earlier days are "not checked".

| Date | CHTR | Event at the time |
| --- | ---: | --- |
| 2026-04-24 | −25.50% | Results for 2026Q1: Internet customers fell by 120,000, against 59,000 a year before |
| 2025-07-25 | −18.49% | Results for 2025Q2 |
| 2024-02-02 | −16.51% | Results for 2023Q4 |
| 2022-12-14 | −16.38% | Not checked |
| 2020-03-16 | −14.33% | Not checked. The market fell too |
| 2018-04-27 | −11.68% | Not checked |
| 2023-10-27 | −9.65% | Results for 2023Q3 |
| 2024-12-09 | −9.20% | Not checked |
| 2023-12-05 | −8.70% | Not checked |
| 2011-08-08 | −8.68% | Not checked. The market fell too |
| 2024-07-26 | +16.62% | Results for 2024Q2 |
| 2019-01-31 | +14.19% | Results for 2018Q4 |
| 2024-11-01 | +11.87% | Results for 2024Q3 |
| 2016-05-18 | +11.83% | Not checked |
| 2026-12-08 | +11.48% | Section 7 |
| 2025-04-25 | +11.43% | Results for 2025Q1 |
| 2026-11-10 | +10.61% | Section 7 |
| 2013-02-22 | +10.37% | Not checked |
| 2020-03-24 | +9.85% | Not checked. The market rose too |
| 2026-06-29 | +9.38% | Not checked |

Eight of the twenty days are results days. The fall from 2021 is a series of results-day falls: −7.19% on 2021-01-29, −16.51% on 2024-02-02, −18.49% on 2025-07-25 and −25.50% on 2026-04-24. The press releases in our reading put Internet customers first. Results days with gains also came in this span, such as +16.62% on 2024-07-26.

**2026.** The stock closed at $208.75 on 2025-12-31 and at $174.56 on 2026-12-10, a return of −16.4%. Its high close of the year was $248.19 on 2026-02-10, and its low $102.18 on 2026-10-26. It lost 22.0% from 2026-06-30 to 2026-09-30, the quarter of the Cox close and the chief financial officer's resignation. Then it rose 70.8% from the low of 2026-10-26 to 2026-12-10.

## 5. What drives it

1. **Internet customers.** Internet is Charter's core product, and the 10-K for 2025 names fibre (AT&T and Verizon) and fixed wireless as its rivals. Each results release of 2026 reported fewer Internet customers. The largest falls of the stock are on those days (section 4). The new operating model of 2026-11-06 aims to return to growth in Internet customers.
2. **Mobile lines.** Charter sells mobile service on Verizon's network to its Internet customers. It added 1.8 million lines in the twelve months to 2026-09-30, on a pro forma basis. Mobile is the part of the business that grows.
3. **Debt.** Long-term debt is $105.1 billion against equity of $11.0 billion (`sec-xbrl`), at 3.93 times Adjusted EBITDA. Interest expense was $1.34 billion in the quarter. So a small change in the value of the business is a large change in the value of the stock.
4. **Costs.** Charter expects more than $1 billion a year of savings from Cox, and targets $2 billion more within 18 months (the release of 2026-11-06).
5. **Buybacks.** From September 2016 to 2026-09-30, Charter bought back about 188.1 million Class A shares and Holdings units. In the first nine months of 2026, it bought 5.5 million shares in the market for about $1.2 billion. It also bought 2.9 million from Liberty Broadband for $614 million. It bought only about 0.1 million in the third quarter, and had $836 million of authority left on 2026-09-30. Advance/Newhouse sells to Charter in proportion to its buybacks. Cox Enterprises told Charter that it suspended its part (the 10-Q).

**Literature.** Reviews that the project has:

- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it. For `CHTR`, our copy holds one results day of 34 (#2722).
- [Event studies](../literature/event-studies.md): the method for a price response around an event, which needs the event's time.
- [In search of attention](../literature/in-search-of-attention.md): attention moves prices for a short time. `sp100-attention` reads it for `CHTR`.
- [Lazy prices](../literature/lazy-prices.md): firms whose 10-K text changes earn less. `sec-text` holds the measures for Charter's 100 filings.
- [Merger arbitrage risk](../literature/merger-arbitrage-risk.md): the returns of holding a target until a deal closes. The Liberty Broadband merger was paid in Charter stock.

Papers with open issues and no review yet:

- **#910:** Lakonishok and Lee (2001) study whether insiders' trades predict returns.
- **#2618:** Huson, Malatesta and Parrino (2004) study firm performance around a change of chief executive.

## 6. What the project knows

35 strategies have `CHTR` in their universe. None trades it alone, so no verdict below is about `CHTR` itself. Each holds S&P 100 members as known at the time, and `CHTR` was a member only from 2017-09-05 to 2025-09-21. The table gives the net results in `backtests/`, against equal weights in the same universe (1/N) where the record has them.

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009 | 22.1% | 0.98 | 0.73 | paper trade |
| `pead-sp100-sue` | 2011 | 15.6% | 0.78 | 0.78 | candidate |
| `gross-profitability-sp100` | 2010 | 13.4% | 0.73 | 0.69 | candidate |
| `sp100-attention` | 2016 | 16.0% | 0.72 | 0.68 | candidate |
| `asset-growth-sp100` | 2010 | 13.3% | 0.64 | 0.69 | candidate |
| `insider-open-market-buyers` | 2008 | 12.8% | 0.63 | 0.75 | candidate |
| `sp100-momentum-12-1` | 2009 | 13.5% | 0.59 | 0.73 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.7% | 0.46 | 0.67 | candidate |
| `graham-defensive-eight` | 2016 | 16.8% | 0.71 | 0.65 | **rejected** |
| `graham-defensive-count` | 2016 | 14.8% | 0.66 | 0.65 | **rejected** |
| `emotion-disgust-jump-21d` | 2023 | 13.0% | 0.62 | none | **rejected** |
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
| `pead-sp100-next-announcement` | 2011 | 1.6% | 0.11 | 0.77 | **rejected** |
| `emotion-fear-jump-5d` | 2023 | 4.8% | 0.09 | none | **rejected** |
| `emotion-surprise-jump-5d` | 2023 | 4.7% | 0.08 | none | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.04 | 0.65 | **rejected** |
| `lazy-prices-sp100` | 2009 | 0.3% | −0.22 | 0.74 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.7% | −0.32 | none | **rejected** |
| `emotion-anticipation-jump-21d` | 2023 | −18.1% | −1.67 | none | **rejected** |
| `emotion-joy-jump-21d` | 2023 | −18.5% | −1.70 | none | **rejected** |
| `emotion-anticipation-jump-5d` | 2023 | −25.3% | −2.14 | none | **rejected** |
| `emotion-joy-jump-5d` | 2023 | −25.2% | −2.20 | none | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |
| `sp100-weekly-reversal` | 2008 | −45.3% | −3.54 | none | **rejected** |

- **The results-day rules** (`pead-sp100-sue`, `pead-sp100-next-announcement`) enter at `8-K 2.02 close`. Our copy holds no Charter results day while it was a member (#2722). So they never held `CHTR` for a results day, including the largest moves of section 4.
- **Rules that read the share count** (`graham-defensive-eight`, the Piotroski strategies, `greenwald-epv-sp100`) read Charter's count of 2016-06-30 (#2723).
- **The emotion and HAR strategies** start in 2023, when `CHTR` was a member to 2025-09-21. They read `gdelt`, which matches the name `charter communications` (section 3).

**Earlier draws.** No earlier draw names `CHTR`. `draw-1211184848`, this one, is its first research draw. No other cable or telecom company has a report.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-10. Each 8-K's time comes from EDGAR's list. The returns come from `scripts/ticker_news.py`, against SPY.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-13 | Adam Ray leaves the job of chief commercial officer (8-K Item 5.02, accepted 10:02 UTC) | The 8-K says the company announced it on 2026-10-12. The 8-K came before the open | +4.36% | +4.37% |
| 2026-10-26 | No event in our reading. The stock's low close of the year, $102.18 | — | −5.92% | −6.63% |
| 2026-10-27 | Pay for the interim chief financial officer, and a dividend on the preferred stock (8-K Items 5.02 and 7.01, accepted 20:16 UTC) | After the close, so the next session took it | +2.69% | +2.13% |
| 2026-11-06 | Results for 2026Q3 and a new operating model with $2 billion of savings (8-K Item 2.02 and the 10-Q, accepted 12:00 UTC) | Before the open | −6.19% | −6.50% |
| 2026-11-10 | No filing. Articles tie the rise to the operating model of 2026-11-06 (gurufocus) | During the session | +10.61% | +10.98% |
| 2026-11-25 | No filing. An article says that the stock rose without company news, while the market fell (Yahoo Finance) | During the session | +8.39% | +8.68% |
| 2026-12-08 | No filing. An article ties the rise to AT&T's chief executive, who said that the fourth quarter is "typically just not a great broadband quarter" (Yahoo Finance) | During the session | +11.48% | +11.03% |

- **The results** (the release of 2026-11-06): Charter lost 233,000 Internet customers on a pro forma basis and added 508,000 mobile lines. Pro forma revenue fell 1.5%, and the net loss was $2.4 billion after the impairment. Free cash flow was $674 million, $947 million less than a year before. The stock fell 6.19% that day.
- **After the results**, the stock rose on most days. It closed at $110.90 on 2026-09-30, $102.18 on 2026-10-26, and $174.56 on 2026-12-10, a gain of 57.4% in the quarter. The articles for 2026-11-10, 2026-11-25 and 2026-12-08 are the last choice of source, and they disagree on the causes. This report gives them as what the market read, not as causes.
- **Insiders** sold $149,780 of shares in the quarter, on 2026-12-02, and bought none (section 2).

**News and emotions.** `gdelt` gives 449 mentions in 58 days of 2026Q4, to 2026-12-08. Its share is 0.8 per 10,000 articles. That is above 2026Q1 to 2026Q3 (0.4 to 0.5), and below 2023Q3 (2.0), the highest of its 16 quarters. Sadness is 9.81 words per 1,000, the highest of the 16 quarters, against 5.47 to 9.34 before. Fear is 3.60, also the highest, against 1.48 to 2.88. So the quarter's articles used more sad and fearful words while the stock rose. The busiest days were 2026-11-04 (69 mentions), 2026-11-06 (68), 2026-12-08 (63), 2026-12-04 (54) and 2026-11-07 (23). 2026-11-06 is the results day and 2026-12-08 the largest rise. This report found no event in our data for 2026-11-04, when the stock rose 5.68%, or 2026-12-04. The counts are thin, about 8 a day.

### Ahead

Known events from 2026-12-11 to the end of 2027Q1 (2027-03-31):

- **Results for 2026Q4 and the 10-K for 2026:** this report found no announced date. In EDGAR's list, the results for the December quarter came on 2025-01-31 and 2026-01-30, before the open, with the 10-K on the same day. So they may come at the end of January 2027.
- **Chief financial officer:** the search for a permanent chief financial officer started on 2026-08-31 (the 8-K). Kevin Howard is interim.
- **The preferred dividend** is payable on 2027-01-15 to holders of record on 2026-12-31 (the 8-K of 2026-10-27). The common stock pays none.
- **Adam Ray** leaves the company on 2026-12-31 (the 8-K of 2026-10-13).
- **The annual meeting:** the last two were on 2025-04-22 and 2026-04-21, with the proxy in March.
- **Data:** #2722 and #2723 may change the inputs of the strategies in section 6 for `CHTR`, and so their records.

**Company risk.** Charter has more than $100 billion of debt (section 5). This report found no announced split, merger or spin-off after the Cox close, and no sign of a delisting risk.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`.

- **Retest the results-day rules with every Item 2.02 event.** After #2722 fills in the history of Item 2.02, rerun `pead-sp100-sue` as a revision in its family. Charter's largest moves are on results days that the current record never saw. The same may be true for the other 29 companies with one event or none. Source: [post-earnings drift](../literature/post-earnings-drift.md). Refuted if the revision's net Sharpe ratio is not higher than the current record's 0.78. Also refuted if its DSR, which counts both trials, is under 0.95. `data_through: 2026-12-10`.
- **Buy the S&P 100 members whose insiders buy after a results-day fall.** On each results day where a member falls more than 10% less SPY, look at its `sec-insiders` series for the next 15 sessions. When there are at least two filings with open-market buys, hold the member in equal shares for six months. Insiders who buy after a bad report know the firm's state better than the market. Charter's insiders bought $3.8 million in the 16 sessions after the −25.50% of 2026-04-24, and the stock then fell further, to its low of 2026-10-26. So `CHTR` is a case against the idea as well as for it. Source: Lakonishok and Lee (2001, #910). It is a trial in the family of `insider-open-market-buyers`, and needs #2722 first. Refuted if the net excess return over 1/N in the S&P 100 is not positive after costs, or if the DSR is under 0.95. `data_through: 2026-12-10`.
- **Hold the S&P 100 members after a chief financial officer resigns, or avoid them.** Find each 8-K Item 5.02 that reports a chief financial officer's resignation and names no successor. Measure the member's return less 1/N over the next 126 sessions. Test whether it differs from zero. A resignation with no successor may tell the market of trouble that the next results release shows. Charter's chief financial officer resigned on 2026-08-28, and the stock fell further before it rose. Source: Huson, Malatesta and Parrino (2004, #2618), on firm performance around a change of chief executive. It applies to a chief financial officer only by analogy. It needs Item 5.02 events in `sec-edgar`, which our copy does not read. Refuted if the mean excess return over 126 sessions is within two standard errors of zero. Also refuted if a strategy built on it has a DSR under 0.95. `data_through: 2026-12-10`.
