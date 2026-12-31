---
ticker: KO
written: 2026-12-24T04:30:00Z
quarter: 2026Q4
data_through: 2026-12-23
driver: ""
summary: >-
  The common stock of The Coca-Cola Company, a Delaware-incorporated global beverage
  company that derives 60.1% of its revenue outside the United States and trades on the
  NYSE under CIK 21344. Our copy has daily bars from 1962, SEC filings, Form 4 insider
  summaries, Form 13F positions, and GDELT news, though local XBRL and earnings tables
  require seeding from the Modal Volume when run outside the backtest harness. The stock
  is a textbook low-beta, bond-like consumer staple with 65 years of compounding,
  contributes to S&P 100 cross-sectional factor strategies, and serves as a tough
  benchmark for single-name timing rules.
sources:
  - https://www.coca-colacompany.com/investors/sec-filings
  - https://www.coca-colacompany.com/about-us/leadership
  - https://www.coca-colacompany.com/media-center
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000021344
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - "Baker, M., Bradley, B., & Wurgler, J. (2011). Benchmarks as Limits to Arbitrage: Understanding the Low-Volatility Anomaly. Financial Analysts Journal, 67(1), 40-54."
  - "Baker, M., & Wurgler, J. (2012). Comovement and Predictability Relationships Between Bonds and the Cross-Section of Stocks. Review of Asset Pricing Studies, 2(1), 57-87."
  - "Bartov, E., & Bodnar, G. M. (1994). Firm Valuation, Earnings Expectations, and the Exchange-Rate Exposure Effect. Journal of Finance, 49(5), 1755-1785."
  - "Madden, T. J., Fehle, F., & Fournier, S. (2006). Brands Matter: An Empirical Demonstration of the Creation of Shareholder Value Through Branding. Journal of the Academy of Marketing Science, 34(2), 224-235."
  - "Frazzini, A., Kabiller, D., & Pedersen, L. H. (2018). Buffett's Alpha. Financial Analysts Journal, 74(4), 35-55."
---

## 1. What it is

`KO` is the common stock of The Coca-Cola Company, a Delaware corporation in Atlanta, Georgia. It files under SEC CIK `21344` and CUSIP `191216100` (`registry/tickers/KO.yaml`). The Q3 2026 Form 10-Q cover page reports 4,301,902,335 common shares outstanding on 2026-10-26. At the 2026-12-23 close of $93.59, market value equals about $402.6 billion.

**Business.** Operational figures below come from the FY 2025 Form 10-K and Q3 2026 Form 10-Q (period ended 2026-10-02), unless the text names another source.

- The Coca-Cola Company owns and markets nonalcoholic beverage brands worldwide. It sells concentrates and syrups to independent bottling partners (about 59% of FY 2025 revenue) alongside finished products (about 41%).
- In FY 2025, net operating revenues reached $47.94 billion ($19.13 billion in the United States, or 39.9%, and $28.81 billion internationally, or 60.1%). Operating income was $13.76 billion, and net income attributable to shareowners was $13.11 billion ($3.04 diluted EPS).
- In Q3 2026, net revenues rose 7% year over year to $13.4 billion on 5% global unit case volume growth and 1% price/mix. GAAP operating margin reached 33.4%, GAAP EPS rose 8% to $0.93, and comparable EPS rose 11% to $0.91.
- Year-to-date operating cash flow through Q3 2026 reached $12.5 billion, with $11.4 billion in free cash flow.
- At 2026-10-02, cash, cash equivalents, and short-term investments totaled $13.69 billion ($16.60 billion including $2.91 billion of marketable securities). Total gross debt was $41.62 billion ($36.62 billion long-term, $4.92 billion current maturities, and $0.07 billion short-term notes). Shareowners' equity stood at $37.37 billion ($39.53 billion total equity).
- The quarterly cash dividend stands at $0.53 per share ($2.12 annualized) after the February 2026 increase. That raise extended the company's streak to 64 consecutive annual increases.

