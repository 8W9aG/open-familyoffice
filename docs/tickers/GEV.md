---
ticker: GEV
written: 2026-12-26T06:40:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  GE Vernova Inc. is the power, grid electrification, and wind equipment manufacturer spun
  off from General Electric on 2024-04-02. Its short 690-bar history combines explosive
  post-spin compounding with 54.31% annual volatility, a 1.84 SPY beta, and an unrecovered
  41.67% drawdown from its 2026-06-30 peak. Less than three years of daily bars cannot
  isolate standalone return alpha, so empirical tests must pair it with long-history
  power, industrial, or energy assets.
sources:
  - https://www.sec.gov/Archives/edgar/data/1996810/000199681026000163/
  - https://www.sec.gov/Archives/edgar/data/1996810/000199681026000148/
  - https://www.sec.gov/Archives/edgar/data/1996810/000199681026000064/
  - https://www.sec.gov/Archives/edgar/data/1996810/000199681026000015/
  - https://www.sec.gov/Archives/edgar/data/1996810/000199681024000008/
  - https://www.gevernova.com/news/press-releases
  - https://www.gevernova.com/about/leadership
---

## 1. What it is

`GEV` is the common stock of GE Vernova Inc. (SEC CIK `1996810`), listed on the New York Stock Exchange in US dollars. General Electric (now GE Aerospace, `GE`) distributed 100% of GE Vernova shares to shareholders on `2024-04-02` and retained no stake (Form 10-Q for Q1 2024).

**Business segments.** GE Vernova reports three operating segments (Form 10-Q for Q3 2026):

- **Power:** gas, nuclear, steam, and hydro generation equipment plus long-term service agreements. Q3 2026 segment revenue rose by $1.2 billion (+25% year-over-year) on gas-turbine deliveries and pricing.
- **Electrification:** transformers, switchgear, high-voltage direct current (HVDC) grid systems, power conversion, and grid software. Q3 2026 revenue climbed by $1.3 billion (+51% reported, or +16% excluding the Prolec GE acquisition).
- **Wind:** onshore and offshore wind turbines and blades. Q3 2026 revenue grew by $0.1 billion (+4%), while Wind backlog fell 8% in 2026.

Total Q3 2026 revenue reached $12.6 billion (+27% reported, +18% organic) with diluted EPS of $4.81. Total remaining performance obligation (RPO) backlog stood at $196.7 billion on `2026-09-30`, up from $135.3 billion a year earlier.

**Size, balance sheet, and payouts.** With 264.68 million shares outstanding on `2026-09-30` and a `2026-12-24` close of $813.74, market capitalization is approximately $215.4 billion. On `2026-09-30`, cash and restricted cash totaled $16.8 billion alongside a $3.0 billion revolver and $2.6 billion of senior notes issued in February 2026. The company repurchased $5.3 billion of stock in the first nine months of 2026 and expanded its buyback authorization to $20 billion in October 2026. On `2026-12-15`, the board doubled the quarterly dividend from $0.50 to $1.00 per share (GE Vernova press release, `2026-12-15`).

**Trading venue, liquidity, and costs.** Regular NYSE hours run 09:30 to 16:00 Eastern Time. Over the 252 sessions ending `2026-12-24`, median daily volume was 2.63 million shares ($2.37 billion). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), commission is $0.005 per share ($1.00 minimum), less than 0.1 bps at $813.74. `registry/tickers/GEV.yaml` records a 9.13 bps effective half-spread estimate.

**Tax (`open_familyoffice/costs/tax.py`).** As a US operating corporation, `GEV` receives standard equity tax treatment across every modeled regime. US accounts use FIFO with 1-year long-term rates and wash-sale rules. UK accounts use Section 104 pooling with a GBP 3,000 allowance. Australia uses FIFO with a 50% 12-month discount, New Zealand taxes trading gains as income, and the UAE is tax-free. Non-US holders face US dividend withholding tax on the quarterly payout.

## 2. Who runs it

