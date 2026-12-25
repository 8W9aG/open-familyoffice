# Four Hundred Stocks and an HMRC Certificate: Why Vanguard Health Care Resists Tactical Timing

Twenty-two years of daily data on the Vanguard Health Care ETF (`VHT`) turn a familiar sector-rotation story upside down. From January 2004 through December 2026 (5,763 sessions), `VHT` compounded at 10.19% per year with 16.88% annualized volatility. Its Sharpe ratio reached 0.55 with a defensive 0.74 beta to the S&P 500. Unlike narrower US healthcare funds (`IHE` and `IBB`), `VHT` charges 0.09% per year and holds over 400 stocks. It also holds HM Revenue & Customs (HMRC) approved offshore reporting-fund status effective 2010-09-01. That tax certificate dramatically improved after-tax drawdowns across our ten-strategy test suite compared with non-reporting `IHE`. VIX-trend max drawdown fell from −46.56% to −23.59%, and gold-barbell drawdown fell from −45.93% to −26.52%. Yet not one of the ten strategies beat its static benchmark out of sample, and none passed StepM. When the underlying fund already solves diversification, low volatility, low fees, and UK tax efficiency, tactical timing has little left to fix.

## 1. Fund architecture, breadth, and the UK tax advantage

Vanguard started `VHT` on 2004-01-26 to track the MSCI US Investable Market Health Care 25/50 Index (`docs/tickers/VHT.md`). Where `IHE` packs roughly 45% into two drugmakers (`LLY` and `JNJ`), `VHT` holds roughly 400 to 434 companies. Its basket spans pharmaceuticals, biotechnology, medical devices, life-science tools, and managed care. Its top ten holdings account for about 52% of assets. Top names are `LLY` (~14.5%), `JNJ` (~8.4%), `ABBV` (~6.7%), `MRK` (~4.6%), and `UNH` (~4.2%), followed by `TMO`, `AMGN`, `GILD`, `ABT`, and `PFE`.

That breadth lowers both realized volatility and trading friction:

- **Fee compression:** `VHT` charges a 0.09% annual expense ratio, less than a quarter of `IHE`'s 0.37% fee.
- **Liquidity depth:** Over the 252 sessions ending 2026-12-24, `VHT` traded a median 220,600 shares per day ($64.87 million). That liquidity is nearly six times deeper than `IHE` ($11.26 million). At the 2026-12-24 close of $337.05, Interactive Brokers' $0.005-per-share commission equals just 0.15 basis points.
- **HMRC reporting-fund status:** `VHT` (ISIN `US92204A5048`) appears on HMRC's approved offshore reporting funds list from 2010-09-01 (`open_familyoffice/offshore_funds/__init__.py`). Under UK SI 2009/3001, realised gains on `VHT` holdings opened from 2010-09-01 receive Capital Gains Tax treatment rather than offshore income-gain rates. By contrast, `IHE`, `IBB`, `XBI`, `SPY`, `SCHD`, and `TLT` lack HMRC reporting status.

## 2. Twenty-two years of return microstructure

From 2004-01-30 through 2026-12-24 (5,763 bars, zero gaps over five days), `VHT` acts as a low-beta defensive compounder with fat left tails (`scripts/ticker_profile.py VHT`):

| Statistic | VHT (2004–2026) | IHE (2006–2026) | Structural takeaway |
| --- | ---: | ---: | --- |
| Annualized return | +10.19% | +10.97% | Broad breadth trades 78 bps/yr of `LLY` concentration for stability |
| Annualized volatility | 16.88% | 18.70% | 182 bps lower annualized volatility than pure pharma |
| Sharpe ratio (over DTB3) | 0.55 ± 0.21 | 0.56 ± 0.22 | Virtually identical risk-adjusted return |
| Max drawdown | −39.10% | −38.20% | Both peaked before the 2008 crisis and troughed on 2009-03-05 |
| Recovery time | 728 trading days | 284 trading days | Managed-care and medtech drag slowed `VHT`'s post-2009 recovery |
| Skew / Kurtosis | −0.15 / 12.81 | −0.19 / 8.26 | Higher excess kurtosis in `VHT` reflects pandemic crash spikes |
| Hill tail α (lower / upper) | 2.59 / 2.82 | 2.81 / 3.03 | Heavier left tail than right tail |
| Lag-1 autocorrelation (raw) | −0.067 (SE 0.013) | −0.046 (SE 0.014) | Statistically strong 5.15-SE daily mean reversion |
| Lag-1 / Lag-5 abs. autocorr | 0.267 / 0.279 | 0.232 / 0.251 | Persistent volatility clustering |
| SPY correlation / NW beta | 0.817 / 0.74 ± 0.01 | 0.736 / 0.71 ± 0.01 | Broad healthcare tracks the S&P 500 more closely than pure pharma |
| AGG / GLD correlation | 0.024 / 0.042 | 0.018 / 0.044 | Near-zero daily correlation to bonds and gold |

