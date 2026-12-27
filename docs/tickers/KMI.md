---
ticker: KMI
written: 2026-12-27T11:00:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  Kinder Morgan (KMI) is a U.S. C-corporation operating North America's largest natural gas pipeline
  network across 15 years of public history in our store. Our copy captures its 2015–2020
  deleveraging drawdown and 2024–2026 gas-demand rebound, but omits pre-2011 partnership history
  and asset-level contract terms. Existing multi-stock strategies include KMI alongside broader
  energy and large-cap universes rather than isolating its midstream toll-road mechanics.
sources:
  - https://ir.kindermorgan.com/
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001506307
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://en.wikipedia.org/wiki/Kinder_Morgan
---

## 1. What it is

Kinder Morgan, Inc. (`KMI`) is a Delaware C-corporation and one of the largest energy infrastructure companies in North America. Its asset base spans four operating segments: Natural Gas Pipelines, Products Pipelines, Terminals, and CO2. The company moves roughly 40% of U.S. natural gas production through its interstate and intrastate transmission and storage network. Most cash flows come from fee-based and take-or-pay transportation and storage contracts rather than direct commodity production.

`KMI` trades on the New York Stock Exchange in U.S. dollars during regular U.S. equity hours (09:30 to 16:00 Eastern Time). Liquidity is deep. Over the 252 trading days ending `2026-12-24`, median daily volume was 11.72 million shares, or \$371.92 million in daily dollar volume. `registry/tickers/KMI.yaml` records an SEC-derived effective spread of 2.83 basis points since `2013-01-01`.

Because Kinder Morgan consolidated its Master Limited Partnerships into C-corp `KMI` in November 2014, shareholders receive standard Form 1099-DIV dividends rather than Schedule K-1 partnership allocations. Under the tax regimes in `open_familyoffice/tax.py`, `KMI` is a standard U.S. domestic equity. U.S. taxable investors owe qualified-dividend and long-term capital-gains rates subject to holding periods. Non-U.S. investors in UK or Australian accounts face U.S. dividend withholding (typically 15% under treaty) and local capital-gains tax. They avoid partnership Unrelated Business Taxable Income (UBTI).

## 2. Who runs it

Kinder Morgan's 2026 Definitive Proxy Statement (DEF 14A, filed `2026-04-02`) names the current senior leadership and board structure.

- **Kimberly A. (Kim) Dang, Chief Executive Officer and Director.** Promoted from within in August 2023. She joined Kinder Morgan in 2001 as Director of Investor Relations, then served as Treasurer, Chief Financial Officer, and President (from 2018). Before joining Kinder Morgan, she spent six years at Goldman Sachs. Our sources report no enforcement actions or restatements tied to her tenure.
- **David P. Michels, Vice President and Chief Financial Officer.** Promoted from within in 2018. He joined Kinder Morgan in 2012 as Vice President of Finance and previously served as CFO of El Paso Pipeline Partners. Before Kinder Morgan, he worked in energy investment banking at Barclays and Lehman Brothers. Our sources report no enforcement actions or restatements tied to him.
- **Richard D. Kinder, Co-Founder and Executive Chairman.** Co-founded Kinder Morgan in February 1997 with William V. Morgan. He served as President and Chief Operating Officer of Enron Corporation from 1990 until December 1996. That departure came five years before Enron's 2001 bankruptcy. He takes a \$1 annual base salary and remains the company's largest individual shareholder.

**Hindsight.** Leadership biographies written in 2026 know how Enron ended after Richard Kinder's 1996 departure and how Kinder Morgan survived its 2015–2020 deleveraging. A manager's past record is a description, never an edge.

In our `sec-insiders` store for CIK `1506307` through `2026-12-24`, insiders filed Form 4 reports across 29 trading days (48 filings) during calendar year 2026. Open-market purchases totaled 503,000 shares (\$15.08 million), while sales totaled 125,996 shares (\$4.01 million), making 2026 a net insider-buying year. Across the full 2011–2026 archive, Form 4 records show 38.50 million shares bought (\$945.62 million) versus 247.48 million shares sold (\$7.61 billion). Early 2011–2012 secondary sales by private-equity sponsors after the February 2011 IPO account for most historical selling volume.

