---
ticker: LMT
written: 2026-12-26T11:00:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  Lockheed Martin (LMT) is the largest U.S. defense prime contractor, generating 72% of sales from
  the U.S. government across fighter jets, missile defense, helicopters, and space systems. Its
  post-1995 history shows a 0.54 beta to SPY, heavy conflict-driven news anger, and a record
  $292.0 billion backlog in Q3 2026. Our copy extends back to 1962 through pre-merger Lockheed
  Corporation, so pre-1995 drawdowns reflect a different company.
sources:
  - https://www.sec.gov/search-filings/edgar-application-programming-interfaces
  - https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://finance.yahoo.com/
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
  - https://investors.lockheedmartin.com/
  - https://news.lockheedmartin.com/
  - https://www.lockheedmartin.com/en-us/who-we-are/leadership-governance.html
  - https://www.theocc.com/
---

## 1. What it is

`LMT` is the common stock of Lockheed Martin Corporation. It trades on the New York Stock Exchange in U.S. dollars (`registry/tickers/LMT.yaml`). Its SEC filer number (CIK) is 936468.

- **Size.** The latest 10-Q in `sec-xbrl` reports 231,004,640 shares outstanding on 2026-10-19. At the close of $624.79 on 2026-12-24, equity market capitalization is about $144.3 billion.
- **Business segments.** Lockheed Martin reported $75.05 billion in FY2025 net sales across four segments (2025 Form 10-K). Aeronautics generated $30.26 billion (40.3%), Rotary and Mission Systems $17.31 billion (23.1%), Missiles and Fire Control $14.45 billion (19.3%), and Space $13.03 billion (17.4%).
- **Customer concentration.** The U.S. government accounted for 72% of FY2025 consolidated sales, including 63% from the Department of Defense. International and commercial customers made up the remaining 28%.
- **2026 operating scale.** In Q3 2026 (reported 2026-10-22), Lockheed Martin posted $20.7 billion in sales (+11% year over year). Net earnings reached $1.8 billion ($7.97 diluted EPS), and free cash flow hit $3.0 billion. Record backlog reached $292.0 billion after a $52.5 billion multi-year PAC-3 MSE interceptor award. The company delivered 43 F-35 aircraft in Q3 2026 (1,387 cumulative). Management raised FY2026 guidance to $80.0–$82.0 billion in sales, $30.35–$30.75 in EPS, and $7.8–$8.0 billion in free cash flow.
- **News tone.** [Which Emotions Does Each Stock Bring Out in the News?](../../papers/market-psychology/README.md) measures GDELT news text across 132 S&P 100 stocks from 2023. `LMT` shows the highest anger rate in the index at 9.42 words per 1,000 (2.7 times the mean) due to military conflict reporting.

**Venue, hours, and costs.** Regular NYSE hours run 09:30 to 16:00 Eastern Time. Over the last 252 trading days, median daily volume was 1.24 million shares ($697.3 million). The registry records a 2.38 basis-point quoted spread from SEC market data since 2013. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), commission is $0.005 per share ($1.00 minimum), or about 0.08 basis points at $624.79. Default short-borrow fee is 0.20% per year.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow standard equity rules in each jurisdiction:

- **US (2026):** FIFO with wash-sale rules. The long-term capital gains rate applies after 12 months.
- **UK (2026/27):** Same-day, 30-day, then Section 104 pooling, with a GBP 3,000 annual allowance.
- **Australia (2026-27):** FIFO with a 50% discount after 12 months.
- **New Zealand (2026-27):** Tax rules treat trading gains as ordinary income.
- **UAE (2026):** No personal capital gains tax.
- **Dividends:** US withholding is 0% (US), 15% (UK, Australia, New Zealand), or 30% (UAE). On 2026-10-09, the board raised the quarterly dividend 4.3% to $3.60 per share ($14.40 annualized, ~2.30% yield at $624.79), marking 24 consecutive annual increases.

## 2. Who runs it

