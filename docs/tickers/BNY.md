---
ticker: BNY
written: 2026-12-23T11:49:38Z
quarter: 2026Q4
data_through: 2026-12-22
driver: ""
summary: >-
  The stock of The Bank of New York Mellon Corporation, a custody bank that earns mostly fees
  on other people's assets. Our copy has daily bars from 1973, filings text from 2007 and
  results releases with the right session from 2022. But it has almost no news for the company
  (#3940), and its series of Wikipedia page views has a false jump in September 2024 (#3939).
sources:
  - "Registry dataset yahoo-finance, series BNY (daily bars, 1973-05-03 to 2026-12-22)"
  - "Registry dataset sec-text, the 10-K for 2025 of CIK 1390777, accepted 2026-02-25 (accession 0001390777-26-000033)"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-09-30 of CIK 1390777, accepted 2026-10-30 (accession 0001390777-26-000120)"
  - "Registry dataset sec-text, the 10-Qs of CIK 1390777 accepted 2026-05-01 (accession 0001390777-26-000060) and 2026-07-31 (accession 0001390777-26-000086)"
  - "Registry dataset sec-text, the 10-Q of CIK 1390777 accepted 2025-10-31 (accession 0001390777-25-000159)"
  - "Registry dataset sec-text, the 10-Ks of CIK 1390777 accepted 2018-02-28 (accession 0001390777-18-000069), 2022-02-25 (accession 0001390777-22-000043) and 2023-02-27 (accession 0001390777-23-000033)"
  - "Registry dataset sec-text, the 10-Qs of CIK 1390777 accepted 2007-08-08 (accession 0001193125-07-175390), 2008-11-07 (accession 0001193125-08-229568), 2009-05-08 (accession 0001193125-09-105511) and 2009-11-06 (accession 0001193125-09-227567)"
  - "Registry dataset sec-text, the 10-Qs of CIK 1390777 accepted 2015-05-08 (accession 0001390777-15-000085), 2017-11-07 (accession 0001390777-17-000106), 2019-11-07 (accession 0001390777-19-000104), 2020-05-07 (accession 0001390777-20-000062), 2022-11-07 (accession 0001390777-22-000101) and 2023-05-05 (accession 0001390777-23-000046)"
  - "Registry dataset sec-edgar, series 1390777 (8-K Item 2.02, 2022-04-18 to 2026-10-15)"
  - "Registry datasets sec-insiders and sec-insider-owners, series 1390777 (Form 4, 2007-07-03 to 2026-12-01)"
  - "Registry dataset sec-xbrl, series 1390777.* (assets, equity, preferred_stock, revenue, net_income, eps_diluted, eps_diluted_q, shares_outstanding)"
  - "Registry dataset alpha-vantage-earnings, series BNY (1998-03-31 to 2026-10-15)"
  - "Registry dataset index-history, series sp100.BNY"
  - "Registry dataset wikipedia-pageviews, series BNY (2015-07-02 to 2026-12-18)"
  - "Registry dataset gdelt, series BNY@hourly and _all@hourly"
  - "Lakonishok, J., & Lee, I. (2001). Are insider trades informative? Review of Financial Studies, 14(1), 79-111."
---

## 1. What it is

`BNY` is the common stock of The Bank of New York Mellon Corporation, a bank holding company in New York. It trades on the NYSE. The symbol was BK in the 10-Q accepted on 2026-05-01, and BNY in the 10-Q accepted on 2026-07-31. The company came from the merger of The Bank of New York and Mellon Financial, which closed on 2007-07-01. There, each Bank of New York share became 0.9434 of a new share (the 10-Q of 2007-08-08). `index-history` shows `BNY` in the S&P 100 from its first page, 2008-12-02, to today.

At the close of $140.63 on 2026-12-22, the 672,898,490 shares outstanding on 2026-09-30 are worth about $95 billion.

**Business.** All facts in this part come from the 10-Q for the quarter to 2026-09-30, unless the text names another source.

- BNY is a custody bank. It holds, settles and administers other firms' securities. It had $63.4 trillion in assets under custody or administration on 2026-09-30, 10% more than a year before. It managed $2.2 trillion, 2% more.
- It has three segments: Securities Services, Market and Wealth Services, and Investment and Wealth Management.
- Total revenue rose 12% against the third quarter of 2025. Fee revenue rose 12% and net interest income 15%. Noninterest expense rose 8%.
- Diluted EPS was $2.34, against $1.88 a year before. The return on common equity was 16.0%.
- The provision for credit losses was $1 million, so loan losses are a small part of this bank's results.
- `sec-xbrl` gives revenue of $20.1 billion and diluted EPS of $7.40 for 2025. On 2026-09-30 it gives assets of $494.0 billion and equity of $43.6 billion, of which $4.3 billion is preferred stock.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 3.2 million shares, or about $447 million (`yahoo-finance`). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $140.63 a share, that is about 0.36 basis points. The registry gives `BNY` a quoted spread of 3.4 bp from 2013, from the SEC's market data (`registry/tickers/BNY.yaml`).

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE) (`open_familyoffice/withholding/`). The board raised the quarterly dividend by 19% to $0.63 in July 2026 (the 10-Q). That is $2.52 a year, about 1.8% at $140.63.

