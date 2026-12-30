---
ticker: GOOG
written: 2026-12-30T12:00:00Z
quarter: 2026Q4
data_through: 2026-12-29
driver: ""
summary: >-
  The non-voting Class C capital stock of Alphabet Inc., parent of Google Search, YouTube, and
  Google Cloud. Since its 2004 listing, GOOG compounded at 23.59% a year with a 0.78 Sharpe ratio,
  though heavy 2026 AI capital spending and investment-portfolio marks drove a 29.30% drawdown
  from its May 2026 peak. Because founders hold 52.7% of total votes via unlisted Class B shares,
  non-voting GOOG trades near parity with voting GOOGL.
sources:
  - "Registry dataset yahoo-finance, series GOOG (daily bars, dividends and splits, 2004-08-19 to 2026-12-29), and series GOOGL and SPY"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-09-30 of CIK 1652044, accepted 2026-10-29 at 00:29 UTC (accession 0001652044-26-000084)"
  - "Registry dataset sec-text, the 10-K for the year to 2025-12-31 of CIK 1652044, accepted 2026-02-05 (accession 0001652044-26-000018)"
  - "Registry dataset sec-edgar, series 1288776 and 1652044 (25 earnings releases, 2012-10-18 to 2026-10-28)"
  - "Registry dataset sec-insiders and sec-insider-owners, series 1288776 and 1652044 (Form 4 trades, 2006-01-03 to 2026-12-17)"
  - "Registry dataset sec-xbrl, series 1652044.* (revenue, operating_income, net_income, eps_diluted, operating_cash_flow, capex, shares_diluted, long_term_debt)"
  - "Registry dataset alpha-vantage-earnings, series GOOG"
  - "Registry dataset index-history, series sp100.GOOG and sp100.GOOGL"
  - registry/tickers/GOOG.yaml
  - docs/tickers/GOOGL.md
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://doi.org/10.1257/aer.97.1.242
  - https://doi.org/10.2307/2946648
  - https://doi.org/10.1111/j.1756-2171.2006.tb00037.x
---

## 1. What it is

`GOOG` is the non-voting Class C capital stock of Alphabet Inc., the parent company of Google. It lists on Nasdaq under CUSIP `02079K107`. This report calls the 10-K accepted on 2026-02-05 "the 10-K" and the 10-Q accepted on 2026-10-29 "the 10-Q".

**Alphabet has three classes of common stock.** Share counts below come from the 10-Q as of 2026-10-21.

| Class | Symbol | Votes a share | Shares |
| --- | --- | ---: | ---: |
| A | `GOOGL` | 1 | 5,888 million |
| B | Not listed | 10 | 827 million |
| C | `GOOG` | 0 | 5,579 million |

At the 2026-12-29 closes ($281.75 for `GOOG` and $285.55 for `GOOGL`), Alphabet carried a combined market value near $3.5 trillion. Class C shares carry the same dividend and liquidation rights as Class A shares, with zero votes per share.

- **Business segments.** Google Services includes Search, YouTube, Android, Chrome, Maps, Play, and devices. Google Cloud sells infrastructure, AI platforms, workspace software, and custom TPU systems. Other Bets holds ventures such as Waymo (the 10-K and 10-Q).
- **Revenue mix.** Advertising generated over 70% of 2025 revenue (the 10-K). Google Cloud revenue surged 103% year over year to $30.7 billion in Q3 2026 (the 10-Q).
- **History and symbol change.** Google listed on 2004-08-19 under `GOOG`. On 2014-04-03, Google split into voting Class A (`GOOGL`) and non-voting Class C (`GOOG`). Alphabet replaced Google Inc. on 2015-10-02 (`registry/tickers/GOOG.yaml`). All classes split 20 for one in July 2022.

**Venue, liquidity, and costs.** `GOOG` trades on Nasdaq during 09:30 to 16:00 Eastern Time. Over the last 252 trading days through 2026-12-29, median daily volume was 18,688,200 shares, or $6.22 billion (`yahoo-finance`). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), commission is $0.005 per share with a $1.00 minimum, roughly 0.2 basis points at $281.75. The registry records a quoted spread of 3.71 basis points from 2013 based on SEC market data (`registry/tickers/GOOG.yaml`).

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each jurisdiction's equity rules:

