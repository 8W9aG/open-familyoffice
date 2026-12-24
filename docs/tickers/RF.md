---
ticker: RF
written: 2026-12-23T14:07:24Z
quarter: 2026Q4
data_through: 2026-12-22
driver: ""
summary: >-
  The common stock of Regions Financial Corporation, a bank in Birmingham, Alabama, that lends
  across the South, the Midwest and Texas. It left the S&P 100 in September 2012, so most of the
  project's rules that list it could hold it only before then, or never. Our copy has daily bars
  from 1980, but its results releases start in 2018 and its news is thin.
sources:
  - "Registry dataset yahoo-finance, series RF (daily bars, 1980-03-17 to 2026-12-22)"
  - "Registry dataset sec-text, the 10-K for 2025 of CIK 1281761, accepted 2026-02-24 (accession 0001281761-26-000019)"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-09-30 of CIK 1281761, accepted 2026-11-09 (accession 0001281761-26-000073)"
  - "Registry dataset sec-text, the 10-Ks of CIK 1281761 accepted 2005-03-14 (accession 0000950144-05-002476), 2007-03-01 (accession 0001193125-07-043798), 2008-02-26 (accession 0001193125-08-038935), 2009-02-25 (accession 0001193125-09-036452) and 2010-02-22 (accession 0001193125-10-036446)"
  - "Registry dataset sec-text, the 10-Ks of CIK 1281761 accepted 2011-02-24 (accession 0001193125-11-045404), 2015-02-17 (accession 0001281761-15-000022), 2018-02-26 (accession 0001281761-18-000016) and 2019-02-22 (accession 0001281761-19-000019)"
  - "Registry dataset sec-text, the 10-Ks of CIK 1281761 accepted 2024-02-23 (accession 0001281761-24-000010) and 2025-02-21 (accession 0001281761-25-000010)"
  - "Registry dataset sec-text, the 10-Qs of CIK 1281761 accepted 2009-08-05 (accession 0001193125-09-165503), 2012-05-03 (accession 0001193125-12-208340) and 2014-08-06 (accession 0001281761-14-000048)"
  - "Registry dataset sec-text, the 10-Qs of CIK 1281761 accepted 2020-05-06 (accession 0001281761-20-000048), 2020-08-05 (accession 0001281761-20-000075), 2021-08-05 (accession 0001281761-21-000067) and 2022-11-03 (accession 0001281761-22-000060)"
  - "Registry dataset sec-text, the 10-Qs of CIK 1281761 accepted 2023-05-05 (accession 0001281761-23-000032), 2023-11-07 (accession 0001281761-23-000057) and 2024-11-05 (accession 0001281761-24-000097)"
  - "Registry dataset sec-edgar, series 1281761 (8-K Item 2.02, 2018-04-19 to 2026-10-16, and Form 25-NSE)"
  - "Registry datasets sec-insiders and sec-insider-owners, series 1281761 (Form 4, 2006-01-18 to 2026-11-17)"
  - "Registry dataset sec-xbrl, series 1281761.* (assets, equity, net_income, shares_outstanding)"
  - "Registry dataset alpha-vantage-earnings, series RF (1996-04-19 to 2026-10-16)"
  - "Registry dataset index-history, series sp100.RF"
  - "Registry dataset wikipedia-pageviews, series Regions_Financial_Corporation (2015-07-02 to 2026-12-18)"
  - "Registry dataset gdelt, series RF@hourly and _all@hourly"
  - "Lakonishok, J., & Lee, I. (2001). Are insider trades informative? Review of Financial Studies, 14(1), 79-111."
---

## 1. What it is

`RF` is the common stock of Regions Financial Corporation, a Delaware company with its head office in Birmingham, Alabama. It trades on the NYSE. `index-history` shows it in the S&P 100 from its first page, 2008-12-02, to 2012-09-23. It has not been a member since.

At the close of $24.17 on 2026-12-22, the 848,847,340 shares outstanding on 2026-11-06 are worth about $20.5 billion.

**Business.** The facts on the network come from the 10-K for 2025. The results come from the 10-Q for the quarter to 2026-09-30.

