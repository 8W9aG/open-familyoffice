---
ticker: MRK
written: 2026-12-25T19:59:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  The common stock of Merck & Co., a drug company that earned about half of its 2025 sales from one
  cancer medicine, Keytruda, whose main US patent expires in December 2028. The stock reached its
  highest price in August 2026 and is about a tenth below it. Our copy of its filings and insiders'
  trades before November 2009 belongs to another company, Schering-Plough.
sources:
  - "Registry dataset yahoo-finance, series MRK (daily bars, dividends and splits, 1962-01-02 to 2026-12-24), and series SPY, LLY, PFE, JNJ, BMY and ABBV"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-09-30 of CIK 310158, accepted 2026-11-04 (accession 0000310158-26-000248): the cover, MD&A, Notes 2 and 8, and Part II"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-06-30 of CIK 310158, accepted 2026-08-07 (accession 0000310158-26-000212): the cover"
  - "Registry dataset sec-text, the 10-K for 2025 of CIK 310158, accepted 2026-02-24 (accession 0000310158-26-000063): Items 1, 1A, 5 and 7, executive officers and the signatures"
  - "Registry dataset sec-text, the 10-K for 2024 of CIK 310158, accepted 2025-02-25 (accession 0001628280-25-007732): Gardasil in China"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2024-06-30 of CIK 310158, accepted 2024-08-05 (accession 0001628280-24-034715): Gardasil in China"
  - "Registry dataset sec-text, the 10-K for 2023 of CIK 310158, accepted 2024-02-26 (accession 0001628280-24-006850): Prometheus and Daiichi Sankyo"
  - "Registry dataset sec-text, the 10-K for 2021 of CIK 310158, accepted 2022-02-25 (accession 0000310158-22-000003): executive officers and the Organon spin-off"
  - "Registry dataset sec-text, the 10-K for 2020 of CIK 310158, accepted 2021-02-25 (accession 0000310158-21-000004): the change of chief executive"
  - "Registry dataset sec-text, the 10-K for 2016 of CIK 310158, accepted 2017-02-28 (accession 0000310158-17-000010): executive officers"
  - "Registry dataset sec-text, the 10-K for 2009 of CIK 310158, accepted 2010-03-01 (accession 0000950123-10-018679): the merger, Vioxx and the SEAS trial"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2009-03-31 of CIK 310158, then Schering-Plough, accepted 2009-05-01 (accession 0000950123-09-007740): the merger agreement"
  - "Registry dataset sec-text, the 10-Q of Bristol-Myers Squibb (CIK 14272), accepted 2016-10-27 (accession 0000014272-16-000491): CheckMate-026"
  - "Registry dataset sec-text, the 10-K for 2021 of Pfizer (CIK 78003), accepted 2022-02-24 (accession 0000078003-22-000027): Merck KGaA"
  - "Registry dataset sec-edgar, series 310158 (filing events, 2009-10-29 to 2026-10-29)"
  - "Registry dataset sec-insiders, series 310158 (Form 4 daily sums, 2006-01-04 to 2026-11-16)"
  - "Registry dataset sec-insider-owners, series 310158 (Form 4 trades by owner)"
  - "Registry dataset sec-xbrl, series 310158.* (revenue, net_income, eps_diluted, eps_diluted_q, operating_cash_flow, equity, long_term_debt, short_term_debt, cash, dividends_per_share, shares_outstanding)"
  - "Registry dataset alpha-vantage-earnings, series MRK"
  - "Registry dataset index-history, series sp100.MRK"
  - "Registry dataset gdelt, series MRK@hourly and _all@hourly"
  - registry/tickers/MRK.yaml
  - "backtests/*.json for the units in section 6"
  - docs/literature/loss-of-market-exclusivity-investment.md
  - docs/literature/pharma-generic-entry-competition.md
  - docs/literature/biopharmaceutical-investment-returns.md
  - docs/literature/biopharma-news-event-study.md
  - docs/literature/misvaluing-innovation.md
  - docs/literature/rd-stock-valuation.md
  - docs/literature/post-earnings-drift.md
  - docs/literature/earnings-announcement-premium.md
  - docs/literature/spinoff-returns.md
  - docs/literature/biopharmcatalyst.md
---

## 1. What it is

`MRK` is the common stock of Merck & Co., Inc. (SEC CIK 310158), with its head office in Rahway, New Jersey. It trades on the NYSE in US dollars (`registry/tickers/MRK.yaml`). The 10-Q gives 2,465,245,688 shares on 2026-10-31. At the close of $138.86 on 2026-12-24, that count is worth about $342 billion.

An unattended run wrote this report, so it fetched no web page. Facts about the business come from two filings, unless the text names another source. "The 10-Q" is the one for the quarter to 2026-09-30. "The 10-K" is the one for 2025.

**Business.**

