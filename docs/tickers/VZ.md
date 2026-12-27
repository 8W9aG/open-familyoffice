---
ticker: VZ
written: 2026-12-27T02:00:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  Verizon Communications (VZ) is the largest U.S. wireless carrier by revenue, pairing a 5.5%
  dividend yield with more than $158 billion in debt and a 0.60 beta to SPY. Its 43-year history
  reaches a total-return all-time high of $51.29 on 2026-12-24 while staying 17.9% below its 1999
  nominal price peak. A 2025 leadership overhaul and the 2026 Frontier fiber acquisition frame its
  current turnaround, though our copy lacks intraday quotes and granular subscriber series.
sources:
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000732712
  - https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://finance.yahoo.com/
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
  - https://www.verizon.com/about/investors
  - https://www.verizon.com/about/news
  - https://www.verizon.com/about/our-company/executive-bios
---

## 1. What it is

`VZ` is the common stock of Verizon Communications Inc. It trades on the New York Stock Exchange in U.S. dollars (`registry/tickers/VZ.yaml`). Its SEC filer number (CIK) is 732712.

- **Size and leverage.** Verizon reported 4,226 million basic weighted-average shares in FY2025 (2025 Form 10-K, filed 2026-02-17). At the close of $51.29 on 2026-12-24, equity market capitalization is about $216.8 billion. Total debt stood at $158.2 billion at year-end 2025 before the Frontier close.
- **Business segments.** FY2025 consolidated operating revenue totaled $138.19 billion (2025 Form 10-K). Verizon Consumer Group generated $106.81 billion (77.3%), and Verizon Business Group generated $29.07 billion (21.0%).
- **Frontier acquisition.** On 2026-01-20, Verizon closed its $20 billion acquisition of Frontier Communications (Verizon press release and SEC filings, January 2026). Verizon paid $38.50 per share in cash (roughly $9.8 billion) and assumed about $12.9 billion of Frontier debt at fair value. The deal expanded Verizon's fiber footprint across 31 states and Washington, D.C.
- **2026 operating scale.** In Q3 2026 (reported 2026-10-26), revenue reached $34.31 billion (+1.5% year over year), and diluted EPS rose 6.8% to $1.25 (Verizon Q3 2026 release). Adjusted EPS hit $1.31, consolidated Adjusted EBITDA reached a record $13.8 billion (40.2% margin), and free cash flow rose 12.1% to $7.8 billion. Postpaid phone net additions reached 406,000, and total broadband connections reached 17.4 million.

**Venue, hours, and costs.** Regular NYSE hours run 09:30 to 16:00 Eastern Time. Over the last 252 trading days, median daily volume reached 23.66 million shares ($1,104.12 million). The registry records a 2.06 basis-point quoted spread from SEC market data since 2013. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), commission is $0.005 per share ($1.00 minimum), or about 0.97 basis points at $51.29. Default short-borrow fee is 0.20% per year.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow standard equity rules in each jurisdiction:

- **US (2026):** FIFO with wash-sale rules. The long-term capital gains rate applies after 12 months.
- **UK (2026/27):** Same-day, 30-day, then Section 104 pooling, with a GBP 3,000 annual allowance.
- **Australia (2026-27):** FIFO with a 50% discount after 12 months.
- **New Zealand (2026-27):** Tax rules treat trading gains as ordinary income.
- **UAE (2026):** No personal capital gains tax.
- **Dividends:** US withholding is 0% (US), 15% (UK, Australia, New Zealand), or 30% (UAE). In 2026, `VZ` paid four quarterly dividends totaling $2.814 per share (5.49% trailing yield at $51.29). On 2026-12-03, the board declared a $0.7075 quarterly dividend ($2.83 annualized, 5.52% forward yield).

## 2. Who runs it