- **James D. Taiclet (Chairman, President, and Chief Executive Officer).** Taiclet joined Lockheed Martin's board in January 2018 (company leadership disclosures, 2026). He became President and CEO in June 2020, succeeding Marillyn Hewson, and added Chairman in March 2021. A U.S. Air Force Academy graduate (1982) and former C-141B pilot who flew in Operation Desert Shield, he previously worked at McKinsey, Pratt & Whitney, and AlliedSignal/Honeywell Aerospace. From 2001 to 2020 he led American Tower Corporation, expanding its market capitalization from roughly $2 billion to over $100 billion as a global REIT. Public leadership biographies list no SEC enforcement action or accounting restatement during his tenure.
- **Evan T. Scott (Chief Financial Officer).** Scott became CFO in April 2025, succeeding Jesus "Jay" Malave, who departed to pursue other opportunities (Lockheed Martin announcement, April 2025). A 26-year company veteran promoted from within, Scott previously served as corporate treasurer and as CFO of multiple operating units.
- **Insider trading (`sec-insiders`, CIK 936468).** Our local store holds 344 Form 4 filing days from 2006-01-04 to 2026-12-08. Open-market buys occurred on 14 days ($4.29 million total), against 116 days with sales ($647.90 million total). In 2026 through 2026-12-08, insiders logged 15 filing days with $0.00 million in open-market buys and $0.12 million in sales. Our aggregated `sec-insiders` series sums daily activity across officers and directors and does not split trades by individual executive name.

**Hindsight.** We know Taiclet's record at American Tower only after the fact. It is a description, not an edge.

## 3. The data

The primary price source is `yahoo-finance` (`LMT`), with 16,354 daily bars from 1962-01-02 to 2026-12-24. Additional datasets cover filings, fundamentals, index membership, insiders, institutional holders, and news.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily OHLCV, splits, and dividends | No intraday quotes, survivorship-biased universe |
| `sec-edgar` | Filing events such as 8-K Item 2.02 | Only five events in our copy for CIK 936468 |
| `sec-xbrl` | As-filed quarterly and annual fundamentals | Starts in 2007, Q4 standalone rows often absent |
| `index-history` | S&P 100 membership | Starts December 2008, can lag index changes |
| `sec-insiders` | Daily Form 4 open-market sums | Aggregates across all filers |
| `gdelt` | Hourly news mention counts and emotion scores | Starts 2023, coverage lags by roughly two weeks |

- **Gaps:** No gap exceeds 7 calendar days. The longest is 2001-09-10 to 2001-09-17 during the post-9/11 NYSE closure.
- **1995 merger exchange ratio.** The store records three split factors: 3-for-1 on 1983-09-09, 1.63 on 1995-03-16, and 2-for-1 on 1999-01-04. On 1995-03-15, shareholders approved the $10 billion merger of equals between Lockheed Corporation and Martin Marietta Corporation (OCC and company historical records). Each Lockheed share converted into 1.63 shares of Lockheed Martin, while Martin Marietta converted 1-for-1, and `LMT` began NYSE trading on 1995-03-16. Pre-1995 bars therefore represent standalone Lockheed Corporation, not the combined firm.
- **Dividends:** 202 cash dividends since 1962-02-13. Recent quarterly ex-dates fall near the first trading day of March, June, September, and December.
- **Survivorship:** `LMT` sits in the registry as an S&P 100 survivor. Failed or acquired defense peers from earlier decades are absent.

**What our copy cannot show, and better sources:**

- **Full historical 8-K earnings dates** (SEC EDGAR full-text archive, free, high): our copy holds only one Item 2.02 event (`2026-10-22`).
- **Department of Defense contract awards and backlog** (USAspending.gov and DoD daily contract notices, free, medium): tracks multi-year awards like PAC-3 before quarterly 10-Q releases.
- **Direct Geopolitical Risk Index** (Caldara and Iacoviello monthly/daily CSV, free, medium): our store carries FRED's `USEPUINDXD` but not the direct GPR series.
- **Consensus earnings estimates** (paid, medium): needed for true earnings-surprise models.

## 4. How it behaves

Numbers below come from `scripts/ticker_profile.py LMT` through 2026-12-24 and describe the past without testing an edge.

