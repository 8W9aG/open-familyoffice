---
ticker: LLY
written: 2026-12-25T02:00:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  The common stock of Eli Lilly, a drug company that now earns two thirds of its revenue from
  its diabetes and obesity medicines. The stock is near its highest price, and its largest moves
  of recent years came on results days and clinical milestones. Our copy holds its filings and
  insiders' trades, but three insider sale values are impossible and results filings start in 2022.
sources:
  - "Registry dataset yahoo-finance, series LLY (daily bars, dividends and splits, 1972-06-01 to 2026-12-24), and series SPY, PFE, MRK, JNJ, ABBV and BMY"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-09-30 of CIK 59478, accepted 2026-10-29 (accession 0000059478-26-000108): MD&A, Notes 4, 6, 8 and 9, and Part II Item 5"
  - "Registry dataset sec-text, the 10-K for 2025 of CIK 59478, accepted 2026-02-12 (accession 0000059478-26-000013): Item 1, Item 1A, Item 5 and the signatures"
  - "Registry dataset sec-text, the 10-K for 2023 of CIK 59478, accepted 2024-02-21 (accession 0000059478-24-000065): executive officers"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2024-06-30 of CIK 59478, accepted 2024-08-08 (accession 0000059478-24-000187): signatures"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2024-09-30 of CIK 59478, accepted 2024-10-30 (accession 0000059478-24-000245): signatures"
  - "Registry dataset sec-text, the 10-K for 2020 of CIK 59478, accepted 2021-02-17 (accession 0000059478-21-000083): the Elanco disposition and the pipeline"
  - "Registry dataset sec-text, the 10-K for 2016 of CIK 59478, accepted 2017-02-21 (accession 0000059478-17-000098): the change of chief executive and solanezumab"
  - "Registry dataset sec-text, the 10-K for 2008 of CIK 59478, accepted 2009-02-27 (accession 0000950152-09-001897): ImClone and the Zyprexa settlement"
  - "Registry dataset sec-text, the 10-Qs of CIK 59478 accepted 2000-05-12 (accession 0000950131-00-003384) and 2001-11-13 (accession 0000950130-01-505267): the Prozac patents"
  - "Registry dataset sec-edgar, series 59478 (filing events, 2022-03-02 to 2026-10-29)"
  - "Registry dataset sec-insiders, series 59478 (Form 4 daily sums, 2006-01-03 to 2026-12-22)"
  - "Registry dataset sec-insider-owners, series 59478 (Form 4 trades by owner)"
  - "Registry dataset sec-xbrl, series 59478.* (revenue, net_income, eps_diluted, eps_diluted_q, operating_cash_flow, equity, long_term_debt, short_term_debt, cash, dividends_per_share, shares_outstanding)"
  - "Registry dataset alpha-vantage-earnings, series LLY"
  - "Registry dataset index-history, series sp100.LLY"
  - "Registry dataset gdelt, series LLY@hourly and _all@hourly"
  - registry/tickers/LLY.yaml
  - "backtests/*.json for the units in section 6"
  - papers/market-psychology/README.md
  - docs/literature/misvaluing-innovation.md
  - docs/literature/rd-stock-valuation.md
  - docs/literature/post-earnings-drift.md
  - docs/literature/event-studies.md
  - docs/literature/biopharmcatalyst.md
  - docs/literature/quantitative-momentum.md
  - docs/literature/clinical-trial-stock-reactions.md
  - docs/literature/biopharma-news-event-study.md
  - docs/literature/loss-of-market-exclusivity-investment.md
  - docs/literature/clinical-trial-success-rates.md
  - docs/literature/biopharmaceutical-investment-returns.md
  - docs/literature/financing-biomedical-innovation.md
  - https://investor.lilly.com/news-releases/news-release-details/lilly-names-lucas-montarce-executive-vice-president-and-chief
  - https://www.sec.gov/Archives/edgar/data/1652044/000165204424000072/goog-20240605.htm
  - https://www.beckershospitalreview.com/pharmacy/fda-approves-eli-lillys-oral-glp-1-foundayo-for-type-2-diabetes/
  - "Lakonishok, J., & Lee, I. (2001). Are insider trades informative? Review of Financial Studies, 14(1), 79-111."
  - "Cohen, L., Malloy, C., & Pomorski, L. (2012). Decoding inside information. Journal of Finance, 67(3), 1009-1043."
  - "Frazzini, A., & Lamont, O. A. (2007). The earnings announcement premium and trading volume. NBER Working Paper 13090."
---

## 1. What it is

