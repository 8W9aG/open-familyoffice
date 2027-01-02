---
ticker: BOTZ
written: 2027-01-01T22:55:00Z
quarter: 2027Q1
data_through: 2026-12-31
driver: ""
summary: >-
  Global X Robotics & Artificial Intelligence ETF (NASDAQ: BOTZ) tracks a concentrated global
  basket of industrial automation and AI companies, with roughly one-third each in the US and
  Japan. Across ten years of daily bars, BOTZ compounded at 7.85% a year with 26.08% volatility,
  a 55.54% drawdown that took 1,230 days to recover, and a 1.24 equity beta to SPY.
sources:
  - https://www.globalxetfs.com/funds/botz/
  - https://doi.org/10.1162/rest_a_00754
  - https://doi.org/10.1093/ej/ueab009
  - https://doi.org/10.1086/723205
---

## 1. What it is

Global X Robotics & Artificial Intelligence ETF (`BOTZ`, ISIN `US37954Y7159`) is a US-domiciled thematic equity ETF listed on Nasdaq. Global X Management Company (a Mirae Asset subsidiary) launched it on 12 September 2016 with a 0.68% expense ratio (Global X fund page). `BOTZ` tracks the Indxx Global Robotics & Artificial Intelligence Thematic Index, which selects companies tied to industrial robotics, non-industrial robots, autonomous vehicles, and AI hardware.

Unlike US-centric technology funds, `BOTZ` carries heavy international exposure. Approximate country weights are 32% United States, 32% Japan, 15% China, 9% Switzerland, and 12% other developed and emerging markets. Prominent holdings include Intuitive Surgical, Fanuc, Keyence, ABB, Nvidia, SMC Corp, and Daifuku.

`BOTZ` trades in US dollars on Nasdaq during regular US equity hours (09:30 to 16:00 Eastern Time). Liquidity is steady, with 1.22 million shares traded on 31 December 2026 and a 30-day median bid-ask spread near 3 basis points (Global X). Under `open_familyoffice/tax.py` and `open_familyoffice/offshore_funds/__init__.py`, `BOTZ` holds UK HMRC Reporting Fund status (`G0080-0011`) from 1 December 2019. UK investors pay capital gains tax rather than offshore income tax on holdings opened after that date.

## 2. Who runs it

Global X Management Company LLC manages `BOTZ`, while Indxx LLC constructs and maintains the underlying thematic index (Global X fund page). Because `BOTZ` is a passive index ETF, portfolio management follows Indxx index rebalances rather than active stock picking.

## 3. The data

`registry/tickers/BOTZ.yaml` records `BOTZ` with `yahoo-finance/BOTZ` daily OHLCV bars. The series runs from `2016-09-13` to `2026-12-31` (2,590 trading days, 2,589 returns, median spacing 1.0 day, and zero gaps longer than seven days). The longest calendar gap is four days across Christmas 2016 (`2016-12-23` to `2016-12-27`).

Our local copy has clear limits:

- **Ten-year sample without 2008.** Inception in September 2016 excludes the 2000 tech bust and 2008 financial crisis.
- **No daily holdings or FX attribution.** Our store holds USD total-return prices (`Adj Close`) without daily constituent weights, unhedged JPY/CHF currency attribution, or fund-flow series.
- **Pre-reporting UK tax window.** Holdings opened before 1 December 2019 lacked UK HMRC Reporting Fund status.

**Survivorship:** `BOTZ` survived its first decade as the flagship robotics ETF. Thematic ETFs that failed to gather assets closed and do not appear in our registry.

## 4. How it behaves

From `2016-09-13` to `2026-12-31`, `BOTZ` returned 7.85% a year at 26.08% annual volatility for a Sharpe ratio over `DTB3` of 0.32 ± 0.31. Its largest loss was 55.54% from `2021-11-08` to `2022-10-14`, which required 1,230 calendar days to recover. Daily returns show slight negative skew (-0.10) and fat tails (kurtosis 9.38 versus 3.00 for a normal distribution). The lower Hill tail exponent is 3.02 ± 0.27, and the upper exponent is 2.91 ± 0.26.

Raw return autocorrelation is -0.047 at lag 1 (-2.35 Bartlett standard errors of 0.020), +0.032 at lag 5, and +0.019 at lag 21. Absolute return autocorrelation is 0.230 at lag 1, 0.219 at lag 5, and 0.092 at lag 21, showing strong volatility clustering. Across weekdays, Wednesdays averaged +0.099% ± 0.070% and Thursdays averaged -0.066% ± 0.075%. Across months, January averaged +0.168% ± 0.103% and March averaged -0.091% ± 0.170%.

Market conditions split `BOTZ` sharply across `VIXCLS` and `T10Y2Y` regimes. Condition 1 (24.8% of days, n = 641) averaged +0.140% ± 0.047% at 1.181% daily standard deviation. Condition 2 (72.2% of days, n = 1,870) averaged +0.049% ± 0.036% at 1.571% standard deviation. High-VIX Condition 3 (1.3%, n = 34) averaged -1.218% ± 0.580% at 3.379% standard deviation. High-VIX Condition 4 (1.7%, n = 44) averaged -0.595% ± 0.740% at 4.910% standard deviation.

