---
ticker: VHT
written: 2026-12-25T22:50:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  The Vanguard Health Care ETF on NYSE Arca, tracking the MSCI US Investable Market
  Health Care 25/50 Index across roughly 400 US healthcare equities for a 0.09% annual fee.
  Our store holds 5,763 daily bars from 2004-01-30 through 2026-12-24, showing 10.19%
  annual return, 16.88% volatility, and a 39.10% max drawdown. Unlike IHE and IBB, VHT holds
  HMRC approved offshore reporting-fund status from 2010-09-01, giving UK holders capital
  gains tax treatment rather than offshore income tax.
sources:
  - https://investor.vanguard.com/investment-products/etfs/profile/vht
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
  - https://www.cms.gov/medicare/medicare-drug-price-negotiation-program
  - https://www.unitedhealthgroup.com/newsroom.html
---

## 1. What it is

`VHT` is the Vanguard Health Care ETF, an equity exchange-traded fund listed on NYSE Arca (`registry/tickers/VHT.yaml`). Vanguard started the fund on 2004-01-26 (`https://investor.vanguard.com/investment-products/etfs/profile/vht`). It tracks the MSCI US Investable Market Health Care 25/50 Index. That index covers large-, mid-, and small-cap US healthcare firms across pharmaceuticals, biotechnology, medical equipment, life-science tools, and managed care.

**Structure and breadth.** The fund manages roughly $21 billion in assets, charges a 0.09% annual expense ratio, and pays quarterly distributions (`https://investor.vanguard.com/investment-products/etfs/profile/vht`). It holds roughly 400 to 434 stocks using float-adjusted market-capitalization weights under IRS 25/50 diversification caps. Its top ten holdings account for about 52% of assets. Top names are `LLY` (~14.5%), `JNJ` (~8.4%), `ABBV` (~6.7%), `MRK` (~4.6%), and `UNH` (~4.2%). Next come `TMO`, `AMGN`, `GILD`, `ABT`, and `PFE`. That breadth dilutes single-stock concentration sharply relative to `IHE` (roughly 45% in `LLY` and `JNJ` alone).

**Venue, hours and costs.** Regular NYSE Arca trading runs from 09:30 to 16:00 Eastern Time. Over the last 252 sessions through 2026-12-24, median daily volume was 220.6 thousand shares ($64.87 million). That liquidity is nearly six times deeper than `IHE` ($11.26 million). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), orders pay $0.005 per share with a $1.00 minimum. At the 2026-12-24 close of $337.05, $0.005 equals 0.15 basis points. The registry applies the default equity spread and 0.20% annual borrow fee.

**Tax (`open_familyoffice/costs/tax.py` and `open_familyoffice/offshore_funds/__init__.py`).**

- **UK (2026/27):** `VHT` (ISIN `US92204A5048`, Vanguard Health Care Index Fund - ETF Shares) appears on HMRC's approved offshore reporting funds list with effect from 2010-09-01 (`https://www.gov.uk/government/publications/approved-offshore-reporting-funds`). Under SI 2009/3001, UK holders pay Capital Gains Tax rather than offshore income tax on realised gains for holdings opened from 2010-09-01. A regulation 48 deemed-disposal election applies to earlier units.
- **US (2026):** first in, first out, with the wash-sale rule and long-term capital gains rates after 12 months.
- **Australia (2026-27):** first in, first out, with a 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains count as taxable income.
- **UAE (2026):** no personal tax on capital gains.

## 2. Who runs it

The Vanguard Group, Inc. manages `VHT` through its Equity Index Group using a full-replication indexing approach (`https://investor.vanguard.com/investment-products/etfs/profile/vht`). MSCI Inc. maintains the underlying MSCI US Investable Market Health Care 25/50 Index. Because `VHT` is a passive index ETF rather than an operating company, corporate officer biographies and Form 4 insider filings do not apply.

## 3. The data

The price source is `yahoo-finance`, symbol `VHT`, holding 5,763 daily bars from 2004-01-30 through 2026-12-24 (`registry/tickers/VHT.yaml`).

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily USD ETF bars, adjusted for splits and distributions | No historical constituent weights, no bid-ask quotes |

