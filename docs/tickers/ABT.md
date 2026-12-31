---
ticker: ABT
written: 2026-12-31T13:45:00Z
quarter: 2026Q4
data_through: 2026-12-30
driver: ""
summary: >-
  Abbott Laboratories (ABT) is a diversified U.S. medical devices, diagnostics, nutrition, and established pharmaceuticals
  company listed on the NYSE. Over 46.8 years of daily Yahoo Finance data, ABT compounded with lower equity beta than
  the S&P 500 and near-zero daily correlation to Treasuries and gold. Its 2026 close of the Exact Sciences acquisition
  and planned 2027 Nutrition spin-off reshape the firm toward higher-margin medical technology and diagnostics.
sources:
  - https://www.abbott.com/corpnewsroom/leadership.html
  - https://www.abbottinvestor.com/news-releases/news-release-details/abbott-reports-third-quarter-2026-results
  - https://www.abbottinvestor.com/news-releases/news-release-details/abbott-announces-plan-spin-nutrition-business
  - https://www.abbottinvestor.com/news-releases/news-release-details/abbott-completes-acquisition-exact-sciences
  - https://www.abbottinvestor.com/news-releases/news-release-details/abbott-increases-quarterly-dividend-55th-consecutive-year
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000001800&type=DEF+14A
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
---

## 1. What it is

Abbott Laboratories (`ABT`, SEC CIK `0000001800`) is a U.S. healthcare company headquartered in Abbott Park, Illinois. It operates four core segments: Medical Devices, Diagnostics, Nutrition, and Established Pharmaceuticals. Medical Devices includes cardiovascular stents, structural heart implants, rhythm management, neuromodulation, and FreeStyle Libre continuous glucose monitors. Diagnostics spans core laboratory, rapid point-of-care, molecular, and cancer screening platforms following the March 2026 Exact Sciences acquisition.

`ABT` trades common shares on the New York Stock Exchange in USD during standard U.S. equity hours (09:30 to 16:00 Eastern). Liquidity is deep. Over the 252 trading days ending `2026-12-30`, median daily volume was 9,392,100 shares (\$956.25 million). Its recorded SEC half-spread is 2.83 bps since `2013-01-01` (`registry/tickers/ABT.yaml`).

Under `open_familyoffice/tax.py`, `ABT` is a U.S. domestic C-corporation equity. Gains face short-term or long-term capital gains rates depending on holding period. Quarterly cash dividends generally qualify for reduced qualified-dividend rates for U.S. taxable investors. Non-U.S. holders face statutory dividend withholding unless reduced by treaty.

## 2. Who runs it

- **Robert B. Ford (Chairman and Chief Executive Officer).** Ford became CEO in March 2020 and Chairman in December 2021, promoted internally to succeed Miles White (Abbott leadership page and 2026 DEF 14A). He joined Abbott in 1996 in Brazil, led Diabetes Care and Medical Devices, oversaw the 2017 St. Jude Medical integration, and served as President and COO from October 2018. Under his tenure, Abbott scaled COVID-19 rapid diagnostics and weathered the 2022 Sturgis infant formula recall and litigation. In 2026, he closed the Exact Sciences acquisition in March and initiated the Nutrition spin-off in October.
- **Philip P. Boudreau (Executive Vice President, Finance and Chief Financial Officer).** Abbott promoted Boudreau internally to CFO in September 2023 after he joined in 1997 (Abbott leadership page and 2026 DEF 14A). He served as Vice President, Finance and Controller from 2020 to 2023. Earlier, he held divisional controller roles across Medical Devices, Diagnostics, Nutrition, and Diabetes Care.
- **Nancy McKinstry (Lead Independent Director).** McKinstry joined Abbott's board in 2011 and became Lead Independent Director in 2025 (2026 DEF 14A). She chairs executive sessions of independent directors and acts as liaison between independent directors and the combined Chairman and CEO.
- **Daniel Salvadori (Incoming CEO of standalone Nutrition company).** On `2026-10-21`, Abbott named Salvadori, previously Executive Vice President of Established Pharmaceuticals and Nutrition, to lead the planned Nutrition spin-off.