Biographical facts below come from GE Vernova's leadership disclosures, SEC Form 10-K/DEF 14A filings, and the `2026-12-15` governance press release.

- **Scott Strazik — Chief Executive Officer and President (and Chair effective `2027-01-01`).** Promoted internally within General Electric. He led GE's energy business from November 2021 through the April 2024 spin-off. Earlier, he served as CEO of GE Power (2018–2021) and restructured gas-turbine operations. Earlier GE roles included CEO of Power Services, CFO of Gas Power Systems, and GE Aviation finance. On `2026-12-15`, the board appointed him Chair effective `2027-01-01`. No restatements or enforcement actions appear in the reviewed filings.
- **Kenneth ("Ken") Parks — Chief Financial Officer.** Hired from outside in October 2023 to prepare GE Vernova's standalone balance sheet before the spin-off. Previously CFO of Owens Corning, Mylan, and WESCO International, and a divisional CFO at United Technologies Fire & Security. He is a CPA with nearly four decades of industrial finance experience. No enforcement actions appear in the reviewed filings.
- **Stephen F. Angel — Non-Executive Chair (Lead Independent Director effective `2027-01-01`).** Appointed from outside at launch after 22 earlier years at General Electric. Served as CEO of Linde plc (2018–2022) and Chairman and CEO of Praxair (2007–2018) through its merger with Linde, and also led CSX Corporation. Transitions to Lead Independent Director on `2027-01-01`.

**Insider trading (`sec-insiders`).** Our `sec-insiders` series (`1996810`) records 9 filing days in 2026 with $11.5 million in executive sales and zero open-market purchases through `2026-12-24`. That total is negligible next to $2.37 billion of median daily turnover, and the dataset does not separate Rule 10b5-1 scheduled sales from discretionary sales.

**Hindsight.** Knowing that GE Vernova's gas-power turnaround and post-spin share price succeeded makes Strazik's promotion and Angel's appointment look prescient in hindsight. Management history describes governance rather than proving future alpha.

## 3. The data

`registry/tickers/GEV.yaml` links eight datasets: `yahoo-finance`, `sec-edgar`, `sec-xbrl`, `index-history`, `sec-insiders`, `alpha-vantage-earnings`, `sec-13f-filers`, and `sec-13f-filer-sizes`, plus `wikipedia` (`GE_Vernova`).

- **Short history and when-issued bars:** `yahoo-finance` holds 690 daily bars from `2024-03-27` through `2026-12-24`, with zero gaps above 7 days (longest gap: 4 days over Easter 2024). The first three bars (`2024-03-27` to `2024-04-01`) are when-issued trading before the `2024-04-02` regular-way open ($140.00 close).
- **Dividends and splits:** `Adj Close` adjusts for quarterly dividends paid since December 2024. No stock split occurred.
- **M&A distortions in `sec-xbrl`:** Acquiring the remaining 50% of Prolec GE on `2026-02-02` generated a $4.0 billion pre-tax gain in Q1 2026. The Proficy divestiture also closed in Q1 2026 (Form 10-Q). Headline XBRL earnings growth mixes M&A accounting with organic operations.
- **Survivorship:** `GEV` is a surviving mega-cap spin-off. Its single-stock history carries selection bias if generalized to all spin-offs (`SPINCO-1996810.md`).

**What our copy cannot show, and better sources:**

- **Quarterly RPO backlog by segment** (SEC XBRL `RevenueRemainingPerformanceObligation`, free, high): `sec-xbrl` stores company totals but omits backlog and segment margins.
- **Gas-turbine slot reservation and pricing data** (industry trackers, paid, high): captures Power pricing power before revenue recognition.
- **Hourly grid-interconnection and power-market forwards** (ISO/RTO feeds, free/paid, medium): tracks data-center load growth directly.

## 4. How it behaves

All figures below come from `scripts/ticker_profile.py GEV` through `2026-12-24` (690 bars, 689 daily returns). Less than three years of data describe a single post-spin boom-and-pullback cycle and test nothing.