Benchmark regressions show high equity beta and low safe-asset correlation. `SPY` correlation is 0.853 with a Newey-West beta of 1.24 ± 0.03. `AGG` correlation is 0.151 (beta 0.73 ± 0.17), `GLD` correlation is 0.193 (beta 0.30 ± 0.05), and `BTC-USD` correlation is 0.273 (beta 0.12 ± 0.02). The latest dependency graph records no usable edge for `BOTZ`.

## 5. What drives it

Five economic forces govern `BOTZ`:

- **Industrial automation capex and productivity.** Graetz and Michaels (2018) study 17 countries in [Robots at Work](../literature/robots-at-work.md). Industrial robots lifted annual labor productivity growth by 0.36 percentage points, with diminishing returns at high density.
- **Corporate adoption and export cycles.** Koch, Manuylov, and Smolka (2021) study robot adopters in [Robots and Firms](../literature/robots-and-firms.md). Adopting firms expand output 20% to 25% in four years and cut labor cost share 5 to 7 percentage points, especially among exporters.
- **Japanese industrial scale and currency exposure.** Adachi, Kawaguchi, and Saito (2024) study Japan in [Robots and Employment: Evidence from Japan, 1978–2017](../literature/robots-and-employment-japan.md). Falling robot prices lifted employment +2.2% per robot per 1,000 workers via export scale. Because ~32% of `BOTZ` sits in Japanese equities unhedged, yen and broad US dollar swings (`DTWEXBGS`) directly affect USD returns.
- **AI product innovation and superstar concentration.** Babina, Fedyk, He, and Hodson (2024) analyze AI adopters in [AI Investment and Firm Growth](../literature/ai-investment-firm-growth.md). AI investment concentrates growth in large superstar firms, matching `BOTZ`'s cap-weighted tilt toward Nvidia and Intuitive Surgical.
- **Thematic ETF launch timing and fee drag.** Ben-David, Franzoni, Kim, and Moussawi (2023) study niche ETFs in [ETF Competition for Attention](../literature/etf-competition-for-attention.md). Specialized ETFs charge higher fees (0.68% for `BOTZ`) and suffer post-launch sentiment reversals when retail attention fades.

## 6. What the project knows

This report accompanies the initial onboarding of `BOTZ` into the registry. No prior research draws, backtested strategies, or live portfolios used `BOTZ` before this cycle.

## 7. This quarter

### The quarter's news

No single fund-level corporate action moved `BOTZ` during 2026Q4. Macro policy decisions and major AI-hardware earnings drove the largest sessions. On `2026-10-28` (Federal Reserve policy session), `BOTZ` gained +1.64% (+1.30% less `SPY`). On `2026-11-19` (post-Nvidia quarterly earnings session), `BOTZ` fell -2.39% (-0.43% less `SPY`). On `2026-12-09` (December Federal Reserve policy session), `BOTZ` rose +0.50% (+0.44% less `SPY`).

`gdelt` sentiment is Not applicable because `gdelt` records zero mentions for `BOTZ`.

### Ahead

Scheduled catalysts in 2027Q1 include:

- **Q4 2026 earnings season (January–March 2027):** Quarterly results and factory-automation order guidance from Nvidia, Intuitive Surgical, ABB, Fanuc, and Keyence.
- **Bank of Japan and Federal Reserve policy meetings:** Interest-rate differentials drive USD/JPY and directly affect `BOTZ`'s unhedged Japanese holdings.
- **Annual Indxx index rebalance:** Periodic constituent and weight resets under the Indxx Global Robotics & Artificial Intelligence Thematic Index rules.

## 8. Ideas

- **Market-neutral robotics pair against `ROBT` or `EWJ`.** Rank `[BOTZ, ROBT]` or `[BOTZ, EWJ]` on 63-day momentum and hold the winner long against the laggard short. This strips out `BOTZ`'s 1.24 equity beta. Source: [Robots and Employment: Evidence from Japan, 1978–2017](../literature/robots-and-employment-japan.md) and [ETF Competition for Attention](../literature/etf-competition-for-attention.md). Refutation test: net Sharpe below cash or `Mkt-RF` beta above 0.15 over `data_through: 2026-12-31`.
- **Hard-asset inverse-volatility barbell with `GLD`.** Pair `BOTZ` with `GLD` (correlation 0.193) under a 126-day trend filter and 63-day inverse-volatility weights to cut the 55.54% drawdown and reduce `Mkt-RF` beta below 0.15. Source: [Robots at Work](../literature/robots-at-work.md). Refutation test: lower Sharpe than 1/N buy and hold or DSR below 0.95 over `data_through: 2026-12-31`.
- **Falling-dollar or falling-real-yield macro gate.** Condition a `BOTZ` and `GLD` inverse-volatility barbell on non-rising `DTWEXBGS` or `DFII10` to sidestep export-cycle dollar surges and 2022-style real-yield shocks. Source: [Robots and Firms](../literature/robots-and-firms.md). Refutation test: failure to clear DSR 0.95 or deeper drawdown than unconditional buy and hold over `data_through: 2026-12-31`.
- **Multi-asset sovereign all-weather sleeve (`BOTZ`, `GLD`, `GOVT`/`VGIT`).** Combine `BOTZ` with physical gold and US Treasuries under trend-filtered inverse-volatility weights to balance cyclical automation capex with sovereign duration. Source: `docs/tickers/BOTZ.md` profile numbers. Refutation test: failure to beat 1/N drawdown by half or `Mkt-RF` beta above 0.15 over `data_through: 2026-12-31`.
