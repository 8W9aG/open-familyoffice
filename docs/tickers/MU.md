---
ticker: MU
written: 2026-12-23T00:30:00Z
quarter: 2026Q4
data_through: 2026-12-22
driver: ""
summary: >-
  The common stock of Micron Technology, the sole U.S.-headquartered manufacturer of DRAM,
  High Bandwidth Memory (HBM), and NAND flash. Across 42.5 years of daily history (1984 to 2026),
  annual return is 16.10% at 61.09% volatility, punctuated by a 98.25% collapse from 2000 to 2008
  and an 18.8-fold surge from April 2025 to June 2026. Revenue jumped from $15.54 billion in
  fiscal 2023 to $133.19 billion in fiscal 2026 as gross margins swung from negative to above 80%,
  yet shares fell 6.22% after record December 2026 results.
sources:
  - "Registry dataset yahoo-finance, series MU (daily bars, 1984-06-01 to 2026-12-22), and series SNDK, LRCX, AMAT, NVDA, AMD, AVGO, INTC, EWY, QQQ and SPY"
  - "Registry dataset sec-xbrl, series 723125.* (revenue, cogs, operating_income, net_income, eps_diluted, eps_diluted_q, capex, operating_cash_flow, cash, assets, equity, long_term_debt, shares_outstanding, dividends_per_share)"
  - "Registry dataset sec-edgar, series 723125 (8-K Item 2.02 earnings releases through 2026-12-17)"
  - "Registry dataset sec-insiders, series 723125 (Form 4 daily sums, 2020 to 2026-10-20)"
  - "Registry dataset sec-13f-filers, series 595112103 (institutional 13F holdings through 2026-11-25)"
  - "Registry dataset alpha-vantage-options, series MU (weekly options surface snapshots, 2021-01-08 to 2026-12-21)"
  - "Registry dataset gdelt, series MU@hourly and _all@hourly (through 2026-12-13)"
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://investors.micron.com/
  - "Irwin, D. A., & Klenow, P. J. (1994). Learning-by-doing spillovers in the semiconductor industry. Journal of Political Economy, 102(6), 1200-1227."
  - "Thomas, J. K., & Zhang, H. (2002). Inventory changes and future returns. Review of Accounting Studies, 7(2-3), 163-187."
  - "Titman, S., Wei, K. C. J., & Xie, F. (2004). Capital investments and stock returns. Journal of Financial and Quantitative Analysis, 39(4), 677-700."
  - "Cohen, L., & Frazzini, A. (2008). Economic links and predictable returns. Journal of Finance, 63(4), 1977-2011."
  - "Cremers, M., & Weinbaum, D. (2010). Deviations from put-call parity and stock return predictability. Journal of Financial and Quantitative Analysis, 45(2), 335-367."
  - "Xing, Y., Zhang, X., & Zhao, R. (2010). What does the individual option volatility smirk tell us about future equity returns? Journal of Financial and Quantitative Analysis, 45(3), 641-662."
  - "Novy-Marx, R. (2013). The other side of value: The gross profitability premium. Journal of Financial Economics, 108(1), 1-28."
  - "Moreira, A., & Muir, T. (2017). Volatility-managed portfolios. Journal of Finance, 72(4), 1611-1644."
---

## 1. What it is

`MU` is the common stock of Micron Technology, Inc., a Delaware corporation headquartered in Boise, Idaho. Micron is the sole U.S.-based vertically integrated producer of dynamic random-access memory (DRAM), High Bandwidth Memory (HBM), and NAND flash memory. Shares trade on the Nasdaq Global Select Market under `MU` (`registry/tickers/MU.yaml`).

**Business and industry structure.** Micron operates alongside Samsung Electronics and SK Hynix in a three-firm global DRAM oligopoly. It also competes with Samsung, SK Hynix, Kioxia, `SNDK`, and YMTC in NAND flash. Micron's fiscal year ends on the Thursday nearest August 31. Fiscal 2026 ended on 2026-09-03 (`sec-xbrl`). High-bandwidth memory stacks for AI accelerators use three to five times the wafer area of standard DRAM per gigabyte, tightening supply.

