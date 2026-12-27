---
ticker: MA
written: 2026-12-27T03:05:02Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  The common stock of Mastercard, a payments network that earns fees on card spending and sells
  security and data services to banks and merchants. On 2026-12-24 it had its highest close in our
  copy, after a strong fourth quarter that Visa shared. Three gaps in our filings data
  matter: there is no cost of goods sold, the share count stops in 2010, and the largest seller
  among its insiders is a charity, not a manager.
sources:
  - "Registry dataset yahoo-finance, series MA (daily bars, dividends and splits, 2006-05-25 to 2026-12-24), and series SPY, V, AXP and PYPL"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-09-30 of CIK 1141391, accepted 2026-10-29 (accession 0001141391-26-000124): the cover, MD&A, Notes 2, 10 and 14, Part II and the signatures"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-06-30 of CIK 1141391, accepted 2026-07-30 (accession 0001141391-26-000083): Part II and the signatures"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-03-31 of CIK 1141391, accepted 2026-04-30 (accession 0001141391-26-000031): the restructuring charge"
  - "Registry dataset sec-text, the 10-K for 2025 of CIK 1141391, accepted 2026-02-11 (accession 0001141391-26-000013): Items 1, 1A, 5, 7 and 9B, executive officers, Note 19 and the signatures"
  - "Registry dataset sec-text, the 10-K for 2024 of CIK 1141391, accepted 2025-02-12 (accession 0001141391-25-000011): executive officers, Recorded Future and the Foundation"
  - "Registry dataset sec-text, the 10-K for 2022 of CIK 1141391, accepted 2023-02-14 (accession 0001141391-23-000020): the Foundation"
  - "Registry dataset sec-text, the 10-K for 2021 of CIK 1141391, accepted 2022-02-11 (accession 0001141391-22-000023): the signatures"
  - "Registry dataset sec-text, the 10-K for 2020 of CIK 1141391, accepted 2021-02-12 (accession 0001141391-21-000018): the signatures"
  - "Registry dataset sec-text, the 10-K for 2019 of CIK 1141391, accepted 2020-02-14 (accession 0001141391-20-000032): executive officers"
  - "Registry dataset sec-text, the 10-K for 2013 of CIK 1141391, accepted 2014-02-14 (accession 0001141391-14-000003): the stock split"
  - "Registry dataset sec-text, the 10-K for 2010 of CIK 1141391, accepted 2011-02-24 (accession 0001193125-11-044721): debit interchange"
  - "Registry dataset sec-text, the 10-K for 2006 of CIK 1141391, accepted 2007-02-28 (accession 0001193125-07-042384): the IPO and the Foundation"
  - "Registry dataset sec-edgar, series 1141391 (filing events, 2019-04-30 to 2026-10-29), and series 1403161 (Visa)"
  - "Registry dataset sec-insiders, series 1141391 (Form 4 daily sums, 2006-05-30 to 2026-12-04)"
  - "Registry dataset sec-insider-owners, series 1141391 (Form 4 trades by owner, 2006-05-30 to 2026-11-03)"
  - "Registry dataset sec-xbrl, series 1141391.* (revenue, net_income, operating_income, operating_cash_flow, eps_diluted, eps_diluted_q, equity, assets, shares_diluted, shares_outstanding)"
  - "Registry dataset alpha-vantage-earnings, series MA"
  - "Registry dataset index-history, series sp100.MA"
  - "Registry dataset gdelt, series MA@hourly and _all@hourly"
  - registry/tickers/MA.yaml
  - "backtests/*.json for the units in section 6"
  - docs/literature/share-repurchase-underreaction.md
  - docs/literature/gross-profitability-premium.md
  - docs/literature/post-earnings-drift.md
  - docs/literature/earnings-announcement-premium.md
  - docs/literature/event-studies.md
---

## 1. What it is