## 3. The data

`registry/tickers/KMI.yaml` registers `yahoo-finance` daily prices, `sec-edgar` filings, `sec-xbrl` financials, `index-history`, `sec-insiders` Form 4 summaries, `alpha-vantage-earnings`, and `sec-13f-filers` / `sec-13f-filer-sizes` (CUSIP `49456B101`), alongside `gdelt` hourly news mentions.

Our `yahoo-finance` series runs from `2011-02-11` to `2026-12-24` (3,991 daily bars, 3,990 returns, median spacing 1.0 day, zero gaps over 7 days). The longest gap is 5 calendar days (`2012-10-26` to `2012-10-31`) during Hurricane Sandy.

**Survivorship and sample start:** `KMI` debuted on `2011-02-11` after its 2007 leveraged buyout. Our price series therefore omits the 1997–2011 public history of Kinder Morgan Energy Partners (KMP) and excludes the 2008 global financial crisis.

Our copy also inherits Yahoo Finance's back-adjusted dividend convention, which revises prior `Adj Close` values after each ex-dividend date. Existing backtest logs flag 19 historical bar revisions and 2 suspect-move warnings (starting `2014-08-11`, when `KMI` jumped +9.00% on the MLP consolidation announcement).

Our store cannot show asset-level pipeline utilization, FERC tariff rate cases, take-or-pay contract maturities, project backlog conversion, or point-in-time net debt to EBITDA. Future strategies testing fundamental midstream edges would need quarterly contract-backlog schedules and FERC pipeline throughput filings.

## 4. How it behaves

From `scripts/ticker_profile.py KMI`, `KMI` delivered a 5.45% annual total return with 28.36% annualized volatility from `2011-02-11` through `2026-12-24`. Its Sharpe ratio over three-month Treasury bills (`DTB3`) is 0.27 ± 0.25.

The largest drawdown was 72.71% from `2015-04-23` (unadjusted close \$44.57) to `2020-03-18` (unadjusted close \$9.98), requiring 1,699 trading days to recover. Daily returns show negative skew (-0.36) and heavy tails (kurtosis 18.18 versus 3 for a normal distribution). Hill tail exponents are 2.55 ± 0.18 on the lower tail and 2.74 ± 0.19 on the upper tail.

Raw return autocorrelation is near zero: -0.009 at lag 1, 0.007 at lag 5, and -0.022 at lag 21 (Bartlett SE 0.016). Absolute return autocorrelation is strong: 0.338 at lag 1, 0.296 at lag 5, and 0.131 at lag 21, indicating pronounced volatility clustering.

Calendar means are modest relative to standard errors. Fridays averaged +0.113% (±0.060%) while Mondays averaged -0.058% (±0.071%). Across months, January averaged +0.236% (±0.125%) and November +0.118% (±0.094%). September averaged -0.119% (±0.081%) and December -0.096% (±0.103%).

Conditioning on `VIXCLS` and `T10Y2Y` splits `KMI` sharply between calm and stress regimes:

- Condition 1 (47.6% of days, 1,901 bars): mean +0.011% ± 0.039%, period std 1.722%.
- Condition 2 (47.6% of days, 1,901 bars): mean +0.102% ± 0.033%, period std 1.444%.
- Condition 3 (0.9% of days, 34 bars): mean -1.311% ± 0.661%, period std 3.853%.
- Condition 4 (3.9% of days, 154 bars): mean -0.134% ± 0.332%, period std 4.117%.

Despite its reputation as a yield proxy, `KMI` correlates strongly with equities and weakly with bonds. Its correlation with `SPY` is 0.507 (Newey-West beta 0.84 ± 0.04). Its correlation with `AGG` is only 0.051 (beta 0.30 ± 0.31), with `GLD` 0.048 (beta 0.08 ± 0.03), and with `BTC-USD` 0.110 (beta 0.06 ± 0.02). The latest dependency-graph build records no usable predictive edge into `KMI`.