Our `sec-insiders` copy (`1800.jsonl`) records aggregate daily Form 4 totals rather than named-officer rows, so individual executive trades are not broken out in the local store. Across `701` filing days from `2006-01-04` to `2026-12-16`, insiders reported 1,303,324 shares bought (\$59.38 million) and 18,789,359 shares sold (\$1,323.55 million). During calendar year 2026 (`21` filing days), insiders reported 43,000 shares bought (\$4.40 million) and 487,999 shares sold (\$55.76 million).

**Hindsight.** Executive track records reflect outcomes known as of `2026-12-30`. Past operational execution is descriptive background, not a trading signal.

## 3. The data

`registry/tickers/ABT.yaml` links eight datasets: `yahoo-finance` (`ABT`), `sec-edgar` (`1800`), `sec-xbrl` (`1800`), `index-history` (`ABT`), `sec-insiders` (`1800`), `alpha-vantage-earnings` (`ABT`), `sec-13f-filers` (`002824100`), and `sec-13f-filer-sizes` (`002824100`). Daily prices span `1980-03-17` to `2026-12-30` (`11,793` bars, `0` gaps longer than 7 calendar days, longest gap 7 days around `2001-09-11`).

**Survivorship:** `ABT` is a surviving S&P 500 incumbent. Evaluating any single-stock rule on `ABT` alone carries survivorship bias relative to delisted healthcare peers.

Two structural breaks sit inside the adjusted Yahoo Finance series. First, Yahoo Finance back-adjusts prices for splits, dividends, and the 2004 Hospira and 2013 AbbVie spin-offs. Pre-2013 bars therefore reflect a combined pharmaceutical-and-device conglomerate rather than today's medtech-led firm. Second, `sec-edgar` holds 33 `8-K 2.02` earnings timestamps, while `sec-insiders` aggregates daily Form 4 totals without separating planned 10b5-1 sales by officer. Better future sources would add segment-level organic revenue series, FDA PMA and 510(k) approval timestamps, and point-in-time consensus EPS revisions.

## 4. How it behaves

From `1980-03-17` to `2026-12-30` (`11,792` daily returns), `ABT` compounded at 14.76% per year with 25.43% volatility, giving a 0.51 ± 0.15 Sharpe over `DTB3` (`scripts/ticker_profile.py`). `ABT` closed `2026-12-30` at \$111.44, down 17.44% from its `2025-03-03` adjusted peak (\$134.98 adjusted, \$140.22 unadjusted). It fell 8.84% in 2026 year-to-date and gained 13.45% in `2026Q4`.

Its largest historical drawdown was 45.64% from `2002-01-31` to `2002-07-23`, recovering in 899 trading days. An FDA consent decree on Abbott's Lake County diagnostics plant coincided with the 2002 bear market. Daily returns show near-symmetric skew (-0.07), fat tails (kurtosis 8.14), and heavy tail exponents (Hill lower 2.95 ± 0.12, upper 3.27 ± 0.13).

Raw return autocorrelation is negligible (-0.003 at lag 1, -0.021 at lags 5 and 21, Bartlett SE 0.009). Absolute return autocorrelation is strong (0.185 at lag 1, 0.140 at lag 5, 0.094 at lag 21), showing persistent volatility clustering. Weekday means are flat Monday through Thursday (0.076% to 0.078% per day) and lower on Friday (0.031%). Monthly means peak in April (0.119%), July (0.114%), and October (0.100%) and dip in August and September (0.012% each).

Across `VIXCLS` and `T10Y2Y` regimes, `ABT` earns its highest returns with its lowest dispersion in Condition 1 (0.097% per day, std 1.339%, `n = 2,909`). Condition 2 averages 0.053% (std 1.416%, `n = 3,000`). Returns flatten and volatility rises in Condition 3 (0.017%, std 1.882%, `n = 1,170`) and Condition 4 (0.025%, std 1.930%, `n = 1,986`).