- Regions takes deposits and makes loans through Regions Bank, a state-chartered bank in Alabama. At the end of 2025 it had 1,247 branches and 19,969 full-time equivalent employees. Most are in the South, the Midwest and Texas.
- It has three segments: Corporate Bank, Consumer Bank, and Wealth Management.
- Deposits fund more than 90% of average earning assets. Over half of the loans are commercial.
- In the third quarter of 2026 it earned $611 million for common holders. That is $0.71 a diluted share, against $0.61 a year before.
- Net interest income was $1.3 billion and other income $675 million, so lending gives about two thirds of revenue.
- The net interest margin was 3.68%, up 0.09 points in a year.
- Net charge-offs were 0.29% of average loans, against 0.55% a year before.
- `sec-xbrl` gives assets of $163.2 billion and equity of $17.8 billion on 2026-09-30. Net income for 2025 was $2.16 billion.

**How it was built.** Regions merged with Union Planters in July 2004 (the 10-K of 2005) and with AmSouth in November 2006 (the 10-K of 2007). It sold the broker Morgan Keegan in April 2012 and its insurance broker in July 2018 (the 10-K of 2019).

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 10.6 million shares, or about $299 million (`yahoo-finance`). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $24.17 a share, that is about 2.1 basis points. The registry gives `RF` a quoted spread of 10.78 bp from 2013, which is probably too high today (section 3).

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE) (`open_familyoffice/withholding/`). The board raised the quarterly dividend by 13% to $0.30 in the third quarter of 2026 (the 10-Q). That is $1.20 a year, about 5.0% at $24.17.

## 2. Who runs it

Each role and earlier job below comes from the 10-K for 2025, accepted on 2026-02-24, unless the text names another source. Our copy of `sec-edgar` has no 8-K Item 5.02 events for RF. This report read no proxy statement, so it gives no pay.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| Chief executive and president | John M. Turner, Jr. | 2018 | Promoted, after about seven years at Regions |
| Chair of the board | John M. Turner, Jr. | Between the 10-Ks of February 2024 and February 2025 | In addition to chief executive |
| Chief financial officer | David J. Turner, Jr. | 2010 | Promoted, from head of internal audit |

**John M. Turner, Jr.** (64 in the 10-K) has been an executive officer since 2011. Before Regions, Turner was president of Whitney National Bank and its holding company. At Regions, Turner ran the South Region and then the Corporate Banking Group. Turner became president on 2018-01-01 (the 10-K of 2018). That 10-K still names Grayson Hall as chief executive, and the 10-K of 2019 names Turner.

**David J. Turner, Jr.** (62) has been an executive officer since 2010. Turner was director of the internal audit division before (the 10-K of 2015). Irene Esteves signed the 10-K of 2010 as chief financial officer, and Turner signed the 10-K of 2011. The filings read here don't say whether the two Turners are related.

**Other officers** in the 10-K:

- Kate R. Danella, head of the Consumer Banking Group. An officer from 2018, and earlier at Capital Group.
- Brian R. Willman, head of the Corporate Banking Group. An officer from 2024, promoted.
- Russell Zusi, chief risk officer. An officer from 2024, from Bank of America.
- C. Dandridge Massey, head of operations and technology. An officer from 2022, from Truist.
- Tara A. Plimpton, chief legal officer. An officer from 2020, from General Electric.
- David R. Keenan, head of administration and human resources, and William D. Ritter, head of Wealth Management. Both have been officers since 2010.

**Earlier chief executives.** Each of the two large mergers brought in a later leader:

- After the merger with Union Planters, Jackson Moore was named to follow Carl Jones as chief executive (the 10-K of 2005).
- C. Dowd Ritter had been chairman and chief executive of AmSouth, and led Regions after that merger (the 10-K of 2008).
- Grayson Hall was promoted to follow Ritter, who retired on 2010-03-31 (the 10-K of 2010). Hall retired from the board on 2018-12-31 (the 10-K of 2019).

**Enforcement and lawsuits.** The filings read here give two cases:

- **Problem loans in 2009.** In June 2014 Regions made a deferred prosecution agreement with the SEC. Its bank agreed a consent order with the Federal Reserve and Alabama, and paid a penalty of $51 million. Both covered the accounting for some problem loans in the first quarter of 2009 (the 10-Q of 2014-08-06).
- **Overdraft fees.** In September 2022 Regions agreed a consent order with the consumer regulator, the CFPB. The terms were a penalty of $50 million and about $141 million for customers (the 10-Q of 2022-11-03). In December 2023 a shareholder sued current and former directors and officers over it, in *Brewer v. Turner* (the 10-Q of 2026-11-09). Section 7 gives the state of the case.

**Hindsight.** Ritter led the company through the losses of 2008 and 2009. A history written today knows how large they were. It does not show who or what caused them.

**Insiders' trades.** `sec-insiders` holds daily sums, and `sec-insider-owners` holds each filer's number but no name.