## 2. Who runs it

Each role, date and earlier job below comes from the 10-K for 2025, accepted on 2026-02-25, unless the text names another source. Our copy of `sec-edgar` has no 8-K Item 5.02 events for BNY. This report read no proxy statement, so it gives no pay.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| Chief executive and president | Robin Vince | September 2022 | Promoted, after two years at BNY |
| Chair of the board | Robin Vince | September 2025 | Elected by the board, in addition to chief executive |
| Chief financial officer | Dermot McDonogh | February 2023 | Hired from Goldman Sachs in October 2022 |
| Chief operating officer | Alejandro Perez | 2026-02-23 | Promoted. Chief administrative officer from 2023 |

**Robin Vince** (54 in the 10-K) worked at Goldman Sachs from 1994 to September 2020, most recently as chief risk officer. Vince joined BNY in October 2020 as vice chair and head of Global Market Infrastructure. Vince was named chief executive-elect in March 2022. The board announced in June 2025 that Vince would also be chair from 2025-09-01 (the 10-Q of 2025-10-31).

**Dermot McDonogh** (60) was chief operating officer for Europe, the Middle East and Africa at Goldman Sachs International from 2015 to July 2022. McDonogh was also chief executive of Goldman Sachs International Bank. McDonogh replaced Emily Portney, who had been chief financial officer from July 2020 and then ran Asset Servicing (the 10-Ks for 2021 and 2022).

**Other officers** in the 10-K, several of them also from Goldman Sachs:

- Rajashree Datta, chief risk officer from April 2025. Datta was at Goldman Sachs from 2000 to 2024.
- Jayee Koffey, chief global affairs officer from January 2026. Koffey was at Goldman Sachs from 2011 to 2022.
- Jose Minaya, head of BNY Investments and Wealth from September 2024. Minaya was chief executive of Nuveen.
- Shannon Hobbs, chief people officer from June 2024, from GEICO.
- J. Kevin McCarthy, general counsel from April 2014.

**Earlier chief executives.** The company has changed its chief executive often since 2017:

- Gerald Hassell gave the job to Charles Scharf, a former chief executive of Visa, in July 2017 (the 10-Q of 2017-11-07, the 10-K for 2017).
- Todd Gibbons became interim chief executive in September 2019, and had the full job from March 2020 (the 10-Q of 2019-11-07, the 10-K for 2021).
- Vince followed in 2022.

**Hindsight.** The stock returned 18.5% in 2023, 51.9% in 2024 and 54.5% in 2025, all under Vince. A history written today knows this. It does not show that the change of chief executive caused it. The filings read here name no restatement or enforcement action against these officers. This report read no other source on them.

**Insiders' trades.** `sec-insiders` holds daily sums, and `sec-insider-owners` holds each filer's number but no name.