- **Full-history return and risk (1962–2026):** +10.75% annual return, 34.69% annual volatility, and 0.34 ± 0.12 Sharpe ratio over `DTB3`. Largest loss was −95.23% from 1967-07-18 to 1973-12-28 (3,169-day recovery), reflecting pre-merger Lockheed Corporation's L-1011 TriStar and C-5A financial distress.
- **Post-merger Lockheed Martin (1995-03-16 to 2026-12-24, 7,998 bars):** Annualized total return reached +13.30% at 26.06% volatility. Maximum drawdown was −70.23% (1998-03-20 to 2000-03-14) during the post-Cold War procurement trough and dot-com rotation.
- **Distribution:** Positive skew of 0.72 and kurtosis of 15.07 (normal = 3). Hill tail exponents are 2.60 ± 0.09 (lower) and 2.20 ± 0.08 (upper), giving a heavier upside tail than downside tail.
- **Autocorrelation:** Raw return autocorrelation is 0.041 at lag 1, 0.011 at lag 5, and 0.000 at lag 21 (IID SE 0.008). Absolute-return autocorrelation is strong at 0.262, 0.208, and 0.147, showing persistent volatility clustering.
- **Calendar:** Friday posts the highest daily mean (+0.152% ± 0.037%) and Monday the lowest (−0.003% ± 0.042%). January is the strongest month (+0.163% ± 0.064%) and October the weakest (−0.100% ± 0.064%).
- **Market conditions (`VIXCLS`, `T10Y2Y`):** Daily means are +0.111% ± 0.026% in condition 1 (calmest) and +0.068% ± 0.028% in condition 2. Condition 3 averages −0.003% ± 0.055%, while condition 4 (most turbulent, std 1.922%) averages +0.050% ± 0.043%. Notably, `LMT` maintains a positive mean return in condition 4.
- **Benchmarks:** Correlation with `SPY` is 0.388 with a Newey-West beta of 0.54 ± 0.03, making `LMT` a classic low-beta defensive stock. Correlations with `AGG` (−0.043, beta −0.19 ± 0.16), `GLD` (0.036, beta 0.05 ± 0.03), and `BTC-USD` (0.066, beta 0.03 ± 0.02) are near zero.
- **Dependency graph:** No usable edge in the latest build.
- **2026 performance:** Through 2026-12-24, `LMT` gained +32.30% year to date (+23.42% in Q4 2026). It closed at $624.79, down 7.67% from its 2026-03-02 all-time high close of $676.70. That close sits well above its 252-day low of $483.03 on 2025-12-26.
- **Peers:** Since 2010, daily returns correlate at 0.66 with `GD`, 0.56 with `RTX`, and 0.40 with `BA`, compared with 0.46 with `SPY`.

## 5. What drives it

1. **Sovereign defense budgets and multi-year awards.** The U.S. government generates 72% of sales. Multi-year deals, including the $52.5 billion PAC-3 MSE award and F-35 production lots, anchor cash flows.
2. **Anticipation of military buildups.** [Identifying Government Spending Shocks](../literature/identifying-government-spending-shocks.md) (Ramey, 2011) shows markets anticipate defense buildups long before outlays hit national accounts.
3. **Policy and geopolitical uncertainty.** [Measuring Economic Policy Uncertainty](../literature/measuring-economic-policy-uncertainty.md) (Baker, Bloom & Davis, 2016) identifies defense as a policy-sensitive sector whose volatility rises with `USEPUINDXD`. [Measuring Geopolitical Risk](../literature/measuring-geopolitical-risk.md) (Caldara & Iacoviello, 2022) links conflict shocks to lower broad equity returns. Defense primes often decouple during those shocks.
4. **Political cycles and fiscal exposure.** [Belo, Gala & Li (2013)](../literature/government-spending-political-cycles.md) document persistent cash-flow and return sensitivity among federal contractors across U.S. political cycles.
5. **Low-beta defensive profile and capital returns.** [Betting against beta](../literature/betting-against-beta.md) predicts higher risk-adjusted returns for low-beta equities (`LMT` beta 0.54). Steady dividend growth (24 consecutive years) and buybacks reinforce total return.

Other existing reviews relevant to `LMT` include [Political Uncertainty and Risk Premia](../literature/political-uncertainty-risk-premia.md), [Simple pairs trading](../literature/simple-pairs-trading.md), and [Post-earnings drift](../literature/post-earnings-drift.md). [When are contrarian profits due to overreaction?](../literature/contrarian-profits-overreaction.md) also applies to defense peer dynamics.

## 6. What the project knows

Before the dedicated `lmt-*` strategy suite, 35 S&P 100 cross-section strategies held `LMT` inside a broad universe. The leaders are `accruals-sp100` (paper trade, net Sharpe 0.99), `gross-profitability-sp100` (candidate, 0.76), and `sp100-attention` (candidate, 0.72). All 14 news-emotion jump strategies (`emotion-*-jump-5d` and `21d`) are **rejected**. Two portfolios indirectly hold those rules: `equities-quarterly-invvol` (candidate) and `equities-daily-four-rules-hrp` (rejected).

Earlier draw `draw-1210145558` created the initial unattended report for `LMT` on 2026-12-10. This renewal adds interactive primary-source research, leadership biographies, the 1995 merger history, and Q4 2026 news metrics.

