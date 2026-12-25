---
ticker: TGT
written: 2026-12-23T19:14:11Z
quarter: 2026Q4
data_through: 2026-12-22
driver: ""
summary: >-
  The common stock of Target Corporation, a general merchandise retailer in Minneapolis that makes
  nearly all of its sales in the United States. Its largest moves of the last ten years came mostly
  on the days of its results, and it lost almost two thirds of its value from November 2021 to
  November 2025 before a strong 2026 under a new chief executive. It left the S&P 100 in March 2026
  in our data, so most of the project's rules that list it can no longer hold it.
sources:
  - "Registry dataset yahoo-finance, series TGT (daily bars, 1973-02-21 to 2026-12-22), and series SPY, WMT, COST, HD, LOW, TJX and AMZN"
  - "Registry dataset sec-text, the 10-K for fiscal 2025 of CIK 27419, accepted 2026-03-11 (accession 0000027419-26-000016)"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-10-31 of CIK 27419, accepted 2026-11-25 (accession 0000027419-26-000053)"
  - "Registry dataset sec-text, the 10-Qs of CIK 27419 accepted 2026-05-29 (accession 0000027419-26-000022) and 2026-08-28 (accession 0000027419-26-000042)"
  - "Registry dataset sec-text, the 10-Ks of CIK 27419 accepted 2008-03-13 (accession 0001047469-08-002681), 2009-03-13 (accession 0001047469-09-002623), 2014-03-14 (accession 0000027419-14-000014) and 2015-03-13 (accession 0000027419-15-000012)"
  - "Registry dataset sec-text, the 10-Ks of CIK 27419 accepted 2016-03-11 (accession 0000027419-16-000043), 2017-03-08 (accession 0000027419-17-000008), 2020-03-11 (accession 0000027419-20-000008) and 2024-03-13 (accession 0000027419-24-000032)"
  - "Registry dataset sec-text, the 10-Qs of CIK 27419 accepted 2000-06-09 (accession 0000912057-00-027958), 2004-09-03 (accession 0001104659-04-026876) and 2014-05-29 (accession 0000027419-14-000021)"
  - "Registry dataset sec-text, the 10-Qs of CIK 27419 accepted 2019-08-30 (accession 0000027419-19-000021), 2020-08-28 (accession 0000027419-20-000023), 2022-05-27 (accession 0000027419-22-000015) and 2022-11-23 (accession 0000027419-22-000037)"
  - "Registry dataset sec-text, the 10-Qs of CIK 27419 accepted 2023-11-22 (accession 0000027419-23-000052) and 2024-11-27 (accession 0000027419-24-000179)"
  - "Registry dataset sec-edgar, series 27419 (8-K Item 2.02 from 2016-08-17 to 2026-11-18)"
  - "Registry dataset sec-insiders, series 27419 (2006-01-05 to 2026-12-17), and sec-insider-owners, series 27419 (to 2026-12-10)"
  - "Registry dataset sec-xbrl, series 27419.* (revenue, cogs, net_income, assets, equity, long_term_debt, capex, operating_cash_flow, eps_diluted, shares_outstanding)"
  - "Registry dataset alpha-vantage-earnings, series TGT (1997-03-04 to 2026-11-18)"
  - "Registry dataset index-history, series sp100.TGT"
  - "Registry dataset wikipedia-pageviews, series Target_Corporation (2015-07-02 to 2026-12-21)"
  - "Registry dataset gdelt, series TGT@hourly and _all@hourly"
---

## 1. What it is

`TGT` is the common stock of Target Corporation, a retailer incorporated in Minnesota in 1902, with its head office in Minneapolis. It trades on the NYSE. It was called Dayton Hudson Corporation until early 2000 (the 10-Q of 2000-06-09). `index-history` shows it in the S&P 100 from its first page, 2008-12-02, to 2026-03-22. It has not been a member since.

At the close of $160.64 on 2026-12-22, the 452,742,139 shares outstanding on 2026-11-18 are worth about $72.7 billion.

**Business.** The facts here come from the 10-K for fiscal 2025, which ended on 2026-01-31, unless the text names another source.

- Target sells clothes, beauty products, food, home goods, toys and electronics, and household essentials. It is one segment, and nearly all of its revenue comes from the United States.
- Stores fulfil more than 97% of merchandise sales, including most orders placed online.
- About 30% of merchandise sales are its own and exclusive brands. About half of the goods come from outside the United States, and China is the largest source.
- It also earns advertising revenue (Roundel) and a share of the profit on its credit cards, which TD Bank Group owns.
- It had about 415,000 employees.
- The fourth quarter holds the November and December holidays, so it has a larger share of the year's sales.

**Results** (`sec-xbrl`, fiscal years that end near 31 January of the next year). Gross margin is computed here from the first two columns:

