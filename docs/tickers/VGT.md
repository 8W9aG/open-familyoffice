---
ticker: VGT
written: 2026-12-26T21:10:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  The Vanguard Information Technology ETF on NYSE Arca, tracking the MSCI US Investable
  Market Information Technology 25/50 Index across roughly 320 US technology stocks for a
  0.09% annual fee. Our store holds 5,763 daily bars from 2004-01-30 through 2026-12-24,
  showing 14.29% annual return, 22.99% volatility, and a 54.63% max drawdown. VGT split
  8-for-1 on 2026-04-21 and holds HMRC approved offshore reporting-fund status from
  2010-09-01, giving UK holders capital gains tax treatment.
sources:
  - https://investor.vanguard.com/investment-products/etfs/profile/vgt
  - https://www.msci.com/indexes/index-resources/index-methodology
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
  - https://www.vanguard.com/prospectus
---

## 1. What it is

`VGT` is the Vanguard Information Technology ETF, an equity exchange-traded fund listed on NYSE Arca (`registry/tickers/VGT.yaml`). Vanguard started the fund on 2004-01-26 (`https://investor.vanguard.com/investment-products/etfs/profile/vgt`). It tracks the MSCI US Investable Market Information Technology 25/50 Index across large-, mid-, and small-cap US technology equities under GICS classifications.

**Structure and concentration.** The fund manages roughly \$133 billion to \$153 billion in assets and charges a 0.09% annual expense ratio (`https://investor.vanguard.com/investment-products/etfs/profile/vgt`). It holds roughly 315 to 324 stocks, yet stays fiercely top-heavy. Its top three holdings (`AAPL`, `NVDA`, and `MSFT`) account for nearly 45% of assets, and its top ten exceed 61%. Semiconductors make up roughly 38% of portfolio weight. Because GICS places Amazon, Alphabet, and Meta in consumer discretionary and communication services, `VGT` excludes all three.

**Index capping rules.** To meet US Regulated Investment Company diversification rules, MSCI caps any single issuer at 25% and all issuers above 5% at 50% combined (`https://www.msci.com/indexes/index-resources/index-methodology`). At quarterly rebalances on the last business day of February, May, August, and November, MSCI applies a 10% buffer. No single issuer may exceed 22.5%, and the sum of issuers above 4.5% may not exceed 45%.

**Venue, hours, split, and costs.** Regular NYSE Arca trading runs from 09:30 to 16:00 Eastern Time. Vanguard announced an 8-for-1 forward stock split on 2026-03-24, with record date 2026-04-17 and split-adjusted trading effective 2026-04-21 (`https://investor.vanguard.com/investment-products/etfs/profile/vgt`). Over the last 252 sessions through 2026-12-24, median daily volume reached 4.37 million shares (\$454.8 million). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), orders pay \$0.005 per share with a \$1.00 minimum. At the 2026-12-24 close of \$108.91, \$0.005 equals 0.46 basis points. The registry applies the default equity spread and 0.20% annual borrow fee.

**Tax (`open_familyoffice/costs/tax.py` and `open_familyoffice/offshore_funds/__init__.py`).**

- **UK (2026/27):** `VGT` (ISIN `US92204A7028`, HMRC reference `V0021-0007`) appears on HMRC's approved offshore reporting funds list with effect from 2010-09-01 (`https://www.gov.uk/government/publications/approved-offshore-reporting-funds`). Under SI 2009/3001, UK holders pay Capital Gains Tax on realised gains for holdings opened from 2010-09-01. A regulation 48 deemed-disposal election applies to earlier units.
- **US (2026):** first in, first out, with the wash-sale rule and long-term capital gains rates after 12 months.
- **Australia (2026-27):** first in, first out, with a 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains count as taxable income.
- **UAE (2026):** no personal tax on capital gains.

## 2. Who runs it

The Vanguard Group, Inc. manages `VGT` as an exchange-traded share class of the Vanguard Information Technology Index Fund through its Equity Index Group (`https://www.vanguard.com/prospectus`). Portfolio oversight includes Equity Index Group managers Walter Nejman (since 2016), Nick Birkett, and Kenny Narzikul. MSCI Inc. maintains the underlying MSCI US Investable Market Information Technology 25/50 Index (`https://www.msci.com/indexes/index-resources/index-methodology`). Because `VGT` is a passive index ETF rather than an operating company, executive compensation and Form 4 insider filings do not apply.