**Venue, hours and costs.** `KO` trades on the New York Stock Exchange from 09:30 to 16:00 Eastern Time. Over the last 252 trading days to 2026-12-23, median daily volume was 16.08 million shares, or $1.36 billion per day (`yahoo-finance`). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), commission is $0.005 per share with a $1.00 minimum, or about 0.53 basis points at $93.59. The registry records a quoted spread of 2.51 basis points since 2013-01-01 (`registry/tickers/KO.yaml`).

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's standard rules for U.S. corporate shares:

- **US (2026):** first in, first out with the wash-sale rule. Positions held more than a year qualify for the long-term rate.
- **UK (2026/27):** same-day, 30-day and Section 104 pool matching, with a GBP 3,000 annual exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount for holdings over 12 months.

## 2. Who runs it

Leadership details come from The Coca-Cola Company's leadership disclosures, SEC Form 8-K filings, and Form 4 filings up to `2026-12-23`.

- **Henrique Braun (Chief Executive Officer).** Promoted from within on 2026-03-31, succeeding James Quincey. Braun joined Coca-Cola in Atlanta in 1996 as an engineering trainee and spent 30 years across global operations. He led Greater China and South Korea (2013–2016), Brazil (2016–2020), Latin America (2020–2022), and International Development (2022–2024). He then served as Executive Vice President and Chief Operating Officer from January 2025 to March 2026. No restatements or enforcement actions appear against him in public filings. Under SEC Form 4, Braun sold 93,887 shares on 2026-12-01 for $9.13 million ($97.28 average) under a Rule 10b5-1 plan. He also filed routine February 2026 tax-withholding dispositions.
- **James Quincey (Executive Chairman of the Board).** Moved from Chairman and CEO to Executive Chairman on 2026-03-31 after serving as CEO since 2017. Promoted from within after joining Coca-Cola in the mid-1990s, he previously led Northwest Europe and Nordics and the Europe Group. He also served as President and Chief Operating Officer. Under his tenure as CEO, Coca-Cola refranchised capital-intensive bottling operations and expanded its beverage portfolio. Under SEC Form 4 in 2026, Quincey exercised options and sold shares on the open market. Sales included 337,824 shares on 2026-02-03 (~$26 million) and 250,000 shares on 2026-03-03 (~$19.78 million). He also sold 200,000 shares on 2026-05-07 (~$15.78 million) and 527,087 shares on 2026-07-30 (~$47.47 million).
- **John Murphy (President and Chief Financial Officer).** Appointed Executive Vice President and CFO in March 2019 and added the President title in October 2022. A Coca-Cola veteran since 1988, Murphy worked as a PwC auditor in Dublin before joining the company. He held finance and leadership roles in Japan, Singapore, Indonesia, South Latin, Latin Center, and Asia Pacific (2016–2018). On 2026-11-23, Coca-Cola filed a Form 8-K naming **David Elkins** as incoming Executive Vice President and CFO in April 2027. Murphy will remain President. Under SEC Form 4 in 2026, Murphy sold 72,449 shares on 2026-03-02 (~$5.83 million). He also exercised and sold 152,483 shares on 2026-07-31 (~$13.31 million).
- **Aggregate Form 4 activity (`sec-insiders`).** Across 2026 up to 2026-12-23, our `sec-insiders` store records zero open-market insider purchases and routine executive option exercises and 10b5-1 sales.

**Hindsight.** Executive careers summarized today benefit from knowing how Coca-Cola's refranchising and 2026 share-price rally turned out. Management tenure is a description of governance, not a trading edge.

## 3. The data

`registry/tickers/KO.yaml` registers eight datasets:

- `yahoo-finance` (`KO`): daily split-adjusted and dividend-adjusted bars from `1962-01-02` to `2026-12-23` (16,354 bars). Zero gaps exceed 7 calendar days, and the longest gap spans 7 days across the September 2001 closure.
- `sec-edgar` (`21344`), `sec-xbrl` (`21344`), `sec-insiders` (`21344`): SEC filing timestamps, XBRL accounting facts, and Form 4 daily insider transaction aggregates.
- `alpha-vantage-earnings` (`KO`): quarterly earnings releases and standardized unexpected earnings (`sue`) used by post-earnings drift rules.
- `index-history` (`KO`): point-in-time index membership records.
- `sec-13f-filers` (`191216100`) and `sec-13f-filer-sizes` (`191216100`): quarterly institutional holdings breadth and size changes (10,122 records in our local store).
- `gdelt` (`KO`): hourly news mention counts and emotion scores from 2023Q1 to 2026-12-13.

**Known faults and gaps.**

- **Survivorship:** `KO` is a 65-year survivor in the S&P 500 and Dow Jones Industrial Average. Single-stock backtests on `KO` condition on a franchise that never went bankrupt or delisted.
- **Dividend reinvestment assumption:** `yahoo-finance` `Adj Close` assumes frictionless, tax-free reinvestment of quarterly dividends on ex-dates. For a high-payout stock like `KO`, dividend yield accounts for a large share of long-run total return.
- **Missing granular inputs:** Our store lacks concentrate versus finished-product segment margins, regional unit-case volume series, bottler FX hedge disclosures, and options implied volatility (`#3331`).

## 4. How it behaves

All headline statistics below come from `scripts/ticker_profile.py KO` through `2026-12-23`.

- **Long-run compounding:** Over 16,354 trading days (`1962-01-02` to `2026-12-23`), `KO` returned 12.51% per year at 22.74% volatility (Sharpe 0.44 ± 0.12 over `DTB3`). Recent annual returns were +2.47% (2020), +11.37% (2021), +10.61% (2022), −4.43% (2023), +8.88% (2024), +15.60% (2025), and +37.23% in 2026 YTD (+9.33% in 2026Q4).
- **Drawdown and recovery:** The largest loss was 68.23% from `1973-03-14` to `1974-10-04` during the Nifty Fifty valuation unwind and oil-shock bear market. Recovery took 2,953 trading days (nearly 12 years). A second multi-year stagnation followed the 1998 Asian crisis and late-1990s multiple peak.
- **Tails and clustering:** Daily returns are nearly symmetric (skew −0.06) with heavy tails (kurtosis 15.85). Hill tail exponents are 2.77 ± 0.10 lower and 2.78 ± 0.10 upper. Lag-1 raw return autocorrelation is +0.018 (2.25 times the Bartlett IID SE of 0.008). Absolute-return autocorrelation is +0.260 at lag 1, +0.188 at lag 5, and +0.124 at lag 21, confirming strong volatility clustering.
- **Calendar and market conditions:** Daily means are strongest on Tuesdays (+0.100%) and Wednesdays (+0.084%) and weakest on Mondays (−0.000%) and in September (−0.049%). In calm `VIXCLS`/`T10Y2Y` regimes, `KO` earned +0.067%/day (Condition 1, 32.1% share, 1.157% std) and +0.064%/day (Condition 2, 33.1% share, 1.183% std). Returns fell to −0.003%/day in Condition 3 (12.9% share, 1.562% std) and +0.032%/day in Condition 4 (21.9% share, 1.683% std).
- **Betas, correlations and graph:** `KO` has a `SPY` beta of 0.55 ± 0.02 (corr +0.483 over 8,533 days, flipping to −0.162 in 2026). Its `AGG` beta is +0.16 ± 0.13 (corr +0.047). Full-sample daily peer correlations are +0.533 with `PEP`, +0.474 with `PG`, +0.436 with `CL.N`, +0.515 with `MDLZ`, and +0.522 with `PM`. Daily macro correlations are −0.095 with `DGS10` changes (1962–2026), −0.152 with `DTWEXBGS` (2006–2026), and +0.025 with `SB=F` (2000–2026). The latest dependency graph reports no usable causal edge for `KO`.

## 5. What drives it