Four historical regimes explain the major moves on the price chart. The first is the `2014-08-11` MLP consolidation rally. The second is the 2015–2016 oil-credit crunch and December 2015 75% dividend cut. The third is the March 2020 pandemic crash (-13.87% on `2020-03-16` and -21.04% on `2020-03-18`). The fourth is the 2024–2026 rally on LNG export feedgas and power-grid gas demand. On `2026-12-24`, `KMI` closed at \$34.06, up +28.57% year to date and +13.97% in Q4 2026 (2026 range \$26.59 on `2026-01-06` to \$34.81 on `2026-05-19`).

## 5. What drives it

Four economic mechanisms govern `KMI` returns:

- **Contracted take-or-pay tolling.** Long-term pipeline reservation fees insulate near-term cash flow from spot gas swings, as analyzed in [Efficient Adaptation in Long-Term Contracts](../literature/natural-gas-take-or-pay-contracts.md). However, extreme winter storms create short-term storage and intrastate marketing windfalls, consistent with [Weather, storage, and natural gas price dynamics](../literature/weather-storage-natural-gas.md).
- **Corporate structure, leverage, and dividend policy.** Kinder Morgan pioneered the institutional MLP wrapper studied in [The Energy MLP Goes Institutional](../literature/energy-mlp-goes-institutional.md). High payout commitments paired with heavy pipeline capex created refinancing fragility in 2015. The December 2015 dividend cut triggered the negative drift dynamics documented in [Price Reactions to Dividend Initiations and Omissions](../literature/dividend-initiations-omissions.md).
- **Crude-led energy credit cycles.** North American shale loosened the direct oil-to-gas spot link ([What Drives Natural Gas Prices?](../literature/natural-gas-price-drivers.md) and [The Weak Tie Between Natural Gas and Oil Prices](../literature/oil-natural-gas-weak-tie.md)). Even so, crude crashes still widen high-yield energy credit spreads and stress upstream shipper counterparties.
- **Interest-rate and equity-regime exposure.** Midstream valuations compete with bond yields ([Pricing Interest Rate Risk in Stocks](../literature/pricing-interest-rate-risk-stocks.md)). Yet daily `KMI` returns behave far more like leveraged cyclical equities than Treasuries.

## 6. What the project knows

Two registered multi-stock strategies in `registry/strategies/` include `KMI` in their universes:

- `financial-comps-sp100`: **candidate**. Trades an S&P 100 cross-sectional valuation universe that includes `KMI` after its listing.
- `lng-energy-infrastructure-rotation`: **candidate**. Monthly momentum rotation picking the top 2 stocks among `LNG`, `WMB`, `KMI`, `XOM`, `CVX`, and `COP` with positive 126-day return and 20% volatility targeting.

No single-ticker `kmi-*` strategy or dedicated `KMI` explore draw existed prior to `data_through: 2026-12-24`.

## 7. This quarter

### The quarter's news

Two material company events shaped `KMI` between `2026-10-01` and `2026-12-24`:

- **Q3 2026 earnings release (`2026-10-21` after close, absorbed `2026-10-22`).** Kinder Morgan filed Form 8-K Item 2.02 (`sec-edgar` `1506307`) after the close on `2026-10-21`. GAAP net income reached \$764 million (\$0.34 per share), Adjusted EPS rose 21% to \$0.35, and Adjusted EBITDA rose 9% to \$2.18 billion. The project backlog reached \$14.4 billion (\$13.2 billion in natural gas). Net Debt to Adjusted EBITDA ended at 3.5x, and the quarterly dividend stood at \$0.2975 (\$1.19 annualized). From `scripts/ticker_news.py KMI`, `KMI` returned +1.19% (+0.67% less `SPY`) on `2026-10-21` and -0.74% (+0.45% less `SPY`) on `2026-10-22`.
- **Preliminary 2027 financial expectations (`2026-12-08`, press release).** Kinder Morgan projected nearly \$9.2 billion in 2027 Adjusted EBITDA and \$1.50 in Adjusted EPS. That represents roughly +4% normalized growth after excluding \$335 million pre-tax of non-recurring 2026 storm and geopolitical windfalls. Management planned \$4.4 billion in discretionary capex, a \$1.21 annualized dividend, and 3.7x year-end leverage. `KMI` returned +0.73% (+0.28% less `SPY`) on `2026-12-08` and -1.08% (-1.14% less `SPY`) on `2026-12-09`.

