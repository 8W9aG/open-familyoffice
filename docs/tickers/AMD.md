---
ticker: AMD
written: 2026-12-23T09:10:00Z
quarter: 2026Q4
data_through: 2026-12-22
driver: ""
summary: >-
  The common stock of Advanced Micro Devices, a fabless U.S. semiconductor designer of x86
  server and client CPUs, Instinct AI accelerators, and embedded FPGAs. Across 46.8 years of
  daily history (1980 to 2026), annual return is 11.33% at 59.61% volatility, marked by a
  96.59% collapse from 2000 to 2015 and an 8.3-fold surge from April 2025 to October 2026.
  Data Center revenue nearly doubled year-over-year in Q3 2026 to $8.5 billion as MI450 and
  Helios AI racks ramped, before shares pulled back 26.8% from their October peak.
sources:
  - "Registry dataset yahoo-finance, series AMD (daily bars, 1980-03-17 to 2026-12-22), and series NVDA, INTC, SMH, AVGO, MU, LRCX, AMAT, QCOM, TXN, MSFT, META, QQQ and SPY"
  - "Registry dataset sec-xbrl, series 2488.* (revenue, cogs, operating_income, net_income, eps_diluted, eps_diluted_q, capex, operating_cash_flow, cash, short_term_investments, assets, equity, long_term_debt, shares_outstanding, share_based_compensation)"
  - "Registry dataset sec-edgar, series 2488 (8-K Item 2.02 earnings releases through 2026-11-03)"
  - "Registry dataset sec-insiders, series 2488 (Form 4 daily sums, 2006-01-05 to 2026-12-17)"
  - "Registry dataset sec-13f-filers, series 007903107 (institutional 13F holdings through 2026-11-25)"
  - "Registry dataset gdelt, series AMD@hourly and _all@hourly (through 2026-12-13)"
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://ir.amd.com/
  - "Moskowitz, T. J., & Grinblatt, M. (1999). Do industries explain momentum? Journal of Finance, 54(4), 1249-1290."
  - "Chan, L. K. C., Lakonishok, J., & Sougiannis, T. (2001). The stock market valuation of research and development expenditures. Journal of Finance, 56(6), 2431-2456."
  - "Hou, K. (2007). Industry information diffusion and the lead-lag effect in stock returns. Review of Financial Studies, 20(4), 1113-1138."
  - "Cohen, L., & Frazzini, A. (2008). Economic links and predictable returns. Journal of Finance, 63(4), 1977-2011."
  - "Novy-Marx, R. (2013). The other side of value: The gross profitability premium. Journal of Financial Economics, 108(1), 1-28."
  - "Moreira, A., & Muir, T. (2017). Volatility-managed portfolios. Journal of Finance, 72(4), 1611-1644."
  - "Lee, C. M. C., Sun, S. T., Wang, R., & Zhang, R. (2019). Technological links and predictable returns. Journal of Financial Economics, 132(3), 76-96."
  - "Bernard, V. L., & Thomas, J. K. (1989). Post-earnings-announcement drift: Delayed price response or risk premium? Journal of Accounting Research, 27, 1-36."
---

## 1. What it is

`AMD` is the common stock of Advanced Micro Devices, Inc., a Delaware corporation headquartered in Santa Clara, California. AMD is a fabless semiconductor company that designs x86 data-center CPUs (EPYC) and Instinct AI accelerators. It also designs Ryzen client processors, Radeon graphics, and embedded silicon from its 2022 Xilinx acquisition. Shares trade on the Nasdaq Global Select Market under `AMD` (`registry/tickers/AMD.yaml`).

**Business and industry structure.** After spinning off its wafer fabrication plants into GlobalFoundries in 2009, AMD relies on external foundries—chiefly TSMC—for leading-edge silicon manufacturing. That fabless model keeps capital expenditure low (2.8% of fiscal 2025 revenue) compared with integrated makers such as `INTC` and `MU`. It concentrates execution risk in chiplet architecture, ROCm software, and TSMC wafer allocation. AMD competes against `INTC` in x86 server and PC CPUs and challenges `NVDA` as the primary merchant alternative in frontier AI accelerators (AMD Investor Relations, November 2026).