Five economic channels govern `KO`'s risk and return profile:

- **Low-volatility and benchmark limits to arbitrage:** [low-volatility-benchmarks.md](../literature/low-volatility-benchmarks.md) (Baker, Bradley & Wurgler, 2011) and [betting-against-beta.md](../literature/betting-against-beta.md) (Frazzini & Pedersen, 2014) explain the low-beta anomaly. Tracking-error-constrained institutional funds underweight low-beta defensive stocks (`KO` beta 0.55), preserving their risk-adjusted returns.
- **Bond-like equity duration:** [bond-like-stocks.md](../literature/bond-like-stocks.md) (Baker & Wurgler, 2012) shows that mature, profitable, dividend-paying equities comove with government bonds. That channel matches `KO`'s positive `AGG` beta (+0.16) and negative `DGS10` yield correlation (−0.095).
- **Multinational currency translation:** Because 60.1% of revenue comes from outside the United States, U.S. dollar appreciation reduces translated earnings. [multinational-fx-exposure.md](../literature/multinational-fx-exposure.md) (Bartov & Bodnar, 1994) documents lagged equity adjustment to dollar moves, echoed by `KO`'s −0.152 correlation with `DTWEXBGS`.
- **Brand equity and quality compounding:** [brand-equity-shareholder-value.md](../literature/brand-equity-shareholder-value.md) (Madden, Fehle & Fournier, 2006) links global brand equity to lower beta and higher risk-adjusted returns. [quality-minus-junk.md](../literature/quality-minus-junk.md), [payout-yield-asset-pricing.md](../literature/payout-yield-asset-pricing.md), and [buffetts-alpha.md](../literature/buffetts-alpha.md) tie profitability and cash payout to durable compounding.
- **Beverage duopoly and staples relative value:** [pairs-trading.md](../literature/pairs-trading.md) and [simple-pairs-trading.md](../literature/simple-pairs-trading.md) motivate testing mean reversion and relative momentum between `KO` and `PEP`. They also motivate cross-sectional rotation across mega-cap staples (`KO`, `PEP`, `PG`, `CL.N`, `WMT`, `MO`).

## 6. What the project knows

`KO` appears inside 68 broad S&P 100 cross-sectional strategies (26 candidates, 42 rejected). Leading candidates include `accruals-sp100` (Sharpe 1.014), `sp100-buyback-capex-discipline` (0.878), `sp100-gross-profitability-capex` (0.847), `share-count-shrink-sp100` (0.803), `quality-profit-safety-sp100` (0.787), `gross-profitability-sp100` (0.781), and `pead-sp100-sue` (0.672). No earlier research draw targeted `KO` directly.

Ten dedicated `KO` strategies were pre-registered and backtested in this deep dive, yielding **three candidates and seven rejections**:

| Strategy | Verdict | Span | In Market | Net Annual | Vol | Net Sharpe | Max DD | Benchmark Sharpe | DSR |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `ko-earnings-surprise-drift` | rejected | 2019–2026 | 73.6% | +9.57% | 14.7% | +0.522 | −26.8% | +0.545 | 0.926 |
| `ko-vix-trend-vol-target` | candidate | 1990–2026 | 66.1% | +6.50% | 13.7% | +0.330 | −39.9% | +0.447 | 0.978 |
| `ko-staples-momentum-rotation` | candidate | 1962–2026 | 92.7% | +9.07% | 16.9% | +0.320 | −58.4% | +0.594 | 0.995 |
| `ko-staples-low-vol-rotation` | candidate | 1962–2026 | 94.9% | +8.83% | 17.1% | +0.316 | −57.2% | +0.603 | 0.994 |
| `ko-sugar-input-cost-regime` | rejected | 2000–2026 | 33.5% | +4.11% | 8.5% | +0.296 | −19.9% | +0.379 | 0.936 |
| `ko-dollar-headwind-fx-regime` | rejected | 2006–2026 | 36.4% | +3.56% | 8.8% | +0.246 | −14.5% | +0.561 | 0.869 |
| `ko-pep-relative-momentum` | rejected | 1972–2026 | 36.6% | +5.02% | 11.0% | +0.095 | −37.0% | +0.352 | 0.758 |
| `ko-low-vol-defensive-flight` | rejected | 1993–2026 | 38.1% | +2.61% | 11.3% | +0.062 | −47.4% | +0.404 | 0.641 |
| `ko-bond-proxy-rate-regime` | rejected | 1962–2026 | 33.8% | +3.91% | 10.6% | −0.009 | −33.1% | +0.427 | 0.471 |
| `ko-pep-cola-pairs-reversion` | rejected | 1972–2026 | 31.5% | +3.62% | 10.6% | −0.031 | −31.1% | +0.355 | 0.408 |