- Merck has two segments, Pharmaceutical and Animal Health. It had about 75,000 employees at the end of 2025, about 30,000 of them in the US (the 10-K).
- **One medicine earns half of the sales.** Keytruda, a cancer medicine, made 49% of sales in 2025 (the 10-K). Combined sales of Keytruda and Keytruda Qlex, its form for injection under the skin, grew 7% in the first nine months of 2026 (the 10-Q).
- **The patent ends soon.** The main US patent on Keytruda expires in December 2028. Two related patents expire in 2029, but Merck expects lawsuits over them. So it expects biosimilar copies to hurt sales "materially" between 2028 and 2029. It expects to lose exclusivity in Europe in 2031 (the 10-K).
- **Newer products.** In the third quarter of 2026, sales of Winrevair, for pulmonary arterial hypertension, rose 93%, and sales of Welireg, a cancer medicine, rose 56%. The FDA approved Lipfendra in July 2026. It is the first approved PCSK9 inhibitor for cholesterol that is a tablet (the 10-Q).
- **Older products.** Gardasil, the HPV vaccine, grew 14% in the third quarter. Merck stopped its shipments to China in February 2025 and made only limited ones in 2026. Bridion fell 67% after generic copies came in July 2026. Januvia and Janumet fell 39% after they lost US exclusivity in May 2026 (the 10-Q).
- **Purchases.** Merck buys companies to replace Keytruda's sales:

| Closed | Company | Price | What it brought |
| --- | --- | ---: | --- |
| October 2025 | Verona Pharma | $10.4 billion | Ohtuvayre, for chronic lung disease (COPD) |
| January 2026 | Cidara Therapeutics | $9.2 billion | MK-1406, to prevent influenza, in Phase 3 |
| May 2026 | Terns Pharmaceuticals | $6.8 billion | MK-4208, for a leukemia, in Phase 1/2 |
| July 2026 | TARGAN | $647 million | Devices for poultry farms |

**Two companies in one.** On 2009-11-03, Merck and Schering-Plough merged. In law, Schering-Plough bought "Old Merck" and took the name Merck & Co. In the accounts, Old Merck was the buyer (the 10-K for 2009). This matters for our data (section 3).

**A spin-off.** On 2021-06-02, Merck spun off its women's health, biosimilars and older brands as Organon & Co. (the 10-K for 2021).

**Results, as filed.** `sec-xbrl` gives these yearly values, as last restated:

| Year | Revenue | Net income | Diluted EPS | Operating cash flow | Dividends a share |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2019 | $39,121 million | $9,843 million | $3.81 | $8,884 million | $2.26 |
| 2020 | $41,518 million | $7,067 million | $2.78 | $7,617 million | $2.48 |
| 2021 | $48,704 million | $12,345 million | $5.14 | $13,122 million | $2.64 |
| 2022 | $59,283 million | $14,519 million | $5.71 | $19,095 million | $2.80 |
| 2023 | $60,115 million | $365 million | $0.14 | $13,006 million | $2.96 |
| 2024 | $64,168 million | $17,117 million | $6.74 | $21,468 million | $3.12 |
| 2025 | $65,011 million | $18,254 million | $7.28 | $16,472 million | $3.28 |

Revenue and cash flow for 2019 and 2020 leave out Organon's products. Net income and EPS for those years do not. Net income for 2021 leaves out Organon, but the EPS of $5.14 includes it.

**Purchases make the profit jump.** When Merck buys a company for one medicine in trials, it charges most of the price to research at once. Cidara cost $3.62 a share and Terns $2.31. So diluted EPS was −$1.72, −$0.54 and $2.04 in the first three quarters of 2026 (`sec-xbrl`). But operating cash flow for the nine months rose to $15.8 billion from $13.6 billion (the 10-Q). In 2023, the purchase of Prometheus and the deal with Daiichi Sankyo did the same (the 10-K for 2023).

At 2026-09-30, equity was $44.9 billion, long-term debt $49.7 billion, short-term debt $4.1 billion and cash $9.6 billion (`sec-xbrl`).

**Payouts.** The last dividend was $0.88 a share, with the ex-date on 2026-12-15. Four such payments are $3.52 a year, about 2.5% at $138.86. The dividend has risen each December since at least 2023. Merck bought back $2.3 billion of shares in the first nine months of 2026 and expects about $3.0 billion for the year. $5.1 billion of the authorisation is left (the 10-Q).

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 9.5 million shares, or about $1.2 billion (`yahoo-finance`). The median daily range was 2.2% of the close. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum: about 0.36 basis points at $138.86. The registry gives `MRK` a quoted spread of 2.14 basis points since 2013, from the SEC's market data.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE) (`open_familyoffice/withholding/`).

## 2. Who runs it

Our copy of `sec-edgar` has no 8-K Item 5.02 for Merck, and this report read no proxy statement. So it gives no pay. The roles come from the 10-K, accepted 2026-02-24, unless the text names an earlier one.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| Chief executive | Robert M. Davis | 2021-07-01 | Promoted. Chief financial officer before |
| Chair of the board | Robert M. Davis | December 2022 | Promoted. The roles of chair and chief executive are joined |
| Chief financial officer | Caroline Litchfield | April 2021 | Promoted. Corporate treasurer before |

**Robert M. Davis** (59 in the 10-K) joined as chief financial officer in April 2014, from outside. He came from Baxter International, where he was president of Medical Products (the 10-K for 2016). The board elected him chief executive in February 2021, to follow Kenneth C. Frazier (the 10-K for 2020). Frazier had led Merck since January 2011 and stayed as executive chairman (the 10-K for 2021). The stock's total return was +49.4% in 2022, +1.0% in 2023, −6.3% in 2024, +9.8% in 2025 and +35.5% in 2026 to 2026-12-24 (section 4). A history written today knows how those years ended (*Hindsight caution*). This report read no source on how Baxter did under Davis.