- **US (2026):** FIFO with wash-sale rules and long-term capital gains rates after 12 months.
- **UK (2026/27):** Same-day, 30-day, and Section 104 pooling with a GBP 3,000 annual allowance.
- **Australia (2026-27):** FIFO with a 50% discount after 12 months.
- **New Zealand (2026-27):** Trading gains count as taxable income.
- **UAE (2026):** No personal capital gains tax.
- **Dividends:** Withholding rates are 0% (US), 15% (UK, Australia, New Zealand), and 30% (UAE). Alphabet began paying a quarterly dividend in June 2024, now $0.22 per quarter (0.31% annual yield at $281.75).

## 2. Who runs it

Officer dates come from SEC filings in `sources` and [GOOGL](GOOGL.md). Our `sec-edgar` store holds no 8-K Item 5.02 filings or DEF 14A proxy statements for Alphabet, so this section omits compensation tables.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| Chief executive | Sundar Pichai | 2019 at Alphabet, 2015 at Google | Promoted from Google CEO |
| Chief financial officer | Anat Ashkenazi | Between 2024-07-23 and 2024-10-29 | Hired from Eli Lilly |
| Chair of the board | John Hennessy | On or before 2018-02-05 | Director since April 2004 |
| President and CIO | Ruth Porat | On or before 2024-07-23 | Prior CFO (2015–2024) |
| Chief accounting officer | Marsida Saraci | Between 2026-02-04 and 2026-07-22 | Filing gives no prior bio |

- **Founder voting control.** Co-founders Larry Page and Sergey Brin held 89.3% of unlisted Class B shares on 2025-12-31, giving them 52.7% of total voting power (the 10-K). Both sit on the board, making outside proxy contests impossible.
- **Sundar Pichai** became Google CEO in 2015 and Alphabet CEO in 2019, succeeding Larry Page. The 10-K identifies him as critical personnel.
- **Anat Ashkenazi** signed her offer letter on 2024-06-03 after serving as CFO of Eli Lilly from 2021 to July 2024 ([LLY](LLY.md)). She oversees Alphabet's 2026 AI data-center buildout and debt issuance.
- **John Hennessy** served as president of Stanford University from 2000 to 2016 and joined Google's board in April 2004 before becoming chair by February 2018.
- **Litigation and enforcement.** US and European courts ruled against Google in search and Android antitrust actions under this leadership (section 5). The filings we read report no accounting restatements or personal enforcement actions against these officers.
- **Insider trading (`sec-insiders`).** Alphabet insiders sell consistently and almost never buy on the open market. Form 4 sales totaled $138 million in 2024, $192 million in 2025, and $85 million in 2026 through 2026-12-17. Open 10b5-1 trading plans cover Ruth Porat (100,149 target shares), Kent Walker (230,315 target shares), and John Hennessy (7,800 shares) (the 10-Q).

**Hindsight.** Leadership records reflect outcomes known at `data_through` and do not constitute a standalone trading signal.

## 3. The data

The primary price series is `yahoo-finance` symbol `GOOG`, covering 5,626 daily bars from 2004-08-19 to 2026-12-29. It has zero gaps above seven days (longest: 5 days, 2006-12-29 to 2007-01-03).

| Dataset | Coverage | Main limitation |
| --- | --- | --- |
| `yahoo-finance` | Daily OHLCV, splits, and dividends | No intraday quotes or bid-ask spreads |
| `sec-edgar` | 25 earnings 8-K filings (1288776 / 1652044) | Gap from 2015-10 to 2023-09 |
| `alpha-vantage-earnings` | Quarterly EPS and consensus for `GOOG` | Pre-2014 dates sit one session early |
| `sec-xbrl` | Consolidated financial statements | No segment revenue or cloud backlog |
| `sec-insiders` | Daily Form 4 aggregates | No executive names in daily totals |
| `index-history` | S&P 100 membership (`GOOG`) | Tracks symbol across 2014 class split |
| `sec-13f-filers` | Quarterly institutional holdings (two CUSIPs) | Reported with up to 45-day lag |

