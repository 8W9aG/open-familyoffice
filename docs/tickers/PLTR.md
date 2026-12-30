---
ticker: PLTR
written: 2026-12-30T19:50:00Z
quarter: 2026Q4
data_through: 2026-12-29
driver: ""
summary: >-
  Palantir Technologies builds enterprise data-integration and artificial-intelligence software
  for defense, intelligence, and commercial clients, controlled by its founders through variable-vote
  Class F stock. Since its September 2020 direct listing, PLTR returned 63.98% per year at 69.34%
  volatility with a 1.95 SPY beta and an 84.62% peak-to-trough drawdown. Its extreme volatility and
  strong right tail make risk-budgeted, cross-asset sizing essential in portfolio construction.
sources:
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001321655
  - https://investors.palantir.com/
  - https://www.spglobal.com/spdji/en/
  - https://www.nasdaq.com/market-activity/stocks/pltr
  - https://www.hec.edu/sites/default/files/documents/overestEspr-v12.pdf
---

## 1. What it is

Palantir Technologies Inc. (`PLTR`) sells enterprise software platforms for data integration, operational decision-making, and artificial intelligence. Its core products are Gotham for defense and intelligence agencies and Foundry for commercial enterprises. Apollo handles continuous deployment, and the Artificial Intelligence Platform (AIP) runs large-language-model workflows.

The company went public on 2020-09-30 via a direct listing on the New York Stock Exchange without an underwritten primary offering or traditional lockup period. It transferred its primary listing to the Nasdaq Global Select Market on 2024-11-26 under the same ticker `PLTR`. S&P Dow Jones Indices added `PLTR` to the S&P 500 on 2024-09-23, and Nasdaq added it to the Nasdaq-100 in December 2024.

Palantir uses three share classes: Class A (one vote, public), Class B (ten votes), and variable-vote Class F stock in a founder trust. Under the charter, Class F shares guarantee co-founders Alex Karp, Peter Thiel, and Stephen Cohen up to 49.999999% voting power. That control holds while they meet minimum equity ownership thresholds.

`PLTR` trades in USD during regular U.S. equity hours (09:30 to 16:00 Eastern Time). Liquidity is deep: over the 252 trading days ending 2026-12-29, median daily volume was 38,242,250 shares, or about \$5.82 billion per day. `registry/tickers/PLTR.yaml` models an effective spread of 9.13 bps from the Abdi-Ranaldo spread benchmark.

Under `open_familyoffice/tax.py`, `PLTR` is a standard U.S. C-corporation equity. It pays no regular cash dividend, so investor taxes fall primarily on realized capital gains across the US, UK, AU, and NZ regimes.

## 2. Who runs it

Palantir remains founder-controlled, with long-tenured executives across its top offices.

- **Alex Karp (Chief Executive Officer and Co-Founder).** Karp co-founded Palantir in 2003 and took the CEO role in 2005 (SEC DEF 14A). He holds a J.D. from Stanford University and a Ph.D. in neoclassical social theory from Goethe University Frankfurt. Before Palantir, he founded and ran the London-based money management firm Caedmon Group. No public enforcement action or restatement names him.
- **David Glazer (Chief Financial Officer and Treasurer).** Glazer became CFO in 2020 before the direct listing after serving inside Palantir's finance and legal teams (SEC filings). Before joining Palantir, he practiced corporate and securities law at Wilson Sonsini Goodrich & Rosati, advising technology firms on IPOs and governance. No restatement or enforcement action names him.
- **Peter Thiel (Chair of the Board and Co-Founder).** Thiel co-founded Palantir in 2003 and chairs its board (SEC DEF 14A). He co-founded PayPal, served as its CEO through its 2002 IPO and sale to eBay, was Facebook's first outside investor, and co-founded Founders Fund.
- **Shyam Sankar (Chief Technology Officer and Executive Vice President).** Sankar joined Palantir in 2006 as an early engineer and leads product architecture across Gotham, Foundry, Apollo, and AIP (SEC filings).

