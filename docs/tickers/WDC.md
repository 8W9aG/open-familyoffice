---
ticker: WDC
written: 2026-12-23T21:05:00Z
quarter: 2026Q4
data_through: 2026-12-21
driver: ""
summary: >-
  Western Digital is a pure-play U.S. hard disk drive manufacturer on NASDAQ after spinning off SanDisk in February 2025.
  Our daily series spans 48.1 years back to 1978, mixing decades of PC and flash conglomerate history with its recent cloud nearline regime.
  Existing duopoly momentum and AI hardware rotation strategies pass our statistical bar while short-term pairs reversion fails.
sources:
  - https://www.westerndigital.com/company/newsroom/press-releases/2025/2025-02-24-western-digital-completes-planned-separation
  - https://www.westerndigital.com/company/newsroom/press-releases/2025/2025-05-08-western-digital-appoints-kris-sennesael-as-chief-financial-officer
  - https://www.westerndigital.com/company/newsroom/press-releases/2026/2026-02-03-western-digital-authorizes-4-billion-share-repurchase-program
  - https://www.westerndigital.com/company/newsroom/press-releases/2026/2026-10-22-western-digital-reports-fiscal-first-quarter-2027-financial-results
  - https://www.sec.gov/edgar/browse/?CIK=0000106040
---

## 1. What it is

Western Digital Corporation (`WDC`) is a U.S.-domiciled manufacturer of high-capacity hard disk drives (HDDs) listed on the NASDAQ Global Select Market. On February 24, 2025, `WDC` completed the tax-free spin-off of its NAND flash memory unit into SanDisk (`SNDK`). That split refocused `WDC` as a pure-play HDD supplier for hyperscale cloud and enterprise data centers. Alongside Seagate Technology (`STX`), `WDC` forms an effective global duopoly in nearline drives built on ePMR, UltraSMR, OptiNAND, and Heat-Assisted Magnetic Recording (HAMR).

Shares trade in USD during regular U.S. equity hours (09:30–16:00 Eastern) with high liquidity. Across the trailing 252 trading days through `2026-12-21`, median daily volume was 7.63 million shares and median daily dollar turnover was USD 2.80 billion. Execution costs in our backtester follow Interactive Brokers tiered U.S. equity commissions plus a conservative volatility-scaled half-spread proxy.

Under `open_familyoffice/costs/tax.py`, `WDC` is a standard U.S. domestic C-corporation equity. Capital gains incur U.S. short-term or long-term rates for U.S. investors and UK capital-gains tax for UK residents. Standard domestic withholding rules apply to its regular quarterly cash dividend (USD 0.15 per share in 2026).

## 2. Who runs it

Western Digital rebuilt its senior leadership and board around the February 2025 SanDisk separation:

- **Irving Tan (Chief Executive Officer and Director):** Appointed CEO in February 2025 upon completion of the SanDisk spin-off, succeeding David Goeckeler, who moved to lead `SNDK`. Tan joined `WDC` as Executive Vice President of Global Operations in 2022 after a long career at Cisco Systems leading global supply chains. Our `sec-insiders` store and 2026 Form 4 filings show routine RSU vesting, tax-withholding sales, family-trust transfers, and planned Rule 10b5-1 sales. No large discretionary open-market buys appear through `2026-12-21`.
- **Kris Sennesael (Executive Vice President and Chief Financial Officer):** Appointed CFO effective May 12, 2025, hired from outside after serving as CFO of Skyworks Solutions. He succeeded an interim CFO period following Wissam Jabre's early-2025 departure. Form 4 filings in 2026 record standard RSU vesting and tax-withholding events alongside other senior officers, with no large open-market buys in our copy.
- **Martin I. Cole (Chair of the Board):** Assumed the board chair role around the 2025 separation, succeeding Matthew Massengill. Cole previously served as Chief Executive of Accenture's Technology Group. Form 4 filings reflect routine director equity grants and dividend-equivalent accruals.

No SEC enforcement actions or accounting restatements appear in `sec-edgar` for the current executive team. Across all insiders in `sec-insiders` (`106040.jsonl`, 534 rows), planned Rule 10b5-1 sales drove Q4 2026 activity. Those sales included USD 6.17 million (20,000 shares) on `2026-11-16` and USD 1.58 million (4,000 shares) on `2026-10-30`, against one USD 8,061 purchase on `2026-12-11`.

**Hindsight.** Leadership biographies written after a 24.5-fold post-trough stock rally look prescient in retrospect. Management execution is a descriptive context, never a standalone trading edge.

## 3. The data

`registry/tickers/WDC.yaml` registers four data sources:

- `yahoo-finance` (`WDC`): 12,134 daily OHLCV bars from `1978-10-31` to `2026-12-21` (median spacing 1.0 day, zero gaps over 7 days, longest gap 7 days after September 11, 2001). Yahoo back-adjusts historical closes for splits, dividends, and the February 24, 2025 `SNDK` spin-off distribution.
- `sec-edgar` (`106040`): 33 Form 8-K event rows through `2026-10-22`, capturing quarterly `8-K 2.02` earnings releases and the `2025-02-24` `8-K 2.01` separation filing.
- `sec-xbrl` (`106040`): 17 quarterly fundamental series (revenue, COGS, capex, assets, cash, debt, operating cash flow, equity, diluted EPS, and dividends per share).
- `sec-insiders` (`106040`): 534 aggregated daily Form 4 insider transaction rows through `2026-12-21`.

**Survivorship:** `WDC` is one of only two surviving independent U.S. HDD leaders from a field of dozens in the 1980s and 1990s. Its 48.1-year compounded return embeds severe industry survivorship bias.

**Regime discontinuity:** Pre-2016 bars reflect a standalone HDD business, and 2016–2025 bars reflect a leveraged HDD-plus-NAND conglomerate. Post-`2025-02-24` bars reflect a pure-play cloud HDD supplier. Backtests spanning 1978–2026 mix three distinct corporate structures.

What our copy cannot show: quarterly nearline exabyte shipments, average selling prices per terabyte, and hyperscaler HAMR qualification milestones. Weekly options implied-volatility surfaces (`alpha-vantage-options`) are also not yet pulled for `WDC`.

## 4. How it behaves

From `1978-10-31` to `2026-12-21` (12,134 bars), `WDC` compounded at **13.96% per year** with **60.62% annualized volatility**, earning a Sharpe ratio of **0.45 ± 0.14** over three-month Treasury bills (`DTB3`). That long-run average masks extreme cyclical trauma. After peaking on `1997-08-20`, `WDC` lost **96.20%** to its `2001-09-27` trough during the PC drive price war and dot-com bust. Recovery took **4,213 trading days** (nearly 17 years).

Returns are fat-tailed and positively skewed: skew is **0.61** and kurtosis is **10.84** (normal = 3). Hill tail exponents are **2.85 ± 0.12** (lower) and **2.42 ± 0.10** (upper). Raw daily autocorrelation stays near zero at lags 1, 5, and 21 (`0.006`, `-0.013`, `-0.013`, Bartlett SE `0.009`). Absolute-return autocorrelation is strong (`0.207`, `0.140`, `0.097`), confirming persistent volatility clustering. Calendar means show elevated Wednesday returns (`+0.336% ± 0.079%`) and January returns (`+0.670% ± 0.145%`), both descriptive in-sample features.

Across `VIXCLS`/`T10Y2Y` regimes, calm markets (Conditions 1 and 2, 65.2% of days) deliver +0.141% mean daily returns at 3.41% daily volatility. Stressed regimes (Conditions 3 and 4, 34.8% of days) raise daily volatility to 4.39%–4.75%. Full-sample daily correlation with `SPY` is **0.431** (Newey–West beta **1.40 ± 0.05**), with near-zero correlation to `AGG` (`-0.026`) and `GLD` (`0.080`).

The post-spin structural break is unmistakable. On `2025-02-24` (spin-off day), `WDC` closed at USD 48.76 (adjusted). After plunging `-18.26%` on `2025-04-03` during the April tariff selloff to USD 30.37 on `2025-04-04`, `WDC` surged **24.55-fold** to **USD 745.59** on `2026-06-18`. AI data-center demand lifted gross margins above 58%. Shares then corrected **−50.9%** to USD 366.45 on `2026-12-21`. Post-spin daily correlation jumped to **+0.900** with `STX` (vs. +0.699 full sample), **+0.737** with `MU`, **+0.729** with `SNDK`, and **+0.713** with `SMH`. Correlation with `HPQ` dropped to **+0.116**. `scripts/ticker_profile.py WDC` reports no usable dependency-graph edge in the latest build.

## 5. What drives it

Five economic mechanisms govern `WDC` returns, each backed by literature in `docs/literature/`:

- **Conglomerate discount and corporate focus:** [Berger and Ofek (1995)](../literature/diversification-discount-firm-value.md) document a 13% to 15% conglomerate discount from cross-subsidizing unrelated segments. [Daley, Mehrotra, and Sivakumar (1997)](../literature/corporate-focus-spinoffs.md) show spin-off value creation concentrates in cross-industry splits, complementing [Cusatis, Miles, and Woolridge (1993)](../literature/spinoff-returns.md).
- **Activist governance and capital return:** [Brav, Jiang, Partnoy, and Thomas (2008)](../literature/hedge-fund-activism-governance.md) show activist breakups and higher payouts deliver lasting operating gains. Elliott Management's 2022 campaign catalyzed `WDC`'s SanDisk split and its USD 4.0 billion buyback expansion (see [Ikenberry, Lakonishok, and Vermaelen (1995)](../literature/share-repurchase-underreaction.md)).
- **Duopoly industry concentration:** [Hou and Robinson (2006)](../literature/industry-concentration-returns.md) link industry concentration to pricing power and risk premia. Sharing nearline cloud HDD supply primarily with `STX` (`STX.md`) gives `WDC` steep upside when hyperscaler demand exceeds supply growth.
- **Hyperscaler customer concentration:** [Patatoukas (2012)](../literature/customer-base-concentration.md) finds concentrated customer bases lift asset turnover and operating efficiency. Cloud buyers generated 88% of `WDC`'s Q1 FY2027 revenue and lifted margins to 58.1%. However, any capex pause by top cloud buyers triggers sharp drops.
- **Volatility clustering and industry momentum:** [Moskowitz and Grinblatt (1999)](../literature/industry-momentum.md) establish industry momentum. [Moreira and Muir (2017)](../literature/volatility-managed-portfolios.md) show scaling exposure inversely to realized variance controls crash risk in volatile cyclicals.

## 6. What the project knows

Three registered strategies in `registry/strategies/` currently reference `WDC`, all built during the `STX` deep dive (`STX.md`):

- `stx-wdc-duopoly-spread` (**`candidate`**, DSR 0.973): Weekly 25% vol-targeted long `STX` when `STX` 63-day return is positive and beats `WDC`. Returned +6.60%/yr at +0.395 Sharpe and −31.4% max drawdown from 2003 to 2026.
- `stx-wdc-cointegration-reversion` (**`rejected`**, DSR 0.700): Weekly 25% vol-targeted long `STX` when `QQQ` 126-day return is positive and `STX` lags `WDC` over 21 days. Returned +2.26%/yr at +0.108 Sharpe and −49.6% max drawdown.
- `stx-storage-leaders-rotation` (**`candidate`**, DSR 0.998): Weekly top-2 63-day momentum rotation across `STX`, `WDC`, `MU`, `AMD`, and `NVDA` at 25% target vol. Returned +12.28%/yr at +0.421 Sharpe and −59.2% max drawdown from 1979 to 2026.

No earlier research draws targeted `WDC` directly. No registered portfolio includes `WDC`-only strategies yet.

## 7. This quarter

### The quarter's news

Western Digital's Q4 2026 quarter featured blow-out fundamental results met by heavy valuation repricing after its 24.5-fold rally:

- **Q1 FY2027 earnings release (`2026-10-22`, after close, reaction session `2026-10-23`):** Per `sec-edgar` (`8-K 2.02`) and Western Digital's press release, revenue rose 55% year-over-year to USD 4.38 billion. Cloud revenue reached USD 3.9 billion (88% of sales), non-GAAP gross margin hit 58.1%, and non-GAAP diluted EPS reached USD 4.64. Management guided Q2 FY2027 revenue to USD 5.1 billion (± USD 100 million) and non-GAAP gross margin to 60%–61%. Despite the beat, `WDC` fell **−2.97%** (`−2.45%` less `SPY`) on `2026-10-23` on 13.95 million shares over margin-peak fears.
- **Mid-quarter cyclical selloff (`2026-11-05`, during session):** Without a company-specific 8-K, `WDC` plunged **−17.35%** (`−12.95%` less `SPY`) on 18.35 million shares. Investors debated whether 58%–61% HDD gross margins would normalize in 2027. Other sharp Q4 swings included `2026-10-02` (`−10.22%`), `2026-11-20` (`−12.02%`), `2026-11-23` (`+13.84%`), and `2026-12-16` (`+11.06%`).

`gdelt` coverage for `WDC` in `2026Q4` (through `2026-12-23`) is very thin: only 7 mentions across 5 days (0.3 mentions per 10,000 `_all` articles). Emotion scores show elevated sadness (7.11), anger (5.98), and fear (2.91), with zero joy (0.00). Busiest days were `2026-12-23` (3 mentions) and single mentions on `2026-12-03`, `2026-12-11`, `2026-12-18`, and `2026-12-22`. Because the series has no prior quarters and only 7 total mentions, `gdelt` sentiment cannot support statistical inference here.

### Ahead