- **Symbol discontinuity in April 2014.** `GOOG` represented voting Class A shares before 2014-04-03 and non-voting Class C shares afterward. Backtests across 2014 link both classes smoothly on adjusted close.
- **Duplicate Alphabet exposure in S&P 100.** Both `GOOG` and `GOOGL` sit in `sp100` with identical `sec-xbrl` fundamentals, causing accounting-screened portfolios to double-weight Alphabet ([GOOGL](GOOGL.md)).
- **Investment gains distort GAAP EPS.** Unrealized marks on SpaceX and private equity holdings swung 2026 GAAP EPS far from operating income, making raw earnings-surprise rules noisy.
- **No `gdelt` series.** `registry/tickers/GOOG.yaml` omits `aliases`, so `gdelt` records zero mentions for `GOOG` (news aliases sit on `GOOGL`).
- **Survivorship:** `GOOG` entered our registry as a mega-cap S&P 100 winner. Any full-sample study from 2004 carries strong ex-post selection bias.

**Better sources to consider:** segment-level XBRL revenue and operating income, non-GAAP operating EPS excluding equity-security marks, quarterly cloud backlog series, and DEF 14A proxy statements.

## 4. How it behaves

All headline statistics below come from `scripts/ticker_profile.py GOOG` through `2026-12-29`. They describe historical behavior and test no hypothesis.

- **Return and risk:** `GOOG` compounded at 23.59% a year with 30.81% annual volatility, producing a Sharpe ratio of 0.78 ± 0.21 over `DTB3`.
- **Largest drawdown:** 65.29% from 2007-11-06 to 2008-11-24 during the Global Financial Crisis, recovering after 1,399 calendar days.
- **Distribution:** Positive skew of 0.57 and heavy kurtosis of 11.70 (normal = 3). Hill tail exponents are 2.58 ± 0.15 on the lower tail and 2.45 ± 0.15 on the upper tail, confirming fat tails on both sides.
- **Autocorrelation:** Raw return autocorrelations are statistically indistinguishable from zero at lags 1 (−0.013), 5 (0.000), and 21 (0.007) against a Bartlett SE of 0.013. Absolute return autocorrelations are 0.157, 0.146, and 0.098, showing persistent volatility clustering.
- **Calendar patterns:** Wednesday has the highest mean daily return (+0.152% ± 0.056%) and Thursday the lowest (+0.041% ± 0.053%). October leads monthly means (+0.327% ± 0.112%) while February trails (−0.151% ± 0.100%). Both months cluster earnings announcements.
- **Market conditions (`VIXCLS`, `T10Y2Y`):** `GOOG` thrives in calm regimes and suffers in stress regimes. Condition 1 (41.9% of days, `n=2,359`) averages +0.155% ± 0.035% per day (1.693% std). Condition 2 (48.8%, `n=2,743`) averages +0.098% ± 0.038% (2.003% std). Condition 3 (1.7%, `n=93`) averages −0.475% ± 0.317% (3.057% std). Condition 4 (7.6%, `n=430`) averages −0.029% ± 0.118% (2.439% std).
- **Benchmarks:** Correlation with `SPY` is 0.624 with a Newey-West beta of 1.02 ± 0.02. Correlations with `AGG` (0.023, beta 0.14 ± 0.13) and `GLD` (0.036, beta 0.06 ± 0.03) are effectively zero. Correlation with `BTC-USD` is 0.193 (beta 0.09 ± 0.01).
- **Dependency graph:** The latest build reports no usable lead-lag edge.

**Share-class spread and 2026 drawdown.** Across 3,204 trading days since 2014-04-03 (`yahoo-finance`), `GOOGL` traded between −4.35% below and +5.31% above `GOOG`, with a median premium of +0.10% and a 2026-12-29 spread of +1.35%. `GOOG` peaked at $398.54 adjusted on 2026-05-13 and closed at $281.75 on 2026-12-29, down 29.30% from its high. Full-year 2026 YTD return stands at −10.04% versus +8.81% for `SPY`.

