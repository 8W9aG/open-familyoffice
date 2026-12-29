---
ticker: AAAU
written: 2026-12-30T00:00:00Z
quarter: 2026Q4
data_through: 2026-12-29
driver: ""
summary: >-
  Goldman Sachs Physical Gold ETF is a US grantor trust that holds allocated London Good Delivery
  gold bars for a 0.18% annual sponsor fee. Over its 2018 to 2026 history, AAAU tracked GLD with
  0.997 correlation and beat GLD by 25.4 bps a year, while standing 34.73% below its January 2026
  peak. UK investors face non-reporting offshore income tax on AAAU gains, unlike GLD.
sources:
  - https://am.gs.com/en-us/individual/funds/detail/PV103786/38150K103/goldman-sachs-physical-gold-etf
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001708646
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
  - https://www.bullionvault.com/gold-news/gold-price-news/gold-fed-silver-11-month-low-102920261
  - https://247wallst.com/investing/2026/11/18/gold-is-at-a-14-month-low-as-traders-bet-on-more-fed-hikes/
  - https://www.kitco.com/news/article/2026-12-09/gold-jumps-nearly-2-silver-surges-over-4-after-fed-rate-hike-kitco-pm
  - "Registry dataset yahoo-finance, series AAAU (daily bars, 2018-08-15 to 2026-12-29)"
  - "Registry dataset gdelt (no AAAU series; registry/datasets/gdelt.yaml)"
  - registry/tickers/AAAU.yaml
  - open_familyoffice/offshore_funds/__init__.py
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
---

## 1. What it is

`AAAU` is the Goldman Sachs Physical Gold ETF (`registry/tickers/AAAU.yaml`, ISIN `US38150K1034`, SEC CIK `0001708646`). The trust is a US grantor trust that holds physical gold bullion and nothing else. Its objective is to reflect the performance of the price of gold less the trust's expenses (Goldman Sachs fund page). It is not an investment company under the Investment Company Act of 1940. Because it holds physical bullion instead of futures, it avoids the futures roll drag that `commodity-futures-facts` documents ([review](../literature/commodity-futures-facts.md)).

**History and custodian.** The trust launched on 2018-07-26 as the Perth Mint Physical Gold ETF. On 2020-12-11, Goldman Sachs Asset Management, L.P. assumed sole sponsorship and renamed the fund. That transition removed the earlier retail convertibility option for Perth Mint coins and bars. JPMorgan Chase Bank, N.A. (London branch) holds the trust's allocated London Good Delivery gold bars, and The Bank of New York Mellon acts as trustee. The trust values its bullion against the LBMA Gold Price PM benchmark.

**Size, fee, and liquidity.** Assets under management stood near $2.25 billion in Q4 2026. The sponsor charges a single 0.18% annual fee, which is 22 basis points below `GLD`'s 0.40% fee ([GLD](GLD.md)). The trust sells small amounts of gold to pay that fee, so the bullion per share declines slowly over time. Shares list on Cboe BZX in US dollars. Over the last 252 trading days through 2026-12-29, median daily volume was 1.56 million shares, or $67.64 million. `registry/tickers/AAAU.yaml` records a 3 basis point quoted spread (0.03% 30-day median spread on Goldman Sachs's fund page), compared with 1 basis point on `GLD`. The brokerage model is `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`).

**Tax (`open_familyoffice/costs/tax.py` and `open_familyoffice/offshore_funds/__init__.py`).** The trust pays no dividends, so all returns come as price gains or losses.

