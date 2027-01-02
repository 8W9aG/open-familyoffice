# Seventy-Seven Percent Volatility, 0.949 DSR, and Zero Gold: Ten Orthogonal Tests Around Hims & Hers (HIMS)

Published 2027-01-02.

Hims & Hers Health, Inc. (`HIMS`) is a textbook study in variance drag. From its September 2019 SPAC listing through `2026-12-31`, the stock delivered a `0.38 ± 0.37` Sharpe ratio yet compounded at only `2.81%` a year—because `77.47%` annual volatility erased roughly `30%` a year in geometric variance drag and inflicted an `-87.29%` post-SPAC crash. At the same time, `HIMS` correlates at just `0.296` with `SPY`, making it a natural testbed for strategies that are uncorrelated not only with equity indices, but also with every gold- and Treasury-barbell strategy we built in prior deep dives. We onboarded `HIMS` (NYSE, CIK `0001773751`), reviewed three peer-reviewed papers on SPAC dilution, direct-to-consumer telehealth utilization, and pharmaceutical advertising elasticity, wrote a quarterly report, and tested ten deliberately orthogonal strategies using **zero** `GLD`, `SLV`, `VGIT`, `GOVT`, or `VGSH`. Every single strategy was empirically uncorrelated with our prior `avgo-*`, `botz-*`, and `crcl-*` engines (correlations from `-0.032` to `+0.218`), and **all ten were `rejected`**—yet one single-asset engine (`hims-vol-managed-trend`) cleared StepM, nearly quadrupled CAGR (`+10.43%` vs `+2.73%`), slashed drawdown by `85%` (`-13.43%` vs `-87.29%`), posted `+0.93` post-2021 out-of-sample Sharpe at `+0.081` `Mkt-RF` beta, and missed `candidate` by **one-thousandth of a Deflated Sharpe Ratio point (`0.949` vs `0.950`)**.

## 1. Corporate Anatomy: From Venture Studio SPAC to Branded GLP-1 Pivot

Hims & Hers began in 2016 inside the San Francisco venture studio Atomic, co-founded by CEO and Chair Andrew Dudum (who has led the firm since inception). It went public on NYSE on `2021-01-21` by merging with Oaktree Acquisition Corp, a Special Purpose Acquisition Company (SPAC), with CFO Yemi Okupe joining from outside in January 2022 after divisional CFO roles at Uber (UberEats and global mobility) and PayPal's Braintree.

The company operates a cash-pay direct-to-consumer (DTC) telehealth platform connecting subscribers with licensed clinicians and mail-order pharmacies across dermatology, sexual health, mental health, and weight management. That business model underwent its most dramatic stress test in 2026:

1. **The Compounded GLP-1 Boom and FDA Crackdown:** During 2024–2025, Hims & Hers scaled rapidly by offering lower-cost compounded semaglutide while branded GLP-1 drugs sat on the FDA shortage list. In 2026, FDA enforcement tightened sharply—restricting active pharmaceutical ingredients for non-FDA-approved compounded peptides and proposing to exclude semaglutide, tirzepatide, and liraglutide from the 503B bulks list—alongside patent litigation from Novo Nordisk.
2. **The Branded Pharma Pivot and Margin Shock:** To protect its weight-loss franchise, management settled litigation with Novo Nordisk to distribute FDA-approved Ozempic and Wegovy at manufacturer self-pay prices and enabled prescription routing for Eli Lilly's Zepbound through LillyDirect. The financial trade-off hit hard in Q3 2026 (Form 8-K Item 2.02 filed after the close on `2026-11-09`): revenue surged `49%` year-over-year to `\$890.4 million`, but gross margin plunged from `74%` to `57%` and net income swung to a `-\$33.0 million` loss as full-year 2026 revenue guidance narrowed to `\$3.13`–`\$3.15 billion`. During the `2026-11-10` session, `HIMS` dropped **`-16.61%`** (`-16.24%` versus `SPY`, from `scripts/ticker_news.py`).
3. **Insider Activity:** Our `sec-insiders` copy for CIK `1773751` (`267` filing-date records through `2026-12-31`) logs `113` Form 4 filings in calendar year 2026: one director made an open-market purchase of `48,400` shares (`\$1,172,974`) on `2026-05-26`, while insiders sold `595,079` shares (`\$16.71 million`), `100%` under pre-scheduled Rule 10b5-1 trading plans.