## 7. This quarter

### The quarter's news

Material Q4 2026 events through 2026-12-24:

- **2026-10-09 (dividend raise, before open):** The board raised the quarterly dividend 4.3% to $3.60 per share, marking 24 consecutive annual increases (company press release, 2026-10-09). The payout goes to holders of record on 2026-12-01 and pays on 2026-12-31. In the 2026-10-09 session, `LMT` returned +0.33% (−0.26% less `SPY`).
- **2026-10-22 (Q3 2026 earnings, before open):** Lockheed Martin reported $20.7 billion in sales and $7.97 diluted EPS (8-K Item 2.02 and release, 2026-10-22). Record backlog reached $292.0 billion on the $52.5 billion PAC-3 MSE award, and management raised FY2026 guidance. In the 2026-10-22 session, `LMT` jumped +6.96% (+8.14% less `SPY`).
- **2026-12-01 (dividend record date):** In the 2026-12-01 session, `LMT` returned −1.28% (−2.11% less `SPY`).

**GDELT news volume and emotions (`scripts/ticker_news.py LMT`).** Through 2026-12-13 (74 days of 2026Q4), `LMT` recorded 3,492 mentions, a 5.1 per 10,000 share of `_all` articles. That share sits above its 2023–2025 range (3.4 to 5.3) and below 2026Q3's 6.6. Emotion rates stayed elevated at 10.32 anger words, 3.25 fear words, and 7.87 sadness words per 1,000 words, reflecting sustained military-conflict coverage. The busiest days in 2026Q4 were 2026-11-05 (204 mentions), 2026-10-22 (155, matching Q3 earnings), and 2026-10-06 (150). Election-week coverage also lifted 2026-11-02 (145) and 2026-11-04 (126). Coverage is thin only for the final 11 calendar days after 2026-12-13.

### Ahead

Key milestones from 2026-12-24 through 2027Q1 (2027-03-31):

- **FY2026 Q4 earnings release:** Prior annual schedules (2025 results released 2026-01-29) point to a late January 2027 release. Management will update 2027 guidance and F-35 Lot 20+ negotiations.
- **Q1 2027 dividend:** Historically ex-dividend on the first trading day of March (around 2027-03-01) at $3.60 per share.
- **U.S. defense appropriations:** Congressional FY2027 defense funding bills and supplemental procurement decisions remain the primary policy catalyst through Q1 2027.
- **Index membership:** S&P Dow Jones Indices lists no scheduled S&P 100 change for `LMT`.

## 8. Ideas

Each idea comes after inspecting history through `data_through` and counts as a trial split at `data_through`. None is evidence of an edge.

- **Switch between `LMT` and `SPY` on economic policy uncertainty (`USEPUINDXD`).** Hold `LMT` when the 30-day mean of `USEPUINDXD` exceeds its 252-day median. Hold `SPY` otherwise. Source: [Measuring Economic Policy Uncertainty](../literature/measuring-economic-policy-uncertainty.md). Refuted if net Sharpe fails to beat equal-weight 1/N `LMT`/`SPY` or fails DSR/StepM. `data_through: 2026-12-24`.
- **Rotate between `LMT` and `GD` on 126-day relative momentum.** Hold the defense prime with stronger trailing 6-month total return. Source: [Government Spending, Political Cycles, and the Cross Section of Stock Returns](../literature/government-spending-political-cycles.md) and 0.66 peer correlation in section 4. Refuted if net Sharpe trails 1/N `LMT`/`GD` after costs. `data_through: 2026-12-24`.
- **Pair `LMT` with `GLD` or `TLT` in a defensive geopolitical barbell.** Rotate between `LMT` and `GLD` (or `TLT`) on trailing momentum to harvest near-zero cross-asset correlation (`0.036` with `GLD`, `−0.043` with `AGG`). Source: [Measuring Geopolitical Risk](../literature/measuring-geopolitical-risk.md) and section 4 correlations. Refuted if net Sharpe fails to beat 1/N or drawdown does not improve. `data_through: 2026-12-24`.
- **Test volatility-managed trend on `LMT` (`VIXCLS` cap).** Hold `LMT` only when above its 200-day moving average and `VIXCLS < 25`, else `DTB3`. Source: section 4 market-condition behavior (positive mean in condition 4 warns a VIX cap may hurt). Refuted if net Sharpe trails buy-and-hold `LMT` or DSR falls below 0.95. `data_through: 2026-12-24`.
