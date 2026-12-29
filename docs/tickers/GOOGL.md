---
ticker: GOOGL
written: 2026-12-28T15:20:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  The voting Class A stock of Alphabet, the owner of Google. In 2026 it stopped buying back its
  shares, sold new ones and borrowed, while it built data centres. The stock fell 12.64% on its
  October results, although operating income grew. Two cautions matter for our tests: gains on
  other companies' shares now move its earnings per share, and our universe holds Alphabet twice.
sources:
  - "Registry dataset yahoo-finance, series GOOGL (daily bars, dividends and splits, 2004-08-19 to 2026-12-24), and series GOOG, SPY, QQQ, MSFT, META, AMZN, AAPL and NVDA"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-09-30 of CIK 1652044, accepted 2026-10-29 at 00:29 UTC (accession 0001652044-26-000084): the cover, Notes 2, 3, 6, 8, 10 and 11, MD&A, Part II and the signatures"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-06-30 of CIK 1652044, accepted 2026-07-23 (accession 0001652044-26-000071): Notes 2 and 3, MD&A and the signatures"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-03-31 of CIK 1652044, accepted 2026-04-30 (accession 0001652044-26-000048): Note 2, MD&A and the signatures"
  - "Registry dataset sec-text, the 10-K for the year to 2025-12-31 of CIK 1652044, accepted 2026-02-05 (accession 0001652044-26-000018): Items 1, 1A, 5, 7 and 9B, Note 2 and the signatures"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2025-09-30 of CIK 1652044, accepted 2025-10-30 (accession 0001652044-25-000091): MD&A, legal matters and the signatures"
  - "Registry dataset sec-text, the 10-Qs of CIK 1652044 accepted 2024-07-23 (accession 0001652044-24-000079) and 2024-10-29 (accession 0001652044-24-000118): the exhibits and the signatures"
  - "Registry dataset sec-text, the 10-K for the year to 2022-12-31 of CIK 1652044, accepted 2023-02-03 (accession 0001652044-23-000016): the 20-for-one split"
  - "Registry dataset sec-text, the 10-K for the year to 2020-12-31 of CIK 1652044, accepted 2021-02-03 (accession 0001652044-21-000010): the chief executive's dates"
  - "Registry dataset sec-text, the 10-K for the year to 2017-12-31 of CIK 1652044, accepted 2018-02-06 (accession 0001652044-18-000007): the signatures"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2015-03-31 of CIK 1288776 (accession 0001288776-15-000023): the exhibits and the signature"
  - "Registry dataset sec-text, the 10-K for the year to 2010-12-31 of CIK 1288776, accepted 2011-02-11 (accession 0001193125-11-032930): the symbol of Class A and the change of chief executive"
  - "Registry dataset sec-text, the S-1/A of CIK 1288776 accepted 2004-11-18 (accession 0001193125-04-199531): directors' biographies"
  - "Registry dataset sec-edgar, series 1288776 and 1652044 (25 earnings releases, 2012-10-18 to 2026-10-28)"
  - "Registry dataset sec-insiders and sec-insider-owners, series 1288776 and 1652044 (Form 4 trades, 2006-01-03 to 2026-12-17)"
  - "Registry dataset sec-xbrl, series 1652044.* (revenue, operating_income, net_income, eps_diluted, eps_diluted_q, operating_cash_flow, capex, shares_diluted, long_term_debt, share_based_compensation)"
  - "Registry dataset alpha-vantage-earnings, series GOOGL"
  - "Registry dataset index-history, series sp100.GOOGL and sp100.GOOG"
  - "Registry dataset gdelt, series GOOGL@hourly and _all@hourly"
  - registry/tickers/GOOGL.yaml
  - registry/tickers/GOOG.yaml
  - "backtests/*.json and backtests/portfolios/*.json for the units in section 6"
  - docs/tickers/LLY.md
  - docs/tickers/CRM.md
  - docs/literature/post-earnings-drift.md
  - docs/literature/capital-investments-stock-returns.md
  - docs/literature/ai-investment-firm-growth.md
  - docs/literature/superstar-firms-labor-share.md
  - docs/literature/platform-competition-two-sided-markets.md
  - docs/literature/order-backlog-earnings.md
  - docs/literature/share-repurchase-underreaction.md
  - docs/literature/location-of-trade-twin-stocks.md
  - docs/literature/pairs-trading.md
---

## 1. What it is

`GOOGL` is the Class A common stock of Alphabet Inc., the parent company of Google. It is listed on Nasdaq. This report calls the 10-K accepted on 2026-02-05 "the 10-K", and the 10-Q accepted on 2026-10-29 "the 10-Q".

**Alphabet has three classes of common stock.** The shares are those of 2026-10-21 (the 10-Q).

| Class | Symbol | Votes a share | Shares |
| --- | --- | ---: | ---: |
| A | `GOOGL` | 1 | 5,888 million |
| B | Not listed | 10 | 827 million |
| C | `GOOG` | 0 | 5,579 million |

At the closes of 2026-12-24 ($292.91 for `GOOGL` and $289.20 for `GOOG`), the three classes were worth about $3.6 trillion. This counts a Class B share at the price of a Class A share.