## 5. What drives it

1. **Keyword search auctions.** Search and other advertising drives Alphabet's core cash flow. Generalized Second-Price auctions capture advertiser willingness to pay automatically as query volume and click-through rates scale.
2. **Two-sided platform bottlenecks.** Search, Android, and YouTube give consumers free products to lock in single-homing users while monetizing multi-homing advertisers.
3. **Cloud and AI capital intensity.** Cloud backlog reached $567.7 billion on 2026-09-30, while nine-month 2026 capital spending doubled to $132.0 billion. Q3 capital spending ($51.4 billion) exceeded operating cash flow ($42.3 billion) (the 10-Q).
4. **Capital structure shift.** Alphabet halted buybacks in 2026 and issued $80.8 billion in notes. It also raised roughly $62 billion in equity and convertible preferred stock for AI infrastructure (the 10-Q).
5. **Non-operating equity holdings.** Marketable SpaceX shares ($75.2 billion) and private holdings ($128.2 billion) create large non-operating swings in GAAP net income (the 10-Q).
6. **Antitrust remedies.** US search remedies bar exclusive default distribution payments and mandate data sharing. EU Android and Digital Markets Act fines also added multi-billion-dollar cash outflows in 2026 (the 10-Q).

**Literature.** Reviews in `docs/literature/` that ground these drivers:

- [Generalized Second-Price auctions](../literature/generalized-second-price-auctions.md): proves that locally envy-free keyword auctions allocate slots efficiently and raise at least VCG revenue.
- [Value of corporate votes](../literature/value-of-corporate-votes.md): shows the voting premium depends on vote pivot probability, explaining why `GOOGL` and `GOOG` trade near parity under founder control.
- [Competition in two-sided markets](../literature/competition-two-sided-markets.md): formalizes competitive bottlenecks when users single-home and advertisers multi-home.
- [Extreme governance](../literature/extreme-governance-dual-class.md): separates insider cash-flow incentives from voting-control entrenchment in US dual-class firms.
- [Platform competition in two-sided markets](../literature/platform-competition-two-sided-markets.md): explains cross-subsidization between free user services and paid advertising.
- [Capital investment and stock returns](../literature/capital-investments-stock-returns.md): documents lower forward equity returns after sharp capital-expenditure surges.
- [Twin stocks](../literature/location-of-trade-twin-stocks.md): shows economically identical share classes can sustain persistent price spreads.

## 6. What the project knows

One dedicated mega-cap rotation strategy in `registry/strategies/` explicitly names `GOOG` alongside S&P 100 cross-sectional rules that include `GOOG` from 2008-12-02 via `index-history`. Ten new `goog-*` strategies accompany this deep dive.

| Strategy | Start | Net return a year | Net Sharpe | Benchmark Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `aapl-megacap-tech-winner-take-all` | 1981 | 19.2% | 0.81 | 0.74 | candidate |
| `accruals-sp100` | 2009 | 21.9% | 1.01 | 0.96 | candidate |
| `quality-profit-safety-sp100` | 2009 | 16.9% | 0.82 | 0.98 | candidate |
| `gross-profitability-sp100` | 2010 | 13.2% | 0.78 | 0.93 | candidate |

See [GOOGL](GOOGL.md) for the full list of S&P 100 cross-sectional strategies and portfolios that read Alphabet's shared XBRL accounts. No prior research draw targeted `GOOG` directly.

## 7. This quarter

### The quarter's news

