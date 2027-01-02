---
ticker: AGN
written: 2027-01-01T03:45:00Z
quarter: 2027Q1
data_through: 2020-05-08
driver: ""
summary: >-
  Allergan plc was a large drug company that grew through acquisitions, and was called Actavis
  until June 2015. AbbVie took it over on 2020-05-08, so nobody can trade this ticker now. The
  stock lost almost two thirds of its value from 2015 to 2019, while the market rose by half, and
  the takeover returned only part of that loss.
sources:
  - https://data.sec.gov/submissions/CIK0001578845.json
  - https://data.sec.gov/api/xbrl/companyfacts/CIK0001578845.json
  - https://data.sec.gov/api/xbrl/companyfacts/CIK0001551152.json
  - https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - "Allergan plc, annual reports on Form 10-K filed 2014-02-25 and 2015-02-18 (the table of the largest customers, as the project's copy of the text gives it)"
  - "Dataset yahoo-finance, symbol XLV (a fund of US health care stocks; the registry has no ticker for it)"
---

## 1. What it is

`AGN` was the ordinary share of **Allergan plc** (SEC CIK 1578845). It traded on the NYSE in US dollars.

**It cannot be traded now.** AbbVie took the company over on 2020-05-08, the day of the last bar. The registry keeps `AGN` so that a test on the S&P 100 can hold the members that left the market.

**One series, three names.** The bars start in 1999, but this company registered with the SEC only in 2013.

| From | Name | Symbol on Form 4 | CIK |
| --- | --- | --- | --- |
| 2008 or earlier | Watson Pharmaceuticals | `WPI` | 884629 |
| By March 2013 | Actavis, Inc. | `ACT` | 884629 |
| October 2013 | Actavis plc | `ACT` | 1578845 |
| 2015-06-15 | Allergan plc | `AGN` | 1578845 |

**Another company had the symbol `AGN` before.** In 2013 and 2014, Allergan, Inc. (CIK 850693) filed its Form 4s under it. The prices here before 2015 are those of Actavis and Watson, not those of Allergan, Inc.

**It grew by buying companies, and paid in shares.**

- The share count rose from 174.4 million in April 2014 to 264.3 million in July 2014. An 8-K of 2014-07-02 reports a completed acquisition.
- It rose again, from 266.3 million in February 2015 to 392.4 million in May 2015. An 8-K of 2015-03-18 reports another.
- Total assets went from $22.7 billion at the end of 2013 to $135.6 billion at the end of 2015.
- It then shrank. The share count fell from 396.0 million in August 2016 to 335.2 million in February 2017, so it bought back about 61 million shares. An 8-K of 2016-08-04 reports a completed acquisition or sale.

| Year, USD million | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Revenue, as last restated | 2,603 | 4,677 | 12,688 | 14,571 | 15,941 | 15,787 | 16,089 |
| Operating income | −369 | −2,567 | −3,131 | −1,826 | −5,921 | −6,248 | −4,445 |
| Income before tax | −623 | −2,998 | −4,548 | −2,832 | −10,386 | −6,857 | −5,119 |
| Net income | −750 | −1,631 | 3,915 | 14,973 | −4,126 | −5,096 | −5,271 |
| Operating cash flow | 1,214 | 2,243 | 4,606 | 1,446 | 6,079 | 5,640 | 7,239 |
| Total assets | 22,726 | 52,758 | 135,583 | 128,986 | 118,342 | 101,788 | 94,699 |
| Equity | 9,532 | 28,331 | 76,591 | 76,193 | 73,821 | 65,114 | 58,174 |

The table comes from the company's XBRL facts. The company restated revenue for 2013 to 2015 downwards, when it took out a part of its business. It first gave $8,678 million for 2013 and $15,071 million for 2015.

**The takeover.** This run read no filing text, so the terms below are our estimate, not the contract's.

- **About 0.87 of an AbbVie share.** AbbVie's count rose from 1,476.7 million on 2020-04-30 to 1,764.8 million on 2020-07-28. The rise is 0.874 for each of the 329.8 million `AGN` shares. It can include a few shares issued for other reasons.
- **About $120 in cash.** The last close was $193.02, and 0.874 of an AbbVie share was then worth $73.34. We take the rest as cash, which assumes that no gap was left on the last day.
- **About $63.7 billion in total,** at the last close. Equity was $58.0 billion on 2020-03-31, so the price was about 1.1 times book value.