- **Dan Schulman (Chief Executive Officer).** Verizon's board appointed Schulman CEO effective 2025-10-06, replacing Hans Vestberg (Form 8-K, October 2025, and 2026 DEF 14A). Schulman joined Verizon's board in 2018 and served as Lead Independent Director. He led PayPal as President and CEO from 2014 to 2023 after its 2015 spin-off from eBay. Payments volume expanded sharply under him before post-2021 multiple compression. Earlier, he founded Virgin Mobile USA (sold to Sprint Nextel in 2009) and held senior roles at American Express, Priceline, and AT&T. Public biographies list no SEC enforcement action or accounting restatement during his tenure.
- **Anthony T. "Tony" Skiadas (Executive Vice President and Chief Financial Officer).** Verizon promoted Skiadas to CFO effective 2023-05-01 (company announcement, 2023, and 2026 DEF 14A). A company veteran since joining Bell Atlantic Mobile in 1996, he previously served as Senior Vice President, Controller, and principal accounting officer. During the October 2025 transition, he stayed on as CFO with a multi-year retention award through late 2027.
- **Mark T. Bertolini (Chair of the Board).** Bertolini became independent Board Chair in October 2025 after joining Verizon's board in 2015 (Form 8-K, October 2025, and 2026 DEF 14A). He serves as CEO of Oscar Health (since 2023) and previously served as Co-CEO of Bridgewater Associates. From 2010 to 2018, he led Aetna as CEO and Chair until CVS Health acquired the insurer.
- **Hans Vestberg (former Chairman and CEO).** Vestberg led Verizon from 2018 until his October 2025 removal following subscriber losses and share underperformance (Form 8-K, October 2025). He remained a Special Advisor through 2026-10-04 to support the Frontier integration.
- **Insider trading (`sec-insiders`, CIK 732712).** Our store holds 877 unique Form 4 filing days from 2006-01-03 to 2026-12-21. Open-market buys occurred on 17 days ($5.55 million total), against 157 days with sales ($149.21 million total). In 2026 through 2026-12-21, insiders logged 51 filing days with $0.00 million in open-market buys and $16.29 million in sales. Our aggregated `sec-insiders` series sums daily activity across officers and directors and does not split trades by individual executive name.

**Hindsight.** We know Schulman's record at PayPal and Bertolini's record at Aetna only after the fact. Past executive records describe history and do not establish an edge.

## 3. The data

The primary price source is `yahoo-finance` (`VZ`), with 10,858 daily bars from 1983-11-21 to 2026-12-24. Additional datasets cover filings, fundamentals, index membership, insiders, institutional holders, and news.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily OHLCV, splits, and dividends | No intraday quotes, survivorship-biased universe |
| `sec-edgar` | Filing events such as 8-K Item 2.02 | 18 events in our copy for CIK 732712 |
| `sec-xbrl` | As-filed quarterly and annual fundamentals | Starts in 2007, Q4 standalone rows often absent |
| `index-history` | S&P 100 membership | Starts December 2008, can lag index changes |
| `sec-insiders` | Daily Form 4 open-market sums | Aggregates across all filers |
| `gdelt` | Hourly news mention counts and emotion scores | Starts 2023, coverage lags by roughly two weeks |

- **Gaps:** No gap exceeds 7 calendar days. The longest runs from 2001-09-10 to 2001-09-17 during the post-9/11 NYSE closure.
- **Pre-merger history and spin-offs.** History from 1983-11-21 through June 2000 reflects Bell Atlantic Corporation before its GTE merger (`sec-edgar` logs the name change on 2000-09-13). The store records three 2-for-1 splits (1986-04-18, 1990-05-02, 1998-06-30). It also records three spin-off adjustments: 1.0381 on 2006-11-20, 1.0047 on 2008-04-01, and 1.0662 on 2010-07-02 (Frontier wireline divestiture).
- **Dividends:** 170 cash dividends since 1984-03-26. Quarterly ex-dates fall near the 10th of January, April, July, and October. Because adjusted close reinvests dividends, nominal prices and total returns diverge sharply over multi-decade horizons.
- **Survivorship:** `VZ` sits in the registry as an S&P 100 survivor. Failed or acquired telecom peers such as WorldCom, Sprint, and Nextel are absent.

**What our copy cannot show, and better sources:**

- **Wireless subscriber KPIs and ARPU** (Verizon quarterly earnings supplements, free, high): postpaid phone churn, net adds, and fixed-wireless growth drive earnings reactions.
- **FCC spectrum auction and satellite-licensing filings** (FCC Electronic Comment Filing System, free, medium): captures competitive spectrum shocks like SpaceX's October 2026 deal.
- **Corporate bond spreads and maturity walls** (FINRA TRACE, paid, high): tracks Verizon's $158 billion debt refinancing costs directly.
- **Consensus earnings estimates** (paid, medium): needed for true earnings-surprise models.

## 4. How it behaves

Numbers below come from `scripts/ticker_profile.py VZ` through 2026-12-24 and describe the past without testing an edge.