**Note, 2026-12-31 (#2762):** `ko-earnings-surprise-drift` now reads every earnings release since 2004, and its test starts in July 2012, not April 2019. Its Sharpe ratio is +0.454 against +0.488 for `KO` held, and its DSR is 0.958. So its verdict is now `candidate`, and four of the ten rules are candidates. It still doesn't beat `KO` held. The table and the text show the earlier run.

Three strategies (`ko-vix-trend-vol-target`, `ko-staples-momentum-rotation`, and `ko-staples-low-vol-rotation`) cleared the 0.95 Deflated Sharpe Ratio gate and earned `candidate` verdicts. None of the ten beat its passive benchmark (`buy and hold` or `1/N`) on net Sharpe or StepM.

## 7. This quarter

### The quarter's news

From 2026-10-01 to `2026-12-23`, three material disclosures shaped `KO`'s quarter:

- **2026-10-27 (before the open, session 2026-10-27):** Coca-Cola released Q3 2026 results via Form 8-K and press release. Net revenue reached $13.4 billion (+7%), unit case volume rose 5%, and comparable EPS rose 11% to $0.91. Management raised full-year guidance to at least 5% organic revenue growth and at least 11% comparable EPS growth. The stock closed −1.64% on the session (−2.20% less `SPY`, `scripts/ticker_news.py`).
- **2026-11-23 (during market hours, session 2026-11-23):** Coca-Cola filed a Form 8-K naming David Elkins as Executive Vice President and CFO effective April 2027. John Murphy will remain President. `KO` fell −1.14% (−5.85% less `SPY`).
- **2026-12-01 (after the close, session 2026-12-02):** CEO Henrique Braun reported a Rule 10b5-1 sale of 93,887 shares ($9.13 million) on Form 4. On 2026-12-02, `KO` rose +0.64% (+0.66% less `SPY`). In mid-December 2026, Coca-Cola and Coca-Cola Europacific Partners also signed a letter of intent on franchise operations in Denmark and Finland.

**GDELT media coverage (`scripts/ticker_news.py`).** Through `2026-12-13` (66 days covered in 2026Q4), `gdelt` recorded 284 mentions of `KO` (0.5 per 10,000 `_all` articles). That share matches the 2026Q1–Q3 baseline of 0.4–0.5 and sits well below the 2025Q3 peak (1,916 mentions, 1.8 share). Emotion rates rose in 2026Q4: fear reached 4.92 words per 1,000 (the table high), sadness hit 9.20, anticipation reached 1.34, and joy fell to 0.73. The busiest days were `2026-11-23` (68 mentions, matching the CFO 8-K) and `2026-12-02` (17 mentions, after Braun's Form 4 sale). Other peaks fell on `2026-11-07` (11), `2026-11-27` (10), and `2026-11-11` (8). Daily coverage is thin (4.3 mentions per day), and consumer-brand press can mix corporate news with general beverage stories.

### Ahead

Looking from `2026-12-23` through `2027Q1`:

- **FY 2026 Q4 earnings release (expected mid-February 2027):** Will test whether 2026's 5% volume growth and 33%+ operating margins persisted into the holiday quarter.
- **Annual dividend announcement (expected February 2027):** The Board usually declares the annual dividend increase in mid-February. Another raise would mark the 65th consecutive year.
- **CFO transition (April 2027):** David Elkins assumes CFO duties from John Murphy, who remains President.
- **Macro sensitivities:** `KO` gained 37.23% YTD in 2026 and compressed its dividend yield near 2.2%. A sharp jump in 10-year Treasury yields (`DGS10`) or broad U.S. dollar strength (`DTWEXBGS`) poses valuation and translation headwinds.

## 8. Ideas

- **Beverage duopoly pairs reversion (`ko-pep-cola-pairs-reversion`):** Grounded in [pairs-trading.md](../literature/pairs-trading.md). Refute if holding `KO` after 21-day underperformance versus `PEP` in a 200-day uptrend fails to beat passive `KO` on net Sharpe or StepM (`data_through: 2026-12-23`).
- **Beverage duopoly relative momentum (`ko-pep-relative-momentum`):** Grounded in Jegadeesh & Titman (1993). Refute if holding `KO` only when 126-day `KO` beats `PEP` loses to buy-and-hold `KO` (`data_through: 2026-12-23`).
- **Bond-proxy falling-yield filter (`ko-bond-proxy-rate-regime`):** Grounded in [bond-like-stocks.md](../literature/bond-like-stocks.md). Refute if conditioning `KO` on `DGS10 < mean(DGS10, 63)` fails to improve risk-adjusted returns over buy-and-hold (`data_through: 2026-12-23`).
- **Weak-dollar multinational filter (`ko-dollar-headwind-fx-regime`):** Grounded in [multinational-fx-exposure.md](../literature/multinational-fx-exposure.md). Refute if conditioning `KO` on 63-day `DTWEXBGS` decline fails to beat buy-and-hold `KO` net of costs (`data_through: 2026-12-23`).
- **Sugar input-cost regime (`ko-sugar-input-cost-regime`):** Grounded in commodity input-cost pass-through. Refute if holding `KO` when 63-day `SB=F` falls fails to beat buy-and-hold `KO` (`data_through: 2026-12-23`).
- **Defensive flight-to-quality filter (`ko-low-vol-defensive-flight`):** Grounded in [low-volatility-benchmarks.md](../literature/low-volatility-benchmarks.md) and [brand-equity-shareholder-value.md](../literature/brand-equity-shareholder-value.md). Refute if holding `KO` when 63-day `KO` beats `SPY` fails to beat passive `KO` (`data_through: 2026-12-23`).
- **VIX and trend volatility-managed filter (`ko-vix-trend-vol-target`):** Grounded in [volatility-managed-portfolios.md](../literature/volatility-managed-portfolios.md). Refute if scaling `KO` to 20% target volatility when `VIXCLS < 30` and 200-day return is positive fails to beat passive `KO` (`data_through: 2026-12-23`).
- **Consumer-staples momentum rotation (`ko-staples-momentum-rotation`):** Grounded in [brand-equity-shareholder-value.md](../literature/brand-equity-shareholder-value.md) and Moskowitz & Grinblatt (1999). Refute if rotating monthly into the top 2 of `{KO, PEP, PG, CL.N, WMT, MO}` by 126-day return fails to beat equal-weight `1/N` (`data_through: 2026-12-23`).
- **Consumer-staples low-volatility rotation (`ko-staples-low-vol-rotation`):** Grounded in [low-volatility-benchmarks.md](../literature/low-volatility-benchmarks.md). Refute if selecting the 2 lowest-volatility names in `{KO, PEP, PG, CL.N, WMT, MO}` fails to beat `1/N` (`data_through: 2026-12-23`).
- **Post-earnings surprise drift (`ko-earnings-surprise-drift`):** Grounded in Bernard & Thomas (1989). Refute if holding `KO` when `earnings(sue) > 0` fails to beat buy-and-hold `KO` (`data_through: 2026-12-23`).