In `gdelt` through `2026-12-08` (29 active days in `2026Q4`), `KMI` logged 53 mentions at a 0.2 share per 10,000 `_all` articles. That matches its 2025–2026 baseline share (0.2) but sits below its `2024Q1`–`2025Q1` peak (231 to 409 mentions). Busiest days were `2026-10-21` (8 mentions, Q3 earnings day), followed by `2026-10-02`, `2026-10-14`, `2026-10-20`, and `2026-10-22` (3 mentions each). Emotion rates in `2026Q4` were 2.12 anger, 0.89 anticipation, 1.87 fear, and 4.73 sadness per 1,000 words, with anticipation at its highest quarterly level since 2023. These numbers cover thin mention counts (53 articles across 29 days), so emotion shifts carry high sampling noise.

### Ahead

- **Q4 2026 earnings and formal 2027 budget approval (`2027-01-20`).** The board plans to formally adopt the 2027 budget and dividend rate alongside Q4 2026 results.
- **Winter heating demand and storage draws.** Q1 2027 weather shocks will determine whether `KMI` repeats any portion of its Q1 2026 Winter Storm Fern windfall.
- **Backlog execution and financing.** Raising discretionary capex from \$3.4 billion in 2026 to \$4.4 billion in 2027 increases sensitivity to FERC permits, construction inflation, and credit spreads.

## 8. Ideas

- **High-yield credit-spread gate on `KMI`.** Hold `KMI` only when high-yield spreads (`BAMLH0A0HYM2`) are calm or narrowing and exit to Treasury bills when spreads widen sharply. *Source:* Ciccotello and Muscarella (2003) and section 4 drawdown history. *Refutation test:* Fails if credit gating underperforms buy-and-hold `KMI` net of costs or fails DSR/StepM. `data_through: 2026-12-24`.
- **Volatility-managed `KMI` trend.** Combine 126-day trend with inverse-volatility scaling to cut exposure during 2015–2016 and 2020 volatility clusters (absolute lag-1 autocorrelation 0.338). *Source:* Moreira and Muir (2017) and section 4 profile. *Refutation test:* Fails if net Sharpe falls below buy-and-hold `KMI` or DSR < 0.95. `data_through: 2026-12-24`.
- **Midstream peer momentum (`KMI` vs `WMB` vs `LNG`).** Rotate monthly into the strongest natural-gas infrastructure operator when trend is positive. *Source:* Moskowitz and Grinblatt (1999) and section 5. *Refutation test:* Fails if rotation trails 1/N midstream buy-and-hold on net Sharpe or DSR. `data_through: 2026-12-24`.
- **Pipeline-versus-oil-major duel (`KMI` vs `XOM`).** Switch between fee-based gas pipelines (`KMI`) and integrated crude majors (`XOM`) using relative 126-day momentum. *Source:* Brown and Yücel (2008) and Ramberg and Parsons (2012). *Refutation test:* Fails if net Sharpe trails 1/N `KMI`/`XOM` or fails DSR. `data_through: 2026-12-24`.
- **Yield-equity barbell (`KMI` and `TLT` or `SPY`).** Test whether `KMI`'s near-zero bond correlation (0.051 with `AGG`) supports a trend-filtered `KMI`/`TLT` or `KMI`/`SPY` allocation. *Source:* Section 4 correlation table. *Refutation test:* Fails if net Sharpe trails 1/N or fails DSR. `data_through: 2026-12-24`.
- **Short-term pullback falsification on `KMI`.** Pre-register a 5-day pullback rule to test whether buying sharp `KMI` dips catches falling knives during credit sell-offs (lag-1 autocorrelation -0.009). *Source:* Section 4 profile. *Refutation test:* Confirmed falsification if net Sharpe is negative or below buy-and-hold. `data_through: 2026-12-24`.