- **The business.** Google Services holds Search, YouTube, Android, Chrome, Maps, Play and devices. Google Cloud sells computing, AI services and office software. Other Bets holds the rest, such as the driverless taxi service Waymo (the 10-K).
- **Advertising pays for most of it.** It gave more than 70% of revenue in 2025 (the 10-K).
- **Cloud grows fastest.** Its revenue rose 103% in the third quarter of 2026. It now also sells its own AI chips, called TPUs, as whole systems (the 10-Q).
- **Size.** It had 204,757 employees on 2026-09-30 (the 10-Q).
- **History.** Google dates from 1998 (the 10-K). Its first bar in our data is 2004-08-19. Alphabet replaced Google Inc. as the listed company on 2015-10-02 (`registry/tickers/GOOGL.yaml`). Its shares split 20 for one in July 2022 (the 10-K for 2022).

**Results, as filed** (`sec-xbrl`):

| Year | Revenue | Operating income | Net income | Diluted EPS | Operating cash flow | Capital spending | Diluted shares |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2022 | $282.8 billion | $74.8 billion | $60.0 billion | $4.56 | $91.5 billion | $31.5 billion | 13,159 million |
| 2023 | $307.4 billion | $84.3 billion | $73.8 billion | $5.80 | $101.7 billion | $32.3 billion | 12,722 million |
| 2024 | $350.0 billion | $112.4 billion | $100.1 billion | $8.04 | $125.3 billion | $52.5 billion | 12,447 million |
| 2025 | $402.8 billion | $129.0 billion | $132.2 billion | $10.81 | $164.7 billion | $91.4 billion | 12,230 million |

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 28.5 million shares, or about $9.5 billion (`yahoo-finance`). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $292.91 a share, that is about 0.2 basis points. The registry gives a quoted spread of 3.71 bp from 2013, from the SEC's market data (`registry/tickers/GOOGL.yaml`). So the spread is the larger cost.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE). The first dividend in our bars is of June 2024. It is now $0.22 a quarter, about 0.3% a year at $292.91. So tax on dividends is a small part of the return.

## 2. Who runs it

The dates come from the signatures and exhibits of the filings in `sources`. Our copy of `sec-edgar` has no 8-K Item 5.02 events for Alphabet. The 10-K leaves officers' biographies and pay to the proxy statement, which our data does not hold. So this section gives no pay, and few earlier jobs.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| Chief executive | Sundar Pichai | 2019 at Alphabet, 2015 at Google | Promoted from chief executive of Google |
| Chief financial officer | Anat Ashkenazi | Between 2024-07-23 and 2024-10-29 | Hired from Eli Lilly |
| Chair of the board | John Hennessy | On or before 2018-02-05 | A director since April 2004 |
| President and chief investment officer | Ruth Porat | On or before 2024-07-23 | Finance chief before |
| Chief accounting officer | Marsida Saraci | Between 2026-02-04 and 2026-07-22 | Our data does not say |

**Two founders control the votes.** Larry Page and Sergey Brin held about 89.3% of Class B, and so 52.7% of all votes, on 2025-12-31 (the 10-K). Both are directors. So no other holder, and no bidder, can win a vote against them.

**Sundar Pichai** became chief executive of Google in 2015 and of Alphabet in 2019 (the 10-K for 2020). The 10-K names him as critical to the company. Before him, Eric Schmidt ran Google from July 2001 (the S-1/A of 2004), and Larry Page from April 2011 (the 10-K for 2010).

**Anat Ashkenazi** signed a letter agreement dated 2024-06-03 (the 10-Q of July 2024). She was finance chief of Eli Lilly from 2021 until July 2024 ([LLY](LLY.md)). She signed Alphabet's 10-Q of October 2024 as finance chief.

**Ruth Porat** took Google's offer in a letter dated 2015-03-20 (the 10-Q of April 2015). Patrick Pichette was finance chief before her. In July 2024 she signed as president, chief investment officer and finance chief at once.

**John Hennessy** was president of Stanford University when he joined the board in 2004 (the S-1/A). He signed the 10-K of February 2018 as chair.

**The chief accounting officer changed in 2026.** Amie Thuener O'Toole signed the 10-K of 2026-02-04, and Marsida Saraci the 10-Q of 2026-07-22. Neither filing gives a reason.

**Other officers and directors:**

- Kent Walker is president of global affairs and chief legal officer (the 10-Q).
- Robin Washington is a director. She is also president and finance chief of Salesforce ([CRM](CRM.md)).

**Courts ruled against the company under these people.** Section 5 lists the cases. The filings that this report read name no restatement, and no enforcement action against a person above. That is not proof that there is none.

**Insiders' trades.** `sec-insiders` holds daily sums of Form 4 filings. `sec-insider-owners` holds each owner's number, not the name.