Our local `sec-insiders` series (`1321655`) aggregates daily Form 4 totals rather than naming individual filers. From 2020-10-02 through 2026-12-21, it records 275 filing days with 263,050,513 shares sold (\$8.80 billion) and 860,100 shares bought (\$123.41 million). Of those 275 days, 194 include planned Rule 10b5-1 sales. In 2026, `sec-insiders` records 38 filing days with 6,376,788 shares sold (\$0.94 billion) and 850,100 shares bought (\$122.25 million). That buying occurred on 2026-11-24 alongside reports of a \$122 million pre-arranged purchase by Peter Thiel.

**Hindsight.** Founder continuity and past venture outcomes describe Palantir's governance record up to `data_through`. They do not establish a trading edge.

## 3. The data

`registry/tickers/PLTR.yaml` registers nine sources: `yahoo-finance` (`PLTR`), `sec-edgar` (`1321655`), `sec-xbrl` (`1321655`), `index-history` (`PLTR`), `sec-insiders` (`1321655`), `alpha-vantage-earnings` (`PLTR`), `sec-13f-filers` (`69608A108`), `sec-13f-filer-sizes` (`69608A108`), and `alpha-vantage-listing-fees` (`PLTR`). `gdelt` also tracks hourly news mentions for `PLTR` through 2026-12-10.

`yahoo-finance` covers 1,569 daily bars from 2020-09-30 through 2026-12-29. Median spacing is 1.0 day with zero gaps longer than seven days (longest: four days, 2020-12-24 to 2020-12-28). Palantir pays no dividend and executed no stock split, so adjusted close equals unadjusted close.

**Survivorship:** Selecting `PLTR` in late 2026 after a more than 30-fold recovery from its 2022 low introduces strong single-name hindsight bias. Any strategy evaluated only over 2020–2026 sees one extraordinary bull cycle after one severe rate-hike bear market.

Our copy lacks contract-level federal award timing (USASpending) and structured quarterly Total Contract Value (TCV) or Remaining Performance Obligations (RPO) series. It also lacks commercial customer counts and options-implied volatility surfaces. Useful future datasets would add federal contract award feeds and structured earnings-call booking metrics.

## 4. How it behaves

The profile spans 2020-09-30 to 2026-12-29 (1,568 daily returns). Over this 6.2-year history, `PLTR` compounded at 63.98% per year with 69.34% annualized volatility, yielding a Sharpe ratio over `DTB3` of 1.00 ± 0.40. The closing price on 2026-12-29 was \$208.53, just 0.25% below its all-time closing high of \$209.05 set on 2026-10-09.

Drawdown risk is extreme. `PLTR` lost 84.62% from its 2021-01-27 meme-stock peak to its 2022-12-27 trough (\$6.00) during the Federal Reserve rate-hiking cycle, and required 645 trading days to recover. Return distribution statistics show strong positive skewness (1.12) and heavy kurtosis (9.72 versus 3.00 for a normal distribution). Hill tail exponents confirm pronounced right-tail convexity: upper tail $\alpha$ is 2.25 ± 0.25 compared with lower tail $\alpha$ of 3.80 ± 0.43.

Daily returns show mild positive lag-1 autocorrelation of 0.062 (Bartlett IID SE 0.025), while lag-5 (-0.016) and lag-21 (0.012) are indistinguishable from zero. Volatility clusters strongly, with absolute-return autocorrelation of 0.138 at lag 1 and 0.069 at lag 21. By day of week, Monday (+0.482% ± 0.246%) and Tuesday (+0.526% ± 0.284%) carry the largest average gains, while Thursday (+0.033% ± 0.239%) is flattest. By month, November (+0.950%/day ± 0.488%) and May (+0.672%/day ± 0.475%) lead, while April (-0.036%/day) and December (-0.053%/day) lag.

Across `VIXCLS` and `T10Y2Y` market conditions, `PLTR` posts positive mean returns in calm regimes: Condition 1 (+0.378%/day, 18.9% of days) and Condition 2 (+0.322%/day, 78.4% of days). Stress regimes bring sharp losses: Condition 3 (-1.468%/day, n = 14) and Condition 4 (-1.225%/day, n = 27, daily standard deviation 6.551%).