- **Return and risk:** Annualized return is 94.80% at 54.31% annualized volatility, giving a Sharpe ratio over `DTB3` of 1.42 ± 0.60. From the `2024-04-02` regular close ($140.00) to `2026-12-24` ($813.74), total return reached +484.04%. In 2026, the stock gained +24.81% YTD and fell −14.34% in Q4.
- **Largest loss:** 41.67% from the `2026-06-30` peak ($1,174.86) to the `2026-12-11` trough ($684.93), still unrecovered on `2026-12-24`. An earlier 38.3% pullback ran from `2025-01-23` to `2025-03-10` before recovering by `2025-05-19`.
- **Distribution:** Daily return skew is −0.17 with excess-heavy kurtosis of 6.90 (normal = 3). Hill tail exponents are symmetric at 3.11 ± 0.53 (lower) and 3.08 ± 0.53 (upper).
- **Autocorrelation (Bartlett SE 0.038):** Raw return autocorrelations are slightly negative at lag 1 (−0.053) and lag 5 (−0.044) and flat at lag 21 (+0.002). Absolute-return autocorrelation is +0.105 at lag 1 and +0.069 at lag 5, confirming volatility clustering.
- **Calendar and market conditions:** Wednesday shows the highest mean (+0.861% ± 0.341%) and Thursday the lowest (−0.107% ± 0.287%). April leads months (+0.912% ± 0.517%) while August trails (−0.053% ± 0.296%). Nearly all sessions (681 of 689, or 98.8%) fall in condition 2 (+0.328% ± 0.129%). Eight sessions fall in turbulent condition 4 (+0.035% ± 2.670%, period std 7.552%).
- **Benchmarks and graph:** `GEV` correlates 0.561 with `SPY` at a high beta of 1.84 ± 0.15. Correlations are −0.019 with `AGG`, 0.154 with `GLD` (beta 0.36 ± 0.10), and 0.249 with `BTC-USD` (beta 0.31 ± 0.05). The dependency graph records no usable edge in the latest build.

## 5. What drives it

1. **AI data-center power demand and gas-turbine backlog.** Surging baseload electricity demand drove Q3 2026 orders up 96% organically to $29 billion and lifted total RPO backlog to $196.7 billion.
2. **Grid electrification and vertical M&A.** GE Vernova bought the remaining 50% of Prolec GE ($5.2 billion, February 2026). In October 2026, it agreed to buy Trench Group from Triton Partners (~€8.0 billion / ~$9.0 billion equivalent) to expand high-voltage capacity.
3. **Wind execution risk.** Offshore wind delays and cost inflation remain a drag, with Vineyard Wind commissioning extending into early 2027 (Form 10-Q for Q3 2026).
4. **Capital allocation and buyback intensity.** A $20 billion repurchase authorization (~9.3% of market cap) and a doubled $1.00 quarterly dividend signal strong free cash flow ($5.4 billion in Q3 2026).
5. **High-beta equity sensitivity.** A 1.84 `SPY` beta exposes `GEV` to sharp drawdowns when AI-capex expectations or risk appetite cool. Examples include the −21.52% drop on `2025-01-27` and the 41.67% H2 2026 drawdown.

**Literature.** Existing and newly added reviews in `docs/literature/`:

- [Institutional Investor Preferences and Price Pressure](../literature/abarbanell-bushee-raedy-spinoffs.md) (Abarbanell, Bushee & Raedy, 2003, `#2196`): institutional spin-off rebalancing does not systematically create price pressure.
- [Information Asymmetry, Valuation, and the Corporate Spin-off Decision](../literature/krishnaswami-subramaniam-spinoffs.md) (Krishnaswami & Subramaniam, 1999): spin-offs lower analyst forecast error and remove conglomerate valuation discounts.
- [Dissecting Green Returns](../literature/dissecting-green-returns.md) (Pástor, Stambaugh & Taylor, 2022): unexpected climate-demand shocks drive realized green returns rather than higher equilibrium expected returns.
- Additional reviews cover spin-offs, backlog, and buybacks: [Restructuring through Spinoffs](../literature/spinoff-returns.md), [Corporate Focus and Spin-offs](../literature/corporate-focus-spinoffs.md), [Order Backlog and Future Earnings](../literature/order-backlog-earnings.md), and [Share Repurchase Underreaction](../literature/share-repurchase-underreaction.md).