- **US (2026):** As a grantor trust holding bullion, long-term gains held over one year face the 28% maximum collectibles rate instead of 20%. `open_familyoffice/costs/tax.py` still taxes gold trusts at ordinary long-term rates (#2739), which understates US tax on holdings above one year.
- **UK (2026/27):** `AAAU` (`US38150K1034`) does not appear on HMRC's 2026-12-04 approved offshore reporting-funds list (`open_familyoffice/offshore_funds/__init__.py`). UK investors therefore pay marginal income tax rates on positive disposal gains as offshore income gains, with no annual capital gains exemption. By contrast, `GLD` (`US78463V1070`) holds HMRC reporting-fund status since 2011-10-01.
- **Australia (2026-27):** First in, first out matching, with a 50% capital gains discount after 12 months.
- **New Zealand (2026-27):** Trading gains count as income, and foreign holdings above NZD 50,000 at cost fall under FIF rules.
- **UAE (2026):** No personal capital gains tax and no dividend withholding drag.

## 2. Who runs it

`AAAU` is a passive physical bullion trust with no active portfolio manager. Its key service providers on Goldman Sachs's fund page and Form 10-K (filed 2026-02-24 for FY2025) are:

- **Sponsor:** Goldman Sachs Asset Management, L.P. (assumed sole sponsorship on 2020-12-11).
- **Trustee:** The Bank of New York Mellon.
- **Custodian:** JPMorgan Chase Bank, N.A. (London branch).
- **Benchmark administrator:** ICE Benchmark Administration (LBMA Gold Price PM).

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars and adjusted closes from 2018-08-15 | 16:00 New York close differs from the London LBMA PM NAV time |
| `alpha-vantage-intraday` | No series for `AAAU` | No hourly or extended-hours bars in the local store |
| `gdelt` | No series for `AAAU` | No GDELT news volume or tone history for `AAAU` |

- **History:** 2,104 daily bars from 2018-08-15 to 2026-12-29 (2,103 daily returns), with zero gaps above 7 days. The longest gap is 4 days, from 2018-08-31 to 2018-09-04 over Labor Day.
- **Prices and GLD comparison:** Because `AAAU` pays no dividends, close and adjusted close match. Over the common 2018-08-15 to 2026-12-28 overlap (2,103 bars), `AAAU` compounded at 14.14% a year against `GLD`'s 13.89%. That equals a +25.4 bps annual edge with 1.40% annualized close-to-close tracking error. `AAAU` beat `GLD` in all nine calendar years from 2018 through 2026.
- **Survivorship and timing:** The fund existed throughout the sample after listing, so its own series has no survivorship bias. The 2018 launch date omits the 2008 financial crisis and the 2011–2015 gold bear market that `GLD` captures.

**What our copy cannot show, and better sources:**

- **Daily trust gold ounces and share creations/redemptions** (Goldman Sachs daily holdings CSV, free, high): tracks physical ETF flows directly.
- **LBMA Gold Price AM and PM** (ICE Benchmark Administration, paid, medium): aligns daily valuation with London bullion auctions.
- **Extended-hours and intraday bars** (Polygon.io, paid, medium): captures overnight London and Asian bullion moves.
- **Central bank net gold purchases** (World Gold Council, free with registration, medium): tracks sovereign reserve demand.

## 4. How it behaves

These figures come from `scripts/ticker_profile.py AAAU` through 2026-12-29 and describe the past without testing any hypothesis.

- **Return and risk:** `AAAU` returned 13.89% a year at 17.74% annualized volatility, yielding a Sharpe ratio over `DTB3` of 0.66 ± 0.35. The close rose from $11.74 on 2018-08-15 to $34.875 on 2026-12-29.
- **Largest loss:** 34.73%, from its $53.21 closing peak on 2026-01-29 to $34.73 on 2026-11-20. The drawdown remains unrecovered at 2026-12-29.
- **Distribution:** Daily returns show negative skew (−0.56) and heavy kurtosis (8.78 versus 3 for normal). Hill tail exponents are 2.75 ± 0.27 for losses and 3.25 ± 0.32 for gains, indicating a fatter left tail.
- **Autocorrelation:** Against a 0.022 standard error, raw return autocorrelations are −0.012 (lag 1), −0.011 (lag 5), and +0.069 (lag 21). Absolute return autocorrelations are 0.154, 0.184, and 0.103, confirming moderate volatility clustering.
- **Calendar:** Wednesday had the highest daily mean (+0.092% ± 0.050%) and Friday the lowest (+0.034% ± 0.058%). January led months (+0.162% ± 0.098%) while June trailed (−0.071% ± 0.087%). Neither extreme stands out across 17 tests.
- **Market conditions:** Under `VIXCLS` and `T10Y2Y`, `AAAU` averaged +0.019% ± 0.050% in condition 1 (17.6% of days, 0.968% std). It averaged +0.069% ± 0.027% in condition 2 (78.6% of days, 1.113% std). Condition 3 (34 days) averaged +0.236% ± 0.226%, while condition 4 (44 turbulent days) averaged −0.147% ± 0.308% at 2.044% daily std.
- **Benchmarks:** Correlation with `GLD` is 0.997 (beta 0.99 ± 0.00). Correlation with `AGG` is 0.295 (beta 0.90 ± 0.11), exceeding `SPY` (0.142, beta 0.13 ± 0.03) and `BTC-USD` (0.150, beta 0.05 ± 0.01).
- **Dependency graph:** No usable edge exists in the latest build.

**Regimes and extreme days.** Four distinct regimes shaped `AAAU`'s 8.4-year history:

- **2018 to 2020 (rate cuts and pandemic):** `AAAU` gained +9.20% in late 2018, +18.17% in 2019, and +25.02% in 2020. Its second and third best days occurred during the Federal Reserve liquidity rescue on 2020-03-24 (+5.62%) and 2020-03-23 (+4.24%).
- **2021 to 2022 (inflation surge and rate hikes):** Rising real yields held `AAAU` flat, with −4.01% in 2021 and −0.50% in 2022. Both US stocks and bonds fell over that span.
- **2023 to 2025 (sovereign demand boom):** `AAAU` climbed +12.94% in 2023, +26.97% in 2024, and +64.03% in 2025.
- **2026 (peak and sharp reversal):** `AAAU` peaked at $53.21 on 2026-01-29 and dropped −10.05% on 2026-01-30, its worst day. It bounced +6.23% on 2026-02-03, its best day. Through 2026-12-29, `AAAU` fell −18.04% for the year.

## 5. What drives it

- **Real interest rates.** Erb and Harvey (2013) report a −0.82 correlation between real gold prices and 10-year TIPS yields ([review](../literature/golden-dilemma.md)). Real yields set gold's opportunity cost. `AAAU`'s 0.295 correlation and 0.90 beta to `AGG` reflect this rate sensitivity.
- **Hedge versus safe-haven demand.** Baur and Lucey (2010) show that gold acts as an average equity hedge ([review](../literature/gold-hedge-or-safe-haven.md)). It also acts as a safe haven for roughly 15 trading days after equity crashes.
- **ETF price discovery and execution costs.** Ivanov (2013) finds that physical gold ETFs lead intraday gold price discovery over COMEX futures ([review](../literature/etfs-price-discovery-gold.md)). For `AAAU`, the 22 bps fee saving over `GLD` compounds for patient holders, while its 3 bps spread penalizes frequent trading.
- **Asymmetric volatility.** Baur (2012) shows that positive gold shocks raise gold volatility more than negative shocks, reversing the equity leverage effect ([review](../literature/asymmetric-volatility-gold.md)).
- **US dollar and inflation regimes.** Because bullion trades in dollars, broad dollar strength pressures `AAAU`, while inflationary stagflation regimes favor real assets ([review](../literature/best-strategies-inflationary-times.md)).

## 6. What the project knows

`AAAU` joins the registry in this PR, so no prior strategies or draws targeted `AAAU` directly. The project's extensive `GLD` record sets the baseline for physical gold strategies ([GLD](GLD.md)):

- **Real-yield shock timing:** `gold-real-yield-shock-exit` holds **paper trade** status (`../../papers/gold-real-yield-shock-exit/README.md`), beating passive `GLD` on Sharpe (+0.58 versus +0.49) by exiting during sharp 20-day TIPS yield jumps. Slower level rules (`gold-real-yield`, `gold-real-yield-12m`) failed.
- **Dollar and equity-gold barbells:** `gold-dollar-trend-dxy` and `gold-dollar-trend-long-dollar` hold **candidate** status. Across single-stock and sector suites, inverse-volatility equity-gold barbells consistently cut drawdowns relative to standalone equities.
- **Rejected gold-only timing:** Real-value mean reversion (`gold-real-value*`), most moving-average timers, and overnight split rules failed to beat buy-and-hold `GLD` after costs.

## 7. This quarter

### The quarter's news

`AAAU` is a passive bullion trust with no operating earnings. Its Q3 2026 Form 10-Q (filed in November 2026) reported roughly $79.18 million in net income from bullion valuation changes. Gold prices consolidated lower in Q4 2026 under hawkish Federal Reserve rate expectations. `scripts/ticker_news.py AAAU` records four key macro sessions:

| Session | Event and timing | AAAU return | Less SPY |
| --- | --- | ---: | ---: |
| 2026-10-29 | Gold fell to an 11-month low after hawkish Fed commentary (intraday) | −1.32% | −0.94% |
| 2026-11-18 | Gold hit a 14-month low on higher rate-hike odds (intraday) | −3.17% | −2.86% |
| 2026-12-09 | Gold rebounded after the December Fed rate decision (intraday) | +2.32% | +2.27% |
| 2026-12-18 | Late-quarter bullion pullback during equity strength (intraday) | −1.51% | −2.98% |

Other large Q4 moves occurred on 2026-12-10 (−4.09%) and 2026-11-04 (+3.68%). For news sentiment, **Not applicable**: `gdelt` has no series for `AAAU`.

### Ahead

- **FY2026 Form 10-K:** Expected in late February 2027 (FY2025 Form 10-K posted 2026-02-24).
- **Macro catalysts:** Federal Reserve rate decisions, 10-year TIPS real-yield swings, and US dollar moves in Q1 2027 remain the primary return drivers.
- **UK tax monitoring:** Review HMRC's next offshore reporting-funds update to confirm whether Goldman Sachs registers `AAAU` (`US38150K1034`).

## 8. Ideas

Each idea below is in-sample relative to `data_through: 2026-12-29` and makes no claim of an edge.

- **Inverse-volatility `AAAU` + `SPY` barbell (`data_through: 2026-12-29`):** Motivated by Baur and Lucey (2010) ([review](../literature/gold-hedge-or-safe-haven.md)). Refutation test: monthly inverse-volatility blend of `AAAU` and `SPY` fails to beat 1/N Sharpe or cut maximum drawdown after costs.
- **Real-rate barbell pairing `AAAU` with `TLT` (`data_through: 2026-12-29`):** Motivated by Erb and Harvey (2013) ([review](../literature/golden-dilemma.md)). Refutation test: equal or inverse-volatility allocation to `AAAU` and `TLT` fails to improve risk-adjusted return over `TLT` and 1/N.
- **All-weather 3-asset stack (`AAAU` + `SPY` + `VGIT`, `data_through: 2026-12-29`):** Motivated by low stock-gold correlation and bond diversification. Refutation test: inverse-volatility stack fails DSR candidate threshold or lags 1/N Sharpe.
- **Volatility-managed `AAAU` trend (`data_through: 2026-12-29`):** Motivated by `asymmetric-volatility-gold` ([review](../literature/asymmetric-volatility-gold.md)) and `time-series-momentum`. Refutation test: scaling `AAAU` exposure by 20-day volatility when above its 126-day trend fails to beat passive `AAAU` Sharpe after 3 bps spreads.
- **Hard-asset barbell (`AAAU` + `SLV` or `BTC-USD`, `data_through: 2026-12-29`):** Motivated by monetary debasement hedging. Refutation test: inverse-volatility blend fails to improve Sharpe or drawdown over standalone `AAAU`.
- **Short-term crisis safe-haven entry (`data_through: 2026-12-29`):** Motivated by Baur and Lucey (2010)'s 15-day safe-haven window. Refutation test: holding `AAAU` only during high-VIX stress regimes underperforms passive `AAAU` and fails DSR.
- **High-turnover short-term reversal on `AAAU` (`data_through: 2026-12-29`):** Motivated by Ivanov (2013)'s fee-versus-spread trade-off ([review](../literature/etfs-price-discovery-gold.md)). Refutation test: 5-day mean reversion on `AAAU` loses to 3 bps spread drag and produces negative Sharpe.