`MA` is the Class A common stock of Mastercard Incorporated (SEC CIK 1141391). It trades on the NYSE in US dollars (`registry/tickers/MA.yaml`). The company also has Class B shares, which pay the same dividend, have no vote and convert one for one into Class A (the 10-K). The 10-Q gives 864,657,109 Class A and 6,519,005 Class B shares on 2026-10-26. At the close of $685.49 on 2026-12-24, both together are worth about $597 billion.

An unattended run wrote this report, so it fetched no web page. Facts about the business come from two filings, unless the text names another source. "The 10-Q" is the one for the quarter to 2026-09-30. "The 10-K" is the one for 2025.

**Business.**

- Mastercard runs a payments network. It authorizes, clears and settles card payments between banks. It switches more than 70% of all transactions on its cards, and nearly all of those that cross a border (the 10-K). Its rivals include Visa, American Express, JCB, China UnionPay and Discover.
- **The network earns fees on spending.** Cardholders' banks and merchants' banks pay by the dollar volume of spending and by the number of transactions. They pay more when the card and the merchant are in different countries. Mastercard gives part of that back to its customers as rebates and incentives.
- **Services are the faster half of the growth.** They cover security, data, marketing and processing. In the third quarter of 2026, their net revenue rose 19%, against 11% for the network. Rebates and incentives were $6.4 billion and rose 18%, faster than the network's net revenue (the 10-Q).
- **Few customers matter much.** The five largest gave 21% of net revenue in 2025, about $6.9 billion. The company had about 39,800 employees at the end of 2025 (the 10-K).
- **Purchases.** Mastercard bought Recorded Future, a threat intelligence company, in December 2024 (the 10-K for 2024). On 2026-08-03 it bought BVNK, which provides stablecoin infrastructure, for $1.4 billion in cash. It pays up to $300 million more if BVNK meets targets (the 10-Q).

**How it became a public company.** Banks owned Mastercard until its initial public offering of May 2006. At that time it gave shares equal to about 10% of its equity to a new charity, the MasterCard Foundation (the 10-K for 2006). The Foundation's sales matter for our insiders' data (section 2). The stock split ten for one in January 2014 (the 10-K for 2013).

**Results, as filed.** `sec-xbrl` gives these yearly values:

| Year | Net revenue | Operating income | Net income | Diluted EPS | Diluted shares |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2022 | $22.2 billion | $12.3 billion | $9.9 billion | $10.22 | 971 million |
| 2023 | $25.1 billion | $14.0 billion | $11.2 billion | $11.83 | 946 million |
| 2024 | $28.2 billion | $15.6 billion | $12.9 billion | $13.89 | 927 million |
| 2025 | $32.8 billion | $18.9 billion | $15.0 billion | $16.52 | 906 million |

So operating income was about 58% of net revenue in 2025. Equity was only $6.8 billion on 2026-09-30, against assets of $58.1 billion, because the company buys back most of what it earns.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 3.24 million shares, or about $1.8 billion (`yahoo-finance`). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $685.49 a share, that is about 0.07 basis points. The registry gives `MA` a quoted spread of 6.41 bp from 2013, from the SEC's market data (`registry/tickers/MA.yaml`). So the spread is the larger cost.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE) (`open_familyoffice/withholding/`). The dividend is $0.87 a quarter, up from $0.76 in 2025 (`yahoo-finance`). That is $3.48 a year, about 0.5% at $685.49, so the tax on it matters little.

## 2. Who runs it

Roles, dates and earlier jobs come from the table of executive officers in the 10-K, as of 2026-02-11, unless the text names another filing. Our copy of `sec-edgar` has no 8-K Item 5.02 events for Mastercard. This report read no proxy statement, so it gives no pay.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| President and chief executive | Michael Miebach | January 2021 | Promoted. President in 2020 |
| Chief financial officer | Ling Hai | Between 2026-07-30 and 2026-10-29 | Promoted. Ran the regions outside the Americas |
| Chair of the board | Merit E. Janow | Between February 2021 and February 2022 | A director before. Lead independent director in February 2021 |

