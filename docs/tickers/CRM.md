---
ticker: CRM
written: 2026-12-27T18:05:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  The common stock of Salesforce, which sells customer-management software by subscription. In
  2026 it borrowed $25 billion to buy back its own shares, and the stock then fell with other
  software companies. Two cautions matter for our tests: gains on private holdings inflate its
  2026 earnings per share, and almost all of its great run came before it joined the S&P 100.
sources:
  - "Registry dataset yahoo-finance, series CRM (daily bars, dividends and the split, 2004-06-23 to 2026-12-24), and series SPY, MSFT, ORCL, NOW, ADBE, INTU, IYW, VGT and QQQ"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-10-31 of CIK 1108524, accepted 2026-12-02 (accession 0001108524-26-000260): the cover, MD&A, Notes 2, 3, 4, 9, 12 and 13, Part II and the signatures"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-07-31 of CIK 1108524, accepted 2026-08-26 (accession 0001108524-26-000190): MD&A and the signatures"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-04-30 of CIK 1108524, accepted 2026-05-27 (accession 0001108524-26-000127): MD&A, Part II and the signatures"
  - "Registry dataset sec-text, the 10-K for the year to 2026-01-31 of CIK 1108524, accepted 2026-03-02 (accession 0001108524-26-000060): Items 1, 1A, 4A, 5, 7 and 9B, and the signatures"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2025-10-31 of CIK 1108524, accepted 2025-12-03 (accession 0001108524-25-000238): Part II"
  - "Registry dataset sec-text, the 10-K for the year to 2025-01-31 of CIK 1108524, accepted 2025-03-05 (accession 0001108524-25-000006): executive officers"
  - "Registry dataset sec-text, the 10-K for the year to 2024-01-31 of CIK 1108524, accepted 2024-03-06 (accession 0001108524-24-000005): the first dividend"
  - "Registry dataset sec-text, the 10-K for the year to 2023-01-31 of CIK 1108524, accepted 2023-03-08 (accession 0001108524-23-000011): the co-chief executive, the workforce and the exhibits"
  - "Registry dataset sec-text, the 10-K for the year to 2022-01-31 of CIK 1108524, accepted 2022-03-11 (accession 0001108524-22-000013): executive officers and Slack"
  - "Registry dataset sec-text, the 10-K for the year to 2020-01-31 of CIK 1108524, accepted 2020-03-05 (accession 0001108524-20-000014): the co-chief executive and the finance chief"
  - "Registry dataset sec-text, the 10-K for the year to 2019-01-31 of CIK 1108524, accepted 2019-03-08 (accession 0001108524-19-000009): executive officers"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2013-04-30 of CIK 1108524, accepted 2013-05-24 (accession 0001193125-13-235664): the split"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2004-07-31 of CIK 1108524, accepted 2004-08-25 (accession 0001193125-04-146497): the initial public offering"
  - "Registry dataset sec-edgar, series 1108524 (filing events, 2019-08-05 to 2026-12-02), and series 1373715 (ServiceNow)"
  - "Registry dataset sec-insiders, series 1108524 (Form 4 daily sums, 2006-01-03 to 2026-12-23)"
  - "Registry dataset sec-insider-owners, series 1108524 (Form 4 trades by owner, 2006-01-03 to 2026-12-23)"
  - "Registry dataset sec-xbrl, series 1108524.* (revenue, operating_income, net_income, eps_diluted, eps_diluted_q, shares_diluted, shares_outstanding, operating_cash_flow, capex, cogs, share_based_compensation, equity, long_term_debt)"
  - "Registry dataset alpha-vantage-earnings, series CRM"
  - "Registry dataset index-history, series sp100.CRM"
  - "Registry dataset gdelt, series CRM@hourly and _all@hourly"
  - registry/tickers/CRM.yaml
  - "backtests/*.json for the units in section 6"
  - docs/literature/post-earnings-drift.md
  - docs/literature/share-repurchase-underreaction.md
  - docs/literature/share-repurchase-information-content.md
  - docs/literature/serial-acquirers-returns.md
  - docs/literature/hedge-fund-activism-governance.md
  - docs/literature/order-backlog-earnings.md
  - docs/literature/accruals-cash-flows-earnings.md
---

## 1. What it is

`CRM` is the common stock of Salesforce, Inc., listed on the New York Stock Exchange. There were about 796 million shares on 2026-11-27 (the 10-Q). At the close of $156.67 on 2026-12-24, they were worth about $125 billion. This report calls the 10-K accepted on 2026-03-02 "the 10-K", and the 10-Q accepted on 2026-12-02 "the 10-Q".