Market-regime conditioning sharpens the picture. Under `open_familyoffice/evaluation/conditions.py` (VIX level and the 10-year minus 2-year spread), `VHT` averaged +0.090% per day in calm Condition 1 (43.3% of days, 0.845% std). It averaged +0.043% in Condition 2 (47.6% of days, 1.032% std). Both turbulent regimes were negative: −0.402% per day in Condition 3 (1.6% of days) and −0.111% in Condition 4 (7.5% of days). Its worst single sessions hit during systemic liquidity panics: −11.05% on 2020-03-16, −7.91% on 2020-03-12, and −6.90% on 2008-10-15.

Through 2026-12-24, `VHT` gained +18.98% year to date (+7.26% in 2026Q4), closing at $337.05 after a 2026 high of $351.23 on 2026-11-04. The quarter's sharpest drop (−2.86% on 2026-11-05) followed CMS final rule CMS-4215-F making Medicare drug-price negotiation permanent. Policy shocks still hit the entire sector even when mega-cap earnings drive rallies (+2.14% on 2026-10-14 and +2.23% on 2026-10-29).

## 3. What the academic literature predicts

Three new literature reviews frame the economic forces behind `VHT`, alongside existing healthcare reviews in `docs/literature/`:

- **Secular demographic demand (`docs/literature/demographics-industry-returns.md`):** DellaVigna and Pollet (2007) show that cohort-size shifts forecast industry profitability and abnormal returns five to ten years ahead. That slow demand tailwind favors staying invested in broad healthcare over noisy monthly switching.
- **Persistent sector alpha and factor drift (`docs/literature/industry-costs-of-equity.md`):** Fama and French (1997) show US industry cost-of-equity standard errors exceed 3% per year, with large positive drug-industry alphas. Broad ownership across pharma, medtech, biotech, and payers avoids betting on one unstable sub-industry beta.
- **Gradual cross-sector information diffusion (`docs/literature/do-industries-lead-stock-markets.md`):** Hong, Torous, and Valkanov (2007) find cyclical industries lead broad market returns by two months, while healthcare lags. That motivates testing `VHT` as a defensive refuge inside switches against `SPY` or `QQQ`.
- **Policy-risk premium (`docs/literature/financial-health-economics.md`):** Koijen, Philipson, and Uhlig (2016) document a 4% to 6% annual medical innovation premium compensating investors for government-induced profit risk. November 2026 Medicare pricing moves show that channel in action.

## 4. Ten systematic strategies tested head to head

Every strategy ran through the full `open_familyoffice` harness with Interactive Brokers commissions, default equity spreads, and UK tax accounting. The tax engine models `VHT`'s HMRC reporting-fund status from 2010-09-01 and the regulation 48 deemed-disposal election. Every test includes Deflated Sharpe Ratio (DSR), StepM testing, and out-of-sample splits anchored to each cited paper's sample end.