Against benchmarks, `PLTR` carries a 0.473 correlation and 1.95 ± 0.11 Newey-West beta to `SPY`. Its correlation with `AGG` (0.102, beta 1.24 ± 0.31) and `GLD` (0.092, beta 0.34 ± 0.10) is near zero, while `BTC-USD` shows a moderate 0.263 correlation (beta 0.34 ± 0.04). The latest dependency graph records no usable edge for `PLTR`.

## 5. What drives it

Five structural forces drive Palantir's fundamentals and stock-price dispersion.

1. **Enterprise switching costs and land-and-expand pricing.** [Competition when Consumers have Switching Costs](../literature/switching-costs-competition.md) (Klemperer 1995) models the invest-versus-harvest trade-off when customer migration is costly. Palantir uses short AIP bootcamps to acquire customers quickly, then embeds its ontology across client operations to create high compatibility and learning switching costs.
2. **Government defense budgets and contract cycles.** Defense and intelligence agencies remain core revenue anchors. Related repo reviews include [Defense Procurement Incentives](../literature/defense-procurement-incentives.md), [Defense Stock Fiscal Shocks](../literature/defense-stock-fiscal-shocks.md), and [Geopolitical Risk and Defense Volatility](../literature/geopolitical-risk-defense-volatility.md).
3. **Broad-based stock-based compensation and insider supply.** [Stock Option Plans for Non-Executive Employees](../literature/non-executive-stock-options.md) (Core and Guay 2001) explains broad equity grants at human-capital-intensive growth firms. It also shows employee exercises cluster near 52-week highs. Early dilution weighed on `PLTR` during 2021–2022 before operating leverage drove sustained GAAP profitability.
4. **Direct-listing mechanics and retail sentiment.** [A Review of IPO Activity, Pricing, and Allocations](../literature/ipo-activity-pricing-allocations.md) (Ritter and Welch 2002) shows how underwriting conflicts and sentiment drive non-stationary post-listing paths. [Attention-Induced Trading and Returns: Evidence from Robinhood Users](../literature/robinhood-attention-trading.md) and [Investor Sentiment and the Cross-Section of Stock Returns](../literature/baker-wurgler-investor-sentiment.md) model retail flow surges. Those surges amplify `PLTR`'s right tail.
5. **Founder control and index demand.** [Extreme Governance: An Analysis of Dual-Class Firms in the United States](../literature/extreme-governance-dual-class.md) and [Founder-CEOs, Investment Decisions, and Stock Market Performance](../literature/founder-ceos-investment-performance.md) frame Palantir's Class F voting trust. [The Index Premium and Its Hidden Cost](../literature/index-premium-hidden-cost.md) frames its 2024 S&P 500 and Nasdaq-100 inclusions.

## 6. What the project knows

Only one existing strategy in the registry trades `PLTR`:

- `financial-comps-sp100` — verdict `candidate`. It passes the look-ahead oracle and deflated Sharpe ratio tests (DSR 0.990). It fails StepM and excess return after costs and tax (-0.1085 monthly Sharpe gap over 201 months). Because it rotates across S&P 100 constituents, `PLTR` plays a minor role since its late-2024 inclusion.

No prior explore draw built a dedicated `PLTR` strategy family.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-29, `PLTR` rose 11.48% versus -3.46% for `SPY` (2026 year-to-date: +17.32% versus +8.81% for `SPY`). Four sessions anchored the quarter's narrative, measured with `scripts/ticker_news.py`:

- **2026-11-02 after the close (session 2026-11-03, -1.65%, -1.95% less `SPY`).** Palantir's Q3 2026 Form 8-K and 10-Q showed revenue up 96% year-over-year to \$2.31 billion and EPS of \$0.44. Management raised full-year 2026 revenue guidance to \$8.53–\$8.534 billion (SEC filings). Despite the beat, the stock slipped as investors scrutinized slower Total Contract Value growth.
- **2026-11-05 during the session (-9.73%, -5.32% less `SPY`).** Follow-through selling hit enterprise AI and software names broadly, pushing `PLTR` down to \$154.99 on heavy volume as bears highlighted valuation multiples and bookings deceleration.
- **2026-11-23 during the session (+11.06%, +6.35% less `SPY`).** After touching \$143.49 on 2026-11-20 amid insider-selling headlines, `PLTR` rebounded sharply on dip buying and renewed U.S. commercial AI momentum. On 2026-11-24, `sec-insiders` recorded 850,100 shares bought (\$122.25 million) alongside routine sales.
- **2026-12-01 during the session (+7.22%, +6.38% less `SPY`).** `PLTR` extended its late-quarter rally past \$180.55 during a broader recovery in high-beta software and digital-asset partnership announcements, finishing 2026-12-29 at \$208.53.