- **The business.** Salesforce sells software that companies use to manage sales, customer service, marketing and online shops. It also owns Slack (messaging), Tableau (charts), MuleSoft (links between systems) and Informatica (data management). Agentforce is its product for AI agents (the 10-K).
- **It is paid by subscription.** Subscriptions and support were about 95% of revenue in the nine months to 2026-10-31. Most customers pay a year in advance (the 10-Q).
- **Customers.** None gave more than 10% of revenue in the last three fiscal years (the 10-K). Each year, customers worth about 8% of contract value leave or cut back (the 10-Q).
- **Size.** It had 83,334 employees on 2026-01-31 (the 10-K).
- **History.** Two of its founders, Marc Benioff and Parker Harris, still work there (section 2). It dates from 1999. The initial public offering of June 2004 raised $126.5 million (the 10-Q of August 2004). The shares split four for one in April 2013 (the 10-Q of May 2013).
- **Purchases.** Slack cost about $27.1 billion (the 10-K for fiscal 2022). Informatica cost about $9.6 billion in November 2025 (the 10-K). Section 7 lists the purchases of this quarter.

**Results, as filed.** The fiscal year ends on 31 January, so fiscal 2026 is mostly calendar 2025. `sec-xbrl` gives these values:

| Fiscal year | Revenue | Operating income | Net income | Diluted EPS | Operating cash flow | Diluted shares |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023 | $31.4 billion | $1.0 billion | $0.2 billion | $0.21 | $7.1 billion | 997 million |
| 2024 | $34.9 billion | $5.0 billion | $4.1 billion | $4.20 | $10.2 billion | 984 million |
| 2025 | $37.9 billion | $7.2 billion | $6.2 billion | $6.36 | $13.1 billion | 974 million |
| 2026 | $41.5 billion | $8.3 billion | $7.5 billion | $7.80 | $15.0 billion | 956 million |

The operating margin rose from 3% to 20% in three years, while revenue growth slowed to about 10%.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 11.5 million shares, or about $2.2 billion (`yahoo-finance`). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $156.67 a share, that is about 0.3 basis points. The registry gives a quoted spread of 3.42 bp from 2013, from the SEC's market data (`registry/tickers/CRM.yaml`). So the spread is the larger cost.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE). Salesforce paid its first dividend in 2024 (the 10-K for fiscal 2024). It now pays $0.44 a quarter, about 1.1% a year at $156.67.

## 2. Who runs it

Roles, dates and earlier jobs come from the 10-K's list of executive officers, as of 2026-02-28, unless the text names another filing. Our copy of `sec-edgar` has no 8-K Item 5.02 events for Salesforce. This report read no proxy statement, so it gives no pay.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| Chair and chief executive | Marc Benioff | 2001 as chief executive | Co-founder |
| President, chief operating and financial officer | Robin Washington | March 2025 | A director since 2013 |
| Chief accounting officer | Guy Wanger | Between 2026-05-27 and 2026-08-26 | Our data does not say |

**Marc Benioff** (61 in the 10-K) has twice shared the top job, and both times the other person left.

- Keith Block became co-chief executive in August 2018 (the 10-K for fiscal 2019). The next 10-K has an agreement on his move to an adviser's role.
- Bret Taylor became co-chief executive in November 2021 and resigned in January 2023 (the 10-Ks for fiscal 2022 and 2023). He came with the purchase of his company, Quip, in 2016.

So the company depends on one person, and its own risk factors say so. The filings that this report read name no successor.

**Robin Washington** (63 in the 10-K) was chief financial officer of Gilead Sciences from May 2008 to November 2019. She had the same job at Hyperion Solutions from January 2006 to June 2007. Before that she worked at PeopleSoft. She was the lead independent director from 2022 to 2025, and she is also a director of Alphabet. She took over two jobs at once, from Amy Weaver (finance) and Brian Millham (operations). Both became advisers on 2025-03-21 (the 10-K for fiscal 2025). From that day to 2026-12-24, the stock lost 43% with dividends, while SPY gained 34%. ServiceNow, Intuit and Adobe lost between 46% and 52%, so the fall was not Salesforce's alone.

**The chief accounting officer changed in 2026.** Sundeep Reddy signed the 10-K of 2026-03-02. Robin Washington signed the 10-Q of 2026-05-27 as the principal accounting officer too, so the post had no holder then. Guy Wanger signed the next one, on 2026-08-26. The filings that this report read give no reason.