| Fiscal year | Revenue | Cost of sales | Gross margin | Net income | Diluted EPS | Operating cash flow | Capital spending |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2022 | $109.1 billion | $82.3 billion | 24.6% | $2.78 billion | $5.98 | $4.0 billion | $5.5 billion |
| 2023 | $107.4 billion | $77.8 billion | 27.5% | $4.14 billion | $8.94 | $8.6 billion | $4.8 billion |
| 2024 | $106.6 billion | $76.5 billion | 28.2% | $4.09 billion | $8.86 | $7.4 billion | $2.9 billion |
| 2025 | $104.8 billion | $75.5 billion | 27.9% | $3.71 billion | $8.13 | $6.6 billion | $3.7 billion |

So sales fell for three years in a row. Fiscal 2023 had 53 weeks, and its extra week added $1.7 billion. Sales grew again in fiscal 2026 (section 7).

**How it was built.** Target sold its department stores, Marshall Field's and Mervyn's, in 2004 (the 10-Q of 2004-09-03). It opened 124 stores in Canada in 2013 (the 10-K of 2014) and left that country in January 2015 (the 10-K of 2015). In December 2015 it sold its pharmacies to CVS, which still runs them in the stores (the 10-K of 2016).

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 4.5 million shares, or about $619 million (`yahoo-finance`). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $160.64 a share, that is about 0.3 basis points. The registry gives `TGT` a quoted spread of 1.78 bp from 2013 (section 3).

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE) (`open_familyoffice/withholding/`). The quarterly dividend is $1.16, or $4.64 a year, about 2.9% at $160.64. Target has paid one in every quarter since it went public in 1967 (the 10-Q of 2026-11-25).

## 2. Who runs it

Each role and earlier job below comes from the 10-K for fiscal 2025, accepted on 2026-03-11, unless the text names another source. Our copy of `sec-edgar` has no 8-K Item 5.02 events for `TGT`. This report read no proxy statement, so it gives no pay.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| Chief executive | Michael J. Fiddelke | February 2026 | Promoted, from chief operating officer |
| Executive chair | Brian C. Cornell | February 2026 | Was chair and chief executive from August 2014 |
| Chief financial officer | Jim Lee | September 2024 | Hired from PepsiCo |

**Michael J. Fiddelke** (49 in the 10-K) was chief financial officer from November 2019 to October 2024. Fiddelke was also chief operating officer from February 2024 to January 2026. Before that, Fiddelke held senior posts at Target in operations, merchandising, financial planning and pay (the 10-K of 2020). So Fiddelke was the finance chief in the good results of 2020 and in the bad ones of 2022 (section 4).

**Brian C. Cornell** (67) came from outside. Cornell ran PepsiCo's Americas food business from March 2012 to July 2014. Before that, Cornell ran Walmart's Sam's Club from April 2009 to January 2012 (the 10-K of 2015).

**Jim Lee** (51) was deputy chief financial officer of PepsiCo. Before that, Lee ran its corporate finance, and was strategy chief of its North American drinks business.

**Other officers** in the 10-K:

- Lisa R. Roath, chief operating officer since February 2026. Promoted, from chief merchandising officer for food, essentials and beauty.
- Cara A. Sylvester, chief merchandising officer since February 2026. Promoted, from chief guest experience officer.
- Prat Vemana, chief information and product officer since February 2025. Came from Kaiser Permanente in 2022.
- Melissa K. Kremer, chief human resources officer since January 2019.

**Earlier chief executives.** Three changes since 2008 show both kinds of choice:

- Robert J. Ulrich retired as chief executive on 2008-05-01, and Gregg W. Steinhafel, the president, followed (the 10-K of 2008).
- Steinhafel was in charge for the data theft of 2013 and the start in Canada. By 2014-05-29 John J. Mulligan, the finance chief, was interim chief executive (the 10-Q of that date).
- Cornell followed in August 2014, and announced the exit from Canada five months later (the 10-K of 2015).

**Lawsuits.** The filings read here give three cases:

- **The data theft.** An intruder stole payment data from about 40 million card accounts between 2013-11-27 and 2013-12-15 (the 10-K of 2014).
- **Shareholders' suits.** In January and February 2025 shareholders sued the company and its directors. They say that it misled investors about the risks of its social policies, including its Pride Month goods of 2023. The cases were joined, and moved to the federal court in Minnesota in November 2025. Target says that it will defend them.
- **Plastic bags.** The New York Attorney General warned Target in May 2026 about plastic bags in its stores there. The two sides agreed a settlement in the fourth fiscal quarter. The company calls the amount not material (the 10-Q of 2026-11-25).

**Hindsight.** A history written today knows how each term ended. It does not show how much of the result each chief executive caused.

**Insiders' trades.** `sec-insiders` holds daily sums, and `sec-insider-owners` holds each filer's number but no name.