Cross-asset correlations make `ABT` an unusual portfolio building block. Daily correlation with `SPY` is 0.475 (`n = 8,537`) with a Newey-West beta of 0.64 ± 0.02. Correlation with `AGG` is 0.007 (beta 0.03 ± 0.12, `n = 5,850`), with `GLD` is 0.012 (beta 0.01 ± 0.02, `n = 5,562`), and with `BTC-USD` is 0.105 (beta 0.04 ± 0.01, `n = 2,879`). The latest dependency graph build records no usable edge for `ABT`.

## 5. What drives it

Four economic mechanisms govern `ABT` cash flows and equity risk:

- **FDA pre-market clinical barriers.** [medical-device-regulation-innovation.md](../literature/medical-device-regulation-innovation.md) (Grennan and Town, 2020) shows strict FDA clinical testing screens weak entrants and raises Class III entry costs. That barrier protects Abbott's cardiovascular, structural heart, and diabetes-sensor franchises.
- **Hospital bargaining and pricing power.** [medical-device-price-bargaining.md](../literature/medical-device-price-bargaining.md) (Grennan, 2013) demonstrates that differentiated medical devices with strong physician preference retain bilateral pricing power even when hospitals consolidate into group purchasing organizations.
- **Product recall and litigation tail risk.** [medical-device-recalls-financial-impact.md](../literature/medical-device-recalls-financial-impact.md) (Thirumalai and Sinha, 2011) finds that routine medical device recalls produce insignificant average stock penalties. Recall frequency still rises with R&D breadth. By contrast, [product-recall-wealth-impact.md](../literature/product-recall-wealth-impact.md) (Jarrell and Peltzman, 1985) shows consumer-facing recalls impair brand capital. That pattern matches Abbott's 2022 Similac plant shutdown and litigation overhang.
- **Serial corporate spin-offs and focus.** [spinoff-returns.md](../literature/spinoff-returns.md) (Cusatis, Miles, and Woolridge, 1993) and [corporate-focus-spinoffs.md](../literature/corporate-focus-spinoffs.md) document long-run valuation gains when conglomerates separate distinct businesses. Abbott previously spun off Hospira (2004) and AbbVie (2013) and now plans to separate Nutrition by late 2027.

## 6. What the project knows

Two registered strategies already include `ABT` in multi-stock universes:

- `jnj-medtech-peer-rotation` (`candidate`): monthly top-2 momentum rotation across five U.S. medtech leaders (`JNJ`, `ABT`, `MDT`, `ISRG`, `TMO`) with a 200-day trend filter and 18% volatility target.
- `financial-comps-sp100` (`candidate`): cross-sectional financial-comparables strategy across S&P 100 equities including `ABT`.

No earlier draw in `registry/draws/` targeted `ABT` as a standalone primary ticker.

## 7. This quarter

### The quarter's news

Two major corporate events shaped `ABT` in `2026Q4` through `2026-12-30`:

- **`2026-10-21` (Q3 2026 earnings and Nutrition spin-off announcement).** Abbott filed its `8-K 2.02` at `11:36 UTC` before the NYSE open (`sec-edgar/1800.jsonl`). Q3 2026 net sales reached \$13.01 billion (+14.5% reported, +7.0% comparable) with adjusted diluted EPS of \$1.42 (+9.2% YoY). GAAP EPS fell to \$0.53 after acquisition amortization and legal charges. Alongside earnings, Abbott announced a tax-free spin-off of its \$8.5 billion Nutrition business by late 2027 under incoming CEO Daniel Salvadori. On the `2026-10-21` session, `ABT` returned -1.89%, or -2.42% less `SPY` (`scripts/ticker_news.py`).
- **`2026-12-11` (55th consecutive annual dividend increase).** Abbott's board raised the quarterly common dividend by 6.3% to \$0.67 per share, its 412th consecutive quarterly payout since 1924. On the `2026-12-11` session, `ABT` returned +0.89%, or +0.64% less `SPY` (`scripts/ticker_news.py`).