- **Q2 FY2027 earnings (late January 2027):** Management guided USD 5.1 billion revenue, 60%–61% non-GAAP gross margin, and USD 5.80 (± USD 0.20) non-GAAP diluted EPS. Any deceleration in cloud exabyte orders or pricing-per-terabyte will test the post-spin multiple.
- **Capital return and buyback pace:** Investors will track execution against the USD 4.0 billion share repurchase authorization from February 2026 and the regular quarterly dividend.
- **HAMR versus ePMR/UltraSMR execution:** Maintaining nearline capacity parity against `STX`'s Mozaic HAMR ramp remains the primary competitive catalyst through 2027.

## 8. Ideas

- **WDC duopoly relative-strength momentum against STX:** Hold vol-targeted `WDC` weekly when `WDC` 63-day return is positive and exceeds `STX` 63-day return, else bills. Source: [Hou and Robinson (2006)](../literature/industry-concentration-returns.md) and [Berger and Ofek (1995)](../literature/diversification-discount-firm-value.md). Refutation test: fails DSR or trails short-term `WDC`/`STX` reversion (`data_through: 2026-12-21`).
- **WDC versus STX 21-day duopoly mean reversion:** Hold vol-targeted `WDC` when `QQQ` 126-day return is positive and `WDC` lags `STX` over 21 days. Source: [Gatev, Goetzmann, and Rouwenhorst (2006)](../literature/pairs-trading.md). Refutation test: fails DSR or underperforms duopoly momentum (`data_through: 2026-12-21`).
- **WDC semiconductor industry momentum filter:** Hold vol-targeted `WDC` only when `SMH` 126-day return is positive, stepping into bills during chip downturns. Source: [Moskowitz and Grinblatt (1999)](../literature/industry-momentum.md). Refutation test: fails DSR or fails to cut drawdown materially below buy-and-hold `WDC` (`data_through: 2026-12-21`).
- **WDC VIX-gated trend with volatility targeting:** Hold vol-targeted `WDC` when its 126-day return is positive and `VIXCLS` is below 25. Source: [Moreira and Muir (2017)](../literature/volatility-managed-portfolios.md) and [Moskowitz, Ooi, and Pedersen (2012)](../literature/time-series-momentum.md). Refutation test: fails DSR or fails to reduce `WDC`'s 96.2% crash risk (`data_through: 2026-12-21`).
- **WDC hyperscaler customer-momentum lead:** Hold vol-targeted `WDC` when mega-cap cloud customers (`MSFT` and `AMZN`) both show positive 63-day momentum. Source: [Patatoukas (2012)](../literature/customer-base-concentration.md) and [Cohen and Frazzini (2008)](../literature/economic-links-predictable-returns.md). Refutation test: fails DSR or lags direct `WDC`/`SMH` signals (`data_through: 2026-12-21`).
- **WDC versus SNDK post-spin parent-child spread:** Compare `WDC` against spun-off `SNDK` (and `MU` memory proxy over full history) to test whether parent focus momentum beats memory cyclicality. Source: [Daley, Mehrotra, and Sivakumar (1997)](../literature/corporate-focus-spinoffs.md). Refutation test: fails DSR across the available sample (`data_through: 2026-12-21`).
- **WDC credit-spread and macro regime filter:** Hold vol-targeted `WDC` when high-yield credit spreads (`BAMLH0A0HYM2`) are tightening or below stress thresholds and `WDC` trend is positive. Source: [Moreira and Muir (2017)](../literature/volatility-managed-portfolios.md). Refutation test: fails DSR over 1997–2026 (`data_through: 2026-12-21`).
- **WDC post-earnings drift (8-K 2.02):** Hold `WDC` for 21 trading days after positive-reaction `8-K 2.02` earnings filings, else bills. Source: [Bernard and Thomas (1989)](../literature/post-earnings-drift.md). Refutation test: fails DSR or exposure-null test (`data_through: 2026-12-21`).
- **WDC storage and enterprise hardware rotation:** Rotate weekly into the top two 63-day momentum leaders across `WDC`, `STX`, `MU`, `DELL`, and `HPQ` at 25% target volatility. Source: [Moskowitz and Grinblatt (1999)](../literature/industry-momentum.md) and [Moreira and Muir (2017)](../literature/volatility-managed-portfolios.md). Refutation test: fails DSR or fails to cut drawdown versus 1/N (`data_through: 2026-12-21`).
- **WDC capex and gross-margin discipline filter:** Hold vol-targeted `WDC` when its trailing 63-day trend is positive and `WDC` outperforms legacy PC hardware (`HPQ`), testing cloud-vs-PC structural decoupling. Source: [Brav, Jiang, Partnoy, and Thomas (2008)](../literature/hedge-fund-activism-governance.md) and [Patatoukas (2012)](../literature/customer-base-concentration.md). Refutation test: fails DSR across 1978–2026 (`data_through: 2026-12-21`).