`LLY` is the common stock of Eli Lilly and Company (SEC CIK 59478). It trades on the NYSE in US dollars (`registry/tickers/LLY.yaml`). `sec-xbrl` gives 940,745,031 shares on 2026-10-26. At the close of $1,349.81 on 2026-12-24, that count is worth about $1.27 trillion.

Facts about the business come from the 10-K for 2025 or the 10-Q for the quarter to 2026-09-30, unless the text names another source.

**Business.**

- Lilly was incorporated in Indiana in 1901, to succeed to a business that Colonel Eli Lilly founded in Indianapolis in 1876. It has one segment, human medicines. It sells in about 90 countries and had about 50,000 people at the end of 2025 (the 10-K).
- **One group of medicines earns most of the money.** Mounjaro (type 2 diabetes) and Zepbound (obesity) are both tirzepatide. They made 56% of revenue in 2025 (the 10-K). With Foundayo, they made 66% of revenue in the first nine months of 2026 (the 10-Q).
- **Foundayo** is orforglipron. The FDA approved it for obesity in April 2026, and Lilly began US sales in the second quarter of 2026 (the 10-Q). On 2026-12-11, the FDA approved Foundayo for type 2 diabetes.
- **Other products** include Trulicity and Jardiance (diabetes), Verzenio and Jaypirca (cancer), Taltz, Ebglyss and Omvoh (immunology), and Kisunla (Alzheimer's disease). Boehringer Ingelheim shares Jardiance (the 10-K).
- **Growth in the third quarter of 2026** (the 10-Q). Mounjaro's revenue rose 41% in the US and 93% outside it. Zepbound's rose 48% in the US. Volume rose and realised prices fell.
- **Purchases.** In the first nine months of 2026, Lilly paid $18.2 billion for business development. The largest parts were Centessa, Kelonia, AtaiBeckley, Orna, Ventyx, Curevo and Ajax (the 10-Q). It expensed $7.5 billion of acquired research in those months.
- **An exit.** On 2019-03-11, Lilly gave up its last 80.2% of Elanco Animal Health in a tax-free exchange offer. It recorded a gain of about $3.7 billion (the 10-K for 2020).

**Results, as filed.** `sec-xbrl` gives these yearly values:

| Year | Revenue | Net income | Diluted EPS | Operating cash flow | Dividends a share |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2019 | $22,320 million | $8,318 million | $8.89 | $4,837 million | $2.68 |
| 2020 | $24,540 million | $6,194 million | $6.79 | $6,500 million | $3.07 |
| 2021 | $28,318 million | $5,582 million | $6.12 | $7,366 million | $3.53 |
| 2022 | $28,541 million | $6,245 million | $6.90 | $7,586 million | $4.07 |
| 2023 | $34,124 million | $5,240 million | $5.80 | $4,240 million | $4.69 |
| 2024 | $45,043 million | $10,590 million | $11.71 | $8,818 million | $5.40 |
| 2025 | $65,179 million | $20,640 million | $22.95 | $16,813 million | $6.23 |

Quarterly diluted EPS was $8.26, $7.94 and $7.22 for the first three quarters of 2026, against $3.06, $6.29 and $6.21 a year before. At 2026-09-30, stockholders' equity was $40.3 billion and cash $4.9 billion. Total debt was $49.5 billion, $7.0 billion more than at the end of 2025 (the 10-Q).

**Payouts.** The dividend is $1.73 a quarter, or $6.92 a year. That is about 0.5% at $1,349.81. It rose each February from 2023 to 2026. Lilly bought back $4.3 billion of shares in the first nine months of 2026, with $6.6 billion left of a $15.0 billion programme (the 10-Q).

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 2.70 million shares, or about $3.0 billion (`yahoo-finance`). The median daily range was 2.7% of the close. Under `ibkr-us-stocks` (`open_familyoffice/costs.py`), an order pays $0.005 a share, with a $1.00 minimum: about 0.04 basis points at $1,329. The registry gives `LLY` a quoted spread of 2.01 basis points since 2013, from the SEC's market data. One share costs more than $1,300, so a small account cannot hold a small weight exactly without fractional shares.

**Tax (`open_familyoffice/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE) (`open_familyoffice/withholding/`). At a yield near 0.5%, the withholding matters little for `LLY`.

## 2. Who runs it

Our copy of `sec-edgar` has no 8-K Item 5.02 for Lilly. Executive biographies come from the 10-K for 2025, accepted 2026-02-12, and company announcements listed in `sources`.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| Chief executive | David Ricks | 2017-01-01 | Promoted. President of Lilly Bio-Medicines before |
| Chair of the board | David Ricks | 2017-06-01 | Promoted. The roles of chair and chief executive are joined |
| Chief financial officer | Lucas Montarce | 2024-09-09 | Promoted. Head of the Spain, Portugal and Greece hub before |

**David Ricks** (58 in the 10-K) had 29 years of service at Lilly. He replaced John C. Lechleiter, who retired at the end of 2016 and stayed as chairman to 2017-05-31 (the 10-K for 2016). The stock's total return was positive in each year from 2017 to 2025, and in 2026 to 2026-12-24 (section 4). Revenue, without Elanco, rose from $18.3 billion in 2016 to $65.2 billion in 2025 (`sec-xbrl`). A history written today knows how those years ended (*Hindsight caution*). No cited filing names a restatement or enforcement action against him.

**Lucas Montarce** (48) had 24 years of service at Lilly. He was corporate controller and chief financial officer of Lilly Research Laboratories before he led the Spain, Portugal and Greece hub. He was also global chief financial officer of Elanco. Lilly appointed him executive vice president and chief financial officer on 2024-09-09. He is the third person in the role in 2024:

- Anat Ashkenazi was chief financial officer from 2021 until she departed in July 2024 to become chief financial officer of Alphabet (Alphabet 8-K, 2024-06-05).
- Gordon Brooks signed the 10-Q of 2024-08-08 as interim chief financial officer.
- Montarce took office on 2024-09-09 and signed the 10-Q of 2024-10-30.

**Other officers** in the 10-K for 2025:

- Daniel Skovronsky is chief scientific and product officer, and president of Lilly Research Laboratories.
- Kenneth Custer has led cardiometabolic health since 2025, and Patrik Jonsson has led Lilly International since 2025.
- Carole Ho has led neuroscience since 2025. She was chief medical officer of Denali Therapeutics from 2015 to 2025.
- Anat Hakim has been general counsel since 2020. She came from WellCare.
- Diogo Rau has been chief information and digital officer since 2021. He came from Apple.

**Insiders' trades.** `sec-insiders` gives daily sums, and `sec-insider-owners` gives each owner's number but no name.

- **Purchases after a fall.** On 2025-08-07, the day of its second-quarter results, the stock fell 14.14%. From 2025-08-08 to 2025-08-15, eight insiders filed open-market purchases of 6,987 shares for $4.5 million. The largest was $1.05 million, at about $645 a share, by a filer who is both an officer and a director. The 10-K names one officer who is a director, Ricks, so this buy is probably his. The same filer bought $0.50 million in October 2019. This report did not check the filings.
- **No purchases since.** `sec-insiders` has no open-market purchase after 2025-08-15.
- **Officers' sales** in 2026 were $25.8 million on five filing days, each marked as made under a Rule 10b5-1 plan. The last was 5,000 shares for $7.0 million, filed on 2026-11-03.
- **A large holder.** One owner of more than 10% of the shares makes almost all of the sales in the store. Its last sale was filed on 2026-05-07.
- **Do not sum the sale values.** Three of that owner's filing days have impossible values (section 3).

## 3. The data

The price source is `yahoo-finance`, symbol `LLY`: 13,756 daily bars from 1972-06-01 to 2026-12-24. More datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, dividends and splits | No quotes |
| `sec-edgar` | 8-K events and forms | Its first results filing (Item 2.02) is on 2022-04-14 |
| `sec-xbrl` | Fundamentals as filed | No research spending, and no fourth-quarter EPS from 2020 |
| `sec-text` | The text of 108 of Lilly's 10-K, 10-Q and similar filings, from 1999 | The tables are dropped, so no revenue by product |
| `sec-insiders` | Daily sums of Form 4 trades | Impossible values on three days (below) |
| `sec-insider-owners` | Form 4 trades by owner | Numbers for the owners, not names |
| `alpha-vantage-earnings` | EPS beside the analysts' consensus, from 1996 | Adjusted EPS, as today's copy shows it |
| `index-history` | S&P 100 membership | Two records only (below) |
| `gdelt` | News mentions and emotions, from 2023 | Matches the company's name, not its products |

- **Impossible insider values.** `sell_value` is the filing's shares times its price, and some filings give the price in the wrong unit. For 2025-11-17, the store has 178,295 shares sold for $75.9 billion, or $425,738 a share. For 2023-08-29 it has $546,752 a share, and for 2025-02-25 it has $27,283. #4145 is the fault. The counts of shares are not affected. *Corrected on 2026-12-25:* the fetcher now divides such a price by the power of ten that brings it to the close. The sales of the three days become $183.8 million, $20.9 million and $53.4 million.
- **Results days.** `sec-edgar` has 22 filings under Item 2.02, from 2022-04-14 to 2026-10-29. Three of them, on 2022-04-14, 2022-12-13 and 2025-01-14, do not fall on a quarterly results date. The store does not say what they contain. A rule that reads `8-K 2.02` sees no Lilly results before 2022.
- **Index membership.** `index-history` has `LLY` as a non-member on 2008-12-02 and as a member on 2012-03-23. So the strategies that hold members as known at the time cannot hold `LLY` before March 2012.
- **False name changes.** `sec-edgar` has `name change` bars on 1994-10-14 and 2019-10-25. The 10-K names no change of the company's name in 2019. #2851 is the fault in the fetcher.
- **Splits and dividends:** the store has splits of 2 for 1 in 1986, 1989, 1995 and 1997. It has 218 dividends, the last of $1.73 on 2026-11-13, the ex-date.
- **The Elanco exchange** of 2019 was an offer to swap shares, not a distribution. So the price series needs no adjustment for it. But it cut stockholders' equity from $9.8 billion to $2.5 billion in one quarter, and it lifted net income in 2019 (`sec-xbrl`). A rule that reads book equity or the growth in earnings sees a jump that did not come from the business.
- **Gaps:** none longer than 7 days. The longest is from 2001-09-10 to 2001-09-17.
- **Survivorship:** `LLY` is in the registry because it is in the S&P 100 universe of the project's strategies. A list of today's members holds the companies that did well.

**What our copy cannot show, and better sources:**

- **Revenue by product** (the 10-Q's own tables, free, high): two medicines make most of the revenue, and the store has only the total.
- **Results filings before 2022** (EDGAR's older pages, free, high, #2762): the results-day rules see only 22 events.
- **Research spending** (`sec-xbrl`'s source, free, medium): to value research as capital, as the literature in section 5 does.
- **A point-in-time calendar of approvals and trial results** (openFDA and ClinicalTrials.gov, free, medium). The [BioPharmCatalyst review](../literature/biopharmcatalyst.md) found that the free sources cannot give past calendars.
- **Weekly US prescriptions** (paid, high): investors in this stock can follow volume between results.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py LLY` through 2026-12-24, unless the text says that this report computed them from `yahoo-finance`. They describe the past and test nothing.

- **Return and risk:** the stock returned 14.36% a year, at a volatility of 27.61%. Its Sharpe ratio over bills was 0.46 ± 0.14.
- **Largest loss:** 68.24%, from 2000-08-08 to 2009-03-05. It recovered 2,064 days later, in 2014.
- **Shape:** the skew is −0.20 and the kurtosis 17.60, against 3 for a normal distribution. The tail exponents are 3.01 ± 0.11 for losses and 2.85 ± 0.11 for gains, so both tails are heavy.
- **Autocorrelation:** returns show almost none at lags 1, 5 and 21 (0.022, 0.008 and −0.016, standard error 0.009). Absolute returns show 0.198, 0.140 and 0.092, so volatility clusters.
- **Calendar:** Wednesday has the highest daily mean (+0.110% ± 0.034%) and Friday the lowest (+0.029% ± 0.030%). November has the highest monthly mean (+0.148% ± 0.053%) and September the lowest (−0.024% ± 0.050%). These are the extremes of 17 means, so chance alone gives some large values.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. The daily mean was +0.092% ± 0.030%, +0.119% ± 0.033%, +0.031% ± 0.052% and +0.007% ± 0.045% in conditions 1 to 4. The daily standard deviation rose from 1.61% to 2.02%.
- **Benchmarks:** the correlation with SPY is 0.458, with a beta of 0.71 ± 0.02. With AGG it is 0.014, with GLD 0.034 and with BTC-USD 0.077. In 2026, the correlation with SPY was only 0.11 (computed by this report).
- **Peers** (computed by this report from daily total returns): the correlation with `MRK` is 0.50, with `PFE` 0.47, with `JNJ` 0.46, with `BMY` 0.45 and with `ABBV` 0.38. In 2026, each was between 0.44 and 0.49. So in 2026 the stock moved more with other drug companies than with the market.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst and the ten best days, from the store's total returns. The events happened at the same time as the moves, and this report did not test that they caused them. "Not checked" means that this report read no source for that day.

| Date | LLY | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2000-08-09 | −29.18% | −0.84% | Not checked. The start of the largest loss. The Prozac patent case was on appeal (the 10-Q of May 2000) |
| 1987-10-19 | −23.81% | no data | The crash of October 1987 |
| 2025-08-07 | −14.14% | −0.08% | Results for the second quarter of 2025, before the open |
| 1994-07-11 | −12.85% | −0.35% | Not checked |
| 2008-10-09 | −12.35% | −6.98% | Not checked. The market fell too |
| 1975-09-22 | −12.02% | no data | Not checked |
| 2025-05-01 | −11.66% | +0.71% | Results for the first quarter of 2025, before the open |
| 1999-04-19 | −11.47% | −1.54% | Not checked |
| 2016-11-23 | −10.51% | +0.05% | In November 2016, Lilly said that solanezumab failed its Phase III trial in Alzheimer's disease (the 10-K for 2016, which gives no day) |
| 2020-03-12 | −10.00% | −9.57% | The market fall of March 2020 |
| 2000-06-29 | +16.54% | −0.94% | Not checked |
| 2020-06-16 | +15.68% | +1.92% | Not checked |
| 2023-08-08 | +14.87% | −0.43% | Results for the second quarter of 2023, before the open |
| 2008-10-13 | +14.35% | +14.52% | Not checked. The market rose as much |
| 2025-04-17 | +14.30% | +0.14% | Not checked |
| 2020-11-04 | +13.44% | +2.23% | Not checked |
| 1986-03-19 | +13.29% | no data | Not checked |
| 2021-01-11 | +11.74% | −0.67% | In January 2021, Lilly said that donanemab met the main goal of a Phase II trial (the 10-K for 2020, which gives no day) |
| 2020-03-17 | +10.68% | +5.40% | A market rally in the Covid crash |
| 1987-09-11 | +10.61% | no data | Not checked |

**The patent loss of 2001.** The court of appeals held Lilly's later Prozac patent invalid on 2001-05-30. Generic copies came to the US market in early August 2001. Prozac's US sales were about 19% of all sales in the first half of that year (the 10-Q of November 2001). The largest loss began a year before the copies came. The stock returned −14.4% in 2001 and −17.6% in 2002.

**The loss of 2008.** Net income was −$2.07 billion. The purchase of ImClone and the settlement of the Zyprexa investigations, with a charge of $1.42 billion, caused it (the 10-K for 2008). The stock returned −21.2%.

**Results days.** On the 22 days with an Item 2.02 filing, the mean absolute return was 5.99%, against 1.37% on the other 1,156 days since April 2022. Twelve were rises and ten were falls. All of the last five were rises, from +3.81% to +10.33%. Twenty-two events are too few to test, and this is a description.

**The price does not always follow the surprise.** On 2025-08-07, EPS was 12% above the consensus in `alpha-vantage-earnings`, and the stock fell 14.14%. On 2025-05-01, EPS was 3% below, and the stock fell 11.66%.

**The recent years** (total returns, computed by this report): +31.1% in 2020, +66.1% in 2021 and +34.2% in 2022. They were +60.9% in 2023, +33.3% in 2024 and +40.2% in 2025. The return was +26.36% in 2026 to 2026-12-24. The low close of 2026 was $851.21 on 2026-04-29, the day before the first-quarter results. The high close, also the highest of the series, was $1,443.50 on 2026-11-13.

## 5. What drives it

1. **Demand for tirzepatide and orforglipron.** Two thirds of revenue comes from one group of medicines. The 10-Q says that changes in their volume "can have a disproportionate impact" on the results of any period. It names the uptake in US Medicare as one driver.
2. **Prices.** Realised prices fell in 2026 while volume rose. Lilly agreed with the US government to lower some prices. In return, Medicare patients got access to its obesity medicines at a discount from 2026-07-01 to 2027-12-31. China put Mounjaro on its reimbursement list, at a lower price (the 10-Q).
3. **Access through insurers.** In July 2025, CVS Caremark stopped covering Zepbound as a preferred obesity medicine on some plans, which cut access for those patients (the 10-K).
4. **Trial results and approvals.** In 2026, the FDA approved Foundayo for obesity, and Onswik, an insulin, for type 2 diabetes. The Phase 3 trials of retatrutide in obesity and in type 2 diabetes met their main goals (the 10-Q). The pipeline sets what replaces tirzepatide later.
5. **Patents.** Prozac shows what a loss of exclusivity can do (section 4). In July 2026, Lilly learned that several companies want FDA approval for generic copies of Mounjaro or Zepbound. They want it before some or all of the listed patents expire. Lilly sued them in August. A trial over a generic Verzenio is set for May 2028 (the 10-Q).
6. **US set prices.** The government's price for Jardiance applies from 2026. It chose Trulicity and Verzenio in January 2026, for prices from 2028 (the 10-Q).
7. **The market is a small part.** In 2026, the correlation with SPY was 0.11.

**Literature.** Reviews that the project has:

- [Misvaluing innovation](../literature/misvaluing-innovation.md): investors are slow to price a firm's past success in research. Its review names `LLY` among the drug companies on which to test that.
- [The valuation of research spending](../literature/rd-stock-valuation.md): accounts expense research at once, so book value understates a drug company's capital.
- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it. The drift was smallest in large firms.
- [Event studies](../literature/event-studies.md): the method to measure a return around a dated event, such as the results days in section 4.
- [BioPharmCatalyst](../literature/biopharmcatalyst.md): large moves in drug stocks come on the days of approvals and trial results, but the free sources give no past calendar.
- [Quantitative momentum](../literature/quantitative-momentum.md): rules that buy past winners. `LLY` has risen each year since 2017, so such a rule has often had a reason to hold it.
- [Clinical trial stock reactions](../literature/clinical-trial-stock-reactions.md): studies 13,807 clinical trials (2000 to 2020) and shows sponsor size separates big-pharma gap risk from early-biotech tail swings.
- [Biopharma news event study](../literature/biopharma-news-event-study.md): studies 503,107 news releases across 1,012 firms. Negative clinical setbacks move stocks up to −13%, while big pharma reacts strongly to financial news.
- [Loss of market exclusivity](../literature/loss-of-market-exclusivity-investment.md): shows patent cliffs cut pharmaceutical research spending by about 25% over two years. It frames `LLY`'s incretin concentration risk.
- [Clinical trial success rates](../literature/clinical-trial-success-rates.md), [Biopharmaceutical investment returns](../literature/biopharmaceutical-investment-returns.md), and [Financing biomedical innovation](../literature/financing-biomedical-innovation.md): establish industry base rates and the risk-return split between commercial pharma and early biotech.

Papers with open issues and no review yet:

- **#910:** Lakonishok and Lee (2001) study whether insiders' trades predict returns.
- **#911:** Cohen, Malloy and Pomorski (2012) split insiders' trades into routine and opportunistic ones.
- **#1365:** Frazzini and Lamont (2007), on the higher returns of stocks in the months when they announce results.

## 6. What the project knows

The strategies below have `LLY` in their universe. None trades it alone, so no verdict is about `LLY` itself. Most hold S&P 100 members as known at the time, so they can hold `LLY` only from March 2012 (section 3). This report did not check how often each held it.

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
| `ibb-lly-innovation-leaders-switch` | 1973 | 8.5% | 0.33 | 0.56 | candidate |
| `jnj-pharma-peer-rotation` | 1962 | 8.8% | 0.30 | 0.54 | candidate |
| `emotion-sadness-tail-drop-21d` | 2023 | 20.0% | 0.99 | 0.91 | **rejected** |
| `insider-copy-hashed` | 2008 | 17.0% | 0.80 | 1.00 | **rejected** |
| `graham-defensive-eight` | 2016 | 16.4% | 0.78 | 0.91 | **rejected** |
| `har-news-hold-vol-managed-open-wide` | 2024 | 12.7% | 0.78 | 0.93 | **rejected** |
| `graham-defensive-count` | 2016 | 14.5% | 0.74 | 0.91 | **rejected** |
| `emotion-disgust-jump-21d` | 2023 | 13.8% | 0.69 | 0.91 | **rejected** |
| `narrative-dcf-sp100` | 2020 | 17.9% | 0.60 | 0.94 | **rejected** |
| `graham-record-yield-momentum` | 2016 | 10.4% | 0.59 | 0.91 | **rejected** |
| `emotion-sadness-jump-21d` | 2023 | 12.3% | 0.56 | 0.91 | **rejected** |
| `emotion-surprise-jump-21d` | 2023 | 11.8% | 0.55 | 0.91 | **rejected** |
| `insider-copy-purchases-hashed` | 2008 | 11.6% | 0.55 | 1.00 | **rejected** |
| `insider-copy-opportunistic-hashed` | 2008 | 10.4% | 0.47 | 1.00 | **rejected** |
| `emotion-fear-jump-21d` | 2023 | 10.3% | 0.45 | 0.91 | **rejected** |
| `emotion-anger-jump-5d` | 2023 | 10.4% | 0.45 | 0.98 | **rejected** |
| `emotion-anger-jump-21d` | 2023 | 10.2% | 0.45 | 0.91 | **rejected** |
| `insider-copy-purchases-skilled` | 2008 | 9.3% | 0.44 | 1.00 | **rejected** |
| `insider-net-buyers` | 2008 | 8.8% | 0.43 | 1.00 | **rejected** |
| `insider-copy-opportunistic-skilled` | 2008 | 8.7% | 0.41 | 1.00 | **rejected** |
| `har-news-hold-vol-managed-open` | 2024 | 8.1% | 0.40 | 0.93 | **rejected** |
| `emotion-sadness-jump-5d` | 2023 | 9.9% | 0.40 | 0.98 | **rejected** |
| `har-hold-vol-managed-open` | 2024 | 8.0% | 0.40 | 0.93 | **rejected** |
| `insider-copy-skilled` | 2008 | 8.3% | 0.39 | 1.00 | **rejected** |
| `sp100-calm-conditions` | 2008 | 5.8% | 0.38 | 0.98 | **rejected** |
| `har-news-vol-managed-open` | 2024 | 7.7% | 0.37 | 0.93 | **rejected** |
| `har-vol-managed-open` | 2024 | 7.7% | 0.36 | 0.93 | **rejected** |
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
| `emotion-anticipation-jump-21d` | 2023 | −19.1% | −1.78 | 0.91 | **rejected** |
| `emotion-joy-jump-21d` | 2023 | −19.3% | −1.78 | 0.91 | **rejected** |
| `emotion-joy-jump-5d` | 2023 | −26.3% | −2.29 | 0.98 | **rejected** |
| `emotion-anticipation-jump-5d` | 2023 | −26.4% | −2.31 | 0.98 | **rejected** |
| `sp100-weekly-reversal` | 2008 | −45.7% | −3.62 | none | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |
| `sp100-post-inclusion-fade` | 1962 | 4.6% | none | none | **rejected** |

- **`jnj-pharma-peer-rotation`** is the closest to the stock. It holds two of `JNJ`, `LLY`, `MRK`, `ABBV` and `PFE` by past return. Its Sharpe ratio of 0.30 is below the 0.54 of buying and holding the five.
- **The biotech strategies** hold `LLY` among 13 drug stocks. `biotech-ten-pct-owner-buyers` needs a filing by a 10% owner and an insider's purchase. Lilly's large holder files often (section 2), so the first condition is often true for `LLY` for a reason that says little about the company.
- **The `insider-copy` strategies** read the dollar values of insiders' trades. For `LLY`, three days of those values are impossible (#4145). This report did not measure the effect on the records. #4145 has since corrected the values and rerun the strategies.
- **The results-day rules**, such as `pead-sp100-sue` and `sp100-announcement-month`, read `8-K 2.02`, which our copy has for `LLY` only from 2022.
- **The emotion strategies:** `papers/market-psychology/README.md` puts `LLY` third among the members for sadness in GDELT's news (9.40 words per 1,000). A company whose medicines treat disease draws words about disease, so this is not a measure of investors' mood.

**Earlier draws.** No earlier draw names `LLY`. `draw-1224163145`, this one, is its first research draw. Of its peers, [ABBV](ABBV.md), [JNJ](JNJ.md) and [PFE](PFE.md) have reports.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-24. The returns below come from `scripts/ticker_news.py`, against SPY.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-14 | No company event in our data | — | +3.62% | +4.70% |
| 2026-10-15 | No company event in our data | — | +3.55% | +3.26% |
| 2026-10-29 | Results for the third quarter (8-K accepted 11:03 UTC) and the 10-Q (15:35 UTC) | The results came before the open, so the same session | +6.63% | +7.01% |
| 2026-10-30 | The session after the results | — | +3.19% | +4.96% |
| 2026-11-05 | No company event in our data. The market fell | — | −3.76% | +0.65% |
| 2026-11-09 | No company event in our data. The market rose | — | +4.28% | +1.91% |
| 2026-11-13 | Ex-dividend date of the $1.73 dividend, declared in October | Known in advance | +1.26% | +1.62% |
| 2026-12-11 | FDA approved Foundayo (orforglipron) for type 2 diabetes | During the session | +0.36% | +0.10% |
| 2026-12-14 | Next session after the Foundayo diabetes approval | — | −0.84% | +0.28% |

- **The quarter's results.** Diluted EPS was $7.22 (`sec-xbrl`). Adjusted EPS was $7.48, against a consensus of $5.38 (`alpha-vantage-earnings`). The gross margin rose by 1.0 percentage point. Research spending rose 23%, and selling and administrative spending 14% (the 10-Q).
- **What else the 10-Q told the market on 2026-10-29.** Lilly bought Merida Biosciences in October for up to $2.9 billion. The US tax authority began to examine the tax years 2022 to 2024 in October. In September, an appeals court refused to rehear the Emgality patent case. Its ruling of April was for Teva and against Lilly.
- **Insiders.** One officer sold 5,000 shares for $7.0 million under a plan, filed on 2026-11-03. No insider bought.
- **The stock** closed at $1,157.08 on 2026-09-30 and at $1,349.81 on 2026-12-24. Its total return was +16.80% for the quarter. It stood 6.5% below its 2026-11-13 high close of $1,443.50.

**News and emotions.** `gdelt` gives 4,565 mentions in 2026Q4 to 2026-12-13, covering 74 days of the quarter. Its share was 6.6 per 10,000 articles. That is above the 5.3 of 2026Q3, but below the 9.0 peak of 2025Q4. Fear (4.25 words per 1,000) and sadness (11.58) were each the highest of the 16 quarters while the stock rose. So these words track disease coverage rather than investor mood. The busiest day was 2026-10-28 (684 mentions), the day before third-quarter results. The next were 2026-10-29 (196), the results day, 2026-11-10 (174), 2026-11-07 (142), a Saturday, and 2026-10-12 (141).

### Ahead

Known events from 2026-12-25 to the end of 2027Q1 (2027-03-31). Dates without a company announcement reflect past filing schedules in the store.

- **Results for the fourth quarter of 2026:** the last two came on 2025-02-06 and 2026-02-04, before the open. So the next will probably come in early February 2027.
- **An early update is possible.** Lilly filed an Item 2.02 on 2025-01-14, and the stock fell 6.59% that day. It filed none in January 2026.
- **The 10-K:** the last two were accepted on 2025-02-19 and 2026-02-12.
- **The dividend:** the February ex-dates were 2025-02-14 and 2026-02-13. The dividend rose each February from 2023. The store has no declaration of the next one.
- **Officers' plans to sell:** three plans, for up to 30,655 shares in all, expire on 2027-02-10. The largest is Hakim's, for up to 22,591 shares (the 10-Q).
- **Approvals:** the EU's medicines committee gave positive opinions on orforglipron and on Onswik. The FDA approved Foundayo (orforglipron) for type 2 diabetes on 2026-12-11, leaving European commercial rollouts ahead in 2027.
- **Index:** `LLY` is an S&P 100 member as `index-history` knows it.
- **Data:** #4145 corrected the insider values on 2026-12-25. #2762 may add the results days before 2022.

**Company risk.** The store shows no announced split, merger of Lilly itself or spin-off, and no sign of a delisting. The main risk that the filings show is the weight of one group of medicines.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`. One company gives too few events to test, so each idea uses many stocks.

- **Buy when several insiders buy after a fall on results.** In August 2025, eight of Lilly's insiders bought within six sessions of a 14% fall (section 2). Rule: find the S&P 100 members that fell more than 8% on an Item 2.02 day. Hold a member for six months when at least three insiders buy in the open market in the ten sessions after. Source: Lakonishok and Lee (2001, #910), and Cohen, Malloy and Pomorski (2012, #911). It is a trial in the family of `insider-open-market-buyers`. It counts buyers, so #4145 does not touch it. Refuted if the net return is not above equal weights of the members after costs and tax, or if the DSR is under 0.95. `data_through: 2026-12-24`.
- **Hold only the members that move most on their results.** Lilly's results days moved it four times as much as other days (section 4). Rule: each week, take the members that expect results within six days. Rank them by the past ratio of results-day moves to other days' moves, and hold the top third. Source: Frazzini and Lamont (2007, #1365). It is a trial in the family of `sp100-announcement-month`. Refuted if it does not beat that strategy's recorded net Sharpe ratio by more than the standard error, or if the DSR is under 0.95. `data_through: 2026-12-24`.
- **Follow the price, not the surprise, when they disagree.** On 2025-08-07, EPS beat the consensus and the stock fell 14% (section 4). Rule: on each member's results day, find those with EPS above the consensus and a return more than 3% below SPY's. Hold them short against SPY for 20 sessions. Source: [post-earnings drift](../literature/post-earnings-drift.md), which predicts the opposite sign from the surprise alone. Refuted if the mean net return over 20 sessions is not positive with a t-statistic over 2, or if the DSR is under 0.95. `data_through: 2026-12-24`.
- **Switch between `LLY` and low-correlation macro or defensive peers.** `LLY` returned 14.36% a year since 1972 but suffered a 68.24% patent-cliff drawdown from 2000 to 2009. Rule: each month, hold the stronger of `LLY` or a pairing (`SPY`, `GLD`, `TLT`, `JNJ`, `SCHD`) by 126-day return when its 200-day trend is positive, at 15% target volatility. Source: [loss of market exclusivity](../literature/loss-of-market-exclusivity-investment.md) and [biopharma news event study](../literature/biopharma-news-event-study.md). Refuted if net Sharpe fails to reach DSR 0.95 or does not compress maximum drawdown against 1/N buy-and-hold. `data_through: 2026-12-24`.