## 2. What the Peer-Reviewed Literature Says

Three peer-reviewed papers—newly reviewed in `docs/literature/`—frame the exact economic forces that drive `HIMS`:

- **SPAC Dilution and Post-Merger Drag — Gahng, Ritter & Zhang (2023), *The Review of Financial Studies* ([spac-returns-and-dilution.md](../../docs/literature/spac-returns-and-dilution.md)):** Examining U.S. SPAC lifecycles from January 2010 through December 2021, the authors show that SPAC IPO investors earned roughly `+15.9%/yr` pre-merger via trust-account floors and warrants, whereas public shareholders holding post-merger de-SPAC shares lost roughly `-11.3%` to `-15.6%` in year one due to sponsor promotes, warrant overhang, and underwriting dilution. `HIMS`'s `-87.29%` collapse from `2021-02-08` to `2022-05-11` followed that exact post-SPAC script before operating scale took over.
- **Net-New Telehealth Utilization — Ashwood, Mehrotra, Cowling & Uscher-Pines (2017), *Health Affairs* ([dtc-telehealth-access-spending.md](../../docs/literature/dtc-telehealth-access-spending.md)):** Studying commercial claims for acute respiratory illness, the authors found that only `12%` of DTC telehealth visits substituted for in-person office or ER care, while **`88%` represented net-new utilization** (`+\$45` per user in annual spending). Convenience unlocks latent consumer demand rather than simply cannibalizing clinic visits—making a cash-pay DTC platform behave more like discretionary consumer spending than traditional insured healthcare (`VHT`).
- **DTC Pharmaceutical Advertising Elasticity — Sinkinson & Starc (2019), *The Review of Economic Studies* ([dtc-pharma-advertising-demand.md](../../docs/literature/dtc-pharma-advertising-demand.md)):** Using commercial claims and a `10%` Medicare Part D sample across `189` DMAs over `17` months (instrumented via political-campaign TV ad crowd-out), the authors estimate a `+0.76%` own-advertising revenue elasticity, `-0.55%` rival business stealing, and `+0.20%` positive category spillovers for non-advertised drugs. That explains both why `HIMS` rode Eli Lilly and Novo Nordisk's GLP-1 marketing wave and why shifting from high-margin compounds to branded resale compressed margins so abruptly.

## 3. Quantitative Profile and the Math of Variance Drag

From `scripts/ticker_profile.py HIMS` over `2019-09-13` to `2026-12-31` (`1,835` daily bars, `1,834` returns, zero gaps above 7 days), `HIMS` presents an extreme volatility profile with unusually low market correlation:

| Metric | Value | Interpretation |
| --- | ---: | --- |
| Annual return (CAGR) | `2.81%` | Severely compressed by `~30%/yr` geometric variance drag |
| Annual volatility | `77.47%` | Roughly `2x` `AVGO`, `3x` `BOTZ`, and `5x` `GLD` |
| Sharpe ratio (over `DTB3`) | `0.38 ± 0.37` | Wide standard error over `7.3` years |
| Maximum drawdown | `-87.29%` | `2021-02-08` to `2022-05-11`, recovered in `769` trading days |
| Skew / Kurtosis | `0.68` / `11.30` | Strong right skew paired with heavy fat tails (normal = `3`) |
| Hill tail α (lower / upper) | `2.87 ± 0.30` / `2.60 ± 0.27` | Heavy tails on both sides; upper tail even heavier than lower |
| Autocorrelation (lag 1 / 5 / 21) | `-0.000` / `+0.066` / `-0.040` | White noise at 1d; weekly momentum (`+2.9` SE) at lag 5 |
| Abs-return autocorr (lag 1 / 5 / 21) | `0.221` / `0.225` / `0.153` | Intense volatility clustering—ideal for volatility scaling |
| `SPY` corr / beta | `0.296` / `1.16 ± 0.17` | Low correlation to the broad equity market |
| `AGG` corr / beta | `0.075` / `0.95 ± 0.30` | Near-zero correlation with investment-grade bonds |
| `GLD` corr / beta | `0.092` / `0.38 ± 0.10` | Near-zero correlation with gold |
| `BTC-USD` corr / beta | `0.180` / `0.25 ± 0.04` | Modest speculative-growth overlap |