- **Full-history return and risk (1983–2026):** +9.62% annual return, 23.61% annual volatility, and 0.36 ± 0.15 Sharpe ratio over `DTB3`. Largest loss was −56.87% from 1999-10-04 to 2002-07-23 during the telecom bubble collapse, requiring 3,171 calendar days to recover on a total-return basis.
- **Nominal ceiling versus total return:** `VZ` closed at $51.29 on 2026-12-24, setting a new total-return all-time high (0.00% drawdown). On a raw price basis, it remains 17.94% below its $62.50 peak from 1999-10-04. Dividends account for almost all net wealth creation over the last quarter century.
- **Distribution:** Slight positive skew of 0.20 and heavy kurtosis of 11.21 (normal = 3). Hill tail exponents are 2.80 ± 0.12 (lower) and 2.93 ± 0.13 (upper), showing fat tails on both sides. The largest single-day gains occurred on 2008-10-28 (+14.63%), 1987-10-20 (+14.05%), 2000-03-01 (+12.26%), and 2026-01-30 (+11.83%, Q4 2025 earnings). The sharpest drops occurred on 1987-10-19 (−17.55%), 2002-07-22 (−11.85%), 2000-08-08 (−11.23%), and 2026-10-09 (−8.75%, SpaceX spectrum deal).
- **Autocorrelation:** Raw return autocorrelation is −0.040 at lag 1, −0.010 at lag 5, and 0.009 at lag 21 (IID SE 0.010), indicating short-horizon mean reversion. Absolute-return autocorrelation is strong at 0.268, 0.194, and 0.143, confirming persistent volatility clustering.
- **Calendar:** Friday posts the highest daily mean (+0.133% ± 0.031%) and Wednesday the lowest (−0.011% ± 0.031%). October is the strongest month (+0.122% ± 0.062%) and February the weakest (−0.062% ± 0.049%).
- **Market conditions (`VIXCLS`, `T10Y2Y`):** Daily means remain positive in all four regimes. Condition 1 averages +0.051% ± 0.024% and condition 2 averages +0.044% ± 0.027%. Condition 3 averages +0.023% ± 0.048% and condition 4 averages +0.021% ± 0.041% (std 1.807%). This resilience reflects defensive cash-flow demand during equity turbulence.
- **Benchmarks:** Correlation with `SPY` is 0.458 with a Newey-West beta of 0.60 ± 0.02. Correlations with `AGG` (−0.019, beta −0.08 ± 0.09), `GLD` (0.002, beta 0.00 ± 0.03), and `BTC-USD` (0.040, beta 0.01 ± 0.01) are near zero.
- **Dependency graph:** No usable edge in the latest build.
- **2026 performance:** Through 2026-12-24, `VZ` gained +34.31% year to date in total return (+25.93% price) and +13.55% in Q4 2026 (+11.82% price).
- **Peers:** Daily returns correlate at +0.662 with `T` (n = 10,857), +0.511 with `SCHD`, +0.459 with `SPYD`, and +0.397 with `KO`. Correlations with `TMUS`, `CMCSA`, `TLT`, and `IEF` are +0.361, +0.329, −0.136, and −0.138.

## 5. What drives it

1. **Yield-seeking clienteles and empirical equity duration.** [Reaching for Dividends](../literature/reaching-for-dividends.md) (Jiang & Sun, 2020) shows high-dividend stocks behave like long-duration assets because falling yields drive mutual-fund inflows into income equities. [Bond-like stocks](../literature/bond-like-stocks.md) (Baker & Wurgler, 2012) and [Implied Equity Duration](../literature/implied-equity-duration.md) (Dechow, Sloan & Soliman, 2004) reinforce this channel.
2. **Priced interest-rate risk and capital intensity.** [The Pricing of Interest-Rate Risk](../literature/pricing-interest-rate-risk-stocks.md) (Sweeney & Warga, 1986) documents priced interest-rate risk concentrated in capital-intensive utilities. Verizon's $158.2 billion debt load and recurring spectrum and fiber capex expose equity holders to refinancing costs.
3. **Forced CEO turnover and restructuring.** [Performance Changes Following Top Management Dismissals](../literature/top-management-dismissals.md) (Denis & Denis, 1995) finds that forced CEO dismissals follow operating deterioration and precede downsizing and margin recovery. Verizon's October 2025 replacement of Vestberg with Schulman, headcount cuts, and 2026 EBITDA margin expansion mirror that pattern.
4. **Wireless oligopoly and broadband convergence.** Competition among `VZ`, `T`, `TMUS`, cable operators (`CMCSA`), and low-Earth-orbit satellite entrants determines subscriber churn, device subsidies, and pricing power.
5. **Low-beta defensive profile.** [Betting against beta](../literature/betting-against-beta.md) predicts higher risk-adjusted returns for low-beta equities (`VZ` beta 0.60). [The Dividend Disconnect](../literature/dividend-disconnect.md) explains investor demand for Verizon's 5.5% cash yield.

## 6. What the project knows

Before the dedicated `vz-*` strategy suite, `VZ` appeared inside broad S&P 100 cross-section strategies. Specifically, `accruals-sp100` (candidate, net Sharpe 1.01) and `financial-comps-sp100` (candidate, net Sharpe 0.53) include `VZ` in their registered universe. No earlier research draw targeted `VZ` individually, so this report establishes its baseline profile.

## 7. This quarter

### The quarter's news

Material Q4 2026 events through 2026-12-24:

- **2026-10-09 (SpaceX deal and ex-dividend):** After the 2026-10-08 close, SpaceX announced an $8 billion 800 MHz spectrum deal (market news, October 2026). The deal stoked fears of direct Starlink Mobile competition, and 2026-10-09 was also Verizon's $0.708 ex-dividend date. In the 2026-10-09 session, `VZ` fell −8.61% (−9.21% less `SPY`, `scripts/ticker_news.py VZ`).
- **2026-10-26 (Q3 2026 earnings, before open):** Verizon reported $34.31 billion in revenue and $1.31 adjusted EPS (Verizon press release, 2026-10-26). Postpaid phone net adds reached 406,000, and free cash flow hit $7.8 billion. Management raised full-year 2026 guidance for the third consecutive quarter, though revenue edged below consensus. In the 2026-10-26 session, `VZ` fell −3.49% (−4.20% less `SPY`).
- **2026-12-03 (Q4 2026 dividend declaration, before open):** Verizon declared a $0.7075 quarterly dividend (Verizon press release, 2026-12-03). The payout goes to holders of record on 2027-01-08 and pays on 2027-02-01. In the 2026-12-03 session, `VZ` returned −0.82% (−0.86% less `SPY`).

**GDELT news volume and emotions (`scripts/ticker_news.py VZ`).** Through 2026-12-13 (74 days of 2026Q4), `VZ` logged 3,661 mentions, a 5.3 per 10,000 share of `_all` articles. That share matches 2026Q3 (5.3) and sits near the middle of its 2023–2026 range (4.3 to 9.3). Emotion rates averaged 4.77 anger, 2.71 fear, and 7.89 sadness words per 1,000 words, close to historical norms. The busiest days were 2026-10-12 (189 mentions) and 2026-10-09 (174), matching the SpaceX spectrum shock. Other peaks fell on 2026-11-16 (144), 2026-12-02 (128, before the dividend announcement), and 2026-10-19 (123). `registry/tickers/VZ.yaml` matches `verizon communications`. Coverage lags after 2026-12-13 (11 days uncounted).

### Ahead

Key milestones from 2026-12-24 through 2027Q1 (2027-03-31):

- **Q4 2026 dividend ex-date and payment:** Ex-dividend and record date fall on 2027-01-08 ($0.7075 per share), with payment on 2027-02-01 (Verizon press release, 2026-12-03).
- **FY2026 Q4 earnings release:** Prior annual schedules (FY2025 reported 2026-01-30) point to late January 2027. Investors will track 2027 guidance, Frontier fiber synergy targets, and net debt reduction.
- **Q1 2027 dividend declaration:** Historically announced in early March for an early April ex-date.
- **Index membership:** S&P Dow Jones Indices lists no scheduled S&P 100 change for `VZ`.

## 8. Ideas

Each idea comes after inspecting history through `data_through` and counts as a trial split at `data_through`. None is evidence of an edge.

- **Switch between `VZ` and `SPY` on 10-year Treasury yield regimes (`DGS10`).** Hold `VZ` when the 21-day mean of `DGS10` sits at or below its 252-day median, and `SPY` otherwise. Source: [Reaching for Dividends](../literature/reaching-for-dividends.md) and [Bond-like stocks](../literature/bond-like-stocks.md). Refuted if net Sharpe trails 1/N `VZ`/`SPY` or fails DSR/StepM. `data_through: 2026-12-24`.
- **Rotate between `VZ` and telecom peers (`T`, `TMUS`, `CMCSA`) on 126-day dual momentum.** Hold the stronger trailing 6-month carrier when its 200-day return is positive, scaled to 15% volatility, else `DTB3`. Source: section 4 peer correlations (`+0.662` with `T`, `+0.361` with `TMUS`, `+0.329` with `CMCSA`). Refuted if net Sharpe fails to beat 1/N after costs. `data_through: 2026-12-24`.
- **Condition `VZ` exposure on high-yield credit spreads (`BAMLH0A0HYM2`).** Hold `VZ` scaled to 15% volatility when `BAMLH0A0HYM2` sits below its 252-day median and 126-day trend is positive, else `DTB3`. Source: [The Pricing of Interest-Rate Risk](../literature/pricing-interest-rate-risk-stocks.md) and section 1 leverage ($158.2 billion debt). Refuted if net Sharpe trails buy-and-hold `VZ` or DSR falls below 0.95. `data_through: 2026-12-24`.
- **Test a cross-sectional forced-CEO-turnover rule on S&P 100 `sec-edgar` 8-K Item 5.02 filings.** Go long firms following forced CEO departures after trailing 12-month underperformance. Source: [Performance Changes Following Top Management Dismissals](../literature/top-management-dismissals.md) and section 2. Refuted if equal-weight post-turnover returns fail to beat `SPY` out of sample across registered S&P 100 firms. `data_through: 2026-12-24`.