In `gdelt` (covering 56 days of `2026Q4` through 2026-12-10), `PLTR` logged 217 mentions, or 0.4 per 10,000 articles of `_all`. That share matches `2026Q3` (0.4) and sits well below the `2025Q4` peak (1,132 mentions, 1.1 share). Quarterly emotions averaged 4.17 anger (up from 3.44 in `2026Q3`), 2.77 fear, 6.99 sadness, and 0.30 joy (its highest quarterly joy score in the series). The busiest coverage days were 2026-10-16 (25 mentions, -7.22% pullback) and 2026-11-03 (20 mentions, post-earnings reaction). Next came 2026-10-15 (10), 2026-11-02 (10, Q3 release), and 2026-10-14 (8). Coverage in `2026Q4` is thinner than in 2025 and ends 19 days before `data_through`.

### Ahead

Palantir's fiscal year ends 2026-12-31. Following its historical first-Monday-of-February cadence, Q4 2026 and full-year 2026 earnings should arrive around 2027-02-01 after the close. Palantir usually confirms the exact date in mid-January. Key Q1 2027 items include 2027 revenue and margin guidance plus commercial versus government revenue mix. Investors will also track Total Contract Value growth against \$4.9 billion in remaining performance obligations as of 2026-09-30.

## 8. Ideas

- **Inverse-volatility cross-asset triad with gold and Treasuries.** Combine `PLTR` with low-correlation assets (`GLD`, `VGIT`, or `VGSH`) using inverse-volatility weights so `PLTR`'s 69.34% volatility is automatically sized down while preserving its +1.12 right-tail skew. Source: `docs/tickers/PLTR.md` §4 and [Optimal Versus Naive Diversification](../literature/optimal-versus-naive-diversification.md). Refutation test: Sharpe ratio fails to beat equal-weight `1/N` or fails DSR/StepM after costs and tax. `data_through: 2026-12-29`.
- **Volatility-managed trend filter on `PLTR`.** Scale `PLTR` exposure inversely to realized volatility and hold cash during downtrends to cut its 84.62% drawdown while retaining upside convexity. Source: `docs/tickers/PLTR.md` §4 and [Volatility-Managed Portfolios](../literature/volatility-managed-portfolios.md). Refutation test: risk-adjusted return fails to beat buy-and-hold `PLTR` or fails DSR after costs. `data_through: 2026-12-29`.
- **Defense-and-AI orthogonal sleeve (`PLTR`, `NOC`, `GLD`).** Pair `PLTR`'s high-beta defense-AI software with a traditional prime contractor (`NOC`) and `GLD` under risk-parity or trend-filtered inverse-volatility weights to capture defense budgets with low equity-market beta. Source: `docs/tickers/PLTR.md` §5 and [Defense Stock Fiscal Shocks](../literature/defense-stock-fiscal-shocks.md). Refutation test: fails DSR or StepM, or delivers higher market beta than `0.40`. `data_through: 2026-12-29`.
- **Healthcare-gold-AI barbell (`PLTR`, `VHT`, `GLD`).** Pair `PLTR` with defensive healthcare (`VHT`) and gold (`GLD`) using inverse-volatility weighting to harvest high Sharpe at low equity-market correlation. Source: `docs/tickers/PLTR.md` §4. Refutation test: post-2020 out-of-sample Sharpe trails its `1/N` benchmark or fails DSR. `data_through: 2026-12-29`.
- **Market-neutral idiosyncratic spread (`PLTR` vs. `SPY` or `VGT`).** Test whether time-series momentum on the beta-hedged `PLTR` minus `SPY` spread survives financing and short-borrow costs. Source: `docs/tickers/PLTR.md` §4 and [Time Series Momentum](../literature/time-series-momentum.md). Refutation test: net Sharpe after short-borrow and costs falls below zero or fails DSR. `data_through: 2026-12-29`.