**Other officers** in the 10-K:

- Parker Harris, co-founder, director, and Slack's chief technology officer since January 2024.
- Miguel Milano, chief revenue officer since August 2023. He came back from Celonis.
- Srinivas Tallapragada, chief engineering and customer success officer since February 2025.
- Sabastian Niles, chief legal officer since July 2023, from the law firm Wachtell, Lipton, Rosen & Katz.

**An investor's agreement.** In January 2023, Salesforce signed a nomination and cooperation agreement with ValueAct Capital, an investment firm (exhibit list of the 10-K for fiscal 2023). The same month, it announced a cut of about 10% of its workforce. The operating margin then rose from 3% to 14% in one year.

The filings that this report read name no restatement or enforcement action against these people. That is not proof that there is none.

**Insiders' trades.** `sec-insiders` holds daily sums of Form 4 filings. `sec-insider-owners` holds each owner's number, not the name.

- **The largest seller stopped.** One owner, an officer, sold about $4.5 billion of shares from 2006 to 2025-11-04, and nothing since. It is probably Marc Benioff. He ended his plan to sell up to 351,607 shares on 2026-03-31 (the 10-Q of May 2026).
- **So sales fell.** Insiders sold $1.27 billion in 2024, $117 million in 2025 and $28 million in 2026. The price fell over the same time, so this says little by itself.
- **Parker Harris sold in December.** A filing of 2026-12-09 shows a sale of 138,725 shares for $25.4 million. The number is exactly the size of the plan that he adopted on 2026-09-09 (the 10-Q). It is 92% of the insiders' sales of 2026.
- **Directors bought, in small amounts.** Three purchases in 2026, by two directors, came to $2.0 million. The last was $1.0 million, filed on 2026-09-21.
- **One large buyer is a fund group.** It bought $99.8 million in a filing of 2024-06-05, sold $350.0 million in one of 2024-12-20 and bought $25.0 million in one of 2025-12-08. Eight owner numbers file each trade together, as a director. The group is probably ValueAct, which our copy does not name.

A history written today knows how each of these choices ended (*Hindsight caution*). None of this is an edge.

## 3. The data