- **Gaps:** No gap exceeds 7 days. The longest spans 5 days from 2006-12-29 to 2007-01-03.
- **Splits and distributions:** Yahoo's adjusted close captures quarterly ETF distributions and historical adjustments.
- **Sub-sector drift:** Our store holds ETF prices only, so it cannot separate how pharmaceutical, biotech, medtech, and managed-care weights evolved between 2004 and 2026.
- **Excess Reportable Income:** UK tax modelling treats `VHT` as a reporting fund from 2010-09-01, but Yahoo Finance does not publish annual HMRC Excess Reportable Income figures.

**What our copy cannot show, and better sources:**

- **Monthly historical constituent weights** (Vanguard N-PORT filings, free, high): needed to decompose `VHT` into pharma, biotech, medtech, and managed-care sub-baskets.
- **Annual HMRC Excess Reportable Income tables** (Vanguard UK reporting-fund notices, free, medium): needed to model exact UK income tax on undistributed ERI.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py VHT` through 2026-12-24. They describe history and test no hypothesis.

- **Return and risk:** `VHT` compounded at 10.19% per year with 16.88% annualized volatility. Its Sharpe ratio over three-month Treasury bills (`DTB3`) was 0.55 ± 0.21.
- **Largest loss:** The ETF fell 39.10% from 2007-12-10 to 2009-03-05 and recovered in 728 trading days.
- **Shape:** Daily returns show mild negative skew (−0.15) and 12.81 kurtosis. Hill tail exponents are 2.59 ± 0.15 for losses and 2.82 ± 0.17 for gains, meaning the left tail is heavier than the right.
- **Autocorrelation:** Raw daily returns show strong negative lag-1 autocorrelation (−0.067 against Bartlett SE 0.013, or 5.15 SE). Lags 5 and 21 stay flat (+0.001 and −0.013). Absolute returns cluster strongly at lags 1, 5, and 21 (0.267, 0.279, and 0.140).
- **Calendar:** Wednesday (+0.081% ± 0.031%) and Tuesday (+0.079% ± 0.030%) lead weekdays, while Monday (−0.004%) trails. November (+0.123% ± 0.052%) and July (+0.089% ± 0.039%) lead months, while September (−0.012%) trails. Extremes across 17 calendar bins can occur by chance.
- **Market conditions:** `open_familyoffice/evaluation/conditions.py` classifies regimes from VIX and the 10-year minus 2-year Treasury spread. Daily means were +0.090% in condition 1 (std 0.845%) and +0.043% in condition 2 (std 1.032%). Both turbulent regimes were negative: −0.402% in condition 3 (std 1.790%) and −0.111% in condition 4 (std 1.856%).
- **Benchmarks:** Correlation with `SPY` is 0.817 with a defensive Newey-West beta of 0.74 ± 0.01. Correlations are 0.024 with `AGG`, 0.042 with `GLD`, and 0.174 with `BTC-USD`.
- **Dependency graph:** The latest build contains no edge for `VHT` because it joins the registry in this PR.

**The largest moves.** The table records major historical shocks alongside recent 2025–2026 moves.

| Date | VHT | Context at the time |
| --- | ---: | --- |
| 2020-03-16 | −11.05% | Covid-19 global liquidity crash |
| 2020-03-12 | −7.91% | Covid-19 pandemic declaration sell-off |
| 2008-10-15 | −6.90% | Global financial crisis liquidation wave |
| 2008-11-20 | −6.49% | Financial crisis trough selling |
| 2008-10-09 | −6.45% | Financial crisis credit-freeze sell-off |
| 2008-10-13 | +11.78% | Financial crisis relief rally |
| 2020-03-24 | +7.92% | Covid-19 fiscal and Fed rebound |
| 2025-04-04 | −5.47% | US tariff announcement sell-off |
| 2025-04-09 | +4.65% | US tariff pause rebound |
| 2026-11-05 | −2.86% | CMS permanent Medicare pricing rule release |

Through 2026-12-24, `VHT` rose +18.98% year to date (+7.26% in 2026Q4), closing at $337.05. Its 2026 closing high was $351.23 on 2026-11-04, and its low was $265.36 on 2026-03-27.

## 5. What drives it

1. **Secular demographic demand.** Aging cohorts expand medical consumption across drugs, devices, and care delivery over multi-year horizons (`../literature/demographics-industry-returns.md`).
2. **Government pricing and regulatory risk.** Medicare drug-price negotiations, CMS reimbursement rates, and FDA policy create a sector-wide policy-risk premium (`../literature/financial-health-economics.md`).
3. **Sub-sector balance.** Pairing pharma (`LLY`, `JNJ`, `ABBV`, `MRK`) with managed care (`UNH`), tools (`TMO`), and biotech (`AMGN`, `GILD`) lowers annualized volatility to 16.88%, below both `IHE` (18.70%) and `IBB`.
4. **Low fee and UK reporting-fund efficiency.** The 0.09% expense ratio and HMRC reporting-fund status from 2010-09-01 remove two persistent drags that erode returns in narrower US sector ETFs (`IHE`, `IBB`).
5. **Defensive low beta.** With a 0.74 `SPY` beta and near-zero bond and gold correlations (0.024 and 0.042), `VHT` cushions cyclical equity drawdowns while compounding at 10.19% per year.

**Literature.** Reviews in `docs/literature/` relevant to `VHT`:

- [Demographics and Industry Returns](../literature/demographics-industry-returns.md): DellaVigna and Pollet (2007) on 5-to-10-year demographic demand predictability.
- [Industry Costs of Equity](../literature/industry-costs-of-equity.md): Fama and French (1997) on industry factor-model uncertainty and positive healthcare alphas.
- [Do Industries Lead Stock Markets?](../literature/do-industries-lead-stock-markets.md): Hong, Torous, and Valkanov (2007) on gradual cross-sector information diffusion.
- [Financial Health Economics](../literature/financial-health-economics.md): Koijen, Philipson, and Uhlig (2016) on healthcare's 4% to 6% policy-risk premium.
- [Biopharmaceutical Investment Returns](../literature/biopharmaceutical-investment-returns.md): Thakor et al. (2017) on pharma versus biotech risk-return structure.
- [Industry Momentum](../literature/industry-momentum.md): Moskowitz and Grinblatt (1999) on sector-level momentum.
- [Market Size in Innovation: Theory and Evidence from the Pharmaceutical Industry](../literature/market-size-pharma-innovation.md): Acemoglu and Linn (2004) on demographic demand driving drug approvals.

## 6. What the project knows

`VHT` joins the registry in this PR, so no earlier strategies or draws traded it. Ten dedicated `vht-*` strategies ran through 2026-12-24, yielding six candidates and four rejections, with zero StepM passes and zero out-of-sample benchmark beats.

| Strategy | Start | Net return a year | Net Sharpe | Benchmark Sharpe | Max drawdown | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `vht-gld-healthcare-gold-barbell` | 2004 | +9.96% | +0.637 | +0.711 | −26.52% | candidate |
| `vht-spy-defensive-market-switch` | 1993 | +7.40% | +0.452 | +0.542 | −29.89% | candidate |
| `vht-ihe-broad-vs-pharma-switch` | 2004 | +6.55% | +0.433 | +0.583 | −37.83% | candidate |
| `vht-qqq-healthcare-tech-barbell` | 2000 | +5.71% | +0.352 | +0.301 | −24.29% | candidate |
| `vht-schd-healthcare-dividend-barbell` | 2004 | +5.30% | +0.350 | +0.618 | −28.36% | candidate |
| `vht-lly-etf-vs-leader-switch` | 1973 | +8.52% | +0.338 | +0.394 | −37.20% | candidate |
| `vht-vix-vol-managed-trend` | 2004 | +4.59% | +0.300 | +0.613 | −23.59% | **rejected** |
| `vht-ibb-broad-vs-biotech-switch` | 2002 | +3.44% | +0.191 | +0.411 | −34.91% | **rejected** |
| `vht-tlt-healthcare-duration-switch` | 2003 | +3.33% | +0.177 | +0.470 | −37.44% | **rejected** |
| `vht-post-drop-reversion` | 2004 | +1.29% | −0.126 | +0.613 | −15.03% | **rejected** |

- **Highest Sharpe and dual reporting status:** `vht-gld-healthcare-gold-barbell` posted +9.96%/yr and +0.637 Sharpe with −26.52% drawdown. It cut drawdown by 19.4 points relative to `ihe-gld-pharma-gold-barbell` (−45.93%), yet trailed static 1/N (+0.711).
- **Sole full-sample Sharpe beat:** `vht-qqq-healthcare-tech-barbell` beat 1/N (+0.352 vs +0.301) and capped drawdown at −24.29% (vs −82.96%). Still, 1/N won easily after 2013 (+0.950 vs +0.535).
- **Tax rescue without alpha:** `vht-vix-vol-managed-trend` cut drawdown to −23.59% (vs −46.56% on non-reporting `IHE`), proving HMRC reporting status removes tax blowups. Sitting in cash 31.7% of the time still failed DSR (0.921).

## 7. This quarter

### The quarter's news

Because `VHT` is a broad healthcare ETF, Q4 2026 moves reflected mega-cap constituent earnings (`JNJ`, `LLY`, `UNH`) and CMS Medicare drug-price negotiation milestones (`https://www.cms.gov/medicare/medicare-drug-price-negotiation-program`). Session returns come from `scripts/ticker_news.py VHT`.