**The chief financial officer changed in 2026.** Sachin Mehra signed the 10-Q of 2026-07-30 as chief financial officer. Ling Hai signed the next one, on 2026-10-29. The controller changed too, from Sandra Arkell to Christopher Mullett. Neither filing's text gives a date or a reason. Our data has no 8-K for the change, so this report can't say how the market took it.

**Michael Miebach** (58 in the 10-K) joined Mastercard in 2010 to run the Middle East and Africa. He was chief product officer from 2016 to 2020, then president. Before that he worked at Barclays (2007 to 2010) and at Citigroup (1994 to 2007). From the end of 2020 to 2026-12-24, the stock returned 99% with dividends, against 114% for SPY and 114% for Visa. A history written today knows this result (*Hindsight caution*).

**Ling Hai** (54 in the 10-K for 2024) was president of Greater China from 2010 to 2014, then of enterprise development. He was co-president of Asia Pacific from 2015 to 2021 and co-president of international markets in 2022 and 2023. From January 2024 he was president of Asia Pacific, Europe, the Middle East and Africa. Before Mastercard he worked at Booz Allen Hamilton and Bank of America (the 10-K for 2024). The 10-Q signs him as "Hai Ling". That table names no earlier post as a finance chief.

**Sachin Mehra** (55 in the 10-K) was chief financial officer from April 2019. He joined in 2010 as treasurer, from Hess Corporation, and worked at General Motors and GMAC before. This report has no source on what he does now.

**Merit E. Janow** signed the 10-K for 2020 as lead independent director, and the 10-K for 2021 as chair. She followed Ajay Banga, who signed the first of these as executive chair. Banga was chief executive from July 2010 to the end of 2020 (the 10-Ks for 2019 and 2020).

**Other officers** in the 10-K:

- Edward McLaughlin, president and chief technology officer from May 2017.
- Craig Vosburg, chief services officer from May 2024. He runs the faster-growing half of the business (section 1).
- Jorn Lambert, chief product officer from May 2024.
- Raj Seshadri, chief commercial payments officer from May 2024.
- Rich Verma, chief administrative officer from May 2025. He was a US deputy secretary of state from 2023 to 2025, and Mastercard's chief legal officer before.
- Susan Muigai, chief people officer from April 2025, hired from TransUnion.

The filings that this report read name no restatement or enforcement action against any of these people. That is not proof that there is none.

**Insiders' trades.** `sec-insiders` holds daily sums of Form 4 filings, and `sec-insider-owners` holds each owner's number, not the name.

- **The largest seller is a holder of more than 10%, not a manager.** From 2010 to August 2024, one such owner sold about $9.2 billion of shares, on 277 filing days. It is probably the Foundation, which our copy does not name. The Foundation held about 10.7% of the votes in February 2023 (the 10-K for 2022). It began a seven-year plan of sales in March 2024 (the 10-K). From March 2024, a second owner number files the same trades on the same days, so the two must not be added.
- **Those sales then leave our data.** The Foundation's share of the votes was 9.4% at the end of 2024 (the 10-K for 2024). An owner of less than 10% who is not an officer or a director files no Form 4. Insiders' sales fell from $2.8 billion in 2024 to $109 million in 2025. That does not mean that the Foundation stopped.
- **Officers and directors** sold $75.3 million in 2026 to 2026-12-04, and bought nothing. In the fourth quarter they sold $8.7 million, in three filings, all under Rule 10b5-1 plans. One officer made $8.2 million of these sales.
- **Purchases are rare and small.** Apart from the IPO, the largest since 2006 was $486,016, by a director on 2018-11-05. The last was 1,000 shares by the same director, filed on 2023-11-09.

## 3. The data