The price source is `yahoo-finance`, symbol `CRM`: 5,664 daily bars from 2004-06-23, the first day of trading, to 2026-12-24.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, dividends and the 2013 split | No quotes |
| `sec-edgar` | 14 earnings releases (8-K Item 2.02) | Starts on 2023-08-30 (#2762) |
| `alpha-vantage-earnings` | 90 quarters of adjusted EPS, 87 with a consensus | The consensus is as the provider shows it today |
| `sec-xbrl` | Fundamentals as filed, with cost of goods sold | No backlog, and EPS with investment gains |
| `sec-text` | The text of 10-K, 10-Q and S-1 filings from 2003 to 2026-12-02 | No 8-K or proxy text. Two filings have a late date |
| `sec-insiders`, `sec-insider-owners` | Form 4 trades, by day and by owner | Numbers for owners, not names |
| `index-history` | S&P 100 membership | Not a member on 2008-12-02, and a member from 2020-05-13 |
| `sec-13f-filers`, `sec-13f-filer-sizes` | Funds' positions | Only quarterly, and known weeks later |
| `gdelt` | News mentions and emotions, from 2023Q1 | Few mentions (section 7) |

- **EPS mixes the business with its investments.** Salesforce holds stakes in private companies, and it books their gains in net income. In the nine months to 2026-10-31, those gains added $3.33 to a diluted EPS of $9.15 (the 10-Q). A rule that reads EPS as a sign of the business reads those gains too (section 7).
- **Two filings have a late date.** The officers signed the 10-K for the year to January 2021 on 2021-03-17. Our copy gives its acceptance as 2022-02-24. The 10-Q for April 2020 has the same fault. So four filings have no measure of change from the year before, and `lazy-prices-sp100` can't use them (#4554). `sec-xbrl` has the right date for that year's revenue.
- **Joint filings repeat.** In `sec-insider-owners`, each trade of the fund group in section 2 appears under eight owners. A sum over owners counts it eight times. `sec-insiders` counts it once.
- **Results come after the close.** The SEC accepted each Item 2.02 8-K in our copy between 20:02 and 21:07 UTC, so the next session takes the news. Both `8-K 2.02 close` and `alpha-vantage-earnings` give that session.
- **Gaps:** none longer than five days.
- **Survivorship:** `CRM` is in the registry because it is an S&P 100 member. A study of its whole history picks a winner.

**What our copy cannot show, and better sources:**

- **Backlog and revenue by product** (the 10-Q's tables, free, high): `sec-text` drops the tables, and `sec-xbrl` has no series for remaining performance obligation.
- **8-K text and Item 5.02** (`sec-edgar`, free, high): guidance, the day of each announcement of a purchase, and the changes of officers.
- **Names on Form 4** (`sec-insiders`' source files, free, medium): to name the owners in section 2 with certainty.
- **EPS without investment gains** (the 10-Q's tables, free, medium): to measure the surprise in the business itself.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py CRM` through 2026-12-24. They describe the past and test nothing.

- **Return and risk:** the stock returned 17.44% a year, at a volatility of 41.87%. Its Sharpe ratio over bills was 0.55 ± 0.21.
- **Largest loss:** 70.50%, from 2008-06-23 to 2008-11-19. It recovered in 405 days.
- **Shape:** the skew is 0.44 and the kurtosis 13.22, against 3 for a normal distribution. The tail exponents are 2.99 ± 0.18 for losses and 2.46 ± 0.15 for gains. So both tails are heavy, and the gains' tail is the heavier.
- **Autocorrelation:** returns have −0.035 at lag 1, and about zero at lags 5 and 21. Absolute returns have 0.164, 0.139 and 0.093, so volatility clusters.
- **Calendar:** Thursday has the highest daily mean (+0.171% ± 0.088%) and Monday the lowest (−0.007% ± 0.076%). August has the highest monthly mean (+0.280% ± 0.145%) and June the lowest (−0.061% ± 0.111%). These are the extremes of 17 means, so chance alone gives some large values. August also holds a results day in most years.
- **Market conditions:** in condition 1 (calm) the daily mean is +0.146% ± 0.048%, with a standard deviation of 2.35%. In condition 4 it is +0.010% ± 0.173%, with a standard deviation of 3.59%.
- **Benchmarks:** the correlation with SPY is 0.554, with a beta of 1.24 ± 0.03. With AGG (−0.018) and GLD (0.024) it is about zero, and with BTC-USD 0.185.
- **Dependency graph:** the latest build has no usable edge.

The rest of this section comes from the daily bars in `yahoo-finance`, not from the profile.

**The great run came before the index.** From the first day to 2020-05-13, when our copy first shows it in the S&P 100, the stock returned about 3,800%, against 238% for SPY. From then to 2026-12-24 it lost 5.6%, while SPY gained 188%. So a rule that holds only members could not have earned the first part. A test on `CRM`'s whole history would show it.

**It moves with other software companies.** In 2026, its daily correlation is 0.75 with ServiceNow (`NOW`) and with Adobe (`ADBE`), and 0.63 with Intuit (`INTU`). With SPY it is only 0.15.

**The largest moves.** "Results" means that `alpha-vantage-earnings` dates a quarter's report to that session. "Not checked" means that this report read no source for that day.

| Date | CRM | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2004-07-21 | −27.15% | −1.85% | Not checked. Four weeks after the first day of trading |
| 2024-05-30 | −19.74% | −0.66% | Results: EPS 3% above the consensus |
| 2008-08-21 | −18.45% | +0.17% | Results: EPS 20% below |
| 2020-03-16 | −15.89% | −10.94% | The market's fall in the pandemic |
| 2004-11-18 | −14.49% | +0.13% | Results: no consensus in our data |
| 2008-10-15 | −13.87% | −9.84% | Not checked. The market fell too |
| 2016-02-05 | −12.93% | −1.91% | Not checked |
| 2021-12-01 | −11.74% | −1.11% | Results: EPS 38% above |
| 2020-08-26 | +26.04% | +1.00% | Results: EPS 115% above |
| 2026-08-27 | +22.58% | +0.66% | Results: EPS 111% above (section 7) |
| 2008-11-24 | +19.13% | +6.93% | Not checked. The market rose too |
| 2006-08-17 | +19.00% | +0.25% | Results: EPS of $0.02 against $0.01 |
| 2010-11-19 | +18.11% | +0.28% | Results: EPS equal to the consensus |
| 2008-02-28 | +17.18% | −0.98% | Results: EPS equal to the consensus |
| 2010-08-20 | +16.95% | −0.32% | Results: EPS equal to the consensus |
| 2009-08-21 | +16.22% | +1.96% | Results: EPS equal to the consensus |

- **Results days make most of the large moves.** On 90 results days, the average move less SPY's was 6.8% in either direction, against 1.4% on other days.
- **The EPS surprise explains little of them.** Two of the worst days came after EPS above the consensus, and four of the best after EPS equal to it. The company was above the consensus in 60 of 87 quarters and below it in 2.

**The fall since 2024.** The highest total return came on 2024-12-04, a results day. From there to 2026-06-22 the stock lost 58.7%, and on 2026-12-24 it was still 56.7% below. In 2026 it returned −40.3%, against +9.8% for SPY. ServiceNow lost 47.6%, Adobe 40.2% and Intuit 56.5%. Microsoft lost only 2.7%.

## 5. What drives it

1. **Growth in contracts.** Remaining performance obligation is all revenue under contract and not yet recognized. It was $65.3 billion on 2026-10-31, up 10% on the year. The part due within a year was $33.6 billion, up 14% (the 10-Q).
2. **Growth without purchases.** Revenue rose 12% in the first nine months of fiscal 2027, to $34.1 billion. Informatica gave $1.4 billion of it (the 10-Q). Without that, growth was between 7% and 8%, by this report's arithmetic.
3. **AI, as a product and as a threat.** Salesforce sells AI agents. Its 10-K also names AI-native companies among its rivals, which "may bypass traditional business process workflows". Our data does not say what investors think. But the group in section 4 fell together, and Microsoft did not.
4. **Debt and the buyback.** In March 2026 it sold $25.0 billion of notes to buy back its shares. It got about 133 million, at an average of $187.91 (the 10-Q). The price on 2026-12-24 is 17% lower. In `sec-xbrl`, long-term debt rose from $10.4 billion to $39.3 billion in 2026, and equity fell from $59.1 billion to $41.0 billion. The share count fell 14%, from 923 million to 796 million.
5. **Private holdings.** They were worth about $12.2 billion on 2026-10-31. Gains on Anthropic, an AI company, were $3.0 billion in the nine months. Anthropic listed on 2026-11-19, so its market price now moves Salesforce's earnings each quarter. Limits on sale last up to a year (the 10-Q). Anthropic also makes the model that wrote this report.
6. **Stock pay.** Share-based pay was $3.5 billion in fiscal 2026, about 23% of operating cash flow (`sec-xbrl`).
7. **Lawsuits.** Many plaintiffs sue over software that Salesforce sold to an affiliate of Backpage, a past customer. Most of these cases are on hold. The lawsuits of Slack's investors ended in September 2026. The company expects no material effect on its accounts (the 10-Q).

**Literature.** Reviews that the project has:

- [Post-earnings drift](../literature/post-earnings-drift.md): prices keep moving in the direction of an earnings surprise. `CRM`'s surprise in 2026 is partly investment gains.
- [Buybacks and underreaction](../literature/share-repurchase-underreaction.md) and [the information in buybacks](../literature/share-repurchase-information-content.md): the first finds drift after the announcement of a buyback. The second links buybacks to lower risk. Neither page covers a buyback paid for with debt.
- [Returns of frequent buyers of companies](../literature/serial-acquirers-returns.md): it reports gains for buyers of private companies and losses for buyers of public ones. Salesforce does both.
- [Hedge fund activism](../literature/hedge-fund-activism-governance.md): target companies earn more and pay out more after an activist arrives. Section 2 has the 2023 agreement.
- [Order backlog](../literature/order-backlog-earnings.md): investors misprice backlog as a sign of future earnings. The study's sample is mostly older industrial companies.
- [Accruals](../literature/accruals-cash-flows-earnings.md): earnings backed by cash last longer. Salesforce's cash flow is twice its net income, because customers pay in advance and staff are paid partly in shares.

Papers with open issues and no review yet:

- **#910:** Lakonishok and Lee (2001) study whether insiders' trades predict returns.

## 6. What the project knows

The strategies below have `CRM` in their universe. None trades it alone, so no verdict is about `CRM` itself. Most hold S&P 100 members as known at the time, so they could hold it only from May 2020. This report did not check how often each held it.

The table gives the strategies' results in `backtests/`, net of costs and before UK tax. It sets them against buy and hold of the same universe where the record has it.

| Strategy | Start | Net return a year | Net Sharpe | Buy and hold Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009 | 21.9% | 1.01 | 0.96 | candidate |
| `sp100-buyback-capex-discipline` | 2010 | 14.0% | 0.88 | 0.95 | candidate |
| `sp100-gross-profitability-capex` | 2010 | 12.9% | 0.85 | 0.95 | candidate |
| `fund-net-sellers-skipped` | 2008 | 17.5% | 0.83 | 1.00 | candidate |
| `fund-net-sellers-kept` | 2008 | 16.3% | 0.81 | 1.00 | candidate |
| `share-count-shrink-sp100` | 2010 | 13.4% | 0.80 | 0.93 | candidate |
| `quality-profit-safety-sp100` | 2009 | 17.0% | 0.79 | 0.97 | candidate |
| `gross-profitability-sp100` | 2010 | 13.2% | 0.78 | 0.93 | candidate |
| `sp100-attention` | 2016 | 15.2% | 0.77 | 0.92 | candidate |
| `insider-open-market-buyers` | 2008 | 13.0% | 0.69 | 1.00 | candidate |
| `asset-growth-sp100` | 2010 | 13.0% | 0.68 | 0.93 | candidate |
| `fund-breadth-top-fifth` | 2008 | 10.9% | 0.67 | 1.00 | candidate |
| `pead-sp100-sue` | 2011 | 12.2% | 0.67 | 0.97 | candidate |
| `sp100-post-split-drift` | 2009 | 9.8% | 0.67 | 0.98 | candidate |
| `sp100-attention-spike-skip` | 2016 | 11.5% | 0.66 | 0.92 | candidate |
| `fund-copy-weighted-hashed` | 2008 | 8.8% | 0.63 | 0.99 | candidate |
| `sp100-momentum-12-1` | 2009 | 13.3% | 0.63 | 0.96 | candidate |
| `fund-copy-amended-hashed` | 2008 | 8.2% | 0.59 | 0.99 | candidate |
| `fund-copy-amended-skilled` | 2008 | 8.1% | 0.59 | 0.99 | candidate |
| `fund-copy-hashed` | 2008 | 8.1% | 0.58 | 0.99 | candidate |
| `sp100-announcement-month` | 2009 | 11.0% | 0.58 | 0.97 | candidate |
| `fund-copy-weighted-skilled` | 2008 | 8.1% | 0.58 | 0.99 | candidate |
| `fund-copy-skilled` | 2008 | 8.0% | 0.58 | 0.99 | candidate |
| `insider-buyers-in-uptrend` | 2008 | 9.6% | 0.56 | 1.00 | candidate |
| `financial-comps-sp100` | 2010 | 10.8% | 0.53 | 0.96 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.6% | 0.45 | 0.91 | candidate |
| `emotion-sadness-tail-drop-21d` | 2023 | 20.3% | 1.02 | 0.94 | **rejected** |
| `har-news-hold-vol-managed-open-wide` | 2024 | 13.0% | 0.80 | 0.95 | **rejected** |
| `insider-copy-hashed` | 2008 | 17.0% | 0.80 | 1.00 | **rejected** |
| `graham-defensive-eight` | 2016 | 16.4% | 0.78 | 0.91 | **rejected** |
| `graham-defensive-count` | 2016 | 14.5% | 0.74 | 0.91 | **rejected** |
| `emotion-disgust-jump-21d` | 2023 | 13.8% | 0.69 | 0.94 | **rejected** |
| `graham-record-yield-momentum` | 2016 | 10.4% | 0.59 | 0.91 | **rejected** |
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
| `sp100-earnings-price-divergence` | 2010 | 2.7% | 0.17 | 0.96 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.17 | 0.99 | **rejected** |
| `emotion-surprise-jump-5d` | 2023 | 5.9% | 0.16 | 1.00 | **rejected** |
| `emotion-fear-jump-5d` | 2023 | 5.4% | 0.13 | 1.00 | **rejected** |
| `pead-sp100-next-announcement` | 2011 | −0.9% | 0.01 | 0.97 | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.05 | 0.91 | **rejected** |
| `lazy-prices-sp100` | 2009 | 0.2% | −0.24 | 0.97 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.7% | −0.32 | none | **rejected** |
| `emotion-anticipation-jump-21d` | 2023 | −18.6% | −1.74 | 0.94 | **rejected** |
| `emotion-joy-jump-21d` | 2023 | −18.8% | −1.75 | 0.94 | **rejected** |
| `emotion-anticipation-jump-5d` | 2023 | −25.3% | −2.22 | 1.00 | **rejected** |
| `emotion-joy-jump-5d` | 2023 | −25.3% | −2.22 | 1.00 | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | nan | **rejected** |
| `sp100-post-inclusion-fade` | 1962 | 4.6% | none | nan | **rejected** |
| `sp100-weekly-reversal` | 2008 | −42.8% | −5.10 | none | **rejected** |

- **`narrative-dcf-sp100`** is the only one that names `CRM` itself: it is one of 20 stocks chosen by hand. The strategy is **rejected**.
- **`pead-sp100-sue`** ranks members by the change in GAAP EPS from a year before (`eps_diluted_q`). For the quarter to 2026-07-31, that is $4.29 against $1.96. Most of the rise is gains on private holdings (section 7).
- **`share-count-shrink-sp100`** and `sp100-buyback-capex-discipline` favour a falling share count. `CRM`'s count fell 14% in 2026, paid for with debt. Neither rule reads debt.
- **`lazy-prices-sp100`** misses four of `CRM`'s filings (#4554).

**Portfolios.** Nine hold one of these strategies. `eight-sources-equal-risk` and `eight-sources-past-risk` are paper trades and hold `gross-profitability-sp100`. `eight-sources-traded-bonds`, `equities-weekly-four-sources-minvar`, `equities-quarterly-invvol`, `crypto-monthly-paper-trades-hrp` and `bonds-daily-curve-carry-two-equity-rules-hrp` are candidates. `equities-daily-four-rules-hrp` is **rejected**. `all-kinds-climbed-pool` holds `piotroski-f-score-sp100`.

**Earlier draws.** No earlier draw names `CRM`. `draw-1227174547`, this one, is its first research draw. The nearest company with a report is [MSFT](MSFT.md).

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-24. In unattended mode, this report read only the project's datasets, so it gives the events that they hold. The returns come from `scripts/ticker_news.py`, against SPY.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-15 | No company event in our data. NOW, ADBE and INTU rose too | — | +4.57% | +4.29% |
| 2026-10-22 | No company event in our data. ADBE and INTU rose more | — | +3.52% | +4.70% |
| 2026-10-29 | ServiceNow's results (8-K accepted 2026-10-28 at 20:14 UTC). NOW fell 26.95% | After the close, so this session | −4.63% | −4.25% |
| 2026-11-06 | No company event in our data | — | −3.94% | −4.25% |
| 2026-11-17 | No company event in our data. INTU fell 7.17% and NOW 6.51% | — | −9.45% | −8.44% |
| 2026-11-19 | Anthropic, a holding, listed its shares (the 10-Q) | Our data does not give the time | −3.72% | −1.76% |
| 2026-11-24 | No company event in our data | — | +4.21% | +4.69% |
| 2026-12-03 | Results for the quarter to October (8-K accepted 2026-12-02 at 21:06 UTC), then the 10-Q at 23:25 UTC | After the close, so this session | −4.93% | −4.98% |
| 2026-12-09 | Parker Harris's sale (section 2). ADBE fell 5.66% | The filing day. Our data does not tie the fall to it | −4.70% | −4.75% |
| 2026-12-16 | No company event in our data | — | −2.69% | −3.79% |
| 2026-12-17 | Ex-dividend date of the $0.44 dividend | The store does not have the declaration | +1.86% | −1.45% |

- **The quarter's results.** Diluted EPS was $2.47, against $2.19 a year before (`sec-xbrl`). Adjusted EPS was $3.08, against a consensus of $2.41 (`alpha-vantage-earnings`). The stock still fell 4.93%.
- **Part of the profit is investment gains.** The quarter had $529 million of unrealized gains on private holdings, less $96 million of write-downs (the 10-Q).
- **The quarter before shows the same thing more clearly.** On 2026-08-27 the stock rose 22.58%, after an adjusted EPS of $4.95 against a consensus of $2.35. The unrealized gain on Anthropic in that quarter was $2.7 billion (the 10-Q of August). After tax at 23.5% and over 823 million shares, that is about $2.50 a share. The whole surprise was $2.60. This assumes that the adjusted EPS counts the gain and the consensus does not. Our data can't show that it does. ServiceNow rose 10.04% the same day, so the gain does not explain the stock's move.
- **It is buying companies again.** These deals are in the 10-Q, which gives the month and not the day:
  - Intercom ("Fin"), AI agents for customer service, bought in September 2026.
  - Braze, a listed marketing company, agreed in October 2026: $47.50 a share, or about $6.0 billion.
  - Listen Labs, customer research with AI, bought in November 2026 for about $1.9 billion.
  - Cresta, software for customer calls, agreed in November 2026 for about $2.7 billion.
- **Cash is lower.** Cash and securities were $7.3 billion on 2026-10-31, down from $11.4 billion three months before. Braze is to be paid from cash. The two open deals together cost about $8.7 billion, more than that cash.
- **The buyback ended.** The $25 billion program settled in October 2026, with about 30 million more shares. The company made no material purchase from 2026-10-31 to the 10-Q, and it may still buy $22.9 billion (the 10-Q).
- **The stock** closed at $229.57 on 2026-09-30 and at $156.67 on 2026-12-24, a total return of −31.6%, while SPY lost 2.6%. ServiceNow lost 40.1% and Adobe 12.8%, and Intuit gained 3.6%.

**News and emotions.** `gdelt` gives 114 mentions in 2026Q4 to 2026-12-08, on 44 days. That is fewer than three a day, so its emotions say little. The share was 0.3 per 10,000 articles, the lowest of the 16 quarters, against 0.5 to 1.2 in the others. For a company of this size that is very few, so the name match probably misses articles. This report did not check that. Sadness was 7.13 words per 1,000, the highest of the 16 quarters. Anger (2.69) and fear (2.06) were inside their earlier ranges. The busiest days were 2026-10-20 (13 mentions), 2026-12-03 (7), 2026-11-13 (6), 2026-10-07 (5) and 2026-11-12 (5). Only 2026-12-03 matches a company event in our data, the results.

### Ahead

Known events from 2026-12-25 to the end of 2027Q1 (2027-03-31). Where a filing gives no date, the date below is a pattern of the store's past dates.

- **Results for the quarter to January 2027:** the last two came after the close on 2025-02-26 and 2026-02-25. So the next will probably come in late February 2027. This quarter is the largest for new contracts and renewals (the 10-Q).
- **Anthropic at market price:** that report will be the first to value the holding at its market price (the 10-Q). It can move EPS a lot in either direction.
- **The 10-K:** the last two came on 2025-03-05 and 2026-03-02. It will list the executive officers, so it should give the new chief accounting officer's history.
- **The dividend:** the last spring ex-date was 2026-04-09, after the end of the quarter. The board raised the dividend in February 2026.
- **The purchases:** Cresta should close in the quarter to April 2027, and Braze during fiscal 2028, which starts on 2027-02-01. Both need regulators, and Braze needs its shareholders' vote (the 10-Q).
- **Index:** `CRM` is an S&P 100 member as `index-history` knows it.

**Company risk.** The store shows no announced split, spin-off or merger of Salesforce itself, and no sign of a delisting. The notes of March 2026 mature from 2028 to 2066, and a $6.0 billion loan matures in March 2031 (the 10-Q).

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`. One company gives too few events to test, so each idea uses many stocks.

- **Measure the earnings surprise with operating income, not EPS.** `CRM`'s EPS in 2026 holds large gains on private stakes (section 7). Rule: run `pead-sp100-sue` with the change in quarterly operating income, over its own past variation, in place of EPS. Change nothing else. `sec-xbrl` holds operating income by year only here, so the quarterly series must come first. Source: [post-earnings drift](../literature/post-earnings-drift.md). It is a trial in the family of `pead-sp100-sue`. Refuted if its net Sharpe ratio does not beat that rule's by more than the standard error, or if the DSR is under 0.95. `data_through: 2026-12-24`.
- **Leave out buybacks paid for with debt.** `CRM` cut its share count by 14% in 2026 while its long-term debt nearly quadrupled (section 5). Rule: run `share-count-shrink-sp100`, but skip a member whose long-term debt over total assets rose by more than 5 points in the year. Source: [buybacks and underreaction](../literature/share-repurchase-underreaction.md). That paper does not split buybacks by how they are paid for, so the null result is likely. It is a trial in the family of `share-count-shrink-sp100`. Refuted if its net Sharpe ratio does not beat that rule's by more than the standard error, or if the DSR is under 0.95. `data_through: 2026-12-24`.
- **Rank results by the price move, not by EPS.** On `CRM`'s results days, the EPS surprise explained little of the move (section 4). Rule: after each results session, score a member by its return less SPY's on that session. Hold the top 10 in equal shares for 60 sessions. Source: [post-earnings drift](../literature/post-earnings-drift.md), which uses EPS, not price. It is a trial in the family of `pead-sp100-sue`. Our results dates for many members are recent (#2762), so the sample may be short. Refuted if its net Sharpe ratio does not beat 1/N in the S&P 100, or if the DSR is under 0.95. `data_through: 2026-12-24`.