**Caroline Litchfield** (57) was senior vice president and corporate treasurer from January 2018 to March 2021. Before that, she was a senior vice president in Global Human Health (the 10-K for 2021).

**A lawsuit over disclosure.** A class action of 2025, *Cronin v. Merck*, names Merck and "certain of its officers". It says that they misled buyers of the stock from 2023-10-26 to 2025-02-03 about demand for Gardasil in China. Merck has asked the court to dismiss it (the 10-Q). The 10-Q does not name the officers. No filing that this report read names a restatement or an enforcement action against Davis or Litchfield.

**Other officers** in the 10-K:

- Dean Li has led Merck Research Laboratories since January 2021.
- Jennifer Zachary has been general counsel since April 2018.
- Richard R. DeLuca, Jr. has led Merck Animal Health since September 2011.
- Brian Foard joined from Sanofi on 2026-03-02 to lead Specialty, Pharma and Infectious Diseases.
- David R. Maraldo took over manufacturing on 2026-05-01 from Sanat Chattopadhyay, who was to retire on 2026-07-01.

**Insiders' trades.** `sec-insiders` gives daily sums, and `sec-insider-owners` gives each owner's number but no name. The figures below start after the merger of 2009, because the older ones are Schering-Plough's (section 3).

- **They sell far more than they buy.** From 2010 to 2026-11-16, insiders sold about $1.13 billion and bought about $3.1 million. The largest year of sales was 2022, at $291 million, when the stock rose 49%.
- **Two directors bought after a fall.** On 2025-02-04, the stock fell 9.07% on its results. On 2025-02-07, two directors filed purchases of 17,833 shares for $1.58 million. These are the only purchases of more than $50,000 since 2011.
- **The chief executive's sales.** One filer, both an officer and a director, sold 47,434 shares for $5.6 million, filed on 2026-02-06. The 10-K names one officer who is a director, Davis, so these are probably his. This report did not check the filing.
- **Sales in the second half of 2026.** Officers sold $30.0 million in August. One officer sold 58,185 shares for $8.6 million, filed on 2026-11-16. Our copy marks none of these as made under a Rule 10b5-1 plan.

## 3. The data

The price source is `yahoo-finance`, symbol `MRK`: 16,355 daily bars from 1962-01-02 to 2026-12-24. More datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, dividends and splits | No quotes. The Organon spin-off is a split factor (below) |
| `sec-edgar` | 8-K events and forms | Its first results filing (Item 2.02) is on 2018-07-27 |
| `sec-xbrl` | Fundamentals as filed | Two companies before 2010, and no revenue for 2011 to 2015 |
| `sec-text` | The text of 110 of its 10-K and 10-Q filings, from 2000 | Schering-Plough's before November 2009. The tables are dropped |
| `sec-insiders` | Daily sums of Form 4 trades | Schering-Plough's before November 2009 |
| `sec-insider-owners` | Form 4 trades by owner | The same, with numbers for the owners and not names |
| `alpha-vantage-earnings` | EPS beside the analysts' consensus, from 1996 | Adjusted EPS, as today's copy shows it |
| `index-history` | S&P 100 membership | One record: a member from 2008-12-02 |
| `gdelt` | News mentions and emotions, from 2023 | Matches the one word "merck" (below) |