## 3. The data

The price source is `yahoo-finance`, symbol `VGT`, holding 5,763 daily bars from 2004-01-30 through 2026-12-24 (`registry/tickers/VGT.yaml`).

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily USD ETF bars, adjusted for splits and distributions | No historical constituent weights, no bid-ask quotes |

- **Gaps:** No gap exceeds 7 days. The longest spans 5 days from 2006-12-29 to 2007-01-03.
- **Splits and distributions:** Yahoo's adjusted close captures quarterly ETF distributions and the 2026-04-21 8-for-1 forward stock split (`Stock Splits = 8.0`).
- **Sub-sector drift:** Our store holds ETF prices only, so it cannot track how semiconductor, software, and hardware weights shifted between 2004 and 2026.
- **Excess Reportable Income:** UK tax modelling treats `VGT` as a reporting fund from 2010-09-01, yet Yahoo Finance does not publish annual HMRC Excess Reportable Income tables.

**What our copy cannot show, and better sources:**

- **Monthly historical constituent weights** (Vanguard N-PORT filings, free, high): needed to track MSCI 25/50 capping trades and semiconductor weight drift.
- **Primary ETF creation and redemption flows** (ETF Global or issuer daily baskets, paid, high): needed to test flow-reversal signals directly.
- **Annual HMRC Excess Reportable Income notices** (Vanguard UK reporting-fund archive, free, medium): needed to model exact UK income tax on undistributed ERI.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py VGT` through 2026-12-24. They describe history and test no hypothesis.

- **Return and risk:** `VGT` compounded at 14.29% per year with 22.99% annualized volatility. Its Sharpe ratio over three-month Treasury bills (`DTB3`) was 0.62 ± 0.21.
- **Largest loss:** The ETF fell 54.63% from 2007-10-31 to 2008-11-20 and recovered in 777 trading days.
- **Shape:** Daily returns show near-zero skew (−0.05) and 10.54 kurtosis. Hill tail exponents are 2.87 ± 0.17 for losses and 2.84 ± 0.17 for gains, showing heavy symmetric tails.
- **Autocorrelation:** Raw daily returns show strong negative lag-1 autocorrelation (−0.078 against Bartlett SE 0.013, or 6.0 SE). Lags 5 and 21 sit at −0.006 and +0.023. Absolute returns cluster strongly at lags 1, 5, and 21 (0.249, 0.264, and 0.156).
- **Calendar:** Wednesday (+0.125% ± 0.041%) and Tuesday (+0.090% ± 0.041%) lead weekdays, while Friday (−0.013%) trails. May (+0.138% ± 0.059%) and July (+0.116% ± 0.053%) lead months, while September (+0.006%) trails. Extremes across 17 calendar bins can occur by chance.
- **Market conditions:** `open_familyoffice/evaluation/conditions.py` classifies regimes from VIX and the 10-year minus 2-year Treasury spread. Daily means were +0.103% in condition 1 (std 1.049%) and +0.067% in condition 2 (std 1.493%). Both turbulent regimes were negative: −0.457% in condition 3 (std 2.636%) and −0.076% in condition 4 (std 2.437%).
- **Benchmarks:** Correlation with `SPY` is 0.899 with a cyclical Newey-West beta of 1.11 ± 0.02. Correlations are −0.007 with `AGG`, 0.076 with `GLD`, and 0.265 with `BTC-USD`. Across registered equity peers, daily correlation reaches 0.966 with `QQQ`, 0.887 with `SOXX`, 0.881 with `SMH`, 0.683 with `SCHD`, 0.682 with `VHT`, and −0.243 with `TLT`.
- **Dependency graph:** The latest build contains no edge for `VGT` because it joins the registry in this PR.

**The largest moves.** The table lists the sharpest historical shocks alongside 2025–2026 moves.

| Date | VGT | Context at the time |
| --- | ---: | --- |
| 2020-03-16 | −13.49% | Covid-19 global liquidity crash |
| 2020-03-12 | −9.84% | Covid-19 pandemic declaration sell-off |
| 2008-09-29 | −7.99% | Global financial crisis TARP rejection |
| 2008-10-15 | −7.94% | Global financial crisis liquidation wave |
| 2020-03-09 | −7.71% | Covid-19 oil-price and pandemic shock |
| 2026-11-05 | −7.35% | Q4 2026 AI valuation and semiconductor sell-off |
| 2025-04-09 | +13.48% | US tariff pause relief rally |
| 2020-03-13 | +11.01% | Covid-19 policy rebound |
| 2008-10-13 | +10.97% | Financial crisis bank rescue rebound |
| 2026-11-23 | +8.98% | Nvidia leadership reinstatement relief rally |

Through 2026-12-24, `VGT` rose +16.06% year to date (−13.28% in 2026Q4), closing at \$108.91. Its split-adjusted all-time closing high was \$129.80 on 2026-10-06, leaving it 16.04% below that peak.

## 5. What drives it

1. **Technological adoption and systematic beta shifts.** During major technology waves, rising adoption probability shifts uncertainty from idiosyncratic to systematic risk, lifting beta and volatility near turning points (`../literature/technological-revolutions-stock-prices.md`).
2. **Long implied equity duration.** Technology valuations rely on distant free cash flows, raising sensitivity to 10-year Treasury yields and discount-rate shocks (`../literature/implied-equity-duration.md`).
3. **Inelastic mega-cap flows.** Rigid institutional and passive mandates amplify net inflows into top-heavy cap-weighted baskets where three issuers hold nearly 45% of assets (`../literature/inelastic-markets-hypothesis.md`).
4. **Semiconductor cyclicality.** Because chipmakers represent roughly 38% of `VGT`, capital-spending cycles in AI infrastructure drive short-horizon drawdowns and rebounds (`../literature/etf-arbitrage-non-fundamental-demand.md`).
5. **Low fee and UK reporting-fund efficiency.** The 0.09% annual fee and HMRC reporting-fund status from 2010-09-01 keep holding drag far below narrower US thematic ETFs.

**Literature.** Reviews in `docs/literature/` relevant to `VGT`:

- [Technological Revolutions and Stock Prices](../literature/technological-revolutions-stock-prices.md): Pástor and Veronesi (2009) on beta and volatility peaks during technology adoption.
- [Implied Equity Duration: A New Measure of Equity Risk](../literature/implied-equity-duration.md): Dechow, Sloan, and Soliman (2004) on cash-flow duration and discount-rate sensitivity.
- [In Search of the Origins of Financial Fluctuations: The Inelastic Markets Hypothesis](../literature/inelastic-markets-hypothesis.md): Gabaix and Koijen (2021) on flow multipliers under rigid mandates.
- [ETF Arbitrage, Non-Fundamental Demand, and Return Predictability](../literature/etf-arbitrage-non-fundamental-demand.md): Brown, Davies, and Ringgenberg (2021) on ETF flow reversals.
- [Industry Momentum](../literature/industry-momentum.md): Moskowitz and Grinblatt (1999) on sector-level momentum persistence.
- [Do Industries Lead Stock Markets?](../literature/do-industries-lead-stock-markets.md): Hong, Torous, and Valkanov (2007) on cross-sector information diffusion.
- [Technological Links and Predictable Returns](../literature/technological-links-returns.md): Lee et al. (2019) on sluggish cross-peer adjustment among technology firms.

## 6. What the project knows

`VGT` joins the registry in this PR, so no earlier strategies or draws traded it. Ten dedicated `vgt-*` strategies ran through 2026-12-24, producing eight candidates, two rejections, two StepM passes, and zero `excess after costs and tax` passes.

| Strategy | Start | Net return a year | Net Sharpe | Benchmark Sharpe | Max drawdown | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `vgt-rates-duration-switch` | 2011 | +16.16% | +0.897 | +0.943 | −31.90% | candidate |
| `vgt-mega-cap-core-rotation` | 1981 | +18.99% | +0.797 | +0.671 | −43.18% | candidate (StepM) |
| `vgt-gld-tech-gold-barbell` | 2004 | +8.95% | +0.540 | +0.777 | −25.69% | candidate |
| `vgt-spy-tech-overweight-switch` | 1993 | +8.69% | +0.523 | +0.571 | −25.17% | candidate |
| `vgt-qqq-pure-tech-vs-nasdaq-duel` | 2000 | +8.04% | +0.481 | +0.361 | −28.31% | candidate (StepM) |
| `vgt-smh-broad-tech-vs-semis-duel` | 2001 | +7.85% | +0.450 | +0.518 | −39.15% | candidate |
| `vgt-vht-growth-vs-defensive-barbell` | 2004 | +6.85% | +0.425 | +0.698 | −28.87% | candidate |
| `vgt-vix-vol-managed-trend` | 2004 | +6.01% | +0.371 | +0.719 | −31.84% | candidate |
| `vgt-credit-spread-regime` | 2024 | +9.35% | +0.447 | +0.675 | −13.36% | **rejected** |
| `vgt-tlt-duration-barbell` | 2003 | +4.83% | +0.289 | +0.604 | −38.35% | **rejected** |

## 7. This quarter

### The quarter's news

`VGT` peaked at \$129.80 on 2026-10-06 and fell 13.28% across 2026Q4 through 2026-12-24 (`https://investor.vanguard.com/investment-products/etfs/profile/vgt`). AI infrastructure valuations, semiconductor turbulence, and higher-for-longer Federal Reserve rate expectations weighed on long-duration technology shares.