The price source is `yahoo-finance`, symbol `MA`: 5,179 daily bars from 2006-05-25, the first day of trading, to 2026-12-24.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, dividends and the 2014 split | No quotes |
| `sec-edgar` | 31 earnings releases (8-K Item 2.02) | Starts on 2019-04-30 (#2762) |
| `alpha-vantage-earnings` | 83 quarters of adjusted EPS, 82 with a consensus | The consensus is as the provider shows it today |
| `sec-xbrl` | Fundamentals as filed | No cost of goods sold, and a stale share count (below) |
| `sec-text` | The text of 10-K, 10-Q and S-1 filings from 2002 to 2026-10-29 | The tables of numbers are dropped. No 8-K or proxy text |
| `sec-insiders`, `sec-insider-owners` | Form 4 trades, by day and by owner | Numbers for owners, not names |
| `index-history` | S&P 100 membership | Member since the first page, 2008-12-02 |
| `sec-13f-filers`, `sec-13f-filer-sizes` | Funds' positions, from 2013 | Only quarterly, and known weeks later |
| `gdelt` | News mentions and emotions, from 2023Q1 | A match on the name |

- **No cost of goods sold.** Mastercard reports no such line, so `sec-xbrl` has no `cogs` series for it, and none for Visa (`V`). A rule that computes gross profit can't score either one (section 6).
- **The share count is 16 years old.** `sec-xbrl`'s `shares_outstanding` has four values for `MA`, the last one 122,530,193 on 2010-10-27, before the split. The true count is about 871 million. A rule that reads the field computes a seventh of the right market value. Visa's series also stops in 2010. The likely cause is the one that #2723 suspects for Charter: a company with several share classes reports the count for each class. `shares_diluted` is right, and rules can use it.
- **The split and old EPS.** EPS filed before 2014 is on the old basis: $21.94 for 2012, restated to $2.19 in the 10-K for 2013. `sec-xbrl` keeps both values with their dates. But nothing restates 2010 and earlier, so 2010 stays at $14.05. A rule that compares EPS across the split without an adjustment sees a false collapse.
- **Results come before the open.** Each Item 2.02 8-K in our copy was accepted between 11:47 and 13:04 UTC, one to two hours before the open. So `8-K 2.02 close` is the same session, which is right.
- **Gaps:** none longer than five days.
- **Survivorship:** `MA` is in the registry because it is an S&P 100 member. It is one of the best large US stocks since 2006, so a study of `MA` alone says little about stocks in general.

**What our copy cannot show, and better sources:**

- **Card volume by region and by type** (the 10-Q's tables, free, high): gross dollar volume, cross-border volume and switched transactions drive the fees. `sec-text` drops the tables.
- **8-K text and Item 5.02** (`sec-edgar`, free, high): the date and reason of the change of chief financial officer.
- **Names on Form 4** (`sec-insiders`' source files, free, medium): to separate the Foundation from the managers with certainty.
- **Share counts by class** (`sec-xbrl`, free, medium): the cover of each 10-Q has them (#2723).

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py MA` through 2026-12-24. They describe the past and test nothing.

- **Return and risk:** the stock returned 28.15% a year, at a volatility of 32.07%. Its Sharpe ratio over bills was 0.88 ± 0.22.
- **Largest loss:** 62.66%, from 2008-06-02 to 2009-01-20. It recovered in 897 days.
- **Shape:** the skew is 0.66 and the kurtosis 13.50, against 3 for a normal distribution. The tail exponents are 2.69 ± 0.17 for losses and 2.30 ± 0.14 for gains. So both tails are heavy, and the gains' tail is the heavier.
- **Autocorrelation:** returns have −0.065 at lag 1, about 4.6 standard errors below zero, and about zero at lags 5 and 21. Absolute returns have 0.243, 0.217 and 0.132, so volatility clusters.
- **Calendar:** Wednesday has the highest daily mean (+0.250% ± 0.067%) and Monday the lowest (−0.044% ± 0.065%). November has the highest monthly mean (+0.279% ± 0.119%) and June the lowest (+0.007% ± 0.087%). These are the extremes of 17 means, so some large values are expected by chance.
- **Market conditions:** in condition 1 (calm) the daily mean is +0.154% ± 0.033%, with a standard deviation of 1.58%. In condition 4 it is −0.096% ± 0.158%, with a standard deviation of 3.28%.
- **Benchmarks:** the correlation with SPY is 0.655, with a beta of 1.09 ± 0.03. With AGG (−0.004) and GLD (0.020) it is about zero, and with BTC-USD 0.168.
- **Dependency graph:** the latest build has no usable edge.

The rest of this section comes from the daily bars in `yahoo-finance`, not from the profile.

**Visa is the closest stock.** Since Visa's listing in March 2008, the correlation of daily returns is 0.83, and in 2026 it is 0.88. So most of what moves `MA` also moves `V`. With SPY the correlation in 2026 is only 0.20. The two networks moved apart from the market this year.

**The largest moves.** The table has the ten worst and the ten best days. "Results" means that `alpha-vantage-earnings` dates a quarter's report to that session. "Not checked" means that this report read no source for that day.

| Date | MA | SPY | V | Event at the time |
| --- | ---: | ---: | ---: | --- |
| 2020-03-16 | −12.73% | −10.94% | −13.55% | The market's fall in the pandemic |
| 2008-10-15 | −11.79% | −9.84% | −13.64% | Not checked. The market fell too |
| 2011-08-08 | −10.59% | −6.51% | −5.00% | Not checked. The market fell too |
| 2020-03-12 | −10.48% | −9.57% | −7.44% | The market's fall in the pandemic |
| 2010-12-16 | −10.32% | +0.58% | −12.67% | Not checked. Both networks fell alone (below) |
| 2009-01-15 | −10.32% | +0.04% | −3.12% | Not checked |
| 2010-02-04 | −10.29% | −3.09% | −0.56% | Results: EPS 12% below the consensus |
| 2008-09-22 | −10.13% | −2.26% | −6.31% | Not checked |
| 2008-12-01 | −9.85% | −8.86% | −8.58% | Not checked. The market fell too |
| 2008-07-31 | −9.82% | −1.32% | −6.87% | Results: EPS 5% above the consensus |
| 2007-10-31 | +20.85% | +1.04% | no data | Results: EPS 29% above |
| 2008-11-04 | +18.31% | +3.40% | +13.95% | Results: EPS 14% above |
| 2020-03-24 | +16.61% | +9.06% | +13.84% | The market's recovery |
| 2006-11-01 | +14.80% | −0.67% | no data | Results: EPS 27% above |
| 2008-10-13 | +14.43% | +14.52% | +13.21% | Not checked. The market rose too |
| 2009-02-05 | +14.05% | +1.49% | +9.38% | Results: EPS 19% above |
| 2011-08-03 | +13.39% | +0.54% | +4.69% | Results: EPS 14% above |
| 2008-04-29 | +12.98% | −0.39% | +6.94% | Results: EPS 30% above |
| 2020-04-06 | +12.20% | +6.72% | +11.58% | The market's recovery |
| 2020-03-13 | +11.81% | +8.55% | +9.84% | The market's recovery |

**2010-12-16.** The 10-K for 2010, accepted in February 2011, describes a proposal of the Federal Reserve. It gives two ways to limit debit interchange fees, under the law of 2010. The passage that this report read gives no day, so this report does not tie the fall to it. A fall of both networks on a day when SPY rose fits news about their own industry.

**Results days have become smaller.** On 83 results days since 2006, the average move less SPY's was 3.6% in either direction, against 0.9% on other days. On the 31 results days since April 2019 it was 2.0%. The company beat the consensus in 74 of 82 quarters, so a beat alone is no surprise. The consensus is as the provider shows it now, so this count may flatter the company.

**2026.** The stock returned 20.8% to 2026-12-24, against 9.4% for SPY and 28.6% for Visa. The path was not smooth. It closed at $570.88 on 2025-12-31, fell to its low close of the year, $471.55, on 2026-06-03, and then rose by 45%. With dividends, its fall from 2025-08-22 to 2026-06-03 was 20.9%. The largest falls of the year were −5.77% on 2026-02-23, −4.25% on 2026-04-30 (results) and −3.76% on 2026-01-13. Visa fell 4.50% on the first and 4.46% on the last, so those two were not about Mastercard alone. This report read no source for them.

## 5. What drives it

1. **Consumer spending in dollars.** Network fees follow the dollar volume of card spending and the number of transactions. In the first nine months of 2026, gross dollar volume grew 7% in local currencies and 9% in US dollars (the 10-Q). A weaker dollar adds to growth: it gave 2 points of the 15% growth in net revenue.
2. **Travel.** A payment across a border earns more than one at home. That explains why the pandemic hurt: from 2020-02-19 to 2020-03-23 the stock lost 41%.
3. **Services.** They grow faster than the network and depend less on volume alone (section 1).
4. **The price of keeping customers.** Rebates and incentives grew 21% in the first nine months of 2026, faster than net revenue (the 10-Q). Five customers give a fifth of revenue.
5. **Interchange law and lawsuits.** Merchants pay interchange to the card's bank, not to Mastercard. But a cap on it weakens the reason to issue cards. The main matters are:
   - **US merchants.** All but two of the merchants that left the 2018 settlement have settled. Block and Intuit still claim over $5 billion before trebling. A settlement on the network's rules got preliminary approval in June 2026, with a final hearing in November 2026 (the 10-Q).
   - **US debit.** Two federal courts disagreed in 2025 on the Federal Reserve's cap on debit interchange. The cap stays during the appeals. A bill in Congress would extend routing mandates to credit cards (the 10-K).
   - **US Department of Justice.** It asked for documents on the US debit program in 2023 (the 10-K). None of the three 10-Qs of 2026 mentions it, and this report found no filing that says why.
   - **Europe.** Merchants in the UK and elsewhere claim over £0.5 billion, and two new UK claims of October 2026 ask for about £1.9 billion. The European Commission is looking at fees that merchants' banks pay (the 10-Q).
6. **Buybacks.** Mastercard bought 22.9 million shares for $11.9 billion in the first nine months of 2026, about as much as its operating cash flow (the 10-Q). It issued $5.0 billion of notes in June 2026. Diluted shares fell from 971 million in 2022 to 906 million in 2025, which adds about 2 points a year to EPS growth.
7. **The Foundation's sales.** A holder with about a tenth of the votes sells on a plan to 2031 (section 2). The plan is public, so its price effect should be small.

**Literature.** Reviews that the project has:

- [Buybacks and underreaction](../literature/share-repurchase-underreaction.md): prices rise too little after a company announces a buyback. `share-count-shrink-sp100` tests it with `shares_diluted`, which is right for `MA`.
- [Gross profitability](../literature/gross-profitability-premium.md): profitable firms earn more. The measure needs a cost of goods sold, which `MA` does not report.
- [Post-earnings drift](../literature/post-earnings-drift.md): prices keep moving in the direction of a surprise.
- [The earnings announcement premium](../literature/earnings-announcement-premium.md): stocks earn more in months when they report.
- [Event studies](../literature/event-studies.md): the method for a price response around a dated event.
- [Earnings news and linked companies](../../papers/event-spillovers-sp100/README.md): the project's paper finds no tradable move in S&P 100 companies whose returns are most alike. Visa and Mastercard are such a pair, so Visa's results give no known rule for `MA`.

Papers with open issues and no review yet:

- **#910:** Lakonishok and Lee (2001) study whether insiders' trades predict returns.
- **#2698:** George and Hwang (2004) study the 52-week high as a signal of momentum.

## 6. What the project knows

The strategies below have `MA` in their universe. None trades it alone, so no verdict is about `MA` itself. Most hold S&P 100 members as known at the time, and our copy has `MA` as a member from 2008-12-02. This report did not check how often each held it.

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
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |
| `sp100-post-inclusion-fade` | 1962 | 4.6% | none | none | **rejected** |
| `sp100-weekly-reversal` | 2008 | −42.8% | −5.10 | none | **rejected** |

- **Rules on gross profit skip `MA`.** `gross-profitability-sp100` and `sp100-gross-profitability-capex` need `cogs`, which `sec-xbrl` does not have for `MA` or `V` (section 3). So a rule that looks for profitable companies can't choose two of the most profitable ones.
- **Rules on the share count** can read a value from 2010. #2723 names `graham-defensive-eight`, the Piotroski reads and `greenwald-epv-sp100`. `share-count-shrink-sp100`, `sp100-buyback-capex-discipline` and `financial-comps-sp100` read `shares_diluted`, so they are right.
- **`insider-net-buyers`** compares all insiders' purchases with all their sales. For `MA`, the sales of the holder of more than 10% are 84% to 98% of each year's total from 2020 to 2024. They say nothing about what the managers think. The officers alone are net sellers too, so the rule's choice for `MA` would seldom change.
- **The results-day rules**, such as `pead-sp100-sue` and `sp100-announcement-month`, read `8-K 2.02`, which our copy has for `MA` only from April 2019.

**Portfolios.** Nine hold one of these strategies. `eight-sources-equal-risk` and `eight-sources-past-risk` are paper trades and hold `gross-profitability-sp100`. `eight-sources-traded-bonds`, `equities-weekly-four-sources-minvar`, `equities-quarterly-invvol`, `crypto-monthly-paper-trades-hrp` and `bonds-daily-curve-carry-two-equity-rules-hrp` are candidates. `all-kinds-climbed-pool` is **rejected**, and so is `equities-daily-four-rules-hrp`.

**Earlier draws.** No earlier draw names `MA`. `draw-1227025710`, this one, is its first research draw. Visa has no report. The nearest companies with one are [SCHW](SCHW.md), [BNY](BNY.md) and [IBKR](IBKR.md).

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-24. In unattended mode, this report read only the project's datasets, so it gives the events that they hold. The returns come from `scripts/ticker_news.py`, against SPY.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-09 | Ex-dividend date of the $0.87 dividend | The store does not have the declaration | +2.65% | +2.05% |
| 2026-10-22 | No company event in our data | — | +1.70% | +2.88% |
| 2026-10-28 | Visa's results (its 8-K was accepted 2026-10-27 at 20:05 UTC) | After the close, so this session | +0.08% | −0.27% |
| 2026-10-29 | Results for the third quarter (8-K accepted 12:04 UTC), then the 10-Q at 14:19 UTC | Before the open, so the same session | +4.16% | +4.54% |
| 2026-11-02 | No company event in our data | — | +3.15% | +3.63% |
| 2026-11-04 | No company event in our data | — | +3.94% | +2.29% |
| 2026-11-19 | No company event in our data | — | −2.62% | −0.66% |
| 2026-11-20 | No company event in our data. SPY fell 3.64% | — | −0.15% | +3.50% |
| 2026-11-23 | No company event in our data. SPY rose 4.71% | — | +1.58% | −3.13% |
| 2026-11-24 | No company event in our data | — | +1.88% | +2.37% |
| 2026-12-17 | No company event in our data. SPY rose 3.30% | — | +0.49% | −2.82% |
| 2026-12-22 | No company event in our data | — | +1.65% | +2.03% |

- **The quarter's results.** Net revenue rose 14%, and operating expenses 11%. Diluted EPS was $5.28, up 22%. Adjusted EPS was $5.31, against a consensus of $5.14 (`alpha-vantage-earnings`). A lower tax rate, 19.4% against 21.5%, helped (the 10-Q).
- **What else the 10-Q told the market.** Ling Hai signed as chief financial officer (section 2). The company closed the purchase of BVNK. In September 2026, a court barred a new claim for damages by US merchants, and they have appealed. In October 2026, two new claims for UK merchants came. The company bought $0.6 billion more of its shares from 2026-10-01 to 2026-10-26, and had $4.9 billion left to buy.
- **Insiders.** Officers and directors sold $8.7 million, all under plans, and bought nothing (section 2).
- **The stock** closed at $551.47 on 2026-09-30 and at $685.49 on 2026-12-24, a total return of 24.5%, while SPY lost 2.9%. The last close is its highest in our copy.
- **The rise was not Mastercard's alone.** Visa returned 24.7% in the same time. Both networks barely moved on 2026-11-20, when SPY fell 3.64%. So something moved the pair, and our data does not say what. Results day explains only a sixth of the gain.

**News and emotions.** `gdelt` gives 4,921 mentions in 2026Q4 to 2026-12-13, on 74 days, or about 66 a day. That is enough to read. The share was 7.1 per 10,000 articles, the highest of the 16 quarters, against 4.8 to 6.6 in the others. The match is on the word "Mastercard", so it can also count articles that only name the card. This report read no articles, so it does not know how many. The emotions were ordinary: anger 3.74 words per 1,000, fear 2.46 and sadness 7.93, each inside its earlier range. The busiest days were 2026-11-20 (360 mentions), 2026-12-01 (221), 2026-10-01 (199), 2026-11-19 (197) and 2026-10-29 (145). Only the last one matches a company event in our data, the results.

### Ahead

Known events from 2026-12-25 to the end of 2027Q1 (2027-03-31). Where a filing gives no date, the date below is a pattern of the store's past dates.

- **Results for the fourth quarter of 2026:** the last two came on 2025-01-30 and 2026-01-29, before the open. So the next will probably come in late January 2027. Visa reported after the close on 2026-01-29, the same day.
- **The 10-K:** the last two were accepted on 2025-02-12 and 2026-02-11. It will list the executive officers, so it should date the change of chief financial officer.
- **The dividend:** the last January ex-date was 2026-01-09. The company raised the dividend for January 2026. The store has no declaration of the next one.
- **Buybacks:** the board approved new programs in December 2024 and December 2025. Our data does not show whether it did so in December 2026.
- **Courts:** the UK appeal on merchants' claims is set for February 2027. The final hearing on the US settlement over network rules was set for November 2026, and our data does not have the outcome (the 10-Q).
- **Index:** `MA` is an S&P 100 member as `index-history` knows it.
- **Data:** #2723 may add the share counts by class, and #2762 may add older results days.

**Company risk.** The store shows no announced split, spin-off or merger of Mastercard itself, and no sign of a delisting. The open lawsuits of section 5 are the main known risk. On 2026-09-30, its liability for the US merchant cases was $156 million. It says that it can't estimate the loss if they go to a final judgment.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`. One company gives too few events to test, so each idea uses many stocks.

- **Rank profitability with operating income where a company reports no cost of goods sold.** `gross-profitability-sp100` can't score `MA` or `V` (section 6). Rule: score each S&P 100 member by operating income over total assets, as filed by then. Each quarter, hold the top 10 in equal shares. Change nothing else. Source: [gross profitability](../literature/gross-profitability-premium.md). That paper uses gross profit, not operating income, so the null result is likely. It is a trial in the family of `gross-profitability-sp100`. Refuted if its net Sharpe ratio is not above that rule's by more than the standard error, or if the DSR is under 0.95. `data_through: 2026-12-24`.
- **Leave holders of more than 10% out of the insiders' count.** At Mastercard, one such holder made 84% to 98% of the insiders' sales of 2020 to 2024. It is probably a charity (section 2). Rule: run `insider-net-buyers` with only the trades of officers and directors, from `sec-insider-owners`. Source: Lakonishok and Lee (2001, #910). It is a trial in the family of `insider-net-buyers`. Refuted if its net Sharpe ratio does not beat that rule's by more than the standard error, or if the DSR is under 0.95. `data_through: 2026-12-24`.
- **Hold the S&P 100 members nearest their 52-week high.** `MA` ended the period at its highest close (section 7). Rule: each month, rank the members by price over the highest close of the last 252 bars. Hold the top 10 in equal shares. Source: George and Hwang (2004, #2698). It is a trial in the family of `sp100-momentum-12-1`, which it resembles. The choice of idea follows a strong quarter, so only the span after `data_through` is free of that hindsight. Refuted if its net Sharpe ratio does not beat 1/N in the S&P 100, or if the DSR is under 0.95. `data_through: 2026-12-24`.