- In 2026 to 2026-12-17, insiders sold $44.6 million of shares and bought none. One filer sold $36.0 million of this. That filer is both an officer and a director, and has sold shares in every year since 2020. So it is probably Cornell, who was chair and chief executive for most of that time.
- In this quarter insiders sold $18.6 million, of which the same filer sold $15.2 million. All of the sales were filed after the results of 2026-11-18.
- The last purchases were in March 2017. Two officers and a director bought $1.07 million in total, after the stock fell 12.17% on 2017-02-28.
- The largest purchase in our data was $4.6 million, filed on 2009-03-20, 11 days after the low of the financial crisis.
- The 10-Q of 2026-11-25 has nothing to report under "Other Information", the item for changes to officers' Rule 10b5-1 trading plans.

## 3. The data

The price source is `yahoo-finance`, symbol `TGT`: 13,574 daily bars from 1973-02-21 to 2026-12-22. These datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, adjusted for splits and dividends | Dividends start in 1983 (below) |
| `sec-edgar` | Results releases (8-K Item 2.02) | 43 sessions, from 2016-08-17 only |
| `alpha-vantage-earnings` | 120 quarters of adjusted EPS from 1997 | The consensus may not be the one before the report (#3377) |
| `sec-xbrl` | Fundamentals as filed, known from 2009 | No inventories, and few values of cash (below) |
| `sec-text` | The text of 111 filings from 1999 | Risk factors found in only 24 |
| `sec-insiders`, `sec-insider-owners` | Form 4 trades from 2006 | No names |
| `sec-13f-filers`, `sec-13f-filer-sizes` | Funds' opened and closed positions from 2013 | Long positions only, up to 45 days late |
| `wikipedia-pageviews` | Daily views of the article from 2015 | Readers of the shop's page are not only investors |
| `gdelt` | News counts and emotions from 2023 | "Target" is a common word (below) |
| `index-history` | S&P 100 membership | A member from 2008-12-02 to 2026-03-22 |

- **One release is not a quarter's results.** `sec-edgar` holds an Item 2.02 event on 2026-02-11, three weeks before the fourth-quarter results of 2026-03-03. `alpha-vantage-earnings` has no quarter there. A rule that counts each Item 2.02 event as a new quarter would be wrong on that day.
- **Two meanings of "adjusted" EPS.** For the quarter to 2026-10-31 the company's own adjusted EPS is $2.65, which includes $0.50 of tariff refunds. `alpha-vantage-earnings` gives $2.15, without them. The quarter before has the same gap: $4.11 against $2.46, with $1.65 of refunds. A rule on GAAP EPS from `sec-xbrl` sees the refunds as growth.
- **Inventories are missing.** `sec-xbrl` has no inventory field, although too much stock was a cause of the poor results of 2022 (section 4). The field `cash` has only 4 values.
- **The quoted spread is from another price level.** The registry's 1.78 bp is the median of the SEC's quotes for 2013. The median close of that year was $65.70, where one cent is 1.5 bp. At $160.64, one cent is 0.6 bp. So the true spread may now be lower, and #2403 asks for a spread for each month.
- **News may not be about the company.** `gdelt` matches the cleaned name "target". In a sample of 100 batches in 2026, no organisation matched it. Of 25 page titles with the word, one was about the company (`docs/analyses/gdelt-title-match.md`). So its counts are thin, and some may be false.
- **Old prices.** Yahoo has no dividend before 1983-05-16, so returns before then are too low. 519 of the 4,261 daily returns before 1990 are exactly zero.
- **Gaps:** none longer than 7 days. The longest is from 2001-09-10 to 2001-09-17.
- **Survivorship:** `TGT` still trades. A list of today's large retailers leaves out those that failed, so a comparison with them flatters the group.

**What our copy cannot show, and better sources:**

- **Inventories each quarter** (`sec-xbrl`, free, high): the companies already file them, so this needs a new field and no new provider.
- **Comparable sales each quarter** (the 10-Q's text, free, medium): `sec-text` keeps the sentence that gives them, but no series holds the number.
- **Results releases before August 2016** (EDGAR's older submissions pages, free, medium, #2762).
- **Implied moves before results** (option prices, paid, medium): they would show what the market expected for each results day.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py TGT` through 2026-12-22. The returns of single days and years come from the same `yahoo-finance` series. They describe the past and test nothing.

- **Return and risk:** the stock returned 13.49% a year, at a volatility of 32.36%. Its Sharpe ratio over bills was 0.42 ± 0.14.
- **Largest loss:** 67.68%, from 1973-02-21, the first bar, to 1974-12-19. It recovered in 249 days.
- **The loss of this decade** was almost as large: 64.4% with dividends, from 2021-11-16 to 2025-11-20. It is still open. On 2026-12-22 the stock was 29.3% below its 2021 peak with dividends. SPY returned 66.0% in the same time.
- **Shape:** the skew is −0.19 and the kurtosis 16.41, against 3 for a normal distribution. The tail exponents are 2.80 ± 0.11 for losses and 2.77 ± 0.11 for gains.
- **Autocorrelation:** daily returns show almost none (0.003 at lag 1, standard error 0.009). Absolute returns show much (0.202, 0.158 and 0.126 at lags 1, 5 and 21), so volatility clusters.
- **Calendar:** Wednesday has the highest daily mean (+0.108% ± 0.042%) and Monday the lowest (−0.018% ± 0.040%). March has the highest monthly mean (+0.164% ± 0.059%) and December the lowest (−0.026% ± 0.059%). These are the extremes of 17 means, so some large values are expected by chance.
- **Market conditions** (VIX and the 10-year less 2-year yield): the daily mean is +0.098% ± 0.030% in condition 1. In condition 3 it is −0.001% ± 0.065%. The standard deviation rises from 1.64% in condition 1 to 2.34% in condition 4.
- **Benchmarks:** the correlation with SPY is 0.524, with a beta of 0.93 ± 0.03. With AGG it is −0.009, with GLD −0.014 and with BTC-USD 0.124.
- **Other retailers:** over the last five years the daily correlation is 0.49 with `HD`, 0.46 with `LOW`, 0.39 with `COST`, 0.35 with `WMT`, 0.32 with `AMZN` and 0.27 with `TJX`. This report computed these from the store.
- **Dependency graph:** the latest build has no usable edge. The build as of 2020-01-01 suggests three into `TGT` on daily data (`registry/graphs/suggested-edges.json`). They come from gold futures (`MGC=F`, lag 4, negative), `JNJ` (lag 1, positive) and the one-year Treasury yield (`DGS1`, lag 1, negative). Section 6 gives what happened to the first.

**Results days.** Eleven of the 43 results sessions since August 2016 moved the stock by more than 10%. Of the other 2,559 sessions, four did. The mean absolute move was 7.4% on a results session and 1.3% on another day.

**The largest moves.** "Not checked" means that this report read no source for that day. SPY starts in 1993.

| Date | TGT | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 1987-10-19 | −32.96% | none | The crash of the whole market |
| 2022-05-18 | −24.93% | −4.03% | Results: operating income fell 43.3% as the company cut its stock of unsold goods |
| 2024-11-20 | −21.41% | +0.03% | Results: EPS of $1.85 against a consensus of $2.30 |
| 1998-08-31 | −16.36% | −7.13% | Not checked. The market fell too |
| 2022-11-16 | −13.14% | −0.76% | Results: operating income fell 49.2%, with more markdowns and lost stock |
| 2008-12-01 | −12.50% | −8.86% | Not checked. The market fell too |
| 2017-02-28 | −12.17% | −0.27% | Results: EPS $0.06 below the consensus, after a year of lower comparable sales |
| 2019-08-21 | +20.43% | +0.81% | Results: comparable sales rose 3.4%, and EPS was $0.20 above the consensus |
| 2008-10-28 | +17.80% | +11.69% | Not checked. The market rose too |
| 2023-11-15 | +17.75% | +0.21% | Results: sales fell, but operating income rose 28.9% |
| 1998-09-01 | +14.97% | +4.23% | Not checked. The market rose too |
| 2019-11-20 | +14.06% | −0.37% | Results: EPS $0.17 above the consensus |
| 2020-08-19 | +12.65% | −0.42% | Results: comparable sales rose 24.3% in the pandemic |

The facts on results come from the 10-Q or 10-K of each quarter, and the consensus from `alpha-vantage-earnings`.

**The episodes behind the chart:**

- **The financial crisis:** it fell 63.0% with dividends from 2007-07-13 to 2009-03-09, and recovered in August 2012.
- **The pandemic:** it fell 17.6% from 2020-02-19 to 2020-03-23, against 33.7% for SPY. The stores stayed open. It returned 40.5% in 2020 and 32.9% in 2021.
- **2022:** it lost 34.2%. Discretionary goods sold less than the company expected, and it cut prices to clear them. Freight and other costs rose too.
- **2025:** it lost 24.5%, while SPY gained 17.7%. Comparable sales fell 2.6% in the fiscal year. The 10-K names consumer boycotts through 2025, after the company ended some of its diversity programmes. It also names tariffs. It does not say how much each one cost.
- **2026:** it has returned 70.1% to 2026-12-22, against 7.7% for SPY. The close rose from $97.75 to $160.64.

## 5. What drives it

Company facts here come from the 10-Q of 2026-11-25, unless the text names another source.

1. **Visits to the stores.** Comparable sales rose 5.6%, 3.8% and 5.6% in the first three quarters of fiscal 2026. More visits gave most of this: 4.4%, 3.6% and 5.0%. In fiscal 2025 visits fell 2.2%.
2. **Inventories and markdowns.** Clothes, home goods and toys must be sold in their season. In fiscal 2022 operating income fell from $8.9 billion to $3.8 billion (`sec-xbrl`), and too much stock was one of the causes. Inventories were $16.1 billion on 2026-10-31, up 8% in a year, when sales grew 7.1%.
3. **Tariffs, and refunds of them.** In February 2026 the Supreme Court ruled that one set of tariffs was not lawful. The company has since booked $1.3 billion of refunds as lower costs, of which $301 million came in the third quarter. Without them, adjusted operating income grew about 23.6% in the quarter, not 50.8%. More refunds may come, and new tariffs are in force.
4. **Income that is not from goods.** Non-merchandise sales grew 19.3% in the quarter, most of it from advertising.
5. **Trust in the brand.** The 10-K names two times when social issues led to boycotts: in 2023, over Pride Month goods, and in 2025. Views of its Wikipedia article reached 28,675 on 2025-03-03, against about 2,000 on a usual day.
6. **Capital returned to holders.** The dividend comes before share repurchases. The company bought back $251 million of shares in nine months, and $8.0 billion of its $15 billion programme is left. Shares outstanding fell from 752 million in August 2009 to 453 million (`sec-xbrl`).
7. **Spending and debt.** The 10-K expected capital spending of about $5 billion in 2026 and about 30 new stores. Long-term debt is rated A2 by Moody's and A by S&P.

**Literature.** Reviews that the project has:

- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it.
- [Inventory changes](../literature/inventory-changes-future-returns.md): firms whose inventories grow most have earned less in the next year.
- [The inventory growth spread](../literature/inventory-growth-spread.md): firms with low inventory growth have earned more than those with high growth.
- [Gross profitability](../literature/gross-profitability-premium.md): firms with high gross profit for their assets have earned more.
- [Share repurchases](../literature/share-repurchase-underreaction.md): stocks that announce buybacks have earned more over the next four years.
- [The hidden cost of index funds](../literature/index-premium-hidden-cost.md): prices move when a stock joins or leaves an index.
- [In search of attention](../literature/in-search-of-attention.md): a jump in searches for a stock came before higher prices for two weeks, and then a reversal.

Papers with open issues and no review yet:

- **#1365:** Frazzini and Lamont (2007) study the returns of stocks around their results.
- **#910:** Lakonishok and Lee (2001) study whether insiders' trades predict returns.

## 6. What the project knows

The strategies below have `TGT` in their universe. None trades it alone, so no verdict is about `TGT` itself. Our data have `TGT` in the S&P 100 from 2008-12-02 to 2026-03-22. So the rules fall into two groups, which the column "Could hold `TGT`" gives:

- **Rules that test membership** could hold it only up to March 2026.
- **The emotion rules** don't test membership. They could trade it at any date from 2023.

The table gives the net results in `backtests/`, against equal weights in the same universe (1/N) where the record has them.

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Could hold `TGT` | Verdict |
| --- | --- | ---: | ---: | ---: | --- | --- |
| `accruals-sp100` | 2009 | 21.9% | 1.01 | 0.79 | to March 2026 | candidate |
| `sp100-buyback-capex-discipline` | 2010 | 14.0% | 0.88 | 0.77 | to March 2026 | candidate |
| `sp100-gross-profitability-capex` | 2010 | 12.9% | 0.85 | 0.77 | to March 2026 | candidate |
| `share-count-shrink-sp100` | 2010 | 13.4% | 0.80 | 0.75 | to March 2026 | candidate |
| `quality-profit-safety-sp100` | 2009 | 17.0% | 0.79 | 0.79 | to March 2026 | candidate |
| `gross-profitability-sp100` | 2010 | 13.2% | 0.78 | 0.75 | to March 2026 | candidate |
| `sp100-attention` | 2016 | 15.4% | 0.78 | 0.74 | to March 2026 | candidate |
| `insider-open-market-buyers` | 2008 | 13.0% | 0.69 | 0.82 | to March 2026 | candidate |
| `asset-growth-sp100` | 2010 | 13.0% | 0.68 | 0.75 | to March 2026 | candidate |
| `pead-sp100-sue` | 2011 | 12.3% | 0.68 | 0.80 | to March 2026 | candidate |
| `fund-breadth-top-fifth` | 2008 | 10.9% | 0.67 | 0.82 | to March 2026 | candidate |
| `sp100-post-split-drift` | 2009 | 9.8% | 0.67 | 0.80 | to March 2026 | candidate |
| `sp100-attention-spike-skip` | 2016 | 11.5% | 0.66 | 0.74 | to March 2026 | candidate |
| `fund-copy-weighted-hashed` | 2008 | 8.8% | 0.63 | 0.81 | to March 2026 | candidate |
| `sp100-momentum-12-1` | 2009 | 13.3% | 0.63 | 0.79 | to March 2026 | candidate |
| `sp100-announcement-month` | 2009 | 11.6% | 0.61 | 0.79 | to March 2026 | candidate |
| `fund-copy-amended-hashed` | 2008 | 8.2% | 0.60 | 0.81 | to March 2026 | candidate |
| `fund-copy-amended-skilled` | 2008 | 8.1% | 0.59 | 0.81 | to March 2026 | candidate |
| `fund-copy-hashed` | 2008 | 8.1% | 0.59 | 0.81 | to March 2026 | candidate |
| `fund-copy-weighted-skilled` | 2008 | 8.2% | 0.58 | 0.82 | to March 2026 | candidate |
| `fund-copy-skilled` | 2008 | 8.0% | 0.58 | 0.81 | to March 2026 | candidate |
| `insider-buyers-in-uptrend` | 2008 | 9.6% | 0.57 | 0.82 | to March 2026 | candidate |
| `fund-copy-resized-skilled` | 2008 | 7.8% | 0.56 | 0.81 | to March 2026 | candidate |
| `fund-copy-resized-hashed` | 2008 | 7.4% | 0.53 | 0.81 | to March 2026 | candidate |
| `financial-comps-sp100` | 2010 | 10.9% | 0.53 | 0.79 | to March 2026 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.7% | 0.45 | 0.73 | to March 2026 | candidate |
| `emotion-sadness-tail-drop-21d` | 2023 | 20.3% | 1.01 | none | any date | **rejected** |
| `insider-copy-hashed` | 2008 | 17.1% | 0.80 | 0.82 | to March 2026 | **rejected** |
| `graham-defensive-eight` | 2016 | 16.5% | 0.78 | 0.72 | to March 2026 | **rejected** |
| `har-news-hold-vol-managed-open-wide` | 2024 | 12.7% | 0.78 | none | to March 2026 | **rejected** |
| `graham-defensive-count` | 2016 | 14.5% | 0.74 | 0.72 | to March 2026 | **rejected** |
| `emotion-disgust-jump-21d` | 2023 | 13.8% | 0.69 | none | any date | **rejected** |
| `graham-record-yield-momentum` | 2016 | 10.4% | 0.59 | 0.72 | to March 2026 | **rejected** |
| `emotion-sadness-jump-21d` | 2023 | 12.4% | 0.56 | none | any date | **rejected** |
| `emotion-surprise-jump-21d` | 2023 | 11.9% | 0.55 | none | any date | **rejected** |
| `insider-copy-purchases-hashed` | 2008 | 11.6% | 0.55 | 0.82 | to March 2026 | **rejected** |
| `insider-copy-opportunistic-hashed` | 2008 | 10.5% | 0.47 | 0.82 | to March 2026 | **rejected** |
| `emotion-anger-jump-5d` | 2023 | 10.7% | 0.46 | none | any date | **rejected** |
| `emotion-fear-jump-21d` | 2023 | 10.4% | 0.45 | none | any date | **rejected** |
| `emotion-anger-jump-21d` | 2023 | 10.2% | 0.45 | none | any date | **rejected** |
| `insider-copy-purchases-skilled` | 2008 | 9.4% | 0.44 | 0.82 | to March 2026 | **rejected** |
| `insider-net-buyers` | 2008 | 8.9% | 0.43 | 0.82 | to March 2026 | **rejected** |
| `emotion-sadness-jump-5d` | 2023 | 10.3% | 0.42 | none | any date | **rejected** |
| `insider-copy-opportunistic-skilled` | 2008 | 8.8% | 0.41 | 0.82 | to March 2026 | **rejected** |
| `har-news-hold-vol-managed-open` | 2024 | 8.1% | 0.40 | none | to March 2026 | **rejected** |
| `har-hold-vol-managed-open` | 2024 | 8.0% | 0.40 | none | to March 2026 | **rejected** |
| `insider-copy-skilled` | 2008 | 8.3% | 0.39 | 0.82 | to March 2026 | **rejected** |
| `sp100-calm-conditions` | 2008 | 5.8% | 0.38 | 0.81 | to March 2026 | **rejected** |
| `har-news-vol-managed-open` | 2024 | 7.7% | 0.37 | none | to March 2026 | **rejected** |
| `har-vol-managed-open` | 2024 | 7.7% | 0.36 | none | to March 2026 | **rejected** |
| `emotion-disgust-jump-5d` | 2023 | 8.5% | 0.34 | none | any date | **rejected** |
| `emotion-fear-jump-5d` | 2023 | 8.2% | 0.31 | none | any date | **rejected** |
| `emotion-surprise-jump-5d` | 2023 | 6.6% | 0.21 | none | any date | **rejected** |
| `sp100-gdelt-attention-exhaustion` | 2023 | 6.6% | 0.19 | none | to March 2026 | **rejected** |
| `sp100-earnings-price-divergence` | 2010 | 2.7% | 0.18 | 0.78 | to March 2026 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.17 | 0.81 | to March 2026 | **rejected** |
| `pead-sp100-next-announcement` | 2011 | −0.4% | 0.03 | 0.80 | to March 2026 | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.05 | 0.72 | to March 2026 | **rejected** |
| `lazy-prices-sp100` | 2009 | 0.2% | −0.23 | 0.80 | to March 2026 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.7% | −0.32 | none | to March 2026 | **rejected** |
| `emotion-anticipation-jump-21d` | 2023 | −19.1% | −1.78 | none | any date | **rejected** |
| `emotion-joy-jump-21d` | 2023 | −19.3% | −1.78 | none | any date | **rejected** |
| `emotion-joy-jump-5d` | 2023 | −26.1% | −2.27 | none | any date | **rejected** |
| `emotion-anticipation-jump-5d` | 2023 | −26.3% | −2.30 | none | any date | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | to March 2026 | **rejected** |
| `sp100-post-inclusion-fade` | 1962 | 4.6% | none | none | to March 2026 | **rejected** |
| `sp100-weekly-reversal` | 2008 | −45.3% | −3.72 | none | to March 2026 | **rejected** |

- **The rule on index changes** (`sp100-post-inclusion-fade`) shorts stocks that have just joined the index. No rule here buys or sells one that has just left it.
- **The results-day rule that waits for the next release** (`pead-sp100-next-announcement`) reads `sec-edgar`, whose releases for `TGT` start in August 2016.
- **The emotion rules** need a jump in an emotion. `papers/market-psychology` counts 37 to 66 jumps in each emotion for `TGT`. Most of the news behind them is thin (section 3).
- **Liquidity:** `TGT` was the ticker that limited the size of `pead-sp100-sue` in 2018 (`papers/order-book-depth/results.jsonl`).
- **Accruals:** the rule of `accruals-sp100` held `TGT` in 16 quarters from 2014Q3 to 2024Q4, among ten stocks (`papers/accruals-sp100/results.jsonl`).
- **Portfolios:** none holds `TGT` by name. Eight hold one or two of the rules above. Two of these are paper traded: `eight-sources-equal-risk` and `eight-sources-past-risk` both hold `gross-profitability-sp100`. The others are `equities-daily-four-rules-hrp`, `equities-weekly-four-sources-minvar`, `crypto-monthly-paper-trades-hrp`, `equities-quarterly-invvol`, `bonds-daily-curve-carry-two-equity-rules-hrp` and `all-kinds-climbed-pool`.

**The gold edge did not last.** [The paper on graph edges with several legs](../../papers/graph-multileg-sprt/README.md) traded two motifs with the edge from gold futures to `TGT`, after the build of 2020-01-01. Trading `TGT` on it gave a Sharpe ratio of −1.11 alone, and −1.44 with a hedge. The hedged pair of `CC` against `TGT` gave +0.27, the only positive result of 20 motifs, so it may be chance.

**Earlier draws.** No earlier draw names `TGT`. `draw-1223190616`, this one, is its first research draw. The nearest report is `MCD` ([McDonald's](MCD.md)), another company that sells to American consumers.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-22. In unattended mode, this report read only the project's datasets, so it gives the events that they hold. The returns come from `scripts/ticker_news.py`, against SPY.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-22 | No event in our data | — | +3.76% | +4.94% |
| 2026-10-26 | No event in our data | — | −2.77% | −3.48% |
| 2026-11-04 | No event in our data. The market rose too | — | +5.63% | +3.98% |
| 2026-11-10 | First day without the dividend of $1.16 (`yahoo-finance`) | Known before | −1.78% | −1.42% |
| 2026-11-18 | Results for the quarter to 2026-10-31 (8-K Item 2.02, accepted 11:46 UTC) | Before the open | +4.01% | +4.32% |
| 2026-11-24 | No event in our data | — | +4.68% | +5.17% |
| 2026-11-25 | The 10-Q for the quarter (accepted 18:52 UTC) | During the session | −2.18% | −1.89% |
| 2026-12-08 | No event in our data | — | −2.81% | −3.26% |
| 2026-12-10 | Form 4 sales of $7.0 million by two insiders. The market fell too | The filing day | −3.95% | −1.02% |
| 2026-12-21 | No event in our data | — | −4.58% | −5.14% |

- **The results.** Net sales were $27.1 billion, up 7.1%. Comparable sales rose 5.6%. EPS was $2.65, or $2.15 without tariff refunds, against a consensus of $2.05 (`alpha-vantage-earnings`). It was the sixth quarter in a row above the consensus. The gross margin rate was 30.5%, against 28.2% a year before, and refunds gave 1.1 points of that.
- **Bank lines.** Before the quarter, in August, the company took a new credit line of $4.0 billion that runs to 2031. It replaced two older lines, one of which was due to end in October 2026 (the 10-Q).
- **Insiders** sold $18.6 million after the results, and bought none (section 2).
- **The stock** closed at $156.69 on 2026-09-30 and at $160.64 on 2026-12-22. With dividends it gained 3.2%, while SPY lost 4.4%. Its highest close was $178.70 on 2026-12-07, and its lowest $148.01 on 2026-10-27. It is almost where it was before the results: from 2026-11-17 it returned 0.7%, against −0.5% for SPY.

**News and emotions.** Our copy of `gdelt` runs to 2026-12-11, so it misses the last eleven days.

- It gives 70 mentions on 33 days. The quarter before had 378, but 233 of those came on one day, 2026-08-26. That was a week after results, and our data have no event on it.
- The share is 0.2 mentions per 10,000 articles, as in the first half of 2026.
- The busiest day was 2026-10-22, with 5 mentions. The stock rose 3.76% that day. The next were 2026-10-19, 2026-11-08 and 2026-11-13, with 4 each. The day of the results is not among the five busiest.
- Anger was 3.15 words per 1,000 words, against 6.06 in the quarter before, and sadness 4.64 against 7.44. With 70 mentions and a doubtful name match, these numbers say little.
- Wikipedia views were about 980 on a usual day of the quarter, less than half of the usual 2,000 since 2015.

### Ahead

Known events from 2026-12-23 to the end of 2027Q1 (2027-03-31). Where the text says "probably", the date is a pattern of the store's past dates, not an announcement.

- **Results for the holiday quarter:** the last three fourth-quarter releases came on 2024-03-05, 2025-03-04 and 2026-03-03, each the first Tuesday of March before the open (`sec-edgar`). So the next will probably come on 2027-03-02. An extra release came on 2026-02-11, so an earlier one is possible.
- **The 10-K for fiscal 2026:** the last three came on 2024-03-13, 2025-03-12 and 2026-03-11. So the next will probably come in the second week of March.
- **Dividend:** the last two first-quarter dividends left the price on 2025-02-12 and 2026-02-11 (`yahoo-finance`). So the next will probably do so in the middle of February.
- **Harder comparisons:** growth in the first quarter of fiscal 2027 will be measured against a quarter whose comparable sales rose 5.6%. The refunds of 2026 will not repeat unless new ones come.
- **Tariffs:** the company may receive more refunds, and says that it can't estimate them (the 10-Q).
- **The shareholders' suits** go on in the federal court in Minnesota. This report found no date for a decision.

**Company risk.** This report found no announced split, merger or spin-off in our data, and no sign of a delisting risk.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`. One company gives too few events to test, so each idea uses many stocks.

- **Hold less of a stock over its results.** Start from an equal-weighted S&P 100 portfolio. Halve each stock from the close before its expected results to the close after them. Share the rest among the others. `TGT` took most of its ten-year extremes on those days. The risk may be paid for: Frazzini and Lamont (2007, #1365) find higher returns around results, so this idea bets against them. It is a trial in the family of `sp100-announcement-month`. Refuted if its net Sharpe ratio is not above that of the same portfolio without the rule, or if the DSR is under 0.95. `data_through: 2026-12-22`.
- **Avoid shops whose stock grows faster than their sales.** Among the registered retailers (`TGT`, `WMT`, `COST`, `HD`, `LOW`, `TJX` and `AMZN`), hold each quarter those whose inventories grew less than their sales in the last year. It needs an inventory field in `sec-xbrl` first. The case of 2022 at `TGT` suggested it, so it carries hindsight. Source: [the inventory growth spread](../literature/inventory-growth-spread.md) and [inventory changes](../literature/inventory-changes-future-returns.md). Refuted if the net Sharpe ratio is not above that of equal weights in the same retailers, or if the DSR is under 0.95. `data_through: 2026-12-22`.
- **Follow results without one-off items.** Rank S&P 100 stocks by the surprise against the consensus in `alpha-vantage-earnings`, and hold the top fifth for 60 sessions. For `TGT` in 2026, GAAP EPS mixed in tariff refunds and the consensus surprise did not. Source: [post-earnings drift](../literature/post-earnings-drift.md), and #3380 for this surprise. It is a trial in the family of `pead-sp100-sue`. Refuted if its net Sharpe ratio is not above that rule's 0.68, or if the DSR is under 0.95. `data_through: 2026-12-22`.
- **Hold stocks that have just left the S&P 100.** The report on [Regions](RF.md) proposes this rule, and `TGT` is a second case: from 2026-03-20 to 2026-12-22 it returned 45.3%, against 12.9% for SPY. Both cases were seen after the fact, so neither supports the rule. Source: [the hidden cost of index funds](../literature/index-premium-hidden-cost.md). Refuted if the net Sharpe ratio is not above that of 1/N in the same universe, or if the DSR is under 0.95. `data_through: 2026-12-22`.