**Results** (`sec-xbrl`, series `723125.*`):

| Fiscal year | Revenue | COGS | Operating income | Net income | Diluted EPS | Capex |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2021 | $27.71 billion | $17.28 billion | $6.28 billion | $5.86 billion | $5.14 | $10.03 billion |
| 2022 | $30.76 billion | $16.86 billion | $9.70 billion | $8.69 billion | $7.75 | $12.07 billion |
| 2023 | $15.54 billion | $16.96 billion | −$5.75 billion | −$5.83 billion | −$5.34 | $7.68 billion |
| 2024 | $25.11 billion | $19.50 billion | $1.30 billion | $0.78 billion | $0.70 | $8.39 billion |
| 2025 | $37.38 billion | $22.51 billion | $9.77 billion | $8.54 billion | $7.59 | $15.86 billion |
| 2026 | $133.19 billion | $25.68 billion | $99.34 billion | $84.97 billion | $74.33 | $30.71 billion |

- **Fixed-cost leverage:** Between fiscal 2023 and fiscal 2026, revenue rose 757% while cost of goods sold rose only 51%. Implied GAAP gross margin swung from −9.1% in fiscal 2023 to 80.7% in fiscal 2026 (`sec-xbrl`).
- **Q1 fiscal 2027:** For the quarter ended 2026-12-03, GAAP diluted EPS reached $41.19 (`sec-xbrl`). Management reported $63.6 billion in quarterly revenue ($46.5 billion DRAM, $16.6 billion NAND) and 87% non-GAAP gross margin (Micron Investor Relations, December 2026).
- **Balance sheet and capital allocation:** At 2026-12-03, cash stood at $62.49 billion, total assets at $265.29 billion, and stockholders' equity at $184.20 billion (`sec-xbrl`). Long-term debt fell from $11.53 billion in fiscal 2025 to $2.79 billion in fiscal 2026. Unlike `SNDK`, Micron funded $30.71 billion in fiscal 2026 capital expenditures and debt reduction rather than large buybacks. Shares outstanding rose from 1,122.5 million in September 2025 to 1,130.7 million in December 2026 (`sec-xbrl`). Annual dividends rose from $0.46 per share in fiscal 2025 to $0.53 in fiscal 2026.

**Venue, hours and costs.** Regular trading runs 09:30 to 16:00 Eastern Time on Nasdaq. Over the last 252 trading days through 2026-12-22, median daily volume was 36.50 million shares, or $24.21 billion in daily turnover (`yahoo-finance`). At the 2026-12-22 close of $773.91, Micron's 1,130.7 million shares represent a market capitalisation of about $875 billion. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), commission is $0.005 per share ($1.00 minimum, under 0.1 bp at $773.91). The registry assigns a quoted half-spread proxy of 7.54 bp from SEC market-structure data (`registry/tickers/MU.yaml`).

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow standard equity rules across all five regimes:

- **US (2026):** first in, first out, with wash-sale disallowance and long-term rates past 12 months.
- **UK (2026/27):** same-day, 30-day, and Section 104 pooling, with a GBP 3,000 annual exemption.
- **Australia (2026-27):** first in, first out, with a 50% discount after 12 months.
- **New Zealand (2026-27):** tax rules treat trading gains as ordinary income.
- **UAE (2026):** no personal capital-gains tax.
- **Dividends:** Micron pays a small quarterly cash dividend ($0.53 in fiscal 2026), subject to U.S. dividend withholding for non-U.S. accounts (`open_familyoffice/withholding/`).

## 2. Who runs it

Executive roles and appointments come from Micron's SEC proxy statements (DEF 14A) and investor-relations announcements (Micron Investor Relations).

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| Chief executive and chair | Sanjay Mehrotra | CEO May 2017, Chair Jan 2025 | Hired from outside (co-founder and former CEO of SanDisk) |
| Chief financial officer | Mark J. Murphy | April 2022 | Hired from outside (former CFO of Qorvo) |
| Former chair (director) | Robert E. Switz | Director since 2006, Chair until Jan 2025 | Independent director, succeeded as chair by Mehrotra |