**Results** (`sec-xbrl`, series `2488.*`):

| Fiscal year | Revenue | COGS | Operating income | Net income | Diluted EPS | Capex | Operating cash flow |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2020 | $9.76 billion | $5.42 billion | $1.37 billion | $2.49 billion | $2.06 | $0.29 billion | $1.07 billion |
| 2021 | $16.43 billion | $8.51 billion | $3.65 billion | $3.16 billion | $2.57 | $0.30 billion | $3.52 billion |
| 2022 | $23.60 billion | $13.00 billion | $1.26 billion | $1.32 billion | $0.84 | $0.45 billion | $3.56 billion |
| 2023 | $22.68 billion | $12.22 billion | $0.40 billion | $0.85 billion | $0.53 | $0.55 billion | $1.67 billion |
| 2024 | $25.79 billion | $13.06 billion | $1.90 billion | $1.64 billion | $1.00 | $0.64 billion | $3.04 billion |
| 2025 | $34.64 billion | $17.49 billion | $3.69 billion | $4.33 billion | $2.65 | $0.97 billion | $7.71 billion |

- **Fabless operating leverage:** Between fiscal 2023 and fiscal 2025, revenue rose 52.7% while operating cash flow more than quadrupled from $1.67 billion to $7.71 billion (`sec-xbrl`). Non-cash Xilinx acquisition amortization depressed GAAP operating income in 2022–2024, making operating cash flow a cleaner measure of core profitability.
- **Q3 2026 acceleration:** For the quarter ended 2026-09-26, GAAP diluted EPS rose to $1.46 from $0.75 a year earlier (`sec-xbrl`). Management reported record quarterly revenue of $13.4 billion (+45% YoY) and Data Center revenue of $8.5 billion (+97% YoY). Instinct MI450 accelerators and EPYC CPUs drove 54% GAAP gross margin and $2.8 billion in GAAP operating income (AMD Investor Relations, November 2026).
- **Balance sheet and capital allocation:** At 2026-09-26, cash stood at $7.40 billion and short-term investments at $8.37 billion ($15.77 billion combined liquidity). Total assets reached $94.81 billion and equity stood at $68.39 billion (`sec-xbrl`). Long-term debt rose from $2.35 billion in June 2026 to $7.08 billion in September 2026. That debt funded a roughly $3 billion inventory build for Helios AI rack deployments (AMD Investor Relations, November 2026). AMD pays no cash dividend. Share-based compensation totaled $1.64 billion in fiscal 2025, and shares outstanding edged up to 1.64 billion by October 2026 (`sec-xbrl`).

**Venue, hours and costs.** Regular trading runs 09:30 to 16:00 Eastern Time on Nasdaq. Over the last 252 trading days through 2026-12-22, median daily volume was 28.97 million shares, or $11.68 billion in daily turnover (`yahoo-finance`). At the 2026-12-22 close of $475.64, AMD's 1.64 billion shares represent a market capitalisation of about $780 billion. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), commission is $0.005 per share ($1.00 minimum, about 0.1 bp at $475.64). The registry assigns a quoted half-spread proxy of 27.63 bp from SEC market-structure data (`registry/tickers/AMD.yaml`).

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow standard equity rules across all five regimes:

- **US (2026):** first in, first out, with wash-sale disallowance and long-term rates past 12 months.
- **UK (2026/27):** same-day, 30-day, and Section 104 pooling, with a GBP 3,000 annual exemption.
- **Australia (2026-27):** first in, first out, with a 50% discount after 12 months.
- **New Zealand (2026-27):** tax rules treat trading gains as ordinary income.
- **UAE (2026):** no personal capital-gains tax.
- **Dividends:** AMD pays no cash dividend, so dividend withholding does not apply.

## 2. Who runs it

Executive roles, appointment dates, and biographies come from AMD's SEC proxy statements (DEF 14A) and investor-relations announcements (AMD Investor Relations).

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| Chair, president, and chief executive | Dr. Lisa T. Su | CEO Oct 2014, Chair Feb 2022 | Promoted from within (COO Jul–Oct 2014, joined Jan 2012) |
| Executive vice president, CFO, and treasurer | Jean Hu | January 2023 | Hired from outside (former CFO of Marvell Technology) |