The fourth quarter covers 2026-10-01 through `data_through` (2026-12-29). Session returns come from `scripts/ticker_news.py GOOG` against `SPY`.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-29 | Q3 2026 results (8-K accepted 2026-10-28 at 20:01 UTC) | After the close on 2026-10-28 | −12.29% | −11.91% |
| 2026-11-19 | Broad mega-cap technology selloff, no Alphabet 8-K | Intraday session | −2.93% | −0.97% |
| 2026-11-30 | Post-holiday technology rebound, no Alphabet 8-K | Intraday session | +7.10% | +6.47% |
| 2026-12-07 | Ex-dividend date for $0.22 quarterly dividend | Prior declaration | +0.87% | +1.82% |
| 2026-12-17 | Broad technology rally, no Alphabet 8-K | Intraday session | +5.09% | +1.79% |

- **Q3 2026 earnings selloff (2026-10-29).** Consolidated revenue jumped 25% to $127.6 billion and Cloud surged 103% to $30.7 billion. Yet GAAP EPS fell to $2.12 on SpaceX marks, while capital spending hit $51.4 billion and free cash flow turned negative (the 10-Q). `GOOG` dropped 12.29% (−11.91% versus `SPY`).
- **Quarter performance.** From 2026-09-30 through 2026-12-29, `GOOG` returned −17.31% versus −3.46% for `SPY`.
- **News sentiment (`gdelt`).** Not applicable for `GOOG` because `registry/tickers/GOOG.yaml` carries no news aliases (`gdelt` tracks Alphabet under `GOOGL`).

### Ahead

Known events from 2026-12-30 through 2027Q1 (2027-03-31):

- **Q4 2026 earnings and FY2026 10-K:** Expected in early February 2027 based on prior filing dates (2025-02-04 and 2026-02-04). Investors will scrutinize 2027 AI capital-expenditure guidance and Cloud margins.
- **Quarterly dividend:** Based on the 2026 calendar, the next common ex-dividend date should fall in early March 2027.
- **Antitrust proceedings:** Final judgment in the US ad-tech remedies phase and appellate briefs in the US search case remain pending. The 10-Q lists no fixed 2027Q1 dates.
- **Equity issuance overhang:** Alphabet retains $27.6 billion of remaining at-the-market share-issuance capacity (the 10-Q).

## 8. Ideas

None of these ideas constitutes a verified edge. Each requires out-of-sample testing and counts toward multiple-testing corrections.

- **Pair `GOOG` with zero-correlation hard assets and Treasuries.** `GOOG` shares 0.036 daily correlation with `GLD` and 0.023 with `AGG`. Rule: hold `GOOG`, `GLD`, and `VGSH` or `VGIT` when each ticker's 200-day return is positive, weighted inversely by 63-day volatility at a 10% target volatility. Source: [Platform competition in two-sided markets](../literature/platform-competition-two-sided-markets.md) and profile correlations above. Refuted if net Sharpe fails to beat 1/N or DSR falls below 0.95. `data_through: 2026-12-29`.
- **Volatility-manage `GOOG` trend exposure.** `GOOG` shows 0.157 lag-1 absolute return autocorrelation and negative mean returns in VIX stress regimes (Condition 3: −0.475%/day). Rule: hold `GOOG` when its 200-day return is positive, scaled to 18% target volatility using 63-day realized volatility. Source: [Volatility-managed portfolios](../literature/volatility-managed-portfolios.md). Refuted if maximum drawdown does not fall below 50% or DSR falls below 0.95. `data_through: 2026-12-29`.
- **Rotate between `GOOG` and `MSFT` on cloud-AI momentum.** Both hyperscalers compete directly in cloud infrastructure while their 2026 correlation fell to 0.23. Rule: hold the trailing 126-day leader between `GOOG` and `MSFT` when its 200-day return is positive, scaled to 18% volatility. Source: [Competition in two-sided markets](../literature/competition-two-sided-markets.md). Refuted if net Sharpe trails 1/N or DSR falls below 0.95. `data_through: 2026-12-29`.
- **Test a market-neutral `GOOG` versus `SPY` momentum spread.** Rule: monthly long the 126-day winner and short the loser between `GOOG` and `SPY` in equal dollar weights against cash. Source: [Generalized Second-Price auctions](../literature/generalized-second-price-auctions.md). Refuted if net Sharpe over bills is not positive or DSR falls below 0.95. `data_through: 2026-12-29`.