- In 2026 to 2026-12-01, insiders sold $21.0 million of shares and bought none. No insider has bought on the open market since 2019-07-22.
- The largest sale of the year was 50,000 shares for $7.4 million, in a Form 4 filed on 2026-10-28. The filer is both an officer and a director. Vince is the only executive officer whose entry in the 10-K gives a board seat, so the filer is probably Vince. The filing is not marked as made under a Rule 10b5-1 plan.
- One officer has sold 3,520 shares in each of four filings from 2026-08-31 to 2026-12-01, all under a plan. This fits Jose Minaya's plan in the 10-Q: up to 42,240 shares, from 2026-08-27 to 2027-08-27.
- From 2015 to 2018, one director, filing with a linked holder, bought $148.9 million of shares. The same two filers sold $876.9 million in 2017 and $185.1 million in 2019. Our copy doesn't name them.

## 3. The data

The price source is `yahoo-finance`, symbol `BNY`: 13,524 daily bars from 1973-05-03 to 2026-12-22. These datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, adjusted for splits and dividends | Before 2007-07-02 the prices are those of The Bank of New York |
| `sec-edgar` | Results releases (8-K Item 2.02) | 19 events, from 2022-04-18 only (#2762) |
| `alpha-vantage-earnings` | 115 quarters of adjusted EPS from 1998, most with a consensus | The consensus may not be the one before the report (#3377) |
| `sec-xbrl` | Fundamentals as filed, known from 2009 | Holes and missing fields (below) |
| `sec-text` | The text of 80 10-K and 10-Q filings from 2007 | The 10-K leaves out the annual report (below) |
| `sec-insiders`, `sec-insider-owners` | Form 4 trades from 2007 | No names |
| `sec-13f-filers`, `sec-13f-filer-sizes` | Funds' opened and closed positions from 2013 | Long positions only, up to 45 days late |
| `wikipedia-pageviews` | Daily views of the article | A false jump in 2024 (below) |
| `gdelt` | News counts and emotions | One mention in all (below) |
| `index-history` | S&P 100 membership | A member for the whole record, from 2008-12-02 |

- **Results are timed right.** Each of the 19 releases was accepted between 10:15 and 11:36 UTC, before the open. So `8-K 2.02 close` gives the same day's close, which is the first session that could react.
- **News is missing (#3940).** `gdelt` holds one mention of BNY, on 2026-03-26. The registry name is "BNY Mellon", with no aliases. The legal name is The Bank of New York Mellon Corporation, so the match probably misses most articles.
- **Page views jump for a false reason (#3939).** The series under the title `BNY` has about 1 view a day up to mid-2024 and 525 a day in September 2024. The article probably moved to that title then. The ratio that `sp100-attention` ranks rose from about 1.2 to 28.5 in two weeks.
- **Two dividends are probably false (#3941).** Yahoo gives $0.051 on 2026-01-20 and again on 2026-02-06. The 10-Q of 2026-05-01 names only the $0.53 paid in February. The effect on the return is about 0.04% each.
- **The 10-K text is a shell.** The 10-K refers to the annual report, a separate exhibit, for its financial statements. The splitter found no management discussion in any of the 74 measured filings, and risk factors in 19. So `lazy-prices-sp100` compares BNY's 10-K without its main sections.
- **Fundamentals have holes.** `sec-xbrl` has no revenue for 2016, and pretax income stops at 2015. It has no current assets, current liabilities or cost of goods, as is usual for a bank. So a Graham or Piotroski rule can't read `BNY` as it reads an industrial firm.
- **Gaps:** none longer than 7 days. The longest is from 2001-09-10 to 2001-09-17.
- **Survivorship:** `BNY` is in the registry because it is an S&P 100 member today. The largest losses of 2008 and 2009 are those of a bank that survived.

**What our copy cannot show, and better sources:**

- **News under the legal name** (`gdelt`, free, high): aliases and a back-fill would give the emotion rules an input for `BNY` (#3940).
- **Page views under the article's earlier titles** (Wikimedia, free, medium): they would remove the false jump (#3939).
- **Results releases before 2022** (EDGAR's older submissions pages, free, medium): the 8-K history would reach back to 2004 (#2762).
- **The annual report, Exhibit 13 of the 10-K** (EDGAR, free, medium): it holds the management discussion.
- **Deposits by type and interest rate sensitivity** (the 10-Q's tables, free, medium): `sec-text` drops tables of numbers.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py BNY` through 2026-12-22. The returns of single days and years come from the same `yahoo-finance` series. They describe the past and test nothing.

- **Return and risk:** the stock returned 11.10% a year, at a volatility of 31.77%. Its Sharpe ratio over bills was 0.35 ± 0.14.
- **Largest loss:** 72.42%, from 1989-08-01 to 1990-10-30. It recovered in 727 days.
- **Shape:** the skew is 0.45 and the kurtosis 18.22, against 3 for a normal distribution. The tail exponents are 2.72 ± 0.10 for losses and 2.42 ± 0.09 for gains, so both tails are heavy.
- **Autocorrelation:** daily returns show a small reversal at lag 1 (−0.043, standard error 0.009). Absolute returns show much more (0.325, 0.261 and 0.188 at lags 1, 5 and 21), so volatility clusters.
- **Calendar:** Thursday has the highest daily mean (+0.089% ± 0.037%) and Monday the lowest (+0.011% ± 0.043%). November has the highest monthly mean (+0.144% ± 0.063%) and September the lowest (−0.068% ± 0.067%). These are the extremes of 17 means, so some large values are expected by chance.
- **Market conditions** (VIX and the 10-year less 2-year yield): the daily mean is +0.121% ± 0.032% in condition 1, with a standard deviation of 1.71%. In condition 4 it is +0.048% ± 0.063%, with a standard deviation of 2.81%.
- **Benchmarks:** the correlation with SPY is 0.676, with a beta of 1.25 ± 0.04. With AGG it is −0.092 and the beta −0.60 ± 0.21, so the stock tends to fall when bond prices rise. With GLD it is −0.027, and with BTC-USD 0.171.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** "Not checked" means that this report read no source for that day. SPY has no data before 1993.

| Date | BNY | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2008-09-29 | −27.16% | −7.84% | Not checked. The market fell too |
| 2009-01-20 | −17.25% | −5.28% | The day before the session of the results for 2008Q4 (`alpha-vantage-earnings`) |
| 2008-10-15 | −15.85% | −9.84% | The day before the session of the results for 2008Q3 |
| 2008-10-07 | −15.76% | −4.48% | Not checked. The market fell too |
| 2002-12-18 | −15.51% | −1.16% | Not checked |
| 1987-10-19 | −14.70% | no data | Not checked |
| 2020-03-16 | −14.50% | −10.94% | Not checked. The market fell too |
| 2008-11-24 | +24.81% | +6.93% | Not checked. The market rose too |
| 2008-09-30 | +22.94% | +4.14% | Not checked. The market rose too |
| 2009-01-21 | +22.32% | +4.32% | The session of the results for 2008Q4 |
| 2008-10-28 | +20.00% | +11.69% | Not checked. The market rose too |
| 1990-11-02 | +16.95% | no data | Not checked |

**The financial crisis.** The stock's highest close after the merger was $49.82 on 2007-12-24, and its lowest $18.02 on 2009-03-09. The filings give these events:

- In 2008 the company signed support agreements for cash funds hit by Lehman's bankruptcy. It was one of the first nine firms in the Treasury's Capital Purchase Program (the 10-Q of 2008-11-07).
- It cut the quarterly dividend to 9 cents in the second quarter of 2009 (the 10-Q of 2009-05-08).
- It took a pretax charge of $4.8 billion on its securities in the third quarter of 2009 (the 10-Q of 2009-11-06).

**Later stress.** In March 2020 the company and other large banks stopped share repurchases (the 10-Q of 2020-05-07). In March 2023, after the failures of Silicon Valley Bank and Signature Bank (the 10-Q of 2023-05-05), the stock fell 6.74% on 2023-03-13. In the third quarter of 2022 it wrote down goodwill in Investment Management, and EPS fell to $0.39 (the 10-Q of 2022-11-07).

**Results days.** The largest since 2019 are −9.52% on 2019-04-17, +8.03% on 2025-01-15, −7.83% on 2020-01-16, +7.34% on 2022-07-15 and −7.27% on 2021-01-20.

**2026.** The stock closed at $116.09 on 2025-12-31 and at $140.63 on 2026-12-22. With dividends it returned 23.3%, against 8.0% for SPY. Its highest close was $164.84 on 2026-09-04, and its lowest of the year $114.66 on 2026-03-18.

## 5. What drives it

Company facts here come from the 10-Q of 2026-10-30, unless the text names another source.

1. **The level of stock and bond markets.** Fees for custody and asset management follow the value of the assets. Custody assets were 40% shares and 60% bonds on 2026-09-30. The beta to SPY is 1.25.
2. **Client activity.** Investment services fees rose 15% and foreign exchange revenue 19% against the third quarter of 2025, on higher volumes. Clearing and foreign exchange can gain from busy markets.
3. **Interest rates and deposits.** Net interest income rose 15%, mainly because securities were reinvested at higher yields. The margin on deposits fell. The 10-Q calls the rate positioning "overall balanced". It gives the effect of a fall of $5 billion in noninterest-bearing dollar deposits. The fall would lower the result of a rise of 100 basis points by about $270 million. At very low rates, the company usually waives some money market fund fees.
4. **Losses on securities reach capital.** The after-tax unrealised loss on securities for sale was $1.5 billion on 2026-09-30, against $241 million at the end of 2025, as rates rose. That fits the negative beta to AGG.
5. **Cash returned to holders.** The company bought back $3.0 billion of shares in the first nine months of 2026. Of this, $937 million was in the third quarter, at $160.51 a share. It announced a new authorisation of $10.0 billion in April 2026. Shares outstanding fell 7.5% in two years, from 727,078,320 to 672,898,490 on 2026-09-30 (`sec-xbrl`).
6. **Litigation.** The company puts its reasonably possible losses above accruals at up to $630 million. The cases include trustee duties for mortgage securities, the Stanford fraud, and pension funds in Brazil. In 2015 it agreed to pay $714 million to settle claims about foreign exchange services for custody clients (the 10-Q of 2015-05-08).

**Literature.** Reviews that the project has:

- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it.
- [Share repurchases](../literature/share-repurchase-underreaction.md): stocks that announce buybacks have earned more over the next four years.
- [In search of attention](../literature/in-search-of-attention.md): attention moves prices for a short time. The input for `BNY` is faulty (section 3).
- [Quality minus junk](../literature/quality-minus-junk.md): profitable and safe firms have earned more than their risk explains.

Papers with open issues and no review yet:

- **#910:** Lakonishok and Lee (2001) study whether insiders' trades predict returns.
- **#3793:** He, Kelly and Manela (2017) study how the capital of dealer banks prices assets.

## 6. What the project knows

66 strategies have `BNY` in their universe. None trades it alone, so no verdict below is about `BNY` itself. `BNY` has been an S&P 100 member for the whole of our record, so each rule that tests membership could hold it at any date. The table gives the net results in `backtests/`, against equal weights in the same universe (1/N) where the record has them.

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009 | 21.9% | 1.01 | 0.79 | candidate |
| `sp100-buyback-capex-discipline` | 2010 | 14.0% | 0.88 | 0.77 | candidate |
| `sp100-gross-profitability-capex` | 2010 | 12.9% | 0.85 | 0.77 | candidate |
| `share-count-shrink-sp100` | 2010 | 13.4% | 0.80 | 0.75 | candidate |
| `quality-profit-safety-sp100` | 2009 | 17.0% | 0.79 | 0.79 | candidate |
| `gross-profitability-sp100` | 2010 | 13.2% | 0.78 | 0.75 | candidate |
| `sp100-attention` | 2016 | 15.4% | 0.78 | 0.74 | candidate |
| `insider-open-market-buyers` | 2008 | 13.0% | 0.69 | 0.82 | candidate |
| `asset-growth-sp100` | 2010 | 13.0% | 0.68 | 0.75 | candidate |
| `pead-sp100-sue` | 2011 | 12.3% | 0.68 | 0.80 | candidate |
| `fund-breadth-top-fifth` | 2008 | 10.9% | 0.67 | 0.82 | candidate |
| `sp100-post-split-drift` | 2009 | 9.8% | 0.67 | 0.80 | candidate |
| `sp100-attention-spike-skip` | 2016 | 11.5% | 0.66 | 0.74 | candidate |
| `fund-copy-weighted-hashed` | 2008 | 8.8% | 0.63 | 0.81 | candidate |
| `sp100-momentum-12-1` | 2009 | 13.3% | 0.63 | 0.79 | candidate |
| `sp100-announcement-month` | 2009 | 11.6% | 0.61 | 0.79 | candidate |
| `fund-copy-amended-hashed` | 2008 | 8.2% | 0.60 | 0.81 | candidate |
| `fund-copy-amended-skilled` | 2008 | 8.1% | 0.59 | 0.81 | candidate |
| `fund-copy-hashed` | 2008 | 8.1% | 0.59 | 0.81 | candidate |
| `fund-copy-weighted-skilled` | 2008 | 8.2% | 0.58 | 0.82 | candidate |
| `fund-copy-skilled` | 2008 | 8.0% | 0.58 | 0.81 | candidate |
| `insider-buyers-in-uptrend` | 2008 | 9.6% | 0.56 | 0.82 | candidate |
| `fund-copy-resized-skilled` | 2008 | 7.8% | 0.56 | 0.81 | candidate |
| `fund-copy-resized-hashed` | 2008 | 7.4% | 0.53 | 0.81 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.7% | 0.45 | 0.73 | candidate |
| `emotion-sadness-tail-drop-21d` | 2023 | 18.9% | 0.94 | none | **rejected** |
| `insider-copy-hashed` | 2008 | 17.1% | 0.80 | 0.82 | **rejected** |
| `graham-defensive-eight` | 2016 | 16.5% | 0.78 | 0.72 | **rejected** |
| `graham-defensive-count` | 2016 | 14.5% | 0.74 | 0.72 | **rejected** |
| `har-news-hold-vol-managed-open-wide` | 2024 | 12.1% | 0.74 | none | **rejected** |
| `graham-record-yield-momentum` | 2016 | 10.4% | 0.59 | 0.72 | **rejected** |
| `emotion-disgust-jump-21d` | 2023 | 12.0% | 0.58 | none | **rejected** |
| `insider-copy-purchases-hashed` | 2008 | 11.6% | 0.55 | 0.82 | **rejected** |
| `insider-copy-opportunistic-hashed` | 2008 | 10.5% | 0.47 | 0.82 | **rejected** |
| `emotion-sadness-jump-21d` | 2023 | 10.6% | 0.46 | none | **rejected** |
| `insider-copy-purchases-skilled` | 2008 | 9.4% | 0.44 | 0.82 | **rejected** |
| `insider-net-buyers` | 2008 | 8.9% | 0.43 | 0.82 | **rejected** |
| `emotion-surprise-jump-21d` | 2023 | 9.9% | 0.43 | none | **rejected** |
| `insider-copy-opportunistic-skilled` | 2008 | 8.8% | 0.41 | 0.82 | **rejected** |
| `insider-copy-skilled` | 2008 | 8.3% | 0.39 | 0.82 | **rejected** |
| `har-news-hold-vol-managed-open` | 2024 | 7.8% | 0.38 | none | **rejected** |
| `har-hold-vol-managed-open` | 2024 | 7.8% | 0.38 | none | **rejected** |
| `sp100-calm-conditions` | 2008 | 5.8% | 0.38 | 0.81 | **rejected** |
| `har-news-vol-managed-open` | 2024 | 7.5% | 0.34 | none | **rejected** |
| `emotion-fear-jump-21d` | 2023 | 8.6% | 0.34 | none | **rejected** |
| `har-vol-managed-open` | 2024 | 7.4% | 0.34 | none | **rejected** |
| `emotion-anger-jump-5d` | 2023 | 8.6% | 0.34 | none | **rejected** |
| `emotion-sadness-jump-5d` | 2023 | 8.1% | 0.29 | none | **rejected** |
| `sp100-gdelt-attention-exhaustion` | 2023 | 7.7% | 0.26 | none | **rejected** |
| `emotion-anger-jump-21d` | 2023 | 7.1% | 0.24 | none | **rejected** |
| `emotion-disgust-jump-5d` | 2023 | 6.2% | 0.19 | none | **rejected** |
| `sp100-earnings-price-divergence` | 2010 | 2.7% | 0.18 | 0.78 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.17 | 0.81 | **rejected** |
| `emotion-fear-jump-5d` | 2023 | 4.2% | 0.05 | none | **rejected** |
| `emotion-surprise-jump-5d` | 2023 | 4.0% | 0.03 | none | **rejected** |
| `pead-sp100-next-announcement` | 2011 | −0.4% | 0.03 | 0.80 | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.05 | 0.72 | **rejected** |
| `lazy-prices-sp100` | 2009 | 0.2% | −0.23 | 0.80 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.7% | −0.32 | none | **rejected** |
| `emotion-anticipation-jump-21d` | 2023 | −17.4% | −1.64 | none | **rejected** |
| `emotion-joy-jump-21d` | 2023 | −17.9% | −1.68 | none | **rejected** |
| `emotion-anticipation-jump-5d` | 2023 | −24.6% | −2.15 | none | **rejected** |
| `emotion-joy-jump-5d` | 2023 | −24.5% | −2.17 | none | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |
| `sp100-post-inclusion-fade` | 1962 | 4.6% | none | none | **rejected** |
| `sp100-weekly-reversal` | 2008 | −45.3% | −3.72 | none | **rejected** |

- **The attention rules** (`sp100-attention`, `sp100-attention-spike-skip`) read the page views with the false jump of September 2024 (#3939). This report did not count the weeks in which either held `BNY`.
- **The emotion and news rules** (`emotion-*`, `har-news-*`, `sp100-gdelt-attention-exhaustion`) read `gdelt`, which has one mention of `BNY` (#3940). So their results say nothing about news on this company.
- **The results-day rules** (`pead-sp100-sue`, `pead-sp100-next-announcement`) see `BNY`'s releases at the right session, but `sec-edgar` has them only from 2022.
- **The insider rules** see no open-market buy after 2019-07-22, so a rule that needs one can't have chosen `BNY` on it for long after then.
- **Liquidity:** `BNY` was the ticker that limited the size of `sp100-attention` in 2016, 2019, 2020 and 2022 (`papers/order-book-depth/results.jsonl`).
- **Accruals:** `papers/accruals-sp100` shows `BNY` among the ten highest accruals in 15 quarters from 2012 to 2021, the side that `accruals-sp100` avoids. Accruals mean less for a bank, whose working capital is its business.

**Earlier draws.** No earlier draw names `BNY`. `draw-1223114217`, this one, is its first research draw. The nearest report is `SCHW` ([Charles Schwab](SCHW.md)), a broker and bank that earns more from its clients' cash.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-22. In unattended mode, this report read only the project's datasets, so it gives the events that they hold. The returns come from `scripts/ticker_news.py`, against SPY.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-15 | Results for the quarter to 2026-09-30 (8-K Item 2.02, accepted 10:30 UTC) | Before the open | +3.23% | +2.95% |
| 2026-10-26 | First day without the dividend of $0.63 (`yahoo-finance`) | Known before | +1.75% | +1.04% |
| 2026-10-30 | The 10-Q for the quarter (accepted 11:02 UTC) | Before the open | −1.51% | +0.26% |
| 2026-12-08 | No event in our data | — | +2.43% | +1.98% |
| 2026-12-09 | No event in our data | — | −3.16% | −3.22% |
| 2026-12-15 | No event in our data | — | −2.50% | −1.23% |

- **The results.** Adjusted EPS was $2.37, against a consensus of $2.26 (`alpha-vantage-earnings`). It was the 30th quarter in a row above the consensus, from the release of 2019-07-17. Revenue rose 12% and expenses 8% (the 10-Q). The stock's gain of 3.23% was its largest of the quarter.
- **Preferred stock.** In October 2026 the company issued Series O preferred stock at 7.125% to 2031-12-20. The 10-Q gives no day for it.
- **Stablecoins.** On 2026-10-21 the bank regulator OCC issued its final rule under the GENIUS Act for issuers of payment stablecoins. It covers reserve assets and custody, and takes effect on 2027-01-18 (the 10-Q).
- **Insiders** sold $8.4 million of shares in three filings, and bought none (section 2).
- **The stock** closed at $144.63 on 2026-09-30 and at $140.63 on 2026-12-22, a loss of 2.3% with dividends, against 4.1% for SPY. Its highest close of the quarter was $153.41 on 2026-11-13, and its lowest $132.85 on 2026-12-15.

**News and emotions.** `gdelt` gives no mention of `BNY` in 2026Q4. Its one mention in all is on 2026-03-26, so it has no busiest days to match and no emotions to compare. The name match is the probable cause, not a lack of news (#3940).

### Ahead

Known events from 2026-12-23 to the end of 2027Q1 (2027-03-31). Where the text says "probably", the date is a pattern of the store's past dates, not an announcement.

- **Results for 2026Q4:** the last three fourth-quarter releases came on 2024-01-12, 2025-01-15 and 2026-01-13, before the open (`sec-edgar`). So the next will probably come in mid-January 2027.
- **Dividend:** the last two first-quarter dividends left the price on 2025-01-27 and 2026-01-23 (`yahoo-finance`). So the next will probably do so in late January.
- **The 10-K for 2026:** the last three came on 2024-02-28, 2025-02-27 and 2026-02-25. So the next will probably come in late February.
- **Regulation:** the OCC's stablecoin rule takes effect on 2027-01-18. The company's stress capital buffer stays at 2.5%, the least allowed, to 2027-09-30 (the 10-Q).
- **Preferred stock:** the first dividend of Series O is due on 2027-03-20, if the board declares it (the 10-Q).
- **Insiders:** Minaya's plan runs to 2027-08-27 (section 2).

**Company risk.** This report found no announced split, merger or spin-off in our data, and no sign of a delisting risk.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`. One company gives too few events to test, so each idea uses many stocks.

- **Retest attention with the articles' earlier titles.** After #3939 joins each article's views across its titles, rerun `sp100-attention` as a revision in its family. The present rule can buy a stock because its article moved, as it may have done with `BNY` in September 2024. Source: [in search of attention](../literature/in-search-of-attention.md). Refuted if the revision's net Sharpe ratio is not above that of 1/N. Also refuted if its DSR, which counts every trial of the family, is under 0.95. `data_through: 2026-12-22`.
- **Hold the S&P 100 members with the longest run of results above the consensus.** After each results session, count how many quarters in a row `alpha-vantage-earnings` shows a positive surprise. Hold, in equal shares, the fifth of the members with the longest runs, to the next results. `BNY` has a run of 30. A long run may show that analysts correct their estimates too slowly, or only that firms guide them low. Source: [post-earnings drift](../literature/post-earnings-drift.md), and #3380 for the consensus surprise. Refuted if the net Sharpe ratio is not above that of 1/N, or if the DSR is under 0.95. Also refuted if the rule adds nothing to one that uses the last surprise only. `data_through: 2026-12-22`.
- **Hold the S&P 100 members that cut their share count and raise their dividend.** Each quarter, rank members by the fall in `sec-xbrl` shares outstanding over four quarters, as known then. Keep only those whose dividend a share rose over the same time, and hold the top fifth. The dividend may separate firms with cash to spare from those that borrow to buy back. Source: [share repurchases](../literature/share-repurchase-underreaction.md). It is a trial in the family of `share-count-shrink-sp100`. Refuted if its net Sharpe ratio is not above that strategy's 0.80, or if the DSR is under 0.95. `data_through: 2026-12-22`.