## 6. What the project knows

`GEV` enters one dedicated sector strategy (`pwr-ai-power-stack-rotation`), plus broad S&P 100 cross-sectional strategies and the three spin-off strategies via `SPINCO-1996810` (`SPINCO-1996810.md`).

| Strategy | Role of `GEV` | Net return | Net Sharpe | Max DD | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `pwr-ai-power-stack-rotation` | Top-2 monthly rotation across `{PWR, GEV, CAT, NVDA, NEE}` | +11.03%/yr | +0.380 | −54.32% | candidate |
| `spin-offs` | Held days 30–1,095 post-spin via `SPINCO-1996810` | +11.4%/yr | +0.45 | −60.1% | candidate |
| `spin-offs-capped-2y` | Held days 60–730 (exited `2026-04-02`) | +9.7%/yr | +0.43 | −65.9% | candidate |
| `spin-offs-smallest-8` | Excluded by mega-cap size | +4.0%/yr | +0.23 | −81.9% | rejected |

None of these strategies passes StepM across its family. `pwr-ai-power-stack-rotation` shaved 26.4 percentage points off `1/N`'s −80.71% drawdown but trailed `1/N` Sharpe (+0.380 vs +0.560) and failed the exposure null (`p = 1.000`). No dedicated `gev-*` strategy family existed prior to this report.

## 7. This quarter

### The quarter's news

From `2026-10-01` to `2026-12-24`, `GEV` fell 14.34% (from $950.49 to $813.74), touching its cycle trough of $684.93 on `2026-12-11` before rebounding into year-end. Material events and session returns (`scripts/ticker_news.py GEV`):

| Event date | Timing | Session | Event and source | GEV | Less SPY |
| --- | --- | --- | --- | ---: | ---: |
| 2026-10-28 | Before open | `2026-10-28` | Q3 2026 earnings ($12.6B rev, $4.81 EPS, $196.7B RPO), raised 2026 guidance, $20B buyback authorization, and Trench Group acquisition agreement (Form 10-Q / press release, `2026-10-28`) | −1.90% | −2.25% |
| 2026-12-15 | After close | `2026-12-16` | Quarterly dividend doubled from $0.50 to $1.00/share. CEO Scott Strazik named Chair effective `2027-01-01` as Stephen Angel shifts to Lead Independent Director (press release, `2026-12-15`) | +8.63% | +7.52% |

On `2026-12-15` itself, `GEV` gained +0.37% (+1.64% less `SPY`), and the full market reaction landed on `2026-12-16` (+8.63%, +7.52% less `SPY`). Larger idiosyncratic sell-offs occurred on `2026-10-22` (−10.64%) and `2026-11-04` (−9.30%) during broader AI-infrastructure valuation resets.

**GDELT attention and emotions (`scripts/ticker_news.py GEV`, through `2026-12-10`).** Over 50 covered days in `2026Q4`, `GEV` logged 133 mentions (0.3 per 10,000 `_all` articles), matching `2026Q3` (0.3) and below the `2025Q1` peak (626 mentions, 0.6 share). `2026Q4` emotions showed lower anger (1.58 vs 2.16 in `2026Q3`), higher anticipation (0.96 vs 0.61), higher sadness (6.36 vs 5.53), and elevated disgust (0.15 vs 0.07). The busiest days (`2026-10-24` and `2026-10-26` with 8 mentions each, `2026-10-28` with 5, `2026-11-08` with 5, and `2026-11-12` with 6) cluster around the Trench Group deal and Q3 earnings week. Coverage is thin (under 3 mentions per covered day) and ends on `2026-12-10`, before the dividend hike.

### Ahead

Scheduled and expected milestones from `2026-12-25` through `2027-03-31`:

- **`2027-01-01`:** Scott Strazik assumes the combined Chair and CEO role. Stephen Angel becomes Lead Independent Director (GE Vernova press release, `2026-12-15`).
- **`2027-01-12` and `2027-02-09`:** Record and payment dates for the doubled $1.00 quarterly dividend (GE Vernova press release, `2026-12-15`).
- **Late January 2027 (expected):** Q4 and full-year 2026 earnings release before the open (Q4 2025 reported `2026-01-28`).
- **Early 2027:** Commissioning of remaining Vineyard Wind turbines (Form 10-Q for Q3 2026). Regulatory review and debt financing for Trench Group also continue (expected close late 2027).
- **`2027-03-19` (expected):** Quarterly S&P 500 share-count rebalance reflecting ongoing share repurchases.
- **`2027-04-02`:** Day 1,095 post-distribution, when `GEV` exits the `spin-offs` holding window. No delisting risk appears in the filings.

## 8. Ideas

Because `GEV` has only 690 daily bars, standalone single-ticker rules lack statistical power. Multi-asset rotation and barbell tests pair `GEV` with established power, energy, and industrial assets.

- **Parent-spinco relative-strength rotation (`GEV` vs `GE`):** Rotate monthly between `GEV` and former parent `GE` by 126-day return above a 200-day trend filter. Source: Krishnaswami & Subramaniam (1999) and Desai & Jain (1999). Refuted if net Sharpe trails `1/N` or fails StepM. `data_through: 2026-12-24`.
- **Electrification vs regulated-utility barbell (`GEV` vs `NEE` / `DUK`):** Switch monthly between high-beta turbine/grid supplier `GEV` and regulated utilities (`NEE`, `DUK`) by 126-day momentum. Source: Pástor, Stambaugh & Taylor (2022). Refuted if OOS Sharpe trails equal-weight `1/N` after costs and UK/US taxes. `data_through: 2026-12-24`.
- **Gas-turbine vs LNG/fossil-energy switch (`GEV` vs `LNG` / `XOM`):** Rotate between `GEV` (gas-turbine equipment) and `LNG` or `XOM` (natural gas fuel supply) using 63-to-126-day momentum. Source: `docs/literature/global-natural-gas-integration.md` and `docs/tickers/GEV.md`. Refuted if drawdown reduction does not offset lower Sharpe or fails DSR/StepM. `data_through: 2026-12-24`.
- **Industrial-electrification stack rotation (`GEV`, `PWR`, `CAT`, `ETN`/`EMR`):** Hold the top 1–2 names among `{GEV, PWR, CAT, EMR}` by 126-day momentum with a 200-day trend filter and volatility target. Source: `pwr-ai-power-stack-rotation` and `docs/literature/order-backlog-earnings.md`. Refuted if net Sharpe fails to beat `1/N` out of sample. `data_through: 2026-12-24`.
- **Volatility-managed `GEV` trend with `VIXCLS` gate:** Scale `GEV` exposure by 20-day realized volatility only when `GEV` sits above its 200-day moving average and `VIXCLS` stays below 25. Source: Moreira & Muir (2017) (`volatility-managed-portfolios.md`). Refuted if net Sharpe trails buy-and-hold or if exposure-null `p > 0.05`. `data_through: 2026-12-24`.
- **Gold or Treasury defensive barbell (`GEV` + `GLD`, `GEV` + `TLT`):** Pair high-beta `GEV` (beta 1.84) with low-correlation `GLD` (corr 0.154) or `TLT` via trend-filtered switching or volatility-parity weights. Source: `docs/tickers/GEV.md` correlation profile. Refuted if net Sharpe trails static `1/N` OOS. `data_through: 2026-12-24`.
- **Short-horizon post-drop mean reversion:** Buy `GEV` for 5 trading days after a single-day drop above 5% in a 200-day uptrend. Source: `scripts/ticker_profile.py GEV` (−0.053 lag-1 autocorrelation). Refuted if net Sharpe is below 0.50 or DSR fails 0.95. `data_through: 2026-12-24`.