- **2026-10-30:** Broad mega-cap technology earnings digestion and AI capital-spending concerns pushed `VGT` down −4.32% (−2.55% less `SPY`).
- **2026-11-05:** An aggressive AI trade sell-off across semiconductor leaders dragged `VGT` down −7.35% (−2.94% less `SPY`) on 16.17 million shares.
- **2026-11-20:** Executive leadership turbulence at top-three holding Nvidia intensified chip-sector selling, sending `VGT` down −7.00% (−3.36% less `SPY`) on 18.13 million shares.
- **2026-11-23:** Nvidia's reinstatement of CEO Jensen Huang sparked a sharp semiconductor relief rally, lifting `VGT` +8.98% (+4.27% less `SPY`) on 9.69 million shares.
- **2026-12-17:** Late-quarter macro and technology dip-buying lifted `VGT` +5.29% (+1.99% less `SPY`).

These session returns come from `scripts/ticker_news.py VGT`:

| Session | Return | Less SPY |
| --- | ---: | ---: |
| 2026-10-30 | −4.32% | −2.55% |
| 2026-11-05 | −7.35% | −2.94% |
| 2026-11-20 | −7.00% | −3.36% |
| 2026-11-23 | +8.98% | +4.27% |
| 2026-12-17 | +5.29% | +1.99% |