- **2026-10-14 (before open) — Q3 2026 mega-cap healthcare earnings kickoff (`JNJ.md`):** On **2026-10-14**, `VHT` rallied +2.14% (+3.22% versus `SPY`).
- **2026-10-29 (before open) — Q3 2026 pharmaceutical earnings wave (`LLY.md`):** On **2026-10-29**, `VHT` rose +2.23% (+2.62% versus `SPY`).
- **2026-11-05 (during session) — CMS-4215-F permanent Medicare drug-price negotiation final rule (`https://www.cms.gov/medicare/medicare-drug-price-negotiation-program`):** On **2026-11-05**, `VHT` fell −2.86% (+1.55% versus `SPY`), its sharpest drop of 2026.
- **2026-11-23 and 2026-11-30 — CMS Round 3 Medicare pricing announcements (13 Part D and Part B drugs):** On **2026-11-23**, `VHT` rose +1.60% (−3.11% versus `SPY`). On **2026-11-30**, `VHT` slipped −0.42% (−1.05% versus `SPY`).
- **2026-12-18 (quarterly index rebalance and distribution window):** On **2026-12-18**, `VHT` edged +0.07% (−1.41% versus `SPY`).

| Session | Event | Return | Less SPY |
| --- | --- | ---: | ---: |
| 2026-10-14 | Mega-cap healthcare Q3 earnings kickoff | +2.14% | +3.22% |
| 2026-10-29 | Large-cap pharma Q3 earnings wave | +2.23% | +2.62% |
| 2026-11-05 | CMS-4215-F permanent pricing final rule | −2.86% | +1.55% |
| 2026-11-23 | CMS Round 3 negotiation window opens | +1.60% | −3.11% |
| 2026-11-30 | CMS Round 3 negotiation wrap-up | −0.42% | −1.05% |
| 2026-12-18 | Quarterly rebalance and distribution window | +0.07% | −1.41% |