- **Insiders sell, and almost never buy.** They sold $138 million in 2024, $192 million in 2025 and $85 million in 2026, up to 2026-12-17.
- **The two largest sellers** each sold about $10 billion from 2006 to April 2022, and nothing since. Both file as 10% owners, so they are probably the two founders.
- **One officer and director** sold $127 million in 2025 and $62 million in 2026. The last sale is in a filing of 2026-03-18. This is probably Sundar Pichai.
- **Three plans to sell are open.** Porat's covers 100,149 target shares from 2026-12-01. Walker's covers 230,315 target shares from 2026-11-30. Hennessy's covers 7,800 shares from 2026-11-03 (the 10-Q).
- **Our copy holds two false-looking purchases.** Section 3 describes them.

**Hindsight.** A history written today knows how each of these choices ended. None of this is an edge.

## 3. The data

The price source is `yahoo-finance`, symbol `GOOGL`: 5,624 daily bars from 2004-08-19 to 2026-12-24.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, dividends and splits | No quotes |
| `sec-edgar` | 25 earnings releases (8-K Item 2.02) | None from 2015-10 to 2023-09 |
| `alpha-vantage-earnings` | 89 quarters of EPS and consensus | Early dates are one session early |
| `sec-xbrl` | Fundamentals as filed | Diluted shares only from 2022, and no shares outstanding |
| `sec-text` | The text of 10-K, 10-Q and S-1 filings | No tables, 8-K or proxy text |
| `sec-insiders`, `sec-insider-owners` | Form 4 trades, by day and by owner | Two false 2017 rows dropped by parser (#4765) |
| `index-history` | S&P 100 membership | A member only from 2016-08-16 |
| `sec-13f-filers`, `sec-13f-filer-sizes` | Funds' positions, under two CUSIPs | Only quarterly, and known weeks later |
| `gdelt` | News mentions and emotions, from 2023Q1 | "Google" is also a word for a tool (section 7) |

- **EPS counts gains on other companies' shares.** Alphabet books changes in the value of its holdings in net income. `alpha-vantage-earnings` gives the same EPS as the GAAP value in `sec-xbrl` for the first three quarters of 2026: $5.11, $9.11 and $2.12. The consensus was $2.53, $2.88 and $2.94. So the "surprise" of 2026 is mostly not about the business (section 5).
- **Look-ahead: early earnings dates are one session too soon.** Seven of our 25 8-Ks disagree with `alpha-vantage-earnings`. They are all of those from January 2013 to July 2014, and each stamp is one session before the 8-K's. For the 37 reports to the end of 2013, the average move less SPY's is 1.5% on the stamped session and 6.3% on the next. This report moves those stamps by one session, except that of 2012-10-18, which matches its 8-K. A rule that reads the stamps would see the results before the market did (#3380).
- **The symbol `GOOG` has two meanings.** Until April 2014 it was the symbol of Class A (the 10-K for 2010). Since 2014-04-03 it is the symbol of the new Class C, and Class A trades as `GOOGL` (the 10-K). `index-history` follows the symbol. So `GOOG` is a member from 2008-12-02, and `GOOGL` only from 2016-08-16.
- **Alphabet is in our universe twice.** `GOOG` and `GOOGL` are both in the `sp100` basket, with the same accounts. A rule that ranks on accounts can hold both, so it puts a double share in one company. `accruals-sp100` and `quality-profit-safety-sp100` record that it did.
- **Two false purchases fixed (#4765).** The 2017-02-01 filing (4.51 billion shares at $0) had `equitySwapInvolved=1`, and the 2017-02-02 filing (7.37 million shares, $6.0 billion) had `transactionAcquiredDisposedCode=D`. Both had `TenPercentOwnerOther`, which the quarterly TSV parser dropped. The parser now excludes equity swaps and code/direction mismatches, and strips glued `Other` role suffixes.
- **Gaps:** none longer than five days.
- **Survivorship:** `GOOGL` is in the registry because it is an S&P 100 member. A study of its whole history picks a winner.

**What our copy cannot show, and better sources:**

- **EPS without investment gains** (the filings' own tables, free, high): to measure the surprise in the business. `sec-text` drops the tables.
- **8-K text and Item 5.02** (`sec-edgar`, free, high): guidance on capital spending, and the changes of officers.
- **Revenue and profit by segment** (the filings' XBRL, free, high): `sec-xbrl` holds only the totals. Cloud and Search move differently.
- **Backlog by quarter** (the filings' XBRL, free, medium): the text gives it, but no series does.
- **Proxy statements** (EDGAR, free, medium): for officers' pay and biographies.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py GOOGL` through 2026-12-24. They describe the past and test nothing.

- **Return and risk:** the stock returned 23.79% a year, at a volatility of 30.86%. Its Sharpe ratio over bills was 0.79 ± 0.21.
- **Largest loss:** 65.29%, from 2007-11-06 to 2008-11-24. It recovered in 1,399 days.
- **Shape:** the skew is 0.55 and the kurtosis 11.67, against 3 for a normal distribution. The tail exponents are 2.64 ± 0.16 for losses and 2.39 ± 0.14 for gains. So both tails are heavy.
- **Autocorrelation:** returns have about zero at lags 1, 5 and 21. Absolute returns have 0.152, 0.147 and 0.097, so volatility clusters.
- **Calendar:** Wednesday has the highest daily mean (+0.150% ± 0.056%) and Thursday the lowest (+0.039% ± 0.053%). October has the highest monthly mean (+0.322% ± 0.112%) and February the lowest (−0.151% ± 0.100%). These are the extremes of 17 means, so chance alone gives some large values. Both months also hold results days.
- **Market conditions:** in condition 1 (the calmest) the daily mean is +0.154% ± 0.035%, with a standard deviation of 1.69%. In condition 4 it is −0.027% ± 0.118%, with a standard deviation of 2.45%. Condition 3 has only 93 days, with a mean of −0.489% ± 0.316%.
- **Benchmarks:** the correlation with SPY is 0.624, with a beta of 1.02 ± 0.02. With AGG (0.022) and GLD (0.036) it is about zero, and with BTC-USD 0.194.
- **Dependency graph:** the latest build has no usable edge.

The rest of this section comes from the daily bars in `yahoo-finance`, not from the profile.

**Most of the lead over the market came early.** Until 2016-08-16, when our copy first shows `GOOGL` in the S&P 100, the stock returned about 1,500%, against 154% for SPY. From then to 2026-12-24 it returned 639%, against 301% for SPY and 525% for QQQ.

**It now moves less with some of its peers.** In 2026 its daily correlation is 0.62 with `AMZN`, 0.57 with SPY, 0.33 with `META` and 0.23 with `MSFT`. Since April 2014 these are 0.63, 0.69, 0.58 and 0.62.

**The two listed classes trade close together.** The correlation of `GOOGL` with `GOOG` since April 2014 is 0.995. By close, `GOOGL` has cost from 4.3% less to 5.3% more, with a median of 0.1% more. On 2026-12-24 it cost 1.3% more. Both have the same claim on profits, and only `GOOGL` has votes.

**The largest moves.** Results sessions come from `alpha-vantage-earnings`, with the change of dates in section 3. "Not checked" means that this report read no source for that day.

| Date | GOOGL | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2026-10-29 | −12.64% | −0.38% | Results: EPS 28% below the consensus (section 7) |
| 2020-03-16 | −11.63% | −10.94% | The market's fall in the pandemic |
| 2008-09-29 | −11.61% | −7.84% | Not checked. The market fell too |
| 2008-07-18 | −9.77% | +0.62% | Results: EPS 2% below |
| 2023-10-25 | −9.51% | −1.44% | Results: EPS 7% above |
| 2008-12-01 | −9.21% | −8.86% | Not checked. The market fell too |
| 2022-10-26 | −9.14% | −0.75% | Results: EPS 15% below |
| 2008-04-18 | +19.99% | +1.04% | Results: EPS 7% above |
| 2015-07-17 | +16.26% | +0.08% | Results: EPS 4% above |
| 2004-10-22 | +15.43% | −1.12% | Results: EPS 25% above. The first in our data |
| 2008-10-13 | +14.77% | +14.52% | Not checked. The market rose too |
| 2013-10-18 | +13.80% | +0.68% | Results: EPS 4% above |
| 2011-07-15 | +12.98% | +0.58% | Results: EPS 11% above |
| 2005-10-21 | +12.10% | +0.39% | Results: EPS 12% above |

- **Results days make many of the large moves.** On 89 results days the average move less SPY's was 5.4% in either direction, against 0.9% on other days. Fifteen of the 26 largest moves were on results days.
- **The EPS surprise often misses the direction.** The company was above the consensus in 62 of 89 quarters. The stock then fell against SPY in 17 of the 62.
- **A remedy in court moved it too.** On 2025-09-03 it rose 9.14%. That month a court ruled on remedies in the search case (the 10-Q of October 2025). The filing does not give the day.

**2025 and 2026.** The stock returned 66.0% in 2025, against 17.7% for SPY. Its highest total return came on 2026-05-13. From there it lost 34.7% to 2026-12-15, while SPY lost 6.8%. For 2026 to 2026-12-24 it returned −6.2%, against +9.8% for SPY, +18.8% for `AMZN` and −2.7% for `MSFT`.

## 5. What drives it

1. **Advertising on Search and YouTube.** Search and other revenue rose $6.8 billion in the third quarter of 2026. Paid clicks rose 8%, and the cost for each click 4% (the 10-Q).
2. **Cloud contracts.** The backlog, which is signed revenue not yet earned, was $242.8 billion at the end of 2025 and $567.7 billion on 2026-09-30. Just over 55% should become revenue in 24 months. In 2026 the company also began to count contracts of one year or less. So the two numbers do not compare exactly (the 10-K and the 10-Q).
3. **Capital spending.** It was $132.0 billion in the first nine months of 2026, against $63.6 billion a year before. In the third quarter it was $51.4 billion, and operating cash flow was $42.3 billion. So the business did not pay for its own growth in that quarter. Commitments, mostly to suppliers, were $802.1 billion. Leases not yet started add $130.5 billion (the 10-Q).
4. **Outside money.** This is new for the company (the 10-Q):
   - It issued $80.8 billion of notes in nine months. Long-term debt rose from $46.5 billion to $125.1 billion (`sec-xbrl`).
   - It raised about $62 billion from shares, by this report's sum. A public offering gave $20.5 billion, and Berkshire Hathaway $10.0 billion. Preferred stock that converts in May 2029 gave $19.0 billion. Sales in the market gave $12.4 billion, mainly to pay the taxes on staff's shares.
   - It bought back no shares in the first nine months. It may still sell $27.6 billion in the market.
5. **Holdings in other companies.** Its marketable securities on 2026-09-30 include $75.2 billion of SpaceX shares with short-term limits on their sale. Private holdings were $128.2 billion, mostly one company that the filing does not name (the 10-Q). In the second quarter, other income rose $95.3 billion on the year. After tax at 21% and over 12.3 billion shares, that is about $6.1 a share. The whole EPS surprise was $6.23.
6. **Competition law.** The filings list these cases (the 10-Q):
   - **Search, US.** A court ruled against Google in August 2024. The judgment of December 2025 limits how it pays for distribution, and makes it share some data. Both sides appealed.
   - **Advertising technology, US.** In September 2026 the court refused to order a sale of assets, and ordered changes of conduct. The final judgment is still to come.
   - **European Union.** In July 2026 it paid $5.2 billion in the Android case. It was also fined €890 million under the Digital Markets Act, and has appealed.
   - **Damages claims.** A Swedish court awarded PriceRunner about $2.1 billion in July 2026. Google has appealed.

**Literature.** Reviews that the project has:

- [Capital investment and stock returns](../literature/capital-investments-stock-returns.md): firms that raise capital spending a lot go on to earn less. Alphabet doubled it in 2026.
- [AI investment and firm growth](../literature/ai-investment-firm-growth.md): firms that hired more AI staff grew faster, and the largest gained most. The study ends in 2018 and measures staff, not data centres.
- [Superstar firms](../literature/superstar-firms-labor-share.md): markets move toward a few firms with high profits.
- [Platforms with two sides](../literature/platform-competition-two-sided-markets.md): why a platform gives one side a free product and charges the other. Search is free to users, and advertisers pay.
- [Order backlog](../literature/order-backlog-earnings.md): investors misprice backlog as a sign of future earnings. The study ends in 1999.
- [Post-earnings drift](../literature/post-earnings-drift.md): prices keep moving in the direction of an earnings surprise. Section 3 shows why Alphabet's EPS is a poor measure of it in 2026.
- [Buybacks and underreaction](../literature/share-repurchase-underreaction.md): drift after the announcement of a buyback. Alphabet has now done the reverse.
- [Twin stocks](../literature/location-of-trade-twin-stocks.md): two shares with the same claim can trade far apart for years.

Papers with open issues and no review yet:

- **#3288:** Gompers, Ishii and Metrick (2010) study firms with two classes of shares.
- **#910:** Lakonishok and Lee (2001) study whether insiders' trades predict returns.

## 6. What the project knows

The strategies below have `GOOGL` in their universe. None trades it alone, so no verdict is about `GOOGL` itself. Most hold S&P 100 members as known at the time, so they could hold it only from August 2016, and `GOOG` before. This report did not check how often each held it.

The table gives the strategies' results in `backtests/`, net of costs and before UK tax. It sets them against buy and hold of the same universe where the record has it.

| Strategy | Start | Net return a year | Net Sharpe | Buy and hold Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009 | 21.9% | 1.01 | 0.96 | candidate |
| `sp100-buyback-capex-discipline` | 2010 | 13.9% | 0.87 | 0.95 | candidate |
| `sp100-gross-profitability-capex` | 2010 | 12.9% | 0.85 | 0.95 | candidate |
| `share-count-shrink-sp100` | 2010 | 14.1% | 0.84 | 0.95 | candidate |
| `fund-net-sellers-skipped` | 2008 | 17.5% | 0.83 | 1.00 | candidate |
| `quality-profit-safety-sp100` | 2009 | 16.9% | 0.82 | 0.98 | candidate |
| `fund-net-sellers-kept` | 2008 | 16.3% | 0.81 | 1.00 | candidate |
| `gross-profitability-sp100` | 2010 | 13.2% | 0.78 | 0.93 | candidate |
| `sp100-attention` | 2016 | 15.2% | 0.77 | 0.92 | candidate |
| `pead-sp100-sue` | 2011 | 13.4% | 0.73 | 1.00 | candidate |
| `gross-profitability-sp100-full-cost` | 2009 | 11.6% | 0.72 | 0.98 | candidate |
| `insider-open-market-buyers` | 2008 | 13.0% | 0.69 | 1.00 | candidate |
| `asset-growth-sp100` | 2010 | 13.0% | 0.68 | 0.93 | candidate |
| `fund-breadth-top-fifth` | 2008 | 10.9% | 0.67 | 1.00 | candidate |
| `sp100-post-split-drift` | 2009 | 9.8% | 0.67 | 0.98 | candidate |
| `sp100-attention-spike-skip` | 2016 | 11.5% | 0.66 | 0.92 | candidate |
| `fund-copy-weighted-hashed` | 2008 | 8.8% | 0.63 | 0.99 | candidate |
| `sp100-momentum-12-1` | 2009 | 13.3% | 0.63 | 0.96 | candidate |
| `sp100-announcement-month` | 2009 | 11.8% | 0.62 | 0.99 | candidate |
| `fund-copy-amended-hashed` | 2008 | 8.2% | 0.59 | 0.99 | candidate |
| `fund-copy-amended-skilled` | 2008 | 8.1% | 0.59 | 0.99 | candidate |
| `fund-copy-hashed` | 2008 | 8.1% | 0.58 | 0.99 | candidate |
| `fund-copy-weighted-skilled` | 2008 | 8.1% | 0.58 | 0.99 | candidate |
| `fund-copy-skilled` | 2008 | 8.0% | 0.58 | 0.99 | candidate |
| `insider-buyers-in-uptrend` | 2008 | 9.6% | 0.56 | 1.00 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.6% | 0.45 | 0.93 | candidate |
| `emotion-sadness-tail-drop-21d` | 2023 | 20.3% | 1.02 | 0.94 | **rejected** |
| `har-news-hold-vol-managed-open-wide` | 2024 | 13.0% | 0.80 | 0.95 | **rejected** |
| `insider-copy-hashed` | 2008 | 17.0% | 0.80 | 1.00 | **rejected** |
| `graham-defensive-count` | 2016 | 15.5% | 0.78 | 0.94 | **rejected** |
| `graham-defensive-eight` | 2016 | 14.2% | 0.71 | 0.94 | **rejected** |
| `emotion-disgust-jump-21d` | 2023 | 13.8% | 0.69 | 0.94 | **rejected** |
| `graham-record-yield-momentum` | 2016 | 11.2% | 0.64 | 0.94 | **rejected** |
| `emotion-sadness-jump-21d` | 2023 | 12.6% | 0.58 | 0.94 | **rejected** |
| `fund-copy-resized-skilled` | 2008 | 7.7% | 0.56 | 0.99 | **rejected** |
| `insider-copy-purchases-hashed` | 2008 | 11.6% | 0.55 | 1.00 | **rejected** |
| `emotion-surprise-jump-21d` | 2023 | 11.8% | 0.55 | 0.94 | **rejected** |
| `fund-copy-resized-hashed` | 2008 | 7.4% | 0.53 | 0.99 | **rejected** |
| `insider-copy-opportunistic-hashed` | 2008 | 10.4% | 0.47 | 1.00 | **rejected** |
| `emotion-fear-jump-21d` | 2023 | 10.4% | 0.46 | 0.94 | **rejected** |
| `insider-copy-purchases-skilled` | 2008 | 9.3% | 0.44 | 1.00 | **rejected** |
| `insider-net-buyers` | 2008 | 8.7% | 0.42 | 1.00 | **rejected** |
| `har-hold-vol-managed-open` | 2024 | 8.2% | 0.42 | 0.95 | **rejected** |
| `har-news-hold-vol-managed-open` | 2024 | 8.2% | 0.41 | 0.95 | **rejected** |
| `insider-copy-opportunistic-skilled` | 2008 | 8.8% | 0.41 | 1.00 | **rejected** |
| `insider-copy-skilled` | 2008 | 8.3% | 0.39 | 1.00 | **rejected** |
| `har-news-vol-managed-open` | 2024 | 7.9% | 0.38 | 0.95 | **rejected** |
| `har-vol-managed-open` | 2024 | 7.9% | 0.38 | 0.95 | **rejected** |
| `sp100-calm-conditions` | 2008 | 5.8% | 0.38 | 0.98 | **rejected** |
| `emotion-anger-jump-21d` | 2023 | 9.0% | 0.36 | 0.94 | **rejected** |
| `emotion-anger-jump-5d` | 2023 | 8.7% | 0.34 | 1.00 | **rejected** |
| `emotion-disgust-jump-5d` | 2023 | 8.2% | 0.33 | 1.00 | **rejected** |
| `narrative-dcf-sp100` | 2020 | 6.9% | 0.27 | 1.00 | **rejected** |
| `emotion-sadness-jump-5d` | 2023 | 7.4% | 0.25 | 1.00 | **rejected** |
| `sp100-gdelt-attention-exhaustion` | 2023 | 7.0% | 0.22 | 0.93 | **rejected** |
| `sp100-earnings-price-divergence` | 2010 | 2.7% | 0.18 | 0.96 | **rejected** |
| `emotion-surprise-jump-5d` | 2023 | 5.9% | 0.16 | 1.00 | **rejected** |
| `emotion-fear-jump-5d` | 2023 | 5.4% | 0.13 | 1.00 | **rejected** |
| `pead-sp100-next-announcement` | 2011 | 0.5% | 0.07 | 1.00 | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.05 | 0.94 | **rejected** |
| `lazy-prices-sp100` | 2009 | 0.2% | −0.24 | 0.97 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | −2.0% | −0.25 | 1.01 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.6% | −0.32 | none | **rejected** |
| `emotion-anticipation-jump-21d` | 2023 | −18.6% | −1.74 | 0.94 | **rejected** |
| `emotion-joy-jump-21d` | 2023 | −18.8% | −1.75 | 0.94 | **rejected** |
| `emotion-anticipation-jump-5d` | 2023 | −25.3% | −2.22 | 1.00 | **rejected** |
| `emotion-joy-jump-5d` | 2023 | −25.3% | −2.22 | 1.00 | **rejected** |
| `sp100-weekly-reversal` | 2008 | −42.8% | −5.10 | none | **rejected** |
| `sp100-post-inclusion-fade` | 1962 | 4.6% | none | none | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |

- **`narrative-dcf-sp100`** is the only one that names `GOOGL` itself: it is one of 20 stocks chosen by hand. The strategy is **rejected**.
- **`pead-sp100-sue`** ranks members by the change in GAAP EPS from a year before (`eps_diluted_q`). For the quarter to 2026-06-30 that is $9.11 against $2.31. Most of the rise is gains on holdings (section 5), and `GOOG` has the same EPS.
- **`quality-profit-safety-sp100`** held `GOOG` in 64 and `GOOGL` in 37 of 69 quarterly books, so it often held Alphabet twice. Its write-up calls this a fault of the universe.
- **`share-count-shrink-sp100`** and `sp100-buyback-capex-discipline` favour a falling share count. They read `shares_diluted`, which our copy has for Alphabet only from the filing of February 2025. The new shares of 2026 reach it only with the next 10-K.
- **`asset-growth-sp100`** avoids members whose assets grow fast. Alphabet's assets rose from $595 billion to $1,003 billion in nine months of 2026, partly from gains on holdings. The rule compares each quarter's balance with that of a year before, so it already sees this growth.
- **`insider-open-market-buyers`** holds members whose insiders bought any shares in 126 days. Dropping the two false 2017 rows (#4765) leaves its 2008–2026 candidate result unchanged (13.0% a year, Sharpe 0.69).

**Portfolios.** Nine hold one of these strategies. `eight-sources-equal-risk` and `eight-sources-past-risk` are paper trades and hold `gross-profitability-sp100`. `eight-sources-traded-bonds`, `equities-weekly-four-sources-minvar`, `equities-quarterly-invvol`, `crypto-monthly-paper-trades-hrp` and `bonds-daily-curve-carry-two-equity-rules-hrp` are candidates. `equities-daily-four-rules-hrp` and `all-kinds-climbed-pool` are **rejected**.

**Earlier draws.** No earlier draw names `GOOGL` or `GOOG`. `draw-1228150325`, this one, is its first research draw. The nearest companies with a report are [MSFT](MSFT.md), [AAPL](AAPL.md) and [NVDA](NVDA.md).

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-24. In unattended mode, this report read only the project's datasets, so it gives the events that they hold. The returns come from `scripts/ticker_news.py`, against SPY.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-22 | No company event in our data. `META` fell 7.0% and `AMZN` 4.6% | — | −3.15% | −1.97% |
| 2026-10-29 | Results for the third quarter (8-K accepted 2026-10-28 at 20:01 UTC), then the 10-Q at 00:29 UTC | After the close, so this session | −12.64% | −12.26% |
| 2026-11-05 | No company event in our data. QQQ fell 6.5% | — | −2.20% | +2.21% |
| 2026-11-19 | No company event in our data. The busiest news day of the quarter | — | −3.46% | −1.50% |
| 2026-11-23 | No company event in our data. QQQ rose 7.0% | — | +6.34% | +1.63% |
| 2026-11-30 | No company event in our data. QQQ rose 1.1% | — | +7.35% | +6.71% |
| 2026-12-02 | No company event in our data | — | −2.78% | −2.76% |
| 2026-12-07 | Ex-dividend date of the $0.22 dividend | The store does not have the declaration | +0.90% | +1.86% |
| 2026-12-17 | No company event in our data. QQQ rose 4.5% | — | +5.23% | +1.93% |
| 2026-12-21 | No company event in our data | — | +2.72% | +2.15% |

- **The fall on results is the largest in the stock's history.** Diluted EPS was $2.12, against $2.87 a year before and a consensus of $2.94.
- **The business itself grew.** Revenue was $127.6 billion, up 25%. Operating income was about $40.6 billion, up 30% from about $31.2 billion, by this report's subtraction of the costs in the two 10-Qs. The quarter a year before had a fine of $3.5 billion.
- **EPS fell because of holdings.** Other income fell $21.0 billion on the year, mostly from a lower price of SpaceX and smaller gains on a private company (the 10-Q).
- **Capital spending passed operating cash flow** in the same report (section 5). Our data can't show which of these facts the market sold. `AMZN` fell 4.2% the same day, and `META` rose 2.0%.
- **Results have cost holders twice in a row.** On 2026-07-23 the stock fell 7.13%, after an EPS of three times the consensus.
- **Waymo borrowed for itself.** In October 2026 it agreed a $5.0 billion loan to October 2032, at 5.25% over the Term SOFR rate. Alphabet does not guarantee it (the 10-Q).
- **It appealed two European fines** in October 2026 (section 5).
- **The stock** closed at $344.08 on 2026-09-30 and at $292.91 on 2026-12-24, a total return of −14.8%. SPY lost 2.6%, QQQ 7.8% and `MSFT` 8.8%. `AMZN` gained 10.1%.

**News and emotions.** `gdelt` gives 152,729 mentions in 2026Q4, on 74 days to 2026-12-13. The share was 221.6 per 10,000 articles, the highest of the 16 quarters. The next highest was 162.3, in 2026Q1. Anger (5.57 words per 1,000), fear (3.66), disgust (0.35) and surprise (0.42) were also the highest of the 16 quarters. Sadness (9.88) was the third highest, and joy (0.92) was inside its earlier range.

**Caution:** many of these articles are not about the company. The name match counts each article that names Google, and Google is also a tool that articles mention. The last 11 days to `data_through` are not in the numbers.

The busiest days were 2026-11-19 (3,564 mentions), 2026-12-03 (3,002), 2026-11-10 (2,925), 2026-11-18 (2,789) and 2026-10-29 (2,762). Only 2026-10-29 matches a company event in our data, the results.

### Ahead

Known events from 2026-12-25 to the end of 2027Q1 (2027-03-31). Where a filing gives no date, the date below is a pattern of the store's past dates.

- **Results for the fourth quarter:** the last two came after the close on 2025-02-04 and 2026-02-04. So the next will probably come in early February 2027, with the 10-K. EPS will again hold the change in the price of SpaceX.
- **The 10-K** will give the year's capital spending, and probably words on 2027. It will also be the first yearly filing after the sale of new shares.
- **Dividends:** the preferred stock pays on 2027-02-15 (the 10-Q). The common stock's last spring ex-date was 2026-03-09.
- **TPU systems:** the company expects most of the revenue from its first agreements in 2027 (the 10-Q).
- **Courts:** the final judgment in the US advertising technology case, and the appeals in the search case, have no date in the 10-Q.
- **GFiber:** the sale of about half of this internet service should close in late 2026. It brings $1.5 billion of cash and a $2.0 billion note (the 10-Q).
- **Sales of new shares:** the company may sell up to $27.6 billion more in the market at any time (the 10-Q).
- **Index:** `GOOGL` is an S&P 100 member as `index-history` knows it.

**Company risk.** The store shows no announced split, spin-off or merger of Alphabet, and no sign of a delisting. A credit line of $4.0 billion expires in April 2027, and nothing was drawn on it (the 10-Q).

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`. One company gives too few events to test, so most ideas use many stocks.

- **Trust an EPS surprise only when operating income agrees.** Alphabet's EPS more than tripled in 2026Q2 on gains, and fell in 2026Q3 while operating income rose (section 7). Rule: run `pead-sp100-sue`, but skip a member when its operating income did not move in the same direction as its EPS. `sec-xbrl` holds operating income by year only here, so the quarterly series must come first. Source: [post-earnings drift](../literature/post-earnings-drift.md). It is a trial in the family of `pead-sp100-sue`, beside the related idea in [CRM](CRM.md). Refuted if its net Sharpe ratio does not beat that rule's by more than the standard error, or if the DSR is under 0.95. `data_through: 2026-12-24`.
- **Avoid members whose capital spending is more than their operating cash flow.** Alphabet crossed that line in 2026Q3 (section 5). Rule: hold the S&P 100 members in equal shares, but skip each member whose yearly `capex` is above its `operating_cash_flow`. Source: [capital investment and stock returns](../literature/capital-investments-stock-returns.md). That paper sorts on growth in spending, not on how it is paid for. Few large companies cross the line, so the null result is likely. It is a trial in the family of `asset-growth-sp100`. Refuted if its net Sharpe ratio does not beat that of 1/N by more than the standard error, or if the DSR is under 0.95. `data_through: 2026-12-24`.
- **Trade the gap between Alphabet's two classes.** `GOOGL` has cost from 4.3% less to 5.3% more than `GOOG` (section 4). Rule: act when the gap is more than two standard deviations from its mean of the past year. Buy the cheap class and short the dear one. Close when the gap crosses the mean. Sources: [pairs trading](../literature/pairs-trading.md) and [twin stocks](../literature/location-of-trade-twin-stocks.md). The second shows that such gaps can last for years. Each round trip pays the spread on both classes, 3.71 bp each, and a borrow fee. Refuted if the net return is not above bills by more than the standard error, or if the DSR is under 0.95. `data_through: 2026-12-24`.
- **Hold each company once.** Our S&P 100 rules can hold Alphabet twice (section 3). Rule: run `gross-profitability-sp100`, but give `GOOG` and `GOOGL` one share between them. Change nothing else. Source: the write-ups of `quality-profit-safety-sp100` and `accruals-sp100`, which name the fault. It is a trial in the family of `gross-profitability-sp100`. Refuted if the net Sharpe ratio changes by less than the standard error, which would show that the fault does not matter. `data_through: 2026-12-24`.