- **Dr. Lisa T. Su:** Holds a B.S., M.S., and Ph.D. in electrical engineering from MIT. She spent 13 years at IBM, including as vice president of its Semiconductor Research and Development Center. She later served as CTO of Freescale Semiconductor before joining AMD in January 2012. She became president and CEO in October 2014 and chair of the board in February 2022. *Hindsight:* Su's tenure spans AMD's turnaround from $1.62 in July 2015 to a peak above $649 in October 2026 on Zen, EPYC, and Instinct execution. That record describes past execution, not a future edge.
- **Jean Hu:** Holds a B.S. in chemical engineering and a Ph.D. in economics from Claremont Graduate University. She served as CFO of Marvell Technology from August 2016 to January 2023, and previously as SVP, CFO, and acting CEO of QLogic Corporation. She joined AMD as EVP, CFO, and treasurer in January 2023.

**Insiders' trades (`sec-insiders`, series `2488`).** Our copy holds 755 daily Form 4 aggregate rows from 2006-01-05 to 2026-12-17:

| Year | Open-market buys | Buy value | Open-market sells | Sell value |
| --- | ---: | ---: | ---: | ---: |
| 2020 | 0 | $0.00 million | 2,870,923 | $189.89 million |
| 2021 | 0 | $0.00 million | 2,560,818 | $266.48 million |
| 2022 | 0 | $0.00 million | 527,202 | $56.37 million |
| 2023 | 0 | $0.00 million | 1,155,103 | $129.04 million |
| 2024 | 0 | $0.00 million | 1,233,143 | $203.66 million |
| 2025 | 13,445 | $1.50 million | 675,919 | $115.75 million |
| 2026 (to Dec 17) | 0 | $0.00 million | 1,030,334 | $406.81 million |

- Insiders logged $1.37 billion in open-market sales from 2020 through December 2026, mostly under pre-scheduled Rule 10b5-1 plans (`planned > 0`), with sales hitting $406.81 million in 2026.
- The sole open-market buying cluster since 2020 occurred in 2025 (13,445 shares, $1.50 million), during AMD's pullback toward $78.

## 3. The data

`registry/tickers/AMD.yaml` links eight registered datasets, plus `gdelt` and `wikipedia-pageviews` in the shared store:

1. **`yahoo-finance` (`AMD`):** 11,788 daily bars from 1980-03-17 to 2026-12-22, adjusted for splits, with zero gaps exceeding 7 days (longest: 2001-09-10 to 2001-09-17).
2. **`sec-xbrl` (`2488.*`):** Annual flow series (`revenue`, `cogs`, `operating_income`, `net_income`, `eps_diluted`, `capex`, `operating_cash_flow`, `share_based_compensation`) through fiscal 2025, plus quarterly balance-sheet and EPS rows (`eps_diluted_q`, `cash`, `short_term_investments`, `assets`, `equity`, `long_term_debt`, `shares_outstanding`) through 2026-09-26.
3. **`sec-edgar` (`2488`):** 40 Form 8-K Item 2.02 and 2.01 filing timestamps through 2026-11-03.
4. **`sec-insiders` (`2488`):** 755 Form 4 daily aggregates from 2006-01-05 to 2026-12-17.
5. **`sec-13f-filers` & `sec-13f-filer-sizes` (`007903107`):** Institutional 13F position records through 2026-11-25.
6. **`gdelt` (`AMD@hourly`):** Hourly news mention and emotion counts from 2023Q1 to 2026-12-13.
7. **`index-history` (`sp100.AMD`):** Point-in-time S&P 100 membership (removed 2008-12-02, re-added 2022-09-19).
8. **`alpha-vantage-earnings` (`AMD`):** Registered in `AMD.yaml`, but not populated in the local store.

**Known faults and missing data:**