**Sentiment (`gdelt`).** Not applicable: `gdelt` has no series for `VHT`.

### Ahead

- **Q4 2026 healthcare earnings cycle (mid-January to early February 2027):** `UNH` reports Q4 and full-year 2026 results on 2027-01-15 (`https://www.unitedhealthgroup.com/newsroom.html`), followed by `JNJ`, `LLY`, and `ABBV`.
- **MSCI quarterly index review (February 2027) and Vanguard quarterly distribution (March 2027):** Scheduled constituent weight updates and dividend ex-date (`https://investor.vanguard.com/investment-products/etfs/profile/vht`).
- **CMS IRA implementation milestones (Q1 2027):** Ongoing insurer formulary bidding and legal challenges following the November 2026 Round 3 negotiation list (`https://www.cms.gov/medicare/medicare-drug-price-negotiation-program`).

## 8. Ideas

- **Static dual-reporting-fund barbell (`VHT` + `GLD`)**: `docs/tickers/VHT.md` and `vht-gld-healthcare-gold-barbell` show static 1/N beat monthly switching (+0.711 vs +0.637 Sharpe) under HMRC reporting status. Refuted if equal-weight `VHT`+`GLD` fails to beat `SPY` net of costs and UK tax after 2013 (`data_through: 2026-12-24`).
- **Daily 1-day reversal inside low-VIX regimes**: `scripts/ticker_profile.py VHT` shows strong negative lag-1 autocorrelation (−0.067, 5.15 SE), while `vht-post-drop-reversion` starved at 3.4% time in market. Refuted if a 1-day reversal rule fails after IBKR spreads and UK CGT (`data_through: 2026-12-24`).
- **Healthcare policy-event dispersion trade (`VHT` vs `UNH` / `LLY`)**: `../literature/financial-health-economics.md` links CMS pricing announcements to sector-wide policy premia. Refuted if sub-sector dispersion around CMS release dates shows zero excess return over holding `VHT` (`data_through: 2026-12-24`).