In `gdelt` through `2026-12-10` (`66` covered days in `2026Q4`), `ABT` logged 285 mentions, a 0.4 share per 10,000 articles of `_all`. Coverage thinned compared with `2026Q1` to `2026Q3` (562 to 695 mentions, 0.6 to 0.8 share) and 2023 to 2024 (1,154 to 2,376 mentions, 1.0 to 1.8 share). Emotion rates in `2026Q4` were anger 3.41, anticipation 0.66, disgust 0.14, fear 2.77, joy 0.23, sadness 7.08, and surprise 0.10 per 1,000 words. Anger and sadness stood above 2024 averages. The busiest day was `2026-10-21` (39 mentions), matching the Q3 earnings and Nutrition spin-off announcement, followed by `2026-10-22` (14), `2026-10-13` (12), `2026-10-16` (11), and `2026-10-20` (11). Because `gdelt` ends on `2026-12-10`, it misses the `2026-12-11` dividend hike.

### Ahead

Key milestones from `2026-12-30` through `2027Q1` include:

- **`2027-01-15` ex-dividend and record date** for the \$0.67 quarterly dividend, payable `2027-02-16`.
- **Late January 2027 Q4 2026 earnings release** (historically mid-to-late January in `sec-edgar/1800.jsonl`). Investors will watch full-year 2026 adjusted EPS against the \$5.50 to \$5.55 guidance range, Exact Sciences integration, and Nutrition Form 10 milestones.
- **Ongoing 2027 Nutrition spin-off preparation** and any court developments in remaining infant formula litigation.

## 8. Ideas

- **Zero-correlation all-weather medtech triad (`ABT`, `GLD`, `VGIT`).** `ABT` shows 0.012 daily correlation with `GLD` and 0.007 with `AGG` (`scripts/ticker_profile.py`), while [medical-device-regulation-innovation.md](../literature/medical-device-regulation-innovation.md) and [volatility-managed-portfolios.md](../literature/volatility-managed-portfolios.md) motivate trend-filtered inverse-volatility allocation. Refutation test: net Sharpe fails to beat 1/N buy-and-hold or fails the Deflated Sharpe Ratio test (`data_through: 2026-12-30`).
- **Low-beta medtech, gold, and bitcoin triad (`ABT`, `GLD`, `BTC-USD`).** `ABT` carries 0.105 correlation with `BTC-USD` and 0.64 beta to `SPY` (`scripts/ticker_profile.py`). Pairing defensive healthcare cash flows with monetary hedges and trend-filtered volatility targeting could lift risk-adjusted returns without equity beta crowding. Refutation test: net Sharpe or StepM fails against 1/N buy-and-hold (`data_through: 2026-12-30`).
- **Short-duration crisis barbell (`ABT`, `GLD`, `VGSH`).** Combining `ABT` with bullion and short-term Treasuries under a 200-day trend filter and an 8% volatility target tests drawdown control ([volatility-managed-portfolios.md](../literature/volatility-managed-portfolios.md)). Refutation test: strategy fails to improve Sharpe or drawdown over 1/N buy-and-hold (`data_through: 2026-12-30`).
- **Defensive cross-sector triad (`ABT`, `NOC`, `GLD`).** Pairing FDA-moat medtech with sovereign defense cash flows and bullion tests low-beta multi-sector diversification ([medical-device-price-bargaining.md](../literature/medical-device-price-bargaining.md)). Refutation test: net Sharpe fails DSR or trails 1/N (`data_through: 2026-12-30`).
- **Dividend-aristocrat medtech dual momentum (`ABT`, `JNJ`).** Rotating monthly into the stronger 126-day performer between `ABT` and `JNJ` under a 200-day trend filter tests peer leadership ([medical-device-recalls-financial-impact.md](../literature/medical-device-recalls-financial-impact.md)). Refutation test: net Sharpe trails 1/N buy-and-hold of `ABT` and `JNJ` (`data_through: 2026-12-30`).
- **Single-ticker volatility-managed trend baseline (`ABT`).** Strong absolute-return autocorrelation (0.185 at lag 1) and higher returns in calm VIX regimes (`scripts/ticker_profile.py`) motivate a 200-day trend baseline ([volatility-managed-portfolios.md](../literature/volatility-managed-portfolios.md)). Refutation test: net Sharpe fails to beat `ABT` buy-and-hold (`data_through: 2026-12-30`).