| Strategy | Horizon | Start | Net CAGR | Net Sharpe | Bench Sharpe | Net DD | Bench DD | OOS Sharpe (Strat / Bench) | DSR | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `vht-gld-healthcare-gold-barbell` | Monthly | 2004 | +9.96% | +0.637 | +0.711 | −26.52% | −27.22% | +0.730 / +0.882 | 0.999 | candidate |
| `vht-spy-defensive-market-switch` | Monthly | 1993 | +7.40% | +0.452 | +0.542 | −29.89% | −47.76% | +0.510 / +0.876 | 0.995 | candidate |
| `vht-ihe-broad-vs-pharma-switch` | Monthly | 2004 | +6.55% | +0.433 | +0.583 | −37.83% | −38.73% | +0.580 / +0.708 | 0.979 | candidate |
| `vht-qqq-healthcare-tech-barbell` | Monthly | 2000 | +5.71% | +0.352 | +0.301 | −24.29% | −82.96% | +0.535 / +0.950 | 0.966 | candidate |
| `vht-schd-healthcare-dividend-barbell` | Monthly | 2004 | +5.30% | +0.350 | +0.618 | −28.36% | −39.38% | +0.418 / +0.853 | 0.950 | candidate |
| `vht-lly-etf-vs-leader-switch` | Monthly | 1973 | +8.52% | +0.338 | +0.394 | −37.20% | −61.35% | +0.948 / +1.041 | 0.993 | candidate |
| `vht-vix-vol-managed-trend` | Weekly | 2004 | +4.59% | +0.300 | +0.613 | −23.59% | −39.38% | +0.417 / +0.721 | 0.921 | **rejected** |
| `vht-ibb-broad-vs-biotech-switch` | Monthly | 2002 | +3.44% | +0.191 | +0.411 | −34.91% | −54.63% | +0.326 / +0.511 | 0.830 | **rejected** |
| `vht-tlt-healthcare-duration-switch` | Monthly | 2003 | +3.33% | +0.177 | +0.470 | −37.44% | −28.48% | +0.335 / +0.713 | 0.804 | **rejected** |
| `vht-post-drop-reversion` | Weekly | 2004 | +1.29% | −0.126 | +0.613 | −15.03% | −39.38% | +0.375 / +0.729 | 0.278 | **rejected** |

Six strategies survived as `candidate` and four ended `rejected`. None passed StepM, only one (`vht-qqq-healthcare-tech-barbell`) beat its benchmark's full-sample Sharpe, and **zero out of ten** beat their benchmarks out of sample.

## 5. Four lessons from the experiments

### Finding 1: The HMRC reporting-fund natural experiment (`VHT` versus `IHE`)

Running identical rule templates on `VHT` (HMRC reporting fund since 2010-09-01) and `IHE` (non-reporting offshore fund) creates a clean natural experiment on UK tax drag:

| Strategy pair | VHT net CAGR / Sharpe / DD | IHE net CAGR / Sharpe / DD | Impact of VHT reporting status |
| --- | --- | --- | --- |
| Gold barbell (`GLD`) | +9.96% / +0.637 / −26.52% | +9.27% / +0.564 / −45.93% | +69 bps/yr, +0.073 Sharpe, 19.4 pts shallower DD |
| VIX vol-managed trend | +4.59% / +0.300 / −23.59% | +2.89% / +0.164 / −46.56% | +170 bps/yr, +0.136 Sharpe, 23.0 pts shallower DD |
| Biotech switch (`IBB`) | +3.44% / +0.191 / −34.91% | +2.49% / +0.122 / −54.31% | +95 bps/yr, +0.069 Sharpe, 19.4 pts shallower DD |

On non-reporting `IHE`, weekly VIX trend filtering *worsened* max drawdown relative to buy-and-hold (−46.56% vs −38.4%). Repeated offshore income-tax bills compounded losses during sideways markets. On `VHT`, the exact same rule cut max drawdown to −23.59%, nearly half of buy-and-hold's −39.38%. Pairing reporting-fund `VHT` with reporting-fund `GLD` (`vht-gld-healthcare-gold-barbell`) delivered the suite's best return (+9.96%/yr) and best Sharpe (+0.637). Its market beta stayed at +0.25, and drawdown fell 19.4 percentage points versus `ihe-gld-pharma-gold-barbell`.

Even with both legs under UK Capital Gains Tax, static 50/50 `1/N` of `VHT` and `GLD` still beat monthly switching. Static `1/N` delivered +10.30%/yr, +0.711 Sharpe, −27.22% DD, and +0.882 vs +0.730 post-2013 Sharpe. Removing the tax penalty stopped tactical trading from destroying capital, but it did not create alpha.

### Finding 2: Crash protection versus post-2013 opportunity cost (`QQQ` and `SPY`)