- **Wrong company before the merger (#4329).** CIK 310158 was Schering-Plough's until 2009-11-03 (section 1), but the prices are Old Merck's. So before that date, `MRK` has one company's prices and another's filings. For example, insiders bought at $18.26 in a filing of 2008-04-24, when `MRK` closed at $38.14. Quarterly EPS for 2008 and most of 2009, the share count of September 2009, and every 10-K and 10-Q before the merger are Schering-Plough's too. Section 6 names the strategies that read them.
- **The spin-off as a split.** `yahoo-finance` records a "split" of 1.048 on 2021-06-03, the session after the Organon spin-off. So the total return carries the value of the Organon shares, but a rule that reads splits sees a split.
- **Results days.** `sec-edgar` has 35 filings under Item 2.02, from 2018-07-27 to 2026-10-29. 34 of them came before the open. The other one, on 2022-04-20 after the close, is not a quarterly result, and the store does not say what it contains. A rule that reads `8-K 2.02` sees no Merck results before July 2018.
- **Name changes.** `sec-edgar` has `name change` bars on 2009-10-29 and 2014-12-09, each twice. The merger closed on 2009-11-03, and the filings that this report read name no change of the company's name in 2014. #2851 describes the same fault for other companies.
- **Revenue.** `sec-xbrl` has no yearly revenue from 2011 to 2015. Revenue for 2019 was first $46,840 million and later $39,121 million, without Organon. A rule that reads the first value sees a false fall.
- **News.** The registry gives `MRK` no alias, so `gdelt` counts an article when an organisation in it, cleaned, equals `merck`. Merck KGaA of Germany is a different company (Pfizer's 10-K for 2021 names it). An article that calls that company "Merck" counts for `MRK`.
- **Splits and dividends:** the store has six real splits, from 1964 to 1999. It has 257 dividends, the last of $0.88 on 2026-12-15, the ex-date.
- **Gaps:** none longer than 7 days. The longest is from 2001-09-10 to 2001-09-17.

**Survivorship:** `MRK` is in the registry because it is in the S&P 100 universe of the project's strategies. A list of today's members holds the companies that did well.

**What our copy cannot show, and better sources:**

- **Old Merck's filings and insiders' trades before November 2009** (EDGAR, free, high, #4329).
- **Results filings before July 2018** (EDGAR's older pages, free, high, #2762).
- **Sales by product** (the 10-Q's own tables, free, high): one medicine makes half of the sales, and the store has only the total.
- **A calendar of each product's loss of exclusivity** (the 10-K's Item 1, free, high): it would date the falls in sales that the filings expect.
- **A point-in-time calendar of approvals and trial results** (openFDA and ClinicalTrials.gov, free, medium). The [BioPharmCatalyst review](../literature/biopharmcatalyst.md) found that the free sources cannot give past calendars.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py MRK` through 2026-12-24, unless the text says that this report computed them from `yahoo-finance`. They describe the past and test nothing.

- **Return and risk:** the stock returned 12.58% a year, at a volatility of 24.95%. Its Sharpe ratio over bills was 0.42 ± 0.12.
- **Largest loss:** 68.71%, from 2000-12-28 to 2009-03-09. It recovered 1,799 days later, in 2014.
- **Shape:** the skew is −0.25 and the kurtosis 13.46, against 3 for a normal distribution. The tail exponents are 2.81 ± 0.10 for losses and 3.07 ± 0.11 for gains, so both tails are heavy.
- **Autocorrelation:** returns show almost none at lags 1, 5 and 21 (0.024, −0.007 and −0.011, standard error 0.008). Absolute returns show 0.176, 0.133 and 0.095, so volatility clusters.
- **Calendar:** Tuesday has the highest daily mean (+0.101% ± 0.027%) and Thursday the lowest (+0.016% ± 0.028%). November has the highest monthly mean (+0.150% ± 0.045%) and September the lowest (−0.005% ± 0.046%). These are the extremes of 17 means, so chance alone gives some large values.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. The daily mean was +0.058% ± 0.028%, +0.081% ± 0.029%, −0.012% ± 0.054% and +0.038% ± 0.042% in conditions 1 to 4. The daily standard deviation rose from 1.53% to 1.88%.
- **Benchmarks:** the correlation with SPY is 0.472, with a beta of 0.68 ± 0.02. With AGG it is −0.006, with GLD 0.031 and with BTC-USD 0.062. In 2026, the correlation with SPY was only 0.12 (computed by this report).
- **Peers** (computed by this report from daily total returns): the correlation with `PFE` is 0.51, with `LLY` 0.50, with `BMY` 0.50, with `JNJ` 0.46 and with `ABBV` 0.43. In 2026, each was between 0.45 and 0.53. So in 2026 the stock moved with other drug companies and not with the market.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst and the ten best days, from the store's total returns. The events happened at the same time as the moves, and this report did not test that they caused them. "Not checked" means that this report read no source for that day.

| Date | MRK | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2004-09-30 | −26.78% | −0.07% | Merck withdrew Vioxx, its arthritis medicine, from the market worldwide (the 10-K for 2009) |
| 2008-03-31 | −14.74% | +0.35% | Not checked |
| 1987-10-19 | −13.04% | no data | The crash of October 1987 |
| 2008-07-22 | −11.32% | +1.13% | The day after the SEAS trial of Vytorin gave its results (the 10-K for 2009) |
| 2008-04-29 | −10.38% | −0.39% | Not checked |
| 2005-01-28 | −10.13% | +0.00% | Not checked |
| 1974-09-12 | −10.09% | no data | Not checked |
| 2021-11-05 | −9.86% | +0.35% | Not checked. Merck filed its 10-Q that day |
| 2024-07-30 | −9.81% | −0.51% | Results for the second quarter of 2024. The 10-Q of that quarter tells of too much Gardasil stock in China |
| 2004-11-01 | −9.68% | +0.27% | Not checked. A month after the Vioxx withdrawal |
| 2005-02-18 | +13.03% | +0.13% | Not checked |
| 2009-03-13 | +12.65% | +0.78% | Not checked. Four sessions after the Schering-Plough deal of 2009-03-09, when the stock fell 7.70% to the low of its largest loss |
| 2026-08-19 | +12.60% | +0.21% | Not checked. The 10-Q names no event of that day |
| 2008-10-13 | +12.16% | +14.52% | Not checked. The market rose more |
| 2008-10-28 | +10.70% | +11.69% | Not checked. The market rose more |
| 2016-08-05 | +10.41% | +0.82% | In August 2016, Bristol-Myers Squibb said that Opdivo, a rival of Keytruda, failed a lung cancer trial (its 10-Q, which gives no day) |
| 1987-10-29 | +9.82% | no data | Not checked |
| 2000-01-07 | +9.60% | +5.81% | Not checked. The market rose too |
| 2009-03-12 | +9.53% | +3.94% | Not checked |
| 1978-11-01 | +9.33% | no data | Not checked |

Each of the eight worst days with SPY data came with a move in SPY of less than 1.2%. So they were about the company. Four of the eight best days with SPY data came with a market rally.

**Vioxx and the lost decade.** The stock fell in each year from 2001 to 2004: by 35.9%, 1.3%, 11.4% and 27.8%. It rose 42.7% in 2006 and 37.4% in 2007, then fell 45.3% in 2008.

**Results days.** On the 34 quarterly results days since July 2018, the mean absolute return was 2.75%, against 1.04% on the other 2,080 days. Sixteen were rises and 18 were falls. The two largest moves were both falls, on 2024-07-30 and 2025-02-04, and Gardasil's sales in China were a subject of the filings each time. Thirty-four events are too few to test, and this is a description.

**The price does not always follow the surprise.** On 2025-02-04, adjusted EPS was 3% above the consensus in `alpha-vantage-earnings`, and the stock fell 9.07%. Merck paused its Gardasil shipments to China that month (the 10-K for 2024).

**2026.** The stock closed at $105.26 on 2025-12-31, at $128.50 at the end of June and at $145.31 at the end of September. Its high close, the highest of the series, was $156.45 on 2026-08-25, four sessions after the rise of 12.60%. On a total return basis, the close of 2026-12-24 is 10.1% below that high.

## 5. What drives it

1. **The end of Keytruda's patent.** Half of the sales lose their main US protection in December 2028. The market must price how far newer products and purchases replace them. Merck also expects the US government to choose Keytruda in 2027 for a set Medicare price from 2029 (the 10-Q).
2. **The move to Keytruda Qlex.** Halozyme says that the form for injection under the skin infringes its patents. The US patent office found every challenged claim unpatentable in the eleven cases that it has decided. Courts in Europe went the other way. Their injunctions stop sales in Denmark and Italy. They also keep it off the market in Germany, the Netherlands, Belgium, Ireland and France (the 10-Q).
3. **Purchases.** Merck spent more than $26 billion on Verona, Cidara and Terns in eight months (section 1). The accounts charge most of a purchase in trials at once, so EPS says little about the business in those quarters.
4. **US vaccine policy.** The government cut the list of recommended childhood vaccines in January 2026, and a court stayed the change in March. A presidential order of August 2026 asks for separate measles, mumps and rubella shots. Merck is the only US maker of the four-in-one vaccine and of the chickenpox vaccine (the 10-Q).
5. **US prices and tariffs.** Medicare's set price for Januvia applies from 2026, for Janumet from 2027 and for Lenvima from 2028. In December 2025, Merck made a three-year agreement with the government on prices. In a separate agreement, the Section 232 tariffs are delayed for three years (the 10-Q).
6. **Gardasil in China.** The results days of July 2024 and February 2025 show how one product in one country can move the stock (section 4).
7. **The market is a small part.** In 2026, the correlation with SPY was 0.12.

**Literature.** Reviews that the project has:

- [Loss of market exclusivity](../literature/loss-of-market-exclusivity-investment.md): how drug companies cut research spending when a patent ends. It fits Keytruda in 2028.
- [Generic entry and competition](../literature/pharma-generic-entry-competition.md): generic copies quickly take a brand's sales volume in the US. Januvia and Bridion showed it in 2026.
- [Biopharmaceutical investment returns](../literature/biopharmaceutical-investment-returns.md): how the returns of large drug companies differ from those of young biotechs.
- [Biopharma news event study](../literature/biopharma-news-event-study.md): large drug stocks react strongly to financial news, and less than small ones to trial news.
- [Misvaluing innovation](../literature/misvaluing-innovation.md): investors are slow to price a firm's past success in research.
- [The valuation of research spending](../literature/rd-stock-valuation.md): accounts expense research at once, so book value and earnings understate a drug company. The purchases of 2026 are an extreme case.
- [Post-earnings drift](../literature/post-earnings-drift.md) and the [earnings announcement premium](../literature/earnings-announcement-premium.md): returns on and after results days.
- [Spin-off returns](../literature/spinoff-returns.md): the parent and the new company after a spin-off, as with Organon in 2021.

Papers with open issues and no review yet:

- **#910:** Lakonishok and Lee (2001) study whether insiders' trades predict returns.
- **#911:** Cohen, Malloy and Pomorski (2012) split insiders' trades into routine and opportunistic ones.

## 6. What the project knows

The strategies below have `MRK` in their universe. None trades it alone, so no verdict is about `MRK` itself. Most hold S&P 100 members as known at the time, and our copy has `MRK` as a member from 2008-12-02. This report did not check how often each held it.

The table gives the strategies' results in `backtests/`, net of costs and before UK tax. It sets them against buy and hold of the same universe where the record has it.

| Strategy | Start | Net return a year | Net Sharpe | Buy and hold Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009 | 21.9% | 1.01 | 0.96 | candidate |
| `sp100-buyback-capex-discipline` | 2010 | 14.0% | 0.88 | 0.95 | candidate |
| `sp100-gross-profitability-capex` | 2010 | 12.9% | 0.85 | 0.95 | candidate |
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
| `sp100-announcement-month` | 2009 | 11.3% | 0.60 | 0.97 | candidate |
| `fund-copy-amended-hashed` | 2008 | 8.2% | 0.59 | 0.99 | candidate |
| `fund-copy-amended-skilled` | 2008 | 8.1% | 0.59 | 0.99 | candidate |
| `fund-copy-hashed` | 2008 | 8.1% | 0.58 | 0.99 | candidate |
| `fund-copy-weighted-skilled` | 2008 | 8.1% | 0.58 | 0.99 | candidate |
| `fund-copy-skilled` | 2008 | 8.0% | 0.58 | 0.99 | candidate |
| `insider-buyers-in-uptrend` | 2008 | 9.5% | 0.56 | 1.00 | candidate |
| `fund-copy-resized-skilled` | 2008 | 7.7% | 0.56 | 0.99 | candidate |
| `fund-copy-resized-hashed` | 2008 | 7.4% | 0.53 | 0.99 | candidate |
| `financial-comps-sp100` | 2010 | 10.8% | 0.53 | 0.96 | candidate |
| `biotech-ten-pct-owner-buyers` | 2006 | 10.0% | 0.47 | 0.73 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.6% | 0.45 | 0.91 | candidate |
| `jnj-pharma-peer-rotation` | 1962 | 8.8% | 0.30 | 0.54 | candidate |
| `lly-pharma-winner-take-all` | 1962 | 8.3% | 0.27 | 0.54 | candidate |
| `emotion-sadness-tail-drop-21d` | 2023 | 20.0% | 0.99 | 0.91 | **rejected** |
| `insider-copy-hashed` | 2008 | 17.0% | 0.80 | 1.00 | **rejected** |
| `graham-defensive-eight` | 2016 | 16.4% | 0.78 | 0.91 | **rejected** |
| `har-news-hold-vol-managed-open-wide` | 2024 | 12.7% | 0.78 | 0.93 | **rejected** |
| `graham-defensive-count` | 2016 | 14.5% | 0.74 | 0.91 | **rejected** |
| `emotion-disgust-jump-21d` | 2023 | 13.8% | 0.69 | 0.91 | **rejected** |
| `graham-record-yield-momentum` | 2016 | 10.4% | 0.59 | 0.91 | **rejected** |
| `emotion-sadness-jump-21d` | 2023 | 12.3% | 0.56 | 0.91 | **rejected** |
| `insider-copy-purchases-hashed` | 2008 | 11.6% | 0.55 | 1.00 | **rejected** |
| `emotion-surprise-jump-21d` | 2023 | 11.7% | 0.54 | 0.91 | **rejected** |
| `insider-copy-opportunistic-hashed` | 2008 | 10.4% | 0.47 | 1.00 | **rejected** |
| `emotion-fear-jump-21d` | 2023 | 10.3% | 0.45 | 0.91 | **rejected** |
| `emotion-anger-jump-5d` | 2023 | 10.4% | 0.45 | 0.98 | **rejected** |
| `insider-copy-purchases-skilled` | 2008 | 9.3% | 0.44 | 1.00 | **rejected** |
| `insider-net-buyers` | 2008 | 8.8% | 0.43 | 1.00 | **rejected** |
| `insider-copy-opportunistic-skilled` | 2008 | 8.8% | 0.41 | 1.00 | **rejected** |
| `har-news-hold-vol-managed-open` | 2024 | 8.1% | 0.40 | 0.93 | **rejected** |
| `emotion-sadness-jump-5d` | 2023 | 9.9% | 0.40 | 0.98 | **rejected** |
| `har-hold-vol-managed-open` | 2024 | 8.0% | 0.40 | 0.93 | **rejected** |
| `insider-copy-skilled` | 2008 | 8.3% | 0.39 | 1.00 | **rejected** |
| `sp100-calm-conditions` | 2008 | 5.8% | 0.38 | 0.98 | **rejected** |
| `har-news-vol-managed-open` | 2024 | 7.7% | 0.37 | 0.93 | **rejected** |
| `har-vol-managed-open` | 2024 | 7.7% | 0.36 | 0.93 | **rejected** |
| `emotion-anger-jump-21d` | 2023 | 8.8% | 0.35 | 0.91 | **rejected** |
| `emotion-disgust-jump-5d` | 2023 | 8.2% | 0.32 | 0.98 | **rejected** |
| `emotion-fear-jump-5d` | 2023 | 7.9% | 0.29 | 0.98 | **rejected** |
| `emotion-surprise-jump-5d` | 2023 | 6.5% | 0.20 | 0.98 | **rejected** |
| `sp100-earnings-price-divergence` | 2010 | 2.7% | 0.17 | 0.96 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.17 | 0.99 | **rejected** |
| `sp100-gdelt-attention-exhaustion` | 2023 | 6.3% | 0.17 | 0.90 | **rejected** |
| `biotech-insider-net-buyers` | 2006 | 3.2% | 0.17 | 0.73 | **rejected** |
| `pead-sp100-next-announcement` | 2011 | −0.9% | 0.01 | 0.97 | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.05 | 0.91 | **rejected** |
| `biotech-post-jump-stabilization` | 1962 | 3.2% | −0.17 | 0.60 | **rejected** |
| `lazy-prices-sp100` | 2009 | 0.2% | −0.23 | 0.97 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.7% | −0.32 | none | **rejected** |
| `emotion-anticipation-jump-21d` | 2023 | −18.6% | −1.74 | 0.91 | **rejected** |
| `emotion-joy-jump-21d` | 2023 | −19.3% | −1.78 | 0.91 | **rejected** |
| `emotion-joy-jump-5d` | 2023 | −26.3% | −2.29 | 0.98 | **rejected** |
| `emotion-anticipation-jump-5d` | 2023 | −26.4% | −2.31 | 0.98 | **rejected** |
| `sp100-weekly-reversal` | 2008 | −42.8% | −5.10 | none | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |
| `sp100-post-inclusion-fade` | 1962 | 4.6% | none | none | **rejected** |

- **The two pharma rotations** are the closest to the stock. `jnj-pharma-peer-rotation` holds two of `JNJ`, `LLY`, `MRK`, `ABBV` and `PFE` by past return, and `lly-pharma-winner-take-all` holds one. Their Sharpe ratios of 0.30 and 0.27 are below the 0.54 of buying and holding the five.
- **The insider strategies** read Schering-Plough's insiders for `MRK` before November 2009 (#4329). `insider-open-market-buyers` holds a member with any purchase in the last 126 bars. Schering-Plough's insiders filed purchases in October and November 2008, so the rule can hold `MRK` on them when its backtest starts in December 2008. `insider-net-buyers`, `insider-buyers-in-uptrend`, the `insider-copy` strategies, `biotech-insider-net-buyers` and `biotech-ten-pct-owner-buyers` read the same series. This report did not measure the effect on the records.
- **`lazy-prices-sp100`** compares each filing with the one a year before. In 2010 it compares Merck's text with Schering-Plough's, so it sees a large change that says nothing about Merck (#4329).
- **The results-day rules**, such as `pead-sp100-sue` and `sp100-announcement-month`, read `8-K 2.02`, which our copy has for `MRK` only from July 2018.
- **Rules that read earnings**, such as the Graham and Piotroski screens, see a collapse in 2023 and a loss in 2026. Both come from charges for purchases (section 1).

**Portfolios.** Eight hold one of these strategies. `eight-sources-equal-risk` and `eight-sources-past-risk` are paper trades and hold `gross-profitability-sp100`. `equities-weekly-four-sources-minvar`, `equities-quarterly-invvol`, `crypto-monthly-paper-trades-hrp` and `bonds-daily-curve-carry-two-equity-rules-hrp` are candidates. `all-kinds-climbed-pool` is **rejected**, and so is `equities-daily-four-rules-hrp`.

**Earlier draws.** No earlier draw names `MRK`. `draw-1225194028`, this one, is its first research draw. Of its peers, [ABBV](ABBV.md), [JNJ](JNJ.md), [LLY](LLY.md) and [PFE](PFE.md) have reports.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-24. In unattended mode, this report read only the project's datasets, so it gives the events that they hold. The returns come from `scripts/ticker_news.py`, against SPY.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-05 | No company event in our data | — | −3.30% | −3.97% |
| 2026-10-07 | A Dutch court barred sales of Keytruda SC in Denmark and Italy, and kept it off the market in four other countries (the 10-Q) | The day is known, not the hour | +0.60% | +0.84% |
| 2026-10-14 | No company event in our data | — | +3.80% | +4.88% |
| 2026-10-20 | No company event in our data | — | +3.25% | +2.92% |
| 2026-10-26 | No company event in our data | — | −3.21% | −3.92% |
| 2026-10-29 | Results for the third quarter (8-K accepted 10:43 UTC) | Before the open, so the same session | +3.83% | +4.21% |
| 2026-11-04 | No company event before the close | — | +3.93% | +2.28% |
| 2026-11-05 | The 10-Q (accepted 2026-11-04 at 21:14 UTC) | After the close, so the next session | −2.27% | +2.13% |
| 2026-11-18 | No company event in our data | — | −3.90% | −3.59% |
| 2026-11-19 | The date set for the German appeal over Keytruda SC. Our data does not have the outcome | Known in advance | −3.61% | −1.64% |
| 2026-11-24 | No company event in our data | — | +4.50% | +4.99% |
| 2026-12-14 | The date set to argue the motion to dismiss *Cronin v. Merck*. Our data does not have the outcome | Known in advance | −0.13% | +0.99% |
| 2026-12-15 | Ex-dividend date of the $0.88 dividend, up from $0.85 | The store does not have the declaration | −1.56% | −0.29% |

- **The quarter's results.** Sales were $18.1 billion, 5% more than a year before. About $550 million of US sales came from the timing of purchases. Diluted EPS was $2.04 (`sec-xbrl`). Adjusted EPS was $2.49, against a consensus of $2.12 (`alpha-vantage-earnings`). The gross margin fell to 72.9% from 77.7%, mostly because of the costs of purchases and restructuring (the 10-Q).
- **What else the 10-Q told the market.** Merck and its partner withdrew the US application for ifinatamab deruxtecan in small cell lung cancer. The FDA had said that the data did not support a fast approval. Merck also paid $400 million for rights to a cancer medicine from SciBrunch.
- **A Form 25** was filed on 2026-10-15. It ends the listing of a security, not of the stock. The 10-Q says that notes of 1.0 billion euros matured in October. The cover of the August 10-Q lists notes due in 2026, and the November one does not. So the form is probably for them.
- **Insiders.** One officer sold 58,185 shares for $8.6 million, filed on 2026-11-16. No insider bought.
- **The stock** closed at $145.31 on 2026-09-30 and at $138.86 on 2026-12-24, a total return of −3.8%. Its high close of the quarter was $150.36 on 2026-11-04, and its low close $132.81 on 2026-11-19.

**News and emotions.** `gdelt` gives 407 mentions in 2026Q4 to 2026-12-08, on 61 days. That is about seven a day, so the numbers are thin. Its share was 0.7 per 10,000 articles, the lowest of the 16 quarters, against 2.0 at the peak in 2023Q2. Some mentions can be about Merck KGaA (section 3). Fear (3.11 words per 1,000) was a little below the 3.53 of 2026Q2, and sadness (6.06) and anger (2.42) were near their usual levels. The busiest days were 2026-10-25 (19 mentions), a Sunday, then 2026-10-07, 2026-10-21 and 2026-10-24 (14 each), and 2026-11-09 (13). 2026-10-07 is the day of the Dutch injunction. Our data holds no company event on the others.

### Ahead

Known events from 2026-12-25 to the end of 2027Q1 (2027-03-31). Where a filing gives no date, the date below is a pattern of the store's past dates.

- **Results for the fourth quarter of 2026:** the last two came on 2025-02-04 and 2026-02-03, before the open. So the next will probably come in early February 2027. The 10-Q warns that some of the timing of US purchases will reverse in the fourth quarter.
- **The 10-K:** the last two were accepted on 2025-02-25 and 2026-02-24.
- **The dividend:** the March ex-dates were 2025-03-17 and 2026-03-16. The store has no declaration of the next one.
- **2027-01-01:** Medicare's set price for Janumet and most of Germany's new law on drug prices take effect. Royalties of 2.5% on Keytruda's sales end with 2026 (the 10-Q).
- **2027-03-22:** the FDA's date to decide on Enflonsia for children in their second RSV season (the 10-Q). Two more dates come after the window: Idvynso on 2027-04-22 and sacituzumab tirumotecan on 2027-06-15. Merck hopes for the last one earlier.
- **Keytruda's Medicare price:** Merck expects the government to choose Keytruda in 2027. In 2026, the choices came in January (the 10-Q).
- **Courts:** a UK trial on a Halozyme patent was set to start on 2026-11-30, and an Italian hearing for 2026-12-02 (the 10-Q). Our data does not have the outcomes.
- **Index:** `MRK` is an S&P 100 member as `index-history` knows it.
- **Data:** #4329 may replace the filings from before the merger, and #2762 may add older results days.

**Company risk.** The store shows no announced split, spin-off or merger of Merck itself, and no sign of a delisting of the stock. The US tax authority wants about $1.3 billion more tax on foreign earnings, and $260 million of penalties, and Merck contests it. About 830 lawsuits over talc in a foot powder are open (the 10-Q).

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`. One company gives too few events to test, so each idea uses many stocks.

- **Rank earnings surprises without the charges for purchases.** Merck's EPS was −$1.72 and −$0.54 in the first half of 2026 because of two purchases, while its cash flow rose (section 1). A rule that ranks members by the change in filed EPS sees a collapse. Rule: run `pead-sp100-sue` with the surprise in `alpha-vantage-earnings` in place of the change in filed EPS. Source: [post-earnings drift](../literature/post-earnings-drift.md) and [the valuation of research spending](../literature/rd-stock-valuation.md). It is a trial in the family of `pead-sp100-sue`. Our copy of the consensus is as today shows it, so the thesis must say how far that favours the rule. Refuted if its net Sharpe ratio does not beat that of `pead-sp100-sue` by more than the standard error, or if the DSR is under 0.95. `data_through: 2026-12-24`.
- **Avoid the drug companies close to a patent cliff.** Half of Merck's sales lose their main US patent in December 2028 (section 1). Rule: each year, after the 10-Ks, take the drug companies in the S&P 100. Leave out each one whose largest product makes over 25% of sales and loses its US patent within three years. Hold the rest in equal shares. It needs a table of each product's share of sales and patent date from the 10-Ks, with each filing's day. Source: [loss of market exclusivity](../literature/loss-of-market-exclusivity-investment.md). The market may price a known date in full, so the null result is likely. Refuted if the return after costs and tax is not above that of all the drug members in equal weights. Also refuted if the DSR is under 0.95. `data_through: 2026-12-24`.
- **Hold drug stocks as a diversifier when they leave the market.** In 2026, `MRK` had a correlation of 0.12 with SPY and about 0.5 with its peers (section 4). Rule: each month, compute the 126-day correlation between SPY and equal weights of the drug members, as known then. Below 0.3, hold half in each. Above it, hold SPY. Source: [biopharmaceutical investment returns](../literature/biopharmaceutical-investment-returns.md). Refuted if the net Sharpe ratio is not above that of a constant half in each, or if the DSR is under 0.95. `data_through: 2026-12-24`.
- **More evidence for an idea of [LLY](LLY.md).** That report proposes to buy a member after a fall on results when several insiders buy. Merck's fall of 2025-02-04 was followed by two directors' purchases in three days (section 2). Two buyers are under that rule's minimum of three. So a test must fix the minimum before it runs, and must not choose it to include Merck. Source: Lakonishok and Lee (2001, #910). Refuted as the `LLY` report says. `data_through: 2026-12-24`.