**Sentiment:** Not applicable. `gdelt` has no series for `VGT`.

### Ahead

- **MSCI 25/50 quarterly rebalance (2027-02-26):** MSCI rebalances the MSCI US Investable Market Information Technology 25/50 Index at February's last business day close (`https://www.msci.com/indexes/index-resources/index-methodology`). Any drift by `AAPL`, `NVDA`, or `MSFT` above the 22.5% single-issuer buffer or 45% aggregate buffer triggers forced rebalancing trades.
- **Q4 2026 mega-cap earnings (late January to late February 2027):** Results from `AAPL`, `MSFT`, and `NVDA` will drive `VGT` because those three issuers represent nearly 45% of assets.
- **Quarterly distribution (late March 2027):** Vanguard pays `VGT` quarterly dividends near quarter-end (`https://investor.vanguard.com/investment-products/etfs/profile/vgt`).

## 8. Ideas

- **Quarterly 25/50 rebalance drift study:** Test whether top-three holdings capped at MSCI's 22.5%/45% buffers mean-revert over the 10 sessions around quarterly rebalances. Source: MSCI 25/50 methodology and `../literature/inelastic-markets-hypothesis.md`. Refutation test: zero net excess return over `VGT` after spreads and UK tax across quarterly windows. `data_through: 2026-12-24`.
- **Lag-1 mean-reversion inside an uptrend:** Test whether `VGT`'s −0.078 daily lag-1 autocorrelation supports a short-horizon pullback entry rule when `VGT` trades above its 200-day average. Source: `scripts/ticker_profile.py VGT` and `../literature/etf-arbitrage-non-fundamental-demand.md`. Refutation test: net Sharpe below `VGT` buy-and-hold after IBKR costs and UK CGT. `data_through: 2026-12-24`.
- **Reporting-fund dividend-value duration sleeve:** Replace non-reporting `SCHD` in `vgt-rates-duration-switch` with reporting-fund `VHT` or `GLD` gated on `DGS10`. Test whether removing UK offshore income tax closes the 4.6 bps Sharpe gap to `1/N`. Source: `../literature/implied-equity-duration.md` and `open_familyoffice/offshore_funds/__init__.py`. Refutation test: post-2010 net Sharpe failing to beat static 50/50 after UK tax. `data_through: 2026-12-24`.