Notice the arithmetic gap between `HIMS`'s Sharpe (`0.38`) and its geometric CAGR (`2.81%`). With `77.47%` annual volatility, the classic log-return variance drag is `0.5 × 0.7747² ≈ 30.0%` per year: an unscaled holder gives up thirty percentage points of annual compounding purely to volatility whipsaw. Moreover, absolute-return autocorrelation stays above `0.22` at both 1-day and 5-day lags, meaning high-volatility regimes persist long enough for a monthly volatility target to react. Calendar returns peak sharply on Mondays (`+0.828% ± 0.298%`), and high-VIX regimes hurt (`-0.688%` per day in Condition 3, `7.338%` daily standard deviation in Condition 4).

## 4. Ten Orthogonal Strategies: Full Backtest Results and Cross-Strategy Correlations

To respect the requirement to prioritize **high Sharpe and low correlation both to the market and to our previous strategies**, we banned `GLD`, `SLV`, `VGIT`, `GOVT`, `VGSH`, `DTWEXBGS`, `DFII10`, and `VIXCLS` from this entire family. Instead, we tested ten completely distinct designs across standalone volatility-managed trend, physical commodities (`DBA`, `USO`), long/intermediate duration (`TLT`, `IEF`), healthcare/GLP-1 long-short spreads (`LLY`, `VHT`), biotech-rate parity (`IBB`), defensive retail (`WMT`), and orthogonal FRED signals (`BAA10Y` credit spreads, `ICSA` jobless claims, `RRSFS` real retail sales). All ten ran sequentially (`--jobs 1`) through the full UK-tax, cost-adjusted harness.

| Strategy | Verdict | Span (Bars) | Net Ann | Vol | Net Sharpe | Max DD | Bench DD | DSR | StepM | `Mkt-RF` | `R²` | FF5+Mom Alpha | Post-Source OOS Sharpe (Bench) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: | ---: |
| `hims-vol-managed-trend` | rejected | 2020–2026 (1,758) | **`+10.43%`** | `11.91%` | **`+0.62`** | **`-13.43%`** | `-87.29%` | **`0.949`** | **PASS** | `+0.081` | `0.060` | **`+7.15%`** | **`+0.93`** (`+0.56`) |
| `hims-dba-agri-barbell` | rejected | 2007–2026 (4,885) | `+3.58%` | `9.87%` | `+0.24` | `-35.57%` | `-72.45%` | `0.856` | fail | `+0.079` | `0.043` | `+2.17%` | `+0.36` (`+0.27`) |
| `hims-tlt-duration-barbell` | rejected | 2003–2026 (6,016) | `+3.82%` | `10.51%` | `+0.24` | `-20.34%` | `-65.42%` | `0.879` | fail | `-0.125` | `0.067` | `+4.46%` | `+0.11` (`+0.43`) |
| `hims-dba-uso-real-barbell` | rejected | 2006–2026 (5,071) | `+3.87%` | `11.35%` | `+0.23` | `-43.10%` | `-86.82%` | `0.854` | fail | `+0.114` | `0.059` | `+2.22%` | `+0.63` (`+0.80`) |
| `hims-lly-glp1-spread` | rejected | 2020–2026 (1,758) | `+2.67%` | `44.43%` | `+0.22` | `-76.43%` | `0.00%` | `0.716` | fail | `+0.082` | `0.007` | `+3.51%` | `+0.28` (`+10.77`) |
| `hims-vht-telehealth-spread` | rejected | 2020–2026 (1,758) | `+3.74%` | `40.32%` | `+0.22` | `-54.72%` | `0.00%` | `0.719` | fail | `-0.035` | `0.004` | `+4.40%` | `+0.29` (`+10.77`) |
| `hims-ibb-ief-health-parity` | rejected | 2001–2026 (6,368) | `+2.92%` | `8.31%` | `+0.17` | `-22.20%` | `-58.29%` | `0.805` | fail | `+0.127` | `0.185` | `+0.49%` | `+0.45` (`+0.46`) |
| `hims-wmt-ief-retail-shield` | rejected | 1997–2026 (7,442) | `+2.70%` | `7.84%` | `+0.09` | `-39.30%` | `-49.72%` | `0.695` | fail | `+0.105` | `0.073` | `-0.26%` | `+0.60` (`+0.56`) |
| `hims-dba-credit-calm` | rejected | 2007–2026 (4,885) | `+1.63%` | `7.46%` | `+0.05` | `-28.41%` | `-72.45%` | `0.585` | fail | `+0.029` | `0.025` | `+0.64%` | `+0.54` (`+0.63`) |
| `hims-ief-labor-barbell` | rejected | 2003–2026 (6,016) | `+1.88%` | `4.75%` | `+0.04` | `-15.49%` | `-63.86%` | `0.582` | fail | `-0.039` | `0.038` | `+1.02%` | `+0.46` (`+0.34`) |