- In 2026 to 2026-11-17, insiders sold $1.23 million of shares and bought none. Almost all came from two officers: $1.04 million in a Form 4 filed on 2026-01-26, and $0.20 million in one filed on 2026-05-08.
- The last purchase was a director's: 4,000 shares for $101,920, filed on 2025-08-14.
- The largest purchase since 2012 was also a director's: 50,000 shares for $968,500, filed on 2024-04-24. That was three sessions after results below the consensus.
- Insiders bought $2.0 million of shares in 2008 and $0.66 million in 2009. They sold $19.8 million in 2018, their largest year of sales after 2006.
- No officer or director adopted or ended a Rule 10b5-1 plan in the third quarter of 2026 (the 10-Q).

## 3. The data

The price source is `yahoo-finance`, symbol `RF`: 11,788 daily bars from 1980-03-17 to 2026-12-22. These datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, adjusted for splits and dividends | Stale prices in the 1980s (below) |
| `sec-edgar` | Results releases (8-K Item 2.02) | 36 sessions, from 2018-04-20 only |
| `alpha-vantage-earnings` | 123 quarters of adjusted EPS from 1996 | The consensus may not be the one before the report (#3377) |
| `sec-xbrl` | Fundamentals as filed, known from 2009 | No revenue series (below) |
| `sec-text` | The text of 95 filings from 2004 | The splitter misses some sections (below) |
| `sec-insiders`, `sec-insider-owners` | Form 4 trades from 2006 | No names |
| `sec-13f-filers`, `sec-13f-filer-sizes` | Funds' opened and closed positions from 2013 | Long positions only, up to 45 days late |
| `wikipedia-pageviews` | Daily views of the article from 2015 | About 90 views a day in December 2026 |
| `gdelt` | News counts and emotions from 2023 | One or two mentions on a day with news (below) |
| `index-history` | S&P 100 membership | A member from 2008-12-02 to 2012-09-23 |

- **The quoted spread is one cent at the price of 2013.** The registry's 10.78 bp is the median of the SEC's quotes for 2013. The median close of that year was $9.27, where one cent is 10.8 bp. At $24.17, one cent is 4.1 bp. So a backtest that trades `RF` now probably pays more than twice the true spread. `registry/README.md` states this limit for stocks whose price rose, and #2403 asks for a spread for each month.
- **Two "delistings" are not the stock's.** `sec-edgar` holds Form 25-NSE events on 2021-06-15 and 2024-09-16. The company redeemed its Series A and Series B preferred shares in those two quarters (the 10-Qs of 2021-08-05 and 2024-11-05). So a rule that read `25-NSE` as the end of `RF` would be wrong.
- **Results are timed right.** Up to January 2021 most releases came after the close. Since April 2021 almost all came before the open. `8-K 2.02 close` gives the first close that could react in each case.
- **Prices of the 1980s are stale.** 958 of the 2,475 daily returns before 1990 are exactly zero. A daily rule on those years would measure the quotes and not the stock.
- **Fundamentals have holes.** `sec-xbrl` has no revenue, current assets or current liabilities for `RF`. So a Graham or Piotroski rule can't read it as it reads an industrial firm.
- **The filings' sections.** The splitter found a management discussion in 71 of 86 measured filings, and risk factors in 33.
- **News is thin.** `gdelt` had 249 mentions in the second quarter of 2023, and 31 from 2026-10-01 to 2026-12-07.
- **Gaps:** none longer than 7 days. The longest is from 2001-09-10 to 2001-09-17.
- **Survivorship:** `RF` still trades, so it has prices here. The losses of 2008 and 2009 are those of a bank that survived.

**What our copy cannot show, and better sources:**

- **Quotes for each month** (a dataset of quotes, paid, medium): they would give `RF` a spread that follows its price (#2403).
- **Results releases before 2018** (EDGAR's older submissions pages, free, medium): `RF` was an S&P 100 member only in years that have no release here (#2762).
- **Deposits and loans by type** (the 10-Q's tables, free, medium): `sec-text` drops tables of numbers.
- **News under more names** (`gdelt`, free, low): a labelled sample would show whether articles that say only "Regions" or "Regions Bank" are missed.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py RF` through 2026-12-22. The returns of single days and years come from the same `yahoo-finance` series. They describe the past and test nothing.

- **Return and risk:** the stock returned 9.16% a year, at a volatility of 38.31%. Its Sharpe ratio over bills was 0.31 ± 0.15.
- **Largest loss:** 92.64%, from 2006-10-13 to 2009-02-04. It took 5,683 days to recover, more than 15 years.
- **Shape:** the skew is 1.19 and the kurtosis 51.63, against 3 for a normal distribution. The tail exponents are 2.11 ± 0.09 for losses and 2.05 ± 0.08 for gains. With an exponent near 2, the measured volatility is itself uncertain, and so is the Sharpe ratio.
- **Autocorrelation:** daily returns show almost none at lag 1 (−0.009, standard error 0.009). Absolute returns show much (0.425, 0.348 and 0.294 at lags 1, 5 and 21), so volatility clusters.
- **Calendar:** Wednesday has the highest daily mean (+0.116% ± 0.045%) and Monday the lowest (−0.027% ± 0.055%). November has the highest monthly mean (+0.150% ± 0.070%) and June the lowest (−0.020% ± 0.060%). These are the extremes of 17 means, so some large values are expected by chance.
- **Market conditions** (VIX and the 10-year less 2-year yield): the daily mean is +0.155% ± 0.040% in condition 1. In condition 4 it is −0.006% ± 0.078%, with a standard deviation of 3.49%.
- **Benchmarks:** the correlation with SPY is 0.552, with a beta of 1.27 ± 0.07. With AGG it is −0.081 and the beta −0.76 ± 0.28, so the stock tends to fall when bond prices rise. With GLD it is −0.067, and with BTC-USD 0.139.
- **Dependency graph:** the latest build has no usable edge. The build as of 2020-01-01 had one, from US consumer prices (`CPIAUCSL`) to `RF` at a lag of 3 months, with a positive sign.

**The largest moves.** "Not checked" means that this report read no source for that day. All but one are from the financial crisis.

| Date | RF | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2008-09-29 | −41.07% | −7.84% | Not checked. The market fell too |
| 2009-02-10 | −30.17% | −4.58% | Not checked. The market fell too |
| 2009-01-20 | −24.22% | −5.28% | The session of the results for 2008Q4 (`alpha-vantage-earnings`) |
| 2008-10-09 | −22.05% | −6.98% | Not checked. The market fell too |
| 2008-09-22 | −21.21% | −2.26% | Not checked |
| 2009-04-20 | −19.78% | −4.19% | The day before the session of the results for 2009Q1 |
| 2020-03-09 | −19.34% | −7.81% | Not checked. The market fell too |
| 2009-02-06 | +48.41% | +2.85% | Not checked |
| 2008-09-19 | +35.62% | +3.95% | Not checked |
| 2008-09-18 | +34.31% | +2.97% | Not checked |
| 2009-04-16 | +34.00% | +1.47% | Not checked |
| 2008-10-14 | +28.62% | −1.48% | Not checked |
| 2009-05-04 | +25.97% | +3.40% | Not checked |
| 2009-05-08 | +24.86% | +2.33% | The day after the results of the bank stress test |

**The financial crisis.** The close fell from $38.87 on 2006-10-13 to $2.50 on 2009-02-04. The filings give these events:

- In the fourth quarter of 2008 the company wrote off $6.0 billion of goodwill. It lost $5.6 billion that year, and $1.3 billion in 2009 (the 10-Ks of 2009 and 2010).
- On 2008-11-14 it sold $3.5 billion of preferred stock to the US Treasury (the 10-K of 2009). It bought this back in April 2012 (the 10-Q of 2012-05-03).
- On 2009-05-07 the Federal Reserve's stress test told it to raise $2.5 billion of common capital. On 2009-05-20 it issued 460 million shares at $4. It had 1,188 million shares at the end of June, so this one sale made more than a third of them (the 10-Q of 2009-08-05).
- The quarterly dividend fell from $0.38 to $0.10 in September 2008, and to $0.01 in June 2009. It stayed there until 2013 (`yahoo-finance`).

**Later stress.** Three times stand out:

- **2020:** the stock fell 52.5% from 2020-02-19 to 2020-03-23, against 33.7% for SPY. The company stopped share repurchases (the 10-Q of 2020-05-06), and lost $0.25 a share in the second quarter (the 10-Q of 2020-08-05).
- **March 2023:** it fell 18.1% from 2023-03-08 to 2023-03-15, against 2.4% for SPY. Other banks had failed after sudden losses of deposits (the 10-Q of 2023-05-05).
- **October 2023:** it fell 12.38% on 2023-10-20, its largest move on a results day since 2018. EPS was $0.08 below the consensus. The 10-Q of 2023-11-07 reports higher losses from check fraud.

**Results days.** The next largest since 2018 are +7.57% on 2020-04-17, +6.12% on 2025-07-18, −5.20% on 2022-01-20 and +4.86% on 2020-10-20.

**2026.** The stock closed at $27.10 on 2025-12-31 and at $24.17 on 2026-12-22. With dividends it returned −7.1%, against 8.0% for SPY. Its highest close was $32.40 on 2026-07-16, the day before its second-quarter results. Its lowest was $23.35 on 2026-12-15.

## 5. What drives it

Company facts here come from the 10-Q of 2026-11-09, unless the text names another source.

1. **Credit losses.** The company lost money in 2008 and 2009, when its loans went bad. The provision was $68 million in the third quarter of 2026, against $105 million a year before. The allowance fell to 1.61% of loans, from 1.76% at the end of 2025. The unemployment rate is the most important input to the company's loss models.
2. **Interest rates and deposits.** About half of the loans float with market rates, and most of the money comes from stable retail deposits. So income would naturally rise with rates. The company hedges this, and calls its position "mostly neutral" over the next 12 months. Longer-term rates still matter, because old fixed-rate loans renew at new rates.
3. **Losses on securities reach equity.** The accumulated other comprehensive loss grew from $1.5 billion at the end of 2025 to $3.2 billion on 2026-09-30. Of this, $1.3 billion came in the third quarter. Equity fell from $18.8 billion to $17.8 billion in that quarter (`sec-xbrl`). After the quarter, the company added $2.8 billion of swaps to reduce this exposure.
4. **The regional economy.** The branches are in the South, the Midwest and Texas. The 10-K names this concentration as a risk.
5. **Capital returned to holders.** The company bought back about 19 million shares for $555 million in the first nine months of 2026. The authorisation is $3.0 billion to the end of 2027. Shares outstanding fell 6.6% in two years, from 908,863,765 to 848,847,340 on 2026-11-06 (`sec-xbrl`). The common equity tier 1 ratio was 10.8%.
6. **Fear of bank runs.** In March 2023 the stock fell when other banks failed, although the company called its own deposits diversified and granular (the 10-Q of 2023-05-05). Views of its Wikipedia article reached 2,214 on 2023-03-14, against about 200 on a usual day.

**Literature.** Reviews that the project has:

- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it.
- [Share repurchases](../literature/share-repurchase-underreaction.md): stocks that announce buybacks have earned more over the next four years.
- [Industry information diffusion](../literature/industry-information-diffusion.md): news on large firms reaches others in their industry with a delay.
- [The hidden cost of index funds](../literature/index-premium-hidden-cost.md): prices move when a stock joins or leaves an index.
- [Betting against beta](../literature/betting-against-beta.md): stocks with a high beta have earned less than their risk suggests. The beta of `RF` is 1.27.

Papers with open issues and no review yet:

- **#910:** Lakonishok and Lee (2001) study whether insiders' trades predict returns.
- **#2387:** Bassett, Chosak, Driscoll and Zakrajšek (2014) study bank lending standards and the economy.

## 6. What the project knows

66 strategies have `RF` in their universe. None trades it alone, so no verdict below is about `RF` itself. Our data have `RF` in the S&P 100 only from 2008-12-02 to 2012-09-23. So the rules fall into three groups, which the column "Could hold `RF`" gives:

- **39 rules** test membership and start before `RF` left. They could hold it only up to September 2012.
- **12 rules** test membership and start in 2016 or later. They could never hold it.
- **15 emotion rules** don't test membership. They could trade it at any date from 2023.

The table gives the net results in `backtests/`, against equal weights in the same universe (1/N) where the record has them.

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Could hold `RF` | Verdict |
| --- | --- | ---: | ---: | ---: | --- | --- |
| `accruals-sp100` | 2009 | 21.9% | 1.01 | 0.79 | to September 2012 | candidate |
| `sp100-buyback-capex-discipline` | 2010 | 14.0% | 0.88 | 0.77 | to September 2012 | candidate |
| `sp100-gross-profitability-capex` | 2010 | 12.9% | 0.85 | 0.77 | to September 2012 | candidate |
| `share-count-shrink-sp100` | 2010 | 13.4% | 0.80 | 0.75 | to September 2012 | candidate |
| `quality-profit-safety-sp100` | 2009 | 17.0% | 0.79 | 0.79 | to September 2012 | candidate |
| `gross-profitability-sp100` | 2010 | 13.2% | 0.78 | 0.75 | to September 2012 | candidate |
| `sp100-attention` | 2016 | 15.4% | 0.78 | 0.74 | never | candidate |
| `insider-open-market-buyers` | 2008 | 13.0% | 0.69 | 0.82 | to September 2012 | candidate |
| `asset-growth-sp100` | 2010 | 13.0% | 0.68 | 0.75 | to September 2012 | candidate |
| `pead-sp100-sue` | 2011 | 12.3% | 0.68 | 0.80 | to September 2012 | candidate |
| `fund-breadth-top-fifth` | 2008 | 10.9% | 0.67 | 0.82 | to September 2012 | candidate |
| `sp100-post-split-drift` | 2009 | 9.8% | 0.67 | 0.80 | to September 2012 | candidate |
| `sp100-attention-spike-skip` | 2016 | 11.5% | 0.66 | 0.74 | never | candidate |
| `fund-copy-weighted-hashed` | 2008 | 8.8% | 0.63 | 0.81 | to September 2012 | candidate |
| `sp100-momentum-12-1` | 2009 | 13.3% | 0.63 | 0.79 | to September 2012 | candidate |
| `sp100-announcement-month` | 2009 | 11.6% | 0.61 | 0.79 | to September 2012 | candidate |
| `fund-copy-amended-hashed` | 2008 | 8.2% | 0.60 | 0.81 | to September 2012 | candidate |
| `fund-copy-amended-skilled` | 2008 | 8.1% | 0.59 | 0.81 | to September 2012 | candidate |
| `fund-copy-hashed` | 2008 | 8.1% | 0.59 | 0.81 | to September 2012 | candidate |
| `fund-copy-weighted-skilled` | 2008 | 8.2% | 0.58 | 0.82 | to September 2012 | candidate |
| `fund-copy-skilled` | 2008 | 8.0% | 0.58 | 0.81 | to September 2012 | candidate |
| `insider-buyers-in-uptrend` | 2008 | 9.6% | 0.56 | 0.82 | to September 2012 | candidate |
| `fund-copy-resized-skilled` | 2008 | 7.8% | 0.56 | 0.81 | to September 2012 | candidate |
| `fund-copy-resized-hashed` | 2008 | 7.4% | 0.53 | 0.81 | to September 2012 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.7% | 0.45 | 0.73 | to September 2012 | candidate |
| `emotion-sadness-tail-drop-21d` | 2023 | 20.3% | 1.01 | none | any date | **rejected** |
| `insider-copy-hashed` | 2008 | 17.1% | 0.80 | 0.82 | to September 2012 | **rejected** |
| `har-news-hold-vol-managed-open-wide` | 2024 | 12.7% | 0.78 | none | never | **rejected** |
| `graham-defensive-eight` | 2016 | 16.5% | 0.78 | 0.72 | never | **rejected** |
| `graham-defensive-count` | 2016 | 14.5% | 0.74 | 0.72 | never | **rejected** |
| `emotion-disgust-jump-21d` | 2023 | 13.8% | 0.69 | none | any date | **rejected** |
| `graham-record-yield-momentum` | 2016 | 10.4% | 0.59 | 0.72 | never | **rejected** |
| `emotion-sadness-jump-21d` | 2023 | 12.4% | 0.56 | none | any date | **rejected** |
| `emotion-surprise-jump-21d` | 2023 | 11.9% | 0.55 | none | any date | **rejected** |
| `insider-copy-purchases-hashed` | 2008 | 11.6% | 0.55 | 0.82 | to September 2012 | **rejected** |
| `insider-copy-opportunistic-hashed` | 2008 | 10.5% | 0.47 | 0.82 | to September 2012 | **rejected** |
| `emotion-anger-jump-5d` | 2023 | 10.7% | 0.46 | none | any date | **rejected** |
| `emotion-anger-jump-21d` | 2023 | 10.2% | 0.45 | none | any date | **rejected** |
| `emotion-fear-jump-21d` | 2023 | 10.4% | 0.45 | none | any date | **rejected** |
| `insider-copy-purchases-skilled` | 2008 | 9.4% | 0.44 | 0.82 | to September 2012 | **rejected** |
| `insider-net-buyers` | 2008 | 8.9% | 0.43 | 0.82 | to September 2012 | **rejected** |
| `emotion-sadness-jump-5d` | 2023 | 10.3% | 0.42 | none | any date | **rejected** |
| `insider-copy-opportunistic-skilled` | 2008 | 8.8% | 0.41 | 0.82 | to September 2012 | **rejected** |
| `har-news-hold-vol-managed-open` | 2024 | 8.1% | 0.40 | none | never | **rejected** |
| `har-hold-vol-managed-open` | 2024 | 8.0% | 0.40 | none | never | **rejected** |
| `insider-copy-skilled` | 2008 | 8.3% | 0.39 | 0.82 | to September 2012 | **rejected** |
| `sp100-calm-conditions` | 2008 | 5.8% | 0.38 | 0.81 | to September 2012 | **rejected** |
| `har-news-vol-managed-open` | 2024 | 7.7% | 0.37 | none | never | **rejected** |
| `har-vol-managed-open` | 2024 | 7.7% | 0.36 | none | never | **rejected** |
| `emotion-disgust-jump-5d` | 2023 | 8.5% | 0.34 | none | any date | **rejected** |
| `emotion-fear-jump-5d` | 2023 | 8.2% | 0.31 | none | any date | **rejected** |
| `emotion-surprise-jump-5d` | 2023 | 6.6% | 0.21 | none | any date | **rejected** |
| `sp100-gdelt-attention-exhaustion` | 2023 | 6.6% | 0.19 | none | never | **rejected** |
| `sp100-earnings-price-divergence` | 2010 | 2.7% | 0.18 | 0.78 | to September 2012 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.17 | 0.81 | to September 2012 | **rejected** |
| `pead-sp100-next-announcement` | 2011 | −0.4% | 0.03 | 0.80 | to September 2012 | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.05 | 0.72 | never | **rejected** |
| `lazy-prices-sp100` | 2009 | 0.2% | −0.23 | 0.80 | to September 2012 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.7% | −0.32 | none | to September 2012 | **rejected** |
| `emotion-anticipation-jump-21d` | 2023 | −19.1% | −1.78 | none | any date | **rejected** |
| `emotion-joy-jump-21d` | 2023 | −19.3% | −1.78 | none | any date | **rejected** |
| `emotion-joy-jump-5d` | 2023 | −26.1% | −2.27 | none | any date | **rejected** |
| `emotion-anticipation-jump-5d` | 2023 | −26.3% | −2.30 | none | any date | **rejected** |
| `sp100-weekly-reversal` | 2008 | −45.3% | −3.72 | none | to September 2012 | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | to September 2012 | **rejected** |
| `sp100-post-inclusion-fade` | 1962 | 4.6% | none | none | to September 2012 | **rejected** |

- **The results-day rules** (`pead-sp100-sue`, `pead-sp100-next-announcement`) read releases from `sec-edgar`. `RF` has none before 2018, so these rules never saw one while it was a member.
- **The rules on funds' positions** (`fund-copy-*`, `fund-breadth-top-fifth`) read Form 13F data that start in 2013. So they too had no input for `RF` while it was a member.
- **The emotion rules** need a jump in an emotion. `RF` had 31 mentions on 22 days this quarter, so one article can make a jump. The rules that short a stock after joy or anticipation made large losses.
- **Liquidity:** `RF` was the ticker that limited the size of `asset-growth-sp100` in 2010 and 2011, and of `sp100-momentum-12-1` in 2012 (`papers/order-book-depth/results.jsonl`).
- **Emotions:** `papers/market-psychology` counts 25 to 42 jumps in each emotion for `RF`.

**Earlier draws.** No earlier draw names `RF`. `draw-1223135833`, this one, is its first research draw. The nearest reports are `BNY` ([BNY Mellon](BNY.md)), a custody bank with small loan losses, and `SCHW` ([Charles Schwab](SCHW.md)), a broker and bank.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-22. In unattended mode, this report read only the project's datasets, so it gives the events that they hold. The returns come from `scripts/ticker_news.py`, against SPY.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-16 | Results for the quarter to 2026-09-30 (8-K Item 2.02, accepted 10:01 UTC) | Before the open | +0.51% | +1.62% |
| 2026-10-20 | No event in our data | — | +2.39% | +2.05% |
| 2026-11-02 | A board committee asked the court to dismiss *Brewer v. Turner* (the 10-Q) | The 10-Q gives the date and no time | +1.40% | +1.88% |
| 2026-11-09 | The 10-Q for the quarter (accepted 15:05 UTC) | During the session | +2.19% | −0.18% |
| 2026-11-20 | No event in our data. The market fell too | — | −2.56% | +1.08% |
| 2026-11-23 | No event in our data. The market rose too | — | +2.44% | −2.26% |
| 2026-12-01 | First day without the dividend of $0.30 (`yahoo-finance`) | Known before | −1.37% | −2.21% |
| 2026-12-10 | No event in our data. The market fell too | — | −3.03% | −0.09% |
| 2026-12-11 | No event in our data | — | −2.40% | −2.65% |
| 2026-12-15 | No event in our data | — | −2.42% | −1.15% |

- **The results.** Adjusted EPS was $0.73, against a consensus of $0.67 (`alpha-vantage-earnings`). It was the third quarter in a row above the consensus, after a result $0.04 below it in January. The ratio of net charge-offs to loans fell by 0.13 points from the quarter before (the 10-Q).
- **The lawsuit.** The committee's motion of 2026-11-02 is pending (the 10-Q). For all cases, the company calls its reasonably possible losses above accruals "immaterial".
- **Repurchases** went on: about 1.2 million shares for $33 million from 2026-10-01 to 2026-11-06 (the 10-Q).
- **Insiders** made no purchase, and only one sale, of $14.
- **The stock** closed at $26.88 on 2026-09-30 and at $24.17 on 2026-12-22. With dividends it lost 9.1%, against 4.1% for SPY. Its highest close of the quarter was $29.03 on 2026-11-04, and its lowest $23.35 on 2026-12-15. No event in our data explains the fall from November.

**News and emotions.** Our copy of `gdelt` runs to 2026-12-07, so it misses the last two weeks.

- It gives 31 mentions on 22 days. The quarter before had 43, and 2025Q4 had 66.
- The share is 0.1 mentions per 10,000 articles, as in most quarters since the start of 2025.
- The busiest day was 2026-10-16, the day of the results, with 6 mentions. The next was 2026-10-22 with 3, and our data have no event on that day.
- Sadness was 7.35 words per 1,000 words, against 5.08 in the quarter before. Anticipation was 2.75, against 0.98. With 31 mentions, a few articles decide these numbers.

### Ahead

Known events from 2026-12-23 to the end of 2027Q1 (2027-03-31). Where the text says "probably", the date is a pattern of the store's past dates, not an announcement.

- **Results for 2026Q4:** the last three fourth-quarter releases came on 2024-01-19, 2025-01-17 and 2026-01-16, each a Friday before the open (`sec-edgar`). So the next will probably come in mid-January 2027.
- **The 10-K for 2026:** the last three came on 2024-02-23, 2025-02-21 and 2026-02-24. So the next will probably come in late February.
- **Dividend:** the last two first-quarter dividends left the price on 2025-03-03 and 2026-03-02 (`yahoo-finance`). So the next will probably do so in early March.
- **Capital rules:** the stress capital buffer stays at its floor of 2.5% through the third quarter of 2027 (the 10-Q).
- **The lawsuit:** the court has still to decide on the motion of 2026-11-02, as far as our data show. This report found no date for it.

**Company risk.** This report found no announced split, merger or spin-off in our data, and no sign of a delisting risk.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`. One company gives too few events to test, so each idea uses many stocks.

- **Hold stocks that have just left the S&P 100.** Buy each registered stock when `index-history` first shows that it left, and hold it for 12 months, in equal shares. Funds that follow the index must sell, which may push the price too low. `RF` left in September 2012 and returned 40.2% in 2013, against 32.3% for SPY. That is one case seen after the fact. Source: [the hidden cost of index funds](../literature/index-premium-hidden-cost.md). Refuted if the net Sharpe ratio is not above that of 1/N in the same universe, or if the DSR is under 0.95. The test must also count the leavers that have no prices here. `data_through: 2026-12-22`.
- **Hold large banks while lending standards ease.** Use `BAC`, `C`, `COF`, `JPM`, `RF`, `USB` and `WFC`, in equal shares. Hold them while the Federal Reserve's survey (`DRTSCILM`) shows a smaller net share of banks that tighten than a quarter before. Hold bills at other times. Easier standards may come before lower loan losses, or may only follow good times. Source: Bassett, Chosak, Driscoll and Zakrajšek (2014, #2387). Refuted if the net Sharpe ratio is not above that of the same banks held all the time, or if the DSR is under 0.95. `data_through: 2026-12-22`.
- **Buy when insiders buy after bad results.** Find a stock whose EPS is below the consensus, and an insider who buys on the open market within 10 sessions. Hold the stock for 63 sessions. A director of `RF` did this in April 2024. Insiders may know that the bad quarter was an exception. Source: Lakonishok and Lee (2001, #910), and #3380 for the consensus surprise. It is a trial in the family of `insider-net-buyers`. Refuted if its net Sharpe ratio is not above the 0.69 of `insider-open-market-buyers`, or if the DSR is under 0.95. `data_through: 2026-12-22`.