**Trading it.**

- **Payouts.** It paid $0.70 each quarter in 2017, $0.72 in 2018 and $0.74 from 2019.
- **Liquidity.** The median value traded was about $517 million a day in the last 252 bars, or about 3.0 million shares.
- **Costs.** `registry/tickers/AGN.yaml` gives a quoted spread of 4.19 basis points from 2013, from the SEC's market data. Before 2013 the harness estimates a spread from daily highs, lows and closes ([Abdi and Ranaldo](../literature/abdi-ranaldo-chl-spread.md)).
- **Tax.** `open_familyoffice/costs/tax.py` treats the shares as an ordinary US-listed stock. The US rules tax a gain held for 365 days or less as income. The UK rules tax net gains above GBP 3,000 a year at the gains rate. The Australian rules halve a gain held for at least 12 months. The New Zealand rules tax every gain as income. This report did not check how each country taxes the cash and the shares of the takeover.

## 2. Who runs it

Nobody runs `AGN` now. These people ran it from 2013 to 2020. Their titles and trades come from the SEC's Form 4 data sets. The dates of officer changes come from 8-K Item 5.02 in EDGAR's index. This run was unattended and read no proxy statement and no text of an 8-K. So it gives no biographies and no pay, and it did not check for lawsuits or enforcement.

- **Brent L. Saunders, chief executive, and later chairman.** The first Form 4 with the title is of 2014-07-03. An 8-K of the same day reports both a completed acquisition and an officer change. Saunders has no earlier Form 4 for this company. The title includes "Chairman" from 2017-04-04.
  - Saunders bought about 16,000 shares for about $2.8 million, from August 2015 to March 2019. The prices went from $301.94 down to $142.18.
  - The filings show no sale on the market. Saunders held 229,189 shares directly before the takeover.
- **Matthew M. Walsh, the last chief financial officer.** An 8-K of 2018-02-05 reports an officer change, and Walsh's first Form 4 is of 2018-02-21. Walsh bought 4,000 shares in 2018, at an average of $158.21, and sold none.
- **Maria Teresa Hilado, chief financial officer before Walsh.** An 8-K of 2014-11-12 reports an officer change, and Hilado's first Form 4 is of 2014-12-10. Hilado bought 2,978 shares from 2016 to 2018, at an average of $204.51, and sold none.
- **Paul Bisaro, the chief executive before Saunders.** Bisaro was president and chief executive of Watson by March 2008. The filings call Bisaro executive chairman from July 2014 to February 2017, and then a director until 2018. Bisaro bought 1,000 shares at $297.42 in August 2015, and sold 70,000 at $246.68 on 2017-03-02.

**The insiders bought all the way down.** From August 2015 to March 2019, insiders bought 49,904 shares for $8.9 million, at an average of $179. These purchases are small for a company worth tens of billions of dollars. The stock reached its low of 2019-06-17 three months after the last one.

**They sold before the rise.** From November to December 2013, they sold 421,147 shares for $66.9 million, at about $159. The price was above $300 in 2015.

**Hindsight.** This account knows how the price moved after each trade. Some sales can follow a vesting date or an option's exercise, and this run did not separate them. It describes these people, and shows no edge.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `alpha-vantage-prices` | 5,163 daily bars from 1999-11-01 | No terms of the takeover |
| `sec-edgar` | 47 times of filings and name changes from 2013 | No text, and nothing from before 2013 |
| `sec-xbrl` | The accounts from 2011 | Gaps in debt, and a wrong yearly dividend |
| `sec-insiders` | Form 4 trades from November 2013 | No trade of Watson or Actavis, Inc. |
| `index-history` | S&P 100 member from 2016-08-16 to 2020-05-13 | The dates of edits to a page, not of the index |
| `gdelt` | Mentions of the name in 2026 and 2027 | Nothing from the company's life |