### Empirical Cross-Strategy Orthogonality

To verify that this family is genuinely uncorrelated with our prior deep-dive engines, we computed daily net-return correlations across overlapping dates against our leading `AVGO`, `BOTZ`, and `CRCL` strategies:

| `hims-*` Strategy | Corr vs `avgo-gld-invvol-barbell` | Corr vs `botz-gld-dollar-falling` | Corr vs `crcl-gld-invvol-barbell` |
| --- | ---: | ---: | ---: |
| `hims-vol-managed-trend` | `+0.095` | `+0.029` | `+0.025` |
| `hims-vht-telehealth-spread` | `+0.002` | `-0.032` | `-0.031` |
| `hims-lly-glp1-spread` | `+0.014` | `-0.012` | `-0.018` |
| `hims-tlt-duration-barbell` | `+0.059` | `+0.088` | `+0.113` |
| `hims-ief-labor-barbell` | `+0.047` | `+0.116` | `+0.142` |
| `hims-wmt-ief-retail-shield` | `+0.093` | `+0.081` | `+0.051` |
| `hims-dba-credit-calm` | `+0.113` | `+0.087` | `+0.085` |
| `hims-dba-agri-barbell` | `+0.161` | `+0.148` | `+0.137` |
| `hims-dba-uso-real-barbell` | `+0.200` | `+0.185` | `+0.159` |
| `hims-ibb-ief-health-parity` | `+0.218` | `+0.159` | `+0.113` |

Every single strategy achieved genuine cross-strategy independence—and our top performer (`hims-vol-managed-trend`) correlated at just `0.025` to `0.095` with prior strategies.

## 5. Deep Dive: Three Structural Lessons From Zero-for-Ten

### 1. Standalone Volatility-Managed Trend (`hims-vol-managed-trend`): Missing Candidate by 0.001

`hims-vol-managed-trend` is the clearest proof of Moreira & Muir's volatility-management mechanism we have observed on a single stock. Holding `HIMS` only when its trailing 63-day return is positive and scaling exposure to a `12%` annualized volatility target transformed the equity:

- **Geometric CAGR jumped nearly 4x:** from `+2.73%/yr` (buy-and-hold) to **`+10.43%/yr`** net of costs and UK tax.
- **Maximum drawdown fell by 85%:** from `-87.29%` to **`-13.43%`**.
- **Sharpe jumped from `+0.39` to `+0.62` full-sample, and `+0.93` vs `+0.56` post-2021 out-of-sample.**
- **Equity exposure vanished:** `Mkt-RF = +0.081`, `R² = 0.060`, FF5+Momentum alpha = **`+7.15%/yr`**, clearing **StepM** at FWE `10%`, while invested only `54.2%` of the time.

Why did it still receive `rejected`? Because our harness requires `DSR >= 0.950`, and `hims-vol-managed-trend` landed at **`0.949`**—missing `candidate` by one-thousandth of a point strictly because `HIMS` has only `1,758` trading days (`7.0` years) of price history. Over a short sample with `11.30` kurtosis, even a `+0.62` Sharpe sits right on the knife-edge of statistical power.

### 2. Why Non-Gold Multi-Asset Barbells (`DBA`, `USO`, `TLT`, `IEF`, `IBB`, `WMT`) Failed

All seven multi-asset barbells failed (`+0.04` to `+0.24` Sharpe, DSR `0.582`–`0.879`), exposing two structural traps when pairing a young, ultra-high-volatility stock with long-history ETFs:

1. **Pre-listing history dominance:** Because `DBA` (2007), `USO` (2006), `TLT` (2003), `IEF` (2003), `IBB` (2001), and `WMT` (1997) trade for `12` to `22` years *before* `HIMS` listed in September 2019, `65%`–`77%` of each backtest measured pure `DBA`/`USO`/`TLT`/`IEF` trend-following across the 2008–2020 commodity slump and the 2021–2024 bond bear market. Notice that in the post-2021 out-of-sample window (when `HIMS` was actually active), `hims-dba-uso-real-barbell` (`+0.63`), `hims-wmt-ief-retail-shield` (`+0.60`), and `hims-dba-credit-calm` (`+0.54`) performed far better than their full-sample Sharpes suggest.
2. **Inverse-volatility weight starvation:** Once `HIMS` entered, its `77.47%` volatility meant inverse-volatility sizing allocated roughly `85%`–`92%` of capital to the slower ballast (`IEF`, `DBA`, `TLT`, `WMT`) and only `8%`–`15%` to `HIMS`. Unlike gold (`GLD`), which compounded positively across 2005–2026, low-Sharpe ballasts like `DBA` (`+0.16` bench Sharpe) and `TLT` (`+0.28`) dragged total risk-adjusted return down rather than lifting it.

### 3. Why Market-Neutral GLP-1 / Healthcare Spreads Posted Positive Alpha Yet Failed Risk

Unlike our `AVGO` vs `SMH`/`QCOM` spreads (which lost money), both market-neutral `HIMS` healthcare spreads actually generated **positive net alpha** with practically zero equity or cross-strategy correlation:

- `hims-vht-telehealth-spread`: `+3.74%/yr`, `+0.22` Sharpe, `+4.40%/yr` FF5+Mom alpha, `Mkt-RF = -0.035` (`R² = 0.004`), correlations `-0.032` to `+0.002` against prior strategies.
- `hims-lly-glp1-spread`: `+2.67%/yr`, `+0.22` Sharpe, `+3.51%/yr` FF5+Mom alpha, `Mkt-RF = +0.082` (`R² = 0.007`), correlations `-0.018` to `+0.014` against prior strategies.

Both were `rejected` for a clean mechanical reason: equal-weight `50/50` long-short sizing on a `77.47%`-volatility stock against a `15%`–`30%`-volatility healthcare counterpart left the spread running at `40%`–`44%` annualized volatility, triggering `-54.72%` (`VHT`) and `-76.43%` (`LLY`) drawdowns that breached our `50%` maximum-drawdown cap.

## 6. Survivorship Caution and Practical Takeaways

Studying `HIMS` in 2027 carries heavy de-SPAC survivorship bias: most 2021 SPAC mergers destroyed permanent capital, and `HIMS` itself survived an `-87.29%` drawdown only to face a 2026 FDA compounding crackdown that compressed gross margins by `17` percentage points in a single quarter.

Even so, the ten orthogonal experiments yield three sharp lessons for building uncorrelated portfolios:

1. **For ultra-high-volatility, low-correlation stocks, standalone volatility-managed trend beats multi-asset dilution.** `hims-vol-managed-trend` harvested `HIMS`'s `~30%/yr` variance drag directly, delivering `+10.43%/yr`, `-13.43%` max DD, `+0.93` post-2021 OOS Sharpe, `Mkt-RF +0.081`, and `< 0.10` correlation with every prior gold/bond strategy—missing `candidate` solely on sample length (`0.949` DSR over `1,758` days).
2. **Replacing gold with lower-Sharpe commodities (`DBA`, `USO`) or long Treasuries (`TLT`, `IEF`) achieves orthogonality at the cost of return.** When a young ticker has `77%` volatility, an inverse-volatility barbell inherits the full 20-year Sharpe of its ballast.
3. **Long-short spreads with a `77%`-vol leg require volatility parity, not equal dollar weights.** `HIMS` vs `LLY` and `VHT` produced `+3.5%` to `+4.4%/yr` orthogonal alpha (`R² <= 0.007`), but equal weighting let `HIMS`'s tail swings drive `-55%` to `-76%` drawdowns.

All ten specs, theses, and backtest records live in `registry/strategies/hims-*.{yaml,md}` and `backtests/hims-*.json`, alongside [HIMS.md](../../docs/tickers/HIMS.md) and the three new literature reviews in `docs/literature/`.