- **Sanjay Mehrotra:** Co-founded SanDisk Corporation in 1988 and served as chief executive from 2011 until Western Digital bought SanDisk in May 2016. He became Micron's chief executive in May 2017 and board chair in January 2025. *Hindsight:* Mehrotra's tenure spans two memory busts (2019 and 2023) and the 2025–2026 HBM boom. That record describes past cycles, not a future edge.
- **Mark J. Murphy:** Joined Micron as chief financial officer in April 2022. He previously served as CFO of Qorvo (2016 to 2022) and held finance roles at Delphi Automotive and Praxair.
- **Robert E. Switz:** Former chair and chief executive of ADC Telecommunications. He chaired Micron's board until January 2025 and remains an independent director.

**Insiders' trades (`sec-insiders`, series `723125`).** Our copy holds 641 daily Form 4 filing rows through 2026-10-20, recording dollar totals without individual filer names:

| Year | Open-market buys | Buy value | Open-market sells | Sell value |
| --- | ---: | ---: | ---: | ---: |
| 2020 | 0 | $0.00 million | 239,768 | $13.85 million |
| 2021 | 0 | $0.00 million | 512,904 | $42.49 million |
| 2022 | 0 | $0.00 million | 239,573 | $22.43 million |
| 2023 | 0 | $0.00 million | 751,928 | $52.71 million |
| 2024 | 0 | $0.00 million | 710,842 | $81.79 million |
| 2025 | 0 | $0.00 million | 795,385 | $134.11 million |
| 2026 (to Oct 20) | 23,200 | $7.82 million | 438,382 | $333.05 million |

- Insiders logged zero open-market purchases for six straight calendar years (2020 to 2025) while annual dollar sales climbed nearly tenfold as the stock rallied.
- In 2026 through October 20, insiders recorded their first open-market buys ($7.82 million) alongside $333.05 million in sales, largely executed under Rule 10b5-1 plans (`planned: 1.0`).

## 3. The data

`registry/tickers/MU.yaml` links nine registered datasets:

1. **`yahoo-finance` (`MU`):** 10,723 daily bars from 1984-06-01 to 2026-12-22, adjusted for splits and dividends, with zero gaps exceeding 7 days (longest: 2001-09-10 to 2001-09-17).
2. **`sec-xbrl` (`723125.*`):** 18 annual observations (`revenue`, `cogs`, `capex`, `operating_income`, `net_income`, `eps_diluted`, `operating_cash_flow`) and 64–72 quarterly balance-sheet and EPS rows (`eps_diluted_q`, `cash`, `assets`, `equity`, `shares_outstanding`).
3. **`sec-edgar` (`723125`):** 39 Form 8-K Item 2.02 earnings timestamps through 2026-12-17.
4. **`alpha-vantage-options` (`MU`):** 302 weekly options surface snapshots from 2021-01-08 to 2026-12-21 (`atm_iv`, `call_iv`, `put_iv`, `iv_spread`, `front_iv`, `back_iv`, `term_slope`, `cp_vol_ratio`, `call_oi`, `put_oi`). We compute the volatilities from the quotes, because Alpha Vantage rounds its own to steps of about one point. On 96% of the bars, `iv_spread` is within the error that the bid-ask spread gives (`iv_spread_error`, #4127).
5. **`sec-insiders` (`723125`):** 641 Form 4 daily aggregates through 2026-10-20.
6. **`sec-13f-filers` & `sec-13f-filer-sizes` (`595112103`):** 13,750 institutional position rows through 2026-11-25.
7. **`gdelt` (`MU@hourly`):** Hourly news mention and emotion counts from 2023Q1 to 2026-12-13.
8. **`index-history` (`sp100.MU`, `sp500.MU`):** Point-in-time index membership.
9. **`alpha-vantage-earnings` (`MU`):** Registered in `MU.yaml`, but the local store currently holds 0 rows.

**Known faults and missing data:**

- **Survivorship:** `MU` survived every DRAM consolidation wave since 1984 while rivals such as Elpida and Qimonda went bankrupt. Single-name 42-year returns carry survivorship bias.
- **Missing XBRL inventory and quarterly flow series:** `sec-xbrl` tracks annual `revenue`, `cogs`, and `capex`, but does not yet extract quarterly `inventory` or `gross_profit` for `723125`.
- **Weekly options cadence:** `alpha-vantage-options` snapshots run weekly from 2021-01-08, missing intraday pre-earnings IV spikes and 25-delta OTM put skew.
- **No DRAM/NAND spot prices:** Our store lacks TrendForce or DRAMeXchange DDR5/HBM contract pricing, which leads accounting gross margins by one to two quarters.

## 4. How it behaves

All headline statistics below come directly from `scripts/ticker_profile.py MU` (`data_through: 2026-12-22`).

- **Return and risk:** Over 10,722 daily returns (1984-06-01 to 2026-12-22), `MU` returned 16.10% per year at 61.09% volatility. Its Sharpe ratio over `DTB3` is 0.49 ± 0.15.
- **Drawdowns and boom-bust cycles:** The largest loss was 98.25% from 2000-07-14 ($94.15 adjusted) to 2008-11-20 ($1.65 adjusted). Recovery took 4,793 trading days, nearly 19 years. Later cycles brought a 54% drop in 2018 ($61.05 to $28.29) and a 50% drop in 2022 ($95.16 to $47.93). From the 2025-04-04 low ($64.55), `MU` rose 18.8-fold to $1,213.18 on 2026-06-25, then fell 36.2% to $773.91 on 2026-12-22.
- **Tail structure and clustering:** Daily returns have skew 0.15 and kurtosis 6.45. Both tails have Hill tail exponents of 2.88 ± 0.12. Raw lag-1 autocorrelation is +0.028 (2.8 SE above zero). Absolute-return autocorrelation is 0.203 at lag 1, 0.162 at lag 5, and 0.122 at lag 21, showing strong volatility clustering.
- **Calendar patterns:** Across 42.5 years, Wednesdays averaged +0.345% ± 0.085% while Mondays averaged −0.048% ± 0.085%. Monthly means peak in January (+0.436% ± 0.128%) and May (+0.284% ± 0.109%) and turn slightly negative in September (−0.033%) and October (−0.013%).
- **Market conditions (`VIXCLS`, `T10Y2Y`):** Condition 3 (high volatility, 12.9% of days) posted the highest mean daily return at +0.299% ± 0.121% (std 4.150%). Condition 4 (21.9% of days) earned +0.014% ± 0.100% at the highest daily dispersion (4.434%).
- **Benchmarks and peer correlations:** Against `SPY` (8,532 days), correlation is 0.517 and Newey-West beta is 1.63 ± 0.04. Correlations with `AGG` (−0.008), `GLD` (0.049), and `BTC-USD` (0.176) are low. During 2025–2026 (459 days), daily correlations tightened with `LRCX` (0.813 vs. 0.465 full history) and `AMAT` (0.765 vs. 0.525). Correlations also tightened with `EWY` (0.761 vs. 0.497) and `SNDK` (0.753), all above `MU`'s correlation with `NVDA` (0.580).
- **Dependency graph:** No usable edge in the latest build (`scripts/ticker_profile.py MU`).

## 5. What drives it

Five structural forces govern `MU`'s cash flows and return distribution:

1. **Learning curves and oligopoly capex cycles:** [Irwin and Klenow (1994)](../literature/semiconductor-learning-spillovers.md) estimate 20% internal learning rates in DRAM. That forces production into a high-fixed-cost oligopoly (`MU`, Samsung, SK Hynix) with 18–24 month fab lags. When high margins trigger capex waves, excess wafer starts crash pricing two years later ([Titman, Wei, and Xie, 2004](../literature/capital-investments-stock-returns.md)).
2. **Inventory gluts and gross-margin swings:** [Thomas and Zhang (2002)](../literature/inventory-changes-future-returns.md) show that abnormal inventory increases drive the accruals anomaly and precede sharp margin reversals. Conversely, [Novy-Marx (2013)](../literature/gross-profitability-premium.md) shows that gross profits scaled by total assets predict cross-sectional returns.
3. **Supply-chain and cross-border lead-lag:** [Cohen and Frazzini (2008)](../literature/economic-links-predictable-returns.md) show that investor inattention delays price transmission across linked firms. This links `MU` to `LRCX`, `AMAT`, `EWY`, and `SNDK`.
4. **Options-market information flow:** [Cremers and Weinbaum (2010)](../literature/put-call-parity-deviations.md) show that call-minus-put IV spreads predict weekly equity returns. [Xing, Zhang, and Zhao (2010)](../literature/option-volatility-smirk.md) link steep put smirks to subsequent earnings shocks.
5. **High-beta volatility clustering and earnings inversions:** [Moreira and Muir (2017)](../literature/volatility-managed-portfolios.md) show that inverse-variance scaling improves risk-adjusted returns in volatile assets. [Bernard and Thomas (1989)](../literature/post-earnings-drift.md) document post-earnings drift, though peak-cycle memory stocks often sell off on record profits.

[Chip War](../literature/chip-war.md) reviews the geopolitical supply-chain context.

## 6. What the project knows

Five existing strategies in `registry/strategies/` trade or read `MU`:

| Strategy ID | Role of `MU` | Recorded verdict |
| --- | --- | --- |
| `mu-sndk-options-iv-regime` | Traded alongside `SNDK`. `MU` options `iv_spread` and `term_slope` gate exposure | `candidate` |
| `sndk-semi-vol-managed-trend` | One of ten semiconductor equities in a 20% vol-targeted 126-day trend basket | `candidate` |
| `financial-comps-sp100` | S&P 100 universe member | `candidate` |
| `sndk-mu-earnings-diffusion` | Signal ticker (`sec-edgar/723125` 8-K Item 2.02) timing nine semiconductor peers | `rejected` |
| `sndk-memory-wfe-pairs` | Daily mean-reversion pairs leg against wafer-fab equipment peers | `rejected` |

No prior `registry/draws/` entry targeted `MU` directly.

## 7. This quarter

### The quarter's news

Two material earnings releases fell in 2026Q4 (`sec-edgar`, series `723125`, and `scripts/ticker_news.py MU`):

- **2026-09-30 (after close, 20:02 UTC, session 2026-10-01):** Micron filed Form 8-K Item 2.02 reporting FY2026 results ($133.19 billion revenue, 80.7% gross margin, $74.33 diluted EPS). On 2026-10-01, `MU` returned **+3.03%** (+2.85% less `SPY`).
- **2026-12-17 (after close, session 2026-12-18):** Micron filed Form 8-K Item 2.02 for Q1 FY2027 ($63.6B revenue, 87% non-GAAP gross margin, $41.19 GAAP EPS). Management guided Q2 FY2027 revenue to $68.0 billion. On 2026-12-18, `MU` fell **−6.22%** (−7.69% less `SPY`), illustrating cyclical scepticism at peak margins.

**GDELT news mentions and emotions (`scripts/ticker_news.py MU`, 74 days through 2026-12-13):** Mentions reached 4,971 (7.2 per 10,000 articles). That sits just below 2026Q3's peak of 7,720 (8.6 share) and far above 2025Q2's 837 (0.9 share). Fear reached a 16-quarter high of 4.98 words per 1,000 (up from 2.37 in 2025Q2), while joy fell to a 16-quarter low of 0.15. The busiest days of 2026Q4 were 2026-11-11 (252), 2026-10-01 (219, Q4 earnings), 2026-11-20 (213, `SNDK` split selloff), 2026-11-10 (193), and 2026-11-19 (150).

### Ahead

- **Q2 FY2027 earnings (late March 2027):** Management guided revenue to $68.0 billion (±$1.5 billion) and non-GAAP gross margin near 87%. January 1, 2027 HBM contract resets also take effect (Micron Investor Relations, December 2026).
- **Capital-expenditure ramp:** Multi-billion-dollar U.S. cleanroom investments in Idaho and New York will lift depreciation and capex-to-revenue through 2027. That ramp tests whether HBM contracts prevent future memory gluts.

## 8. Ideas

> **Hindsight.** Every pattern in this report reads history through `data_through: 2026-12-22`. Each idea below is a falsifiable hypothesis, never a claimed edge.

- **Gross-profitability cycle timing (`mu-gross-profitability-cycle`):** Hold `MU` quarterly when `sec-xbrl` gross profit to assets is positive and rising YoY, else bills. Source: [Novy-Marx (2013)](../literature/gross-profitability-premium.md). Refuted if net Sharpe fails to beat buy-and-hold `MU` or fails DSR. `data_through: 2026-12-22`.
- **Capex-discipline timing (`mu-capex-discipline-timing`):** Hold `MU` quarterly when capex-to-revenue is falling YoY or below its trailing norm, else bills. Source: [Titman, Wei, and Xie (2004)](../literature/capital-investments-stock-returns.md). Refuted if net Sharpe and drawdown fail to improve on `MU`. `data_through: 2026-12-22`.
- **Standalone options IV-spread timing (`mu-options-put-call-spread`):** Hold `MU` weekly when `alpha-vantage-options` `iv_spread > 0` and `cp_vol_ratio > 0.50`, else bills. Source: [Cremers and Weinbaum (2010)](../literature/put-call-parity-deviations.md). Refuted if net Sharpe lags `MU` over 2021–2026. `data_through: 2026-12-22`.
- **Options term-structure volatility targeting (`mu-options-iv-vol-target`):** Apply 25% volatility targeting to `MU` weekly only when `term_slope < 0.05` (contango), else bills. Source: [Xing, Zhang, and Zhao (2010)](../literature/option-volatility-smirk.md) and [Moreira and Muir (2017)](../literature/volatility-managed-portfolios.md). Refuted if risk-adjusted return fails DSR. `data_through: 2026-12-22`.
- **Korea DRAM oligopoly lead-lag (`mu-korea-dram-lead-lag`):** Hold `MU` weekly when `EWY` has positive 21-day returns and beats `SPY`, else bills. Source: [Cohen and Frazzini (2008)](../literature/economic-links-predictable-returns.md). Refuted if cash drag leaves net Sharpe below `MU`. `data_through: 2026-12-22`.
- **Wafer-fab equipment trend confirmation (`mu-wfe-equipment-confirm`):** Hold volatility-targeted `MU` weekly when `LRCX` and `AMAT` both hold positive 63-day trends, else bills. Source: [Cohen and Frazzini (2008)](../literature/economic-links-predictable-returns.md). Refuted if net Sharpe lags buy-and-hold `MU`. `data_through: 2026-12-22`.
- **Directional post-earnings drift (`mu-post-earnings-drift`):** Hold `MU` for 45 days after 8-K Item 2.02 releases only when the initial 3-day reaction is positive, else bills. Source: [Bernard and Thomas (1989)](../literature/post-earnings-drift.md). Refuted if low market exposure fails DSR. `data_through: 2026-12-22`.
- **Insider selling exhaustion (`mu-insider-selling-exhaustion`):** Hold `MU` monthly when trailing Form 4 selling slows below its trailing 12-month average, else bills. Source: `sec-insiders`. Refuted if net Sharpe fails to beat `MU`. `data_through: 2026-12-22`.
- **Macro VIX and yield-curve regime (`mu-vix-curve-regime`):** Hold 25% vol-targeted `MU` weekly when 126-day trend is positive and `VIXCLS < 30`, else bills. Source: [Moreira and Muir (2017)](../literature/volatility-managed-portfolios.md). Refuted if after-tax Sharpe fails DSR. `data_through: 2026-12-22`.
- **S&P 100 gross-profitability minus capex composite (`sp100-gross-profitability-capex`):** Rank S&P 100 members quarterly on gross-profitability rank minus capex-to-assets rank, holding the top 25 inverse-vol weighted. Source: [Novy-Marx (2013)](../literature/gross-profitability-premium.md) and [Titman, Wei, and Xie (2004)](../literature/capital-investments-stock-returns.md). Refuted if net Sharpe fails to beat S&P 100 1/N. `data_through: 2026-12-22`.