- **Another company's payouts.** The series holds six payouts of $0.05 from August 2013 to November 2014. XBRL gives this company no dividend before 2017. Allergan, Inc. had the symbol then, so the payouts are probably that company's. They add about 0.19% in total to the adjusted close. #5181 covers this.
- **A Form 25 that is not the end.** `sec-edgar` has a Form 25-NSE of 2018-03-01, and the shares traded for two more years. It was probably for another security of the company. A rule that sells at the first Form 25 would leave too early. The last one is of 2020-05-11.
- **The yearly dividend is a quarter's.** `sec-xbrl` gives $0.70, $0.72 and $0.74 a share for 2017 to 2019. The payouts in those years sum to $2.80, $2.88 and $2.96. #4453 tracks this.
- **Long-term debt has holes.** There is no value from July 2016 to September 2018. The values of 2014 and 2015 are also doubtful: $8.3 billion at the end of 2015, against total liabilities of $59.0 billion.
- **Membership starts late.** `index-history` first has `AGN` in August 2016. The company was already worth more than $100 billion in 2015. The dataset has no series for `ACT`, so it does not show if an earlier membership is missing.
- **The fundamentals are as filed.** A restated year keeps its first value and each later one, with the date of each.
- **No gap.** The longest gap between bars is 7 days, in September 2001. The last bar has volume, so no stale bar follows the end.

**Survivorship:** `AGN` is here because the basket `sp100` includes departed members. `registry/README.md` lists 16 others that are still missing.

Better sources to consider:

| Dataset | Provider | Access | What it adds | Impact |
| --- | --- | --- | --- | --- |
| Text of 8-Ks and merger proxy statements | SEC EDGAR | free | The terms of each deal, and why one ended in 2016 | high |
| Membership dates of the S&P 100 | S&P Dow Jones Indices | paid | The true dates, and the years as `ACT` | medium |
| Filings of Watson and Actavis, Inc. | SEC EDGAR, CIK 884629 | free | Results days and insiders' trades before October 2013 | medium |

## 4. How it behaves

- **Return and risk.** The stock returned 9.17% a year with dividends, with a volatility of 32.76%. The Sharpe ratio over bills is 0.38 ± 0.22. It turned $1.00 into $6.05, and `SPY` turned it into $3.16.
- **Most of that came in one period.** From March 2009 to July 2015 it rose about thirteenfold. From then to June 2019 it fell 64.5%, while `SPY` gained 49.0%.
- **Largest loss.** It lost 73.29% from 2000-09-07 to 2002-07-23, and needed 3,265 days to recover. The second large fall was 64.5%, from 2015-07-28 to 2019-06-17. It never recovered from that one.
- **Shape.** The skew is −1.12 and the kurtosis is 39.80, against 3 for a normal distribution. The tail exponents are 2.58 ± 0.16 for losses and 2.44 ± 0.15 for gains. So a few days hold much of the risk.
- **Days that follow each other.** The autocorrelation at one day is 0.013, against a standard error of 0.014. Absolute returns have 0.186 at one day and 0.108 at 21 days, so wild periods last.

**Against the market and health care stocks.** The phases were chosen after the fact, from the chart. XLV is a fund of US health care stocks.

| Phase | From | To | `AGN` | XLV | `SPY` |
| --- | --- | --- | ---: | ---: | ---: |
| First rise | 1999-11-01 | 2000-09-07 | +105.8% | +4.1% | +12.1% |
| Largest fall | 2000-09-07 | 2002-07-23 | −73.3% | −24.1% | −45.7% |
| Recovery | 2002-07-23 | 2004-04-28 | +129.2% | +43.6% | +45.3% |
| Slow years and the crisis | 2004-04-28 | 2009-03-09 | −38.1% | −24.2% | −33.7% |
| Growth as Watson and Actavis | 2009-03-09 | 2013-10-01 | +449.6% | +157.2% | +174.7% |
| Large acquisitions | 2013-10-01 | 2015-07-28 | +134.3% | +52.3% | +27.9% |
| Before the Pfizer deal | 2015-07-28 | 2015-11-20 | −8.0% | −5.7% | +0.5% |
| Pfizer deal | 2015-11-20 | 2016-04-04 | −11.2% | −2.2% | −0.4% |
| The day before it ended | 2016-04-04 | 2016-04-05 | −14.8% | −1.3% | −1.0% |
| Alone again | 2016-04-05 | 2019-06-17 | −49.0% | +40.3% | +50.3% |
| The week before AbbVie | 2019-06-17 | 2019-06-24 | +12.0% | +2.2% | +2.0% |
| First day of the AbbVie deal | 2019-06-24 | 2019-06-25 | +25.4% | −0.4% | −1.0% |
| AbbVie deal | 2019-06-25 | 2020-05-08 | +20.8% | +9.2% | +2.1% |