`vht-qqq-healthcare-tech-barbell` was the sole strategy to beat its `1/N` benchmark over the full sample (+0.352 vs +0.301 Sharpe). It also achieved the lowest drawdown among all six candidates (−24.29% vs −82.96% for `1/N`). Similarly, `vht-spy-defensive-market-switch` cut drawdown by 17.9 points (−29.89% vs −47.76%) and beat `1/N` before 2013 (+0.779 vs +0.611).

Both advantages reversed after 2013. Out of sample, static `1/N` beat `vht-qqq` (+0.950 vs +0.535) and `vht-spy` (+0.876 vs +0.510) by wide margins. Two mechanics explain the reversal. First, holding cash roughly 20% of the time missed sharp V-shaped rebounds in 2020 and 2023. Second, every rotation into `SPY` (and pre-2024 `QQQ`) re-entered non-reporting offshore tax territory.

### Finding 3: Why intra-healthcare rotation (`IHE`, `IBB`, `LLY`) underperformed

Rotating inside healthcare failed across all three sub-sector pairs:

- **`vht-ihe-broad-vs-pharma-switch`** (+6.55%/yr, +0.433 Sharpe) trailed `1/N` (+10.33%/yr, +0.583 Sharpe) by 378 bps per year. High correlation caused momentum whipsaws, and every switch into `IHE` triggered UK offshore income tax.
- **`vht-ibb-broad-vs-biotech-switch`** (+3.44%/yr, +0.191 Sharpe, rejected) suffered from post-2015 biotech trend reversals plus non-reporting tax drag on `IBB`.
- **`vht-lly-etf-vs-leader-switch`** (+8.52%/yr, +0.338 Sharpe) posted the suite's highest out-of-sample Sharpe (+0.948 after 2013). Both `VHT` and single-stock `LLY` receive UK Capital Gains Tax treatment, and `LLY` surged on GLP-1 demand. Even so, it still trailed static `1/N` (+1.041 OOS Sharpe) and carries survivorship bias from selecting `LLY` after its run.

### Finding 4: The volatility-targeting ceiling and the 5.15-SE reversal trap

Two single-asset timing rules failed outright despite strong statistical motivation in `docs/tickers/VHT.md`:

- **`vht-vix-vol-managed-trend`** (+4.59%/yr, +0.300 Sharpe, DSR 0.921, rejected): `VHT` averaged −0.402% per day in Condition 3 and −0.111% in Condition 4. Still, its unconditional volatility (16.88%) already sits close to the 15% target. Exiting to bills 31.7% of the time gave up 604 bps per year of secular healthcare compounding.
- **`vht-post-drop-reversion`** (+1.29%/yr, −0.126 Sharpe, DSR 0.278, rejected): `VHT`'s −0.067 lag-1 daily autocorrelation is 5.15 standard errors below zero. Waiting for a 3% weekly drop inside a positive 200-day trend left the strategy invested only 3.4% of the time. Signal starvation turned a real daily microstructure property into negative net Sharpe.

## 6. Portfolio implications

The contrast between `VHT` and volatile single stocks (`AAPL`, `TSM`) or tax-trapped narrow ETFs (`IHE`, `IBB`) is clear. High-volatility assets with −80% historical drawdowns reward volatility-managed monthly switches because tail-risk avoidance dominates opportunity cost. `VHT` sits at the opposite pole. Its 400-stock breadth, 16.88% volatility, 0.09% fee, 0.74 beta, and HMRC reporting-fund status already solve the frictions that tactical switches try to patch.

For long-horizon capital, the data point to two grounded conclusions:

1. **Use `VHT` as a static defensive core, not a trading vehicle.** Buy-and-hold `VHT` (+10.63%/yr net benchmark over the 2004–2026 strategy window, +0.613 Sharpe) beat every single-asset timing rule and every intra-healthcare switch.
2. **Pair `VHT` statically with `GLD` when UK tax efficiency matters.** Both funds hold HMRC reporting status and share a 0.042 daily correlation. Equal-weight `1/N` delivered +10.30%/yr, a +0.711 Sharpe ratio, and −27.22% max drawdown, beating every active `vht-*` rule without a single monthly whipsaw.