- **Survivorship:** `AMD` nearly failed during 2012–2015 ($1.62 trough) while many x86 and graphics rivals exited. Single-name 46.8-year returns carry survivorship bias.
- **Wide SEC spread proxy:** `registry/tickers/AMD.yaml` records a 27.63 bp quoted half-spread proxy averaged since 2013, when AMD traded near $2–$4. Today's $11.68 billion daily turnover trades much tighter, so backtests using the static proxy are conservative on high-turnover rules.
- **Missing XBRL R&D and quarterly revenue:** `sec-xbrl` tracks annual `revenue`, `cogs`, and `operating_cash_flow` for `2488`, but does not yet extract quarterly revenue or R&D expense.
- **No options surface or foundry wafer data:** Our local store lacks `alpha-vantage-options` for `AMD`, TSMC CoWoS packaging capacity, and Mercury Research x86 server share.

## 4. How it behaves

All headline statistics below come directly from `scripts/ticker_profile.py AMD` (`data_through: 2026-12-22`).

- **Return and risk:** Over 11,787 daily returns (1980-03-17 to 2026-12-22), `AMD` returned 11.33% per year at 59.61% volatility. Its Sharpe ratio over `DTB3` is 0.41 ± 0.15.
- **Drawdowns and boom-bust cycles:** The largest loss was 96.59% from 2000-06-21 ($47.50) to 2015-07-27 ($1.62), recovering in 1,620 trading days. Subsequent cycles produced a 65.4% drop in 2022 ($161.91 to $55.94) and a 63.0% drop from March 2024 ($211.38) to April 2025 ($78.21). From 2025-04-08 ($78.21), `AMD` surged 8.3-fold to an all-time high of $649.42 on 2026-10-06, then pulled back 26.8% to $475.64 on 2026-12-22.
- **Tail structure and clustering:** Daily returns show skew 0.28 and kurtosis 12.34 (nearly twice `MU`'s 6.45). Hill tail exponents are 2.81 ± 0.12 (lower) and 2.73 ± 0.11 (upper), indicating heavy two-sided tail risk. Raw lag-1 autocorrelation is 0.004 (within noise), while absolute-return autocorrelation is 0.147 at lag 1, 0.091 at lag 5, and 0.064 at lag 21.
- **Calendar patterns:** Across 46.8 years, Mondays averaged +0.197% ± 0.079% while Fridays averaged −0.051% ± 0.076%. Monthly means peak in November (+0.385% ± 0.130%) and January (+0.287% ± 0.137%) and turn negative in June (−0.175%), July (−0.109%), and September (−0.193%).
- **Market conditions (`VIXCLS`, `T10Y2Y`):** Condition 1 (32.1% of days) posted the highest mean daily return at +0.226% ± 0.068% (std 3.679%). Condition 4 (21.9% of days) turned negative at −0.029% ± 0.099% at the highest daily dispersion (4.433%).
- **Benchmarks and peer correlations:** Against `SPY` (8,532 days), correlation is 0.480 and Newey-West beta is 1.59 ± 0.06. Correlations with `AGG` (−0.007), `GLD` (0.054), and `BTC-USD` (0.163) are low. During 2025–2026 (495 days), daily correlation tightened with `QQQ` (0.749 vs. 0.559 full history), `LRCX` (0.710 vs. 0.423), `AMAT` (0.666 vs. 0.464), and `MU` (0.642 vs. 0.455). Those correlations exceed `AMD`'s correlation with GPU incumbent `NVDA` (0.542) or hyperscaler customers `MSFT` (0.293) and `META` (0.347).
- **Dependency graph:** No usable edge in the latest build (`scripts/ticker_profile.py AMD`).

## 5. What drives it

Five structural forces govern `AMD`'s cash flows and return distribution:

1. **Industry momentum and semiconductor beta:** [Moskowitz and Grinblatt (1999)](../literature/industry-momentum.md) show that industry momentum drives a large share of individual stock momentum, linking `AMD` tightly to `SMH` and `QQQ`.
2. **Intra-industry information diffusion and technology links:** [Hou (2007)](../literature/industry-information-diffusion.md) shows that large industry leaders lead smaller rivals via slow information diffusion. [Lee, Sun, Wang, and Zhang (2019)](../literature/technological-links-returns.md) show that technology-linked peers predict focal-firm returns. This links `AMD` to `NVDA`, `INTC`, `AVGO`, `MU`, and `QCOM`.
3. **Supply-chain lead-lag (upstream tools and downstream hyperscalers):** [Cohen and Frazzini (2008)](../literature/economic-links-predictable-returns.md) show that investor inattention slows price transmission across customer-supplier chains. That links `AMD` upstream to `LRCX` and `AMAT` and downstream to `MSFT` and `META`.
4. **Fabless R&D intensity and operating leverage:** [Chan, Lakonishok, and Sougiannis (2001)](../literature/rd-valuation-stock-returns.md) show that immediate R&D expensing raises volatility and creates valuation mispricing after drawdowns. [Novy-Marx (2013)](../literature/gross-profitability-premium.md) shows that gross profitability scaled by assets predicts cross-sectional returns.
5. **High-beta volatility clustering and earnings drift:** [Moreira and Muir (2017)](../literature/volatility-managed-portfolios.md) show that inverse-volatility scaling truncates crashes in volatile equities. [Bernard and Thomas (1989)](../literature/post-earnings-drift.md) document post-earnings drift after earnings surprises.

[Chip War](../literature/chip-war.md) reviews the geopolitical TSMC foundry context.

## 6. What the project knows

Three existing strategies in `registry/strategies/` explicitly reference `AMD` (in addition to `sp100` universe strategies since `2022-09-19`):

| Strategy ID | Role of `AMD` | Recorded verdict |
| --- | --- | --- |
| `sndk-semi-vol-managed-trend` | One of ten semiconductor equities in a 20% vol-targeted 126-day trend basket | `candidate` |
| `financial-comps-sp100` | S&P 100 universe member | `candidate` |
| `sndk-mu-earnings-diffusion` | One of nine semiconductor peers timed by `MU` 8-K earnings releases | `rejected` |

No prior `registry/draws/` entry targeted `AMD` directly.

## 7. This quarter

### The quarter's news

Three notable trading sessions and catalysts shaped 2026Q4 (`sec-edgar`, series `2488`, AMD Investor Relations, and `scripts/ticker_news.py AMD`):

- **2026-10-06 (intraday peak, session 2026-10-06):** `AMD` rose **+2.80%** (+2.25% less `SPY`) to its all-time closing high of $649.42. Market enthusiasm peaked around its multi-gigawatt OpenAI Instinct MI450 and Helios rack-scale ramp (AMD Investor Relations, October 2026).
- **2026-11-03 (after close, session 2026-11-04):** AMD filed Form 8-K Item 2.02 for Q3 2026. Revenue reached $13.4 billion (+45% YoY) and Data Center revenue reached $8.5 billion (+97% YoY). GAAP EPS reached $1.46, and Q4 guidance reached $17 billion (+66% YoY). On 2026-11-04, `AMD` returned **+1.01%** (−0.64% less `SPY`) before sliding to its Q4 low of $404.40 on 2026-11-05 during a broad semiconductor pullback.
- **2026-11-11 (session 2026-11-11):** `AMD` rebounded **+7.32%** (+6.00% less `SPY`) as hyperscaler Helios rack validation updates stabilized sentiment, before mid-November reports on export-control scrutiny weighed on shares.

**GDELT news mentions and emotions (`scripts/ticker_news.py AMD`, 74 days through 2026-12-13):** Mentions surged to 4,595 (6.7 per 10,000 articles). That 16-quarter high is nearly double 2026Q3's 3.6 share and over five times 2024Q4's 1.2 share. Anger (4.79) and fear (5.10) both hit 16-quarter highs while joy stayed near its low (0.14). The busiest days were 2026-11-13 (245), 2026-10-08 (238, post-peak reversal), 2026-11-20 (201), 2026-11-19 (183, export-control headlines), and 2026-11-10 (177).

### Ahead

- **Q4 2026 earnings (early February 2027):** Management guided revenue to roughly $17 billion (±3%). That release will test initial volume shipments of Helios rack-scale systems and 6th-generation EPYC "Venice" processors (AMD Investor Relations, November 2026).
- **Inventory and supply execution:** The $3 billion rack-assembly inventory build and $7.08 billion long-term debt balance raise balance-sheet risk. They increase sensitivity to hyperscaler deployment timing and TSMC advanced-packaging capacity in 2027.

## 8. Ideas

> **Hindsight.** Every pattern in this report reads history through `data_through: 2026-12-22`. Each idea below is a falsifiable hypothesis, never a claimed edge.

- **VIX regime and trend volatility targeting (`amd-vix-trend-vol-target`):** Hold 25% vol-targeted `AMD` weekly when 126-day return is positive and `VIXCLS < 30`, else bills. Source: [Moreira and Muir (2017)](../literature/volatility-managed-portfolios.md). Refuted if net Sharpe fails to beat buy-and-hold `AMD` or fails DSR. `data_through: 2026-12-22`.
- **Semiconductor industry momentum gate (`amd-smh-industry-momentum`):** Hold 25% vol-targeted `AMD` weekly when `SMH` posts a positive 63-day return ahead of `SPY`, else bills. Source: [Moskowitz and Grinblatt (1999)](../literature/industry-momentum.md). Refuted if cash drag leaves net Sharpe below `AMD` or fails DSR. `data_through: 2026-12-22`.
- **NVDA GPU-leader diffusion (`amd-nvda-leader-diffusion`):** Hold 25% vol-targeted `AMD` weekly when `NVDA` posts a positive 21-day return ahead of `SPY`, else bills. Source: [Hou (2007)](../literature/industry-information-diffusion.md). Refuted if net Sharpe fails DSR. `data_through: 2026-12-22`.
- **x86 challenger relative momentum (`amd-intc-challenger-spread`):** Hold 25% vol-targeted `AMD` weekly when `AMD`'s 63-day return is positive and beats `INTC`, else bills. Source: [Lee, Sun, Wang, and Zhang (2019)](../literature/technological-links-returns.md). Refuted if net Sharpe fails DSR over 1980–2026. `data_through: 2026-12-22`.
- **Upstream wafer-fab equipment confirmation (`amd-wfe-foundry-confirm`):** Hold 25% vol-targeted `AMD` weekly when both `LRCX` and `AMAT` hold positive 63-day returns, else bills. Source: [Cohen and Frazzini (2008)](../literature/economic-links-predictable-returns.md). Refuted if net Sharpe fails DSR. `data_through: 2026-12-22`.
- **Downstream hyperscaler customer diffusion (`amd-hyperscaler-capex-diffusion`):** Hold 25% vol-targeted `AMD` weekly when both `MSFT` and `META` hold positive 63-day returns, else bills. Source: [Cohen and Frazzini (2008)](../literature/economic-links-predictable-returns.md). Refuted if net Sharpe lags `AMD` or fails DSR. `data_through: 2026-12-22`.
- **Fabless gross-profitability cycle (`amd-gross-profitability-cycle`):** Hold `AMD` quarterly when point-in-time `sec-xbrl` `(revenue - cogs) / assets` is positive and rising YoY, else bills. Source: [Novy-Marx (2013)](../literature/gross-profitability-premium.md). Refuted if net Sharpe fails DSR. `data_through: 2026-12-22`.
- **Operating cash-flow margin leverage (`amd-operating-leverage-cashflow`):** Hold `AMD` quarterly when point-in-time `sec-xbrl` `operating_cash_flow / revenue` is positive and rising YoY, else bills. Source: [Chan, Lakonishok, and Sougiannis (2001)](../literature/rd-valuation-stock-returns.md). Refuted if net Sharpe fails DSR. `data_through: 2026-12-22`.
- **Directional post-earnings drift (`amd-post-earnings-drift`):** Hold `AMD` daily for 45 days after Form 8-K Item 2.02 filings (`sec-edgar/2488`) only when trailing 3-day return is positive, else bills. Source: [Bernard and Thomas (1989)](../literature/post-earnings-drift.md). Refuted if low exposure fails DSR. `data_through: 2026-12-22`.
- **Technology-linked semiconductor leader rotation (`amd-semi-tech-leaders-rotation`):** Rank seven semiconductor peers (`AMD`, `NVDA`, `AVGO`, `INTC`, `MU`, `QCOM`, `LRCX`) weekly by 63-day return. Hold the top 3 positive names inverse-vol weighted at 25% vol target. Source: [Lee, Sun, Wang, and Zhang (2019)](../literature/technological-links-returns.md) and [Moskowitz and Grinblatt (1999)](../literature/industry-momentum.md). Refuted if net Sharpe fails to beat 1/N or fails DSR. `data_through: 2026-12-22`.