**The largest moves were the company's own.** `SPY` explains little of them:

| Session | Return | Less SPY |
| --- | ---: | ---: |
| 2001-11-13 | −39.47% | −41.72% |
| 2019-06-25 | +25.36% | +26.34% |
| 2000-09-13 | −20.47% | −20.74% |
| 2004-06-28 | −14.87% | −14.52% |
| 2016-04-05 | −14.77% | −13.77% |

Our data gives no cause for the moves of 2000, 2001 and 2004. They come before the first filing in our copy.

- **The fall of 2020-03-16 was different.** `AGN` lost 10.42% on a day when `SPY` lost 10.94%. It was then tied to a deal.
- **Calendar.** Thursday has a mean of 0.156% ± 0.065%, and Friday 0.138% ± 0.055%. Both are above two standard errors. With 17 weekdays and months tested, about one such result is expected by chance. No month is above two.
- **Market conditions.** The mean is 0.108% ± 0.039% in condition 1, which holds on 48.4% of days. The other three are within one standard error of zero.
- **Other assets.** The correlation with `SPY` is 0.398, and the beta is 0.66 ± 0.03. The correlation is −0.021 with `AGG`, −0.005 with `GLD` and 0.079 with `BTC-USD`.
- **Dependency graph.** The latest build has no usable edge for `AGN`.

## 5. What drives it

- **Acquisitions.** [Fuller, Netter and Stegemoller](../literature/serial-acquirers-returns.md) study companies that buy often. They find that the buyer gains when the target is private, and loses about 1% when it is public. Here the stock rose through 2014 and 2015 as the company bought, and then fell for four years.
- **Growth in assets.** [Cooper, Gulen and Schill](../literature/asset-growth-cross-section-returns.md) find that companies whose assets grow fast earn low returns later. Assets grew 132% in 2014 and 157% in 2015, and the long fall followed. This is one case that fits the claim, not a test of it. The stock also rose 53% in 2014, the year of the first large growth.
- **Charges that take no cash.** The company lost money before tax in every year from 2013 to 2019, and its operations brought in cash in every one. In 2019, it lost $5.1 billion before tax and took in $7.2 billion of cash. So its income says little about its cash. The XBRL fields that we keep don't name the charges.
- **A profit that was not from the business.** In 2016, net income was +$15.0 billion, and income before tax was −$2.8 billion. A rule that reads only net income would see a return on assets of 11.6%, and a good company.
- **Fewer shares did not help.** Diluted shares fell 13% in 2017, after the purchases of late 2016. [Ikenberry, Lakonishok and Vermaelen](../literature/share-repurchase-underreaction.md) find gains after such purchases. Here the stock fell 21% in 2017 and 17% in 2018.
- **Large customers.** In 2014, AmerisourceBergen was 28% of revenue, McKesson 21% and Cardinal 13%. So three wholesalers took more than half of sales.
- **Competition from generic drugs.** [Grabowski and Vernon](../literature/pharma-generic-entry-competition.md) show how fast a brand loses sales when its patent ends. Our data has no sales by product, so this report can't measure that here.
- **Results days.** On its 26 quarterly results days from October 2013, the stock moved 2.8% on average against `SPY`, up or down. On all days it moved 1.1%. The worst were 2018-10-30 (−9.04% less `SPY`) and 2019-01-29 (−8.42%).
- **Then the buyer's share price.** The daily correlation with `PFE` went from 0.57 in the year before the Pfizer deal to 0.87 during it. The correlation with `ABBV` went from 0.33 in the year before the second deal to 0.87 during it.

**The gap to AbbVie's offer.** This uses our estimate of 0.874 of a share and $119.68 in cash:

| Close | `AGN` | Offer value | Gap |
| --- | ---: | ---: | ---: |
| 2019-06-24, the last before the news | $129.57 | $188.21 | +45.3% |
| 2019-06-25, the first after it | $162.43 | $177.07 | +9.0% |
| 2019-08-30 | $159.72 | $177.10 | +10.9% |
| 2019-12-31 | $191.17 | $197.02 | +3.1% |
| 2020-02-19 | $198.81 | $201.91 | +1.6% |
| 2020-03-16 | $164.70 | $184.56 | +12.1% |
| 2020-04-30 | $187.34 | $191.48 | +2.2% |
| 2020-05-07 | $192.99 | $193.25 | +0.1% |

- **The first row knows the terms, and the market did not.** Most of the gain came at the open, at $168.39, where a rule that waits for the news can't get it.
- **The gap opened when the market fell.** It went from 1.6% to 12.1% in four weeks of 2020. [Mitchell and Pulvino](../literature/merger-arbitrage-risk.md) find this pattern: deals look safe until the market falls sharply.
- **The two deals ended in opposite ways.** The holder of `AGN` lost 24.3% from the last close before the Pfizer deal to the day before it was called off.

## 6. What the project knows

No strategy trades `AGN` alone, so no verdict below is about Allergan itself. Each strategy lists it in its universe, through the basket `sp100` or a list of tickers. A rule that needs membership could hold it only from 2016-08-16. From then to the end it lost 19.3%, and `SPY` gained 44.4%. We didn't replay any strategy's trades in `AGN`.

- **Candidate:** `accruals-sp100`, `asset-growth-sp100`, `financial-comps-sp100`, `gross-profitability-sp100`, `gross-profitability-sp100-full-cost`, `quality-profit-safety-sp100`, `share-count-shrink-sp100`, `sp100-announcement-month`, `sp100-buyback-capex-discipline`, `sp100-gross-profitability-capex`, `sp100-momentum-12-1` and `sp100-post-split-drift`.
- **Rejected:** `graham-defensive`, `graham-defensive-count`, `graham-defensive-eight`, `graham-record-yield-momentum`, `greenwald-epv-sp100`, `pead-sp100-next-announcement`, `pead-sp100-sue`, `piotroski-f-score-sp100`, `piotroski-f-score-long-short-sp100`, `piotroski-f-score-5-vs-4-long-short-sp100`, `sp100-calm-conditions`, `sp100-earnings-price-divergence`, `sp100-post-inclusion-fade` and `sp100-weekly-reversal`.

**Three rules can read this company wrongly:**

- `quality-profit-safety-sp100` ranks net income over assets. The 2016 value is high for the reason in section 5.
- `accruals-sp100` ranks cash from operations less net income. A large charge that takes no cash makes the score high, and so the company looks good in 2017 to 2019.
- `asset-growth-sp100` and `share-count-shrink-sp100` prefer companies that shrink. Its assets fell in each year from 2016, and its price fell until 2019.

**Portfolios.** These hold at least one of the strategies above:

- **Paper trade:** `fourteen-sources-past-risk`, `fourteen-sources-serve-first` and `fifteen-sources-new-listings`.
- **Candidate:** `eight-sources-equal-risk`, `eight-sources-futures-trend`, `eight-sources-monthly-risk`, `eight-sources-past-risk`, `eight-sources-three-releases`, `eight-sources-traded-bonds`, `equities-daily-four-rules-hrp`, `equities-quarterly-invvol`, `bonds-daily-curve-carry-two-equity-rules-hrp` and `crypto-monthly-paper-trades-hrp`.
- **Rejected:** `all-kinds-climbed-pool`.

**Insider buying on the S&P 100 was rejected.** `insider-net-buyers` tests it on the members that are still listed, so it never read the purchases of section 2.

**No strategy in the registry trades announced mergers.** The review of Mitchell and Pulvino is there, but no rule uses it.

**Earlier draws.** No earlier draw in `registry/draws/` names `AGN`, and this is its first report. The report on [ABBV](ABBV.md) covers the buyer. The reports on [COV](COV.md), [RTN](RTN.md), [WAG](WAG.md) and [AVP](AVP.md) cover other S&P 100 members that left the market.

## 7. This quarter

### The quarter's news

`AGN` stopped trading in 2020. So no event of 2027Q1 can move the series. These are the events of its last years. The times are EDGAR's acceptance times in New York, where our copy has them, and the returns are from `scripts/ticker_news.py`. We have the item numbers of the 8-Ks and not their text.

| Session | Event | Return | Less SPY |
| --- | --- | ---: | ---: |
| 2015-11-23 | Pfizer deal: 8-K Item 7.01 on this day, and Item 1.01 on the next | −3.44% | −3.32% |
| 2016-04-06 | The deal ends: 8-K Item 1.02 | +3.46% | +2.37% |
| 2016-08-08 | 8-K Item 2.02, second-quarter results, 07:15, before the open | −2.18% | −2.12% |
| 2018-02-06 | 8-K Item 2.02, fourth-quarter results, 07:15, before the open | +2.02% | +0.05% |
| 2019-06-25 | AbbVie deal: 8-K Item 1.01 | +25.36% | +26.34% |
| 2020-05-08 | The last session | +0.02% | −1.64% |
| none | 8-K Items 2.01, 3.01 and 5.01, 2020-05-08 17:19, after the close | none | none |

- **The price fell the day before the Pfizer deal ended.** The 8-K is of 2016-04-06, and the fall of 14.77% came on 2016-04-05. So the market had news that the 8-K does not date.
- **Pfizer's name is not in our EDGAR copy.** It comes from a headline that [a review on language models](../literature/gpt-sentiment-lookahead.md) quotes: "Pfizer to buy Allergan in 160 billion deal".
- **The holders voted on the AbbVie deal in October 2019.** An 8-K of 2019-10-15 has Item 5.07, a vote of shareholders.
- **Sentiment.** `gdelt` counts 30 mentions of the name on 12 days of 2026Q4, and 2 on the first day of 2027Q1. That is 0.6 for each 10,000 articles in 2026Q4. They come more than six years after the last bar, so they are about the brand or its owner, and not about this stock.

### Ahead

No market event can change the series from here to 2027-06-30. The company filed Form 15, which ends its duty to report, on 2020-05-21.

- **The old bars can still change,** if Alpha Vantage changes them or #5181 removes the payouts.
- **The next report** should read the merger proxy statement of 2019-09-16 and the 8-Ks of 2015-11-23 and 2016-04-06, if it runs with web access. They give the real terms of both deals.

## 8. Ideas

**Hindsight.** Each idea comes from the full history to 2020-05-08, and none is evidence of an edge. One stock can't test any of them, so each needs the basket `sp100` or a wider one.

- **Rank quality on income before tax.** Use the rule of `quality-profit-safety-sp100`, but divide income before tax by assets, so that a one-time gain after tax can't raise the rank. Source: section 5, the year 2016. It is a new trial in that strategy's family. Refuted if its net Sharpe ratio is not above that of the first rule. `data_through: 2020-05-08`.
- **Drop the companies that shrink after large acquisitions.** Use the rule of `asset-growth-sp100`, but leave out a company whose assets more than doubled in one of the last five years. Source: [Cooper, Gulen and Schill](../literature/asset-growth-cross-section-returns.md), and section 6. It is a new trial in that strategy's family. Refuted if its net Sharpe ratio is not above that of the first rule. `data_through: 2020-05-08`.
- **Buy the gap of pending deals only after the market falls.** Hold the target, and sell the buyer's shares short in the deal's ratio, only while `SPY` is 15% or more below its high. Source: [Mitchell and Pulvino](../literature/merger-arbitrage-risk.md), and the gap of 2020-03-16. It needs each deal's terms from the filings. Refuted if the return, counting the deals that failed, is not above that of holding every deal by two standard errors. `data_through: 2020-05-08`.
- **Follow several insiders who buy after a large fall.** Buy when three or more insiders buy within 60 days, and the price is 40% or more below its high. Hold for 250 sessions. Source: section 2, where six insiders bought from December 2017 to March 2018, and the price was lower a year later. So this case speaks against the idea. Refuted if the return over the basket, net of costs, is not above zero by two standard errors. `data_through: 2020-05-08`.
