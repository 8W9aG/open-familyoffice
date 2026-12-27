# The Top-Quartile Cut: Twenty Years of Vanguard Dividend Appreciation (VIG), Ten Systematic Tests, and Why Gold Beat Treasuries

Vanguard Dividend Appreciation ETF (`VIG`) looks like a dividend fund on the label, yet it yields only `1.56%`, correlates `0.959` with the S&P 500, and holds mega-cap technology and financials at the top of its book. Across `5,196` trading days from `2006-05-02` through `2026-12-24`, `VIG` compounded at `10.16%` a year with `16.90%` volatility (`0.55 ± 0.22` Sharpe over three-month Treasury bills), a `0.84 ± 0.01` beta to `SPY`, and a `46.80%` maximum drawdown during the global financial crisis that recovered in `709` trading days. When we tested ten systematic strategies built around `VIG` — spanning VIX gating, yield-curve timing, falling-rate filters, daily pullback reversion, dividend-factor duels, growth rotation, and cross-asset barbells — six finished as `candidate` strategies and four were `rejected`. Two strategies passed the StepM family-wise alpha test (`vig-gld-quality-gold-barbell` and `vig-qqq-defensive-growth-switch`), and one (`vig-gld-quality-gold-barbell`, `+10.18%/yr`, `+0.729` Sharpe, `-18.39%` max drawdown, `+6.12% ± 2.39%` Fama-French five-factor plus momentum alpha) qualified for the shared pool (`null p = 0.032`). By contrast, short-term pullback trading died on `106%` cost drag despite `VIG`'s `-0.116` lag-1 autocorrelation, intra-dividend duels against `SCHD` and `SPYD` whipsawed into rejection, and pairing `VIG` with long Treasuries (`TLT`) failed after the post-2022 inflation regime broke bond diversification.

## 1. Anatomy of the Index and the Top-Quartile Cut

`VIG` launched on NYSE Arca on April 21, 2006 (`CUSIP 921908844`, `ISIN US9219088443`) and charges a `0.04%` annual expense ratio across roughly `\$115B` to `\$127B` in net assets and `335` to `340` holdings. Over the 252 sessions ending `2026-12-24`, median daily volume was `1.16M` shares (`\$267.04M`) with a `0.01%` (`1` bp) 30-day median bid-ask spread. Four quarterly distributions in 2026 (`\$0.833` on March 27, `\$0.999` on June 26, `\$0.930` on September 28, and `\$1.069` on December 21) totaled `\$3.831` per share, or a `1.56%` trailing yield against the `\$245.15` close.

Two structural details separate `VIG` from conventional income funds and matter directly for quantitative research:

- **The September 20, 2021 benchmark switch.** For its first fifteen years, `VIG` tracked the Nasdaq US Dividend Achievers Select Index. On `2021-09-20`, Vanguard migrated the fund to the S&P U.S. Dividend Growers Index. Any full-sample backtest from 2006 stitches two index methodologies together under one ticker.
- **The top-25% yield exclusion.** The S&P U.S. Dividend Growers Index requires at least ten consecutive years of rising regular annual dividend payments, excludes REITs, caps single stocks at `4%` at the annual March reconstitution, and **removes the top 25% highest-yielding eligible companies** at initial selection (existing holdings exit if their yield climbs into the top `15%`). That single cut prevents distressed "yield traps" from entering the index and keeps `VIG` tilted toward profitable, cash-rich compounders rather than levered bond proxies.

Tax structure adds a third edge for UK-domiciled investors. Under `open_familyoffice/offshore_funds/__init__.py`, `VIG` (`US9219088443`) has held HMRC approved offshore reporting-fund status since `2011-02-01` (`V0018-0002`), meaning realized gains on holdings opened on or after that date are taxed as capital gains rather than offshore income gains. Neither `SCHD`, `SPYD`, `SPY`, nor `TLT` appears on HMRC's approved list, whereas both `GLD` (since `2011-10-01`) and `QQQ` (since `2024-10-01`) do.

## 2. Academic Foundations: Why Dividend Growth Is a Quality Screen

Three foundational corporate-finance papers — reviewed in `docs/literature/` alongside existing quality and dividend-clientele studies — explain why `VIG` behaves like a low-beta quality core fund rather than a bond substitute:

1. **Partial adjustment and permanent earnings ([Lintner, 1956](../../docs/literature/dividend-partial-adjustment-lintner.md)).** Interviewing executives at 28 U.S. industrial firms and modeling aggregate payouts over 1918–1951, Lintner showed that boards anchor on the existing dividend rate, adjust only partially toward a target payout ratio, and refuse to raise dividends unless they expect higher earnings to endure. Requiring ten consecutive annual increases therefore acts as a decade-long managerial attestation of earnings durability.
2. **Dividend increases and future profitability ([Nissim & Ziv, 2001](../../docs/literature/dividend-changes-future-profitability.md)).** Analyzing non-financial, non-utility U.S. dividend payers over 1963–1998, Nissim and Ziv found that regular dividend increases predict higher future earnings over the subsequent two years even after controlling for past earnings, accruals, and market returns. Dividend growth thus proxies for the gross profitability ([Novy-Marx, 2013](../../docs/literature/gross-profitability-premium.md)) and quality-minus-junk ([Asness, Frazzini & Pedersen, 2019](../../docs/literature/quality-minus-junk.md)) factors without relying on explicit accounting ratios.
3. **Who smooths dividends — and who does not ([Leary & Michaely, 2011](../../docs/literature/determinants-of-dividend-smoothing.md)).** Measuring firm-level speed of adjustment over an 80-year U.S. sample, Leary and Michaely showed that dividend smoothing is highest among mature, cash-rich, financially unconstrained firms with lower earnings and return volatility, and lowest among constrained, volatile payers. Pairing a ten-year growth streak with `VIG`'s top-quartile yield cut isolates the unconstrained smoothers while avoiding the rate-sensitive, yield-chasing duration risk documented in [Jiang & Sun (2020)](../../docs/literature/reaching-for-dividends.md).

## 3. Twenty Years of Behavior and Q4 2026 Stress Tests

The `scripts/ticker_profile.py VIG` numbers block (`2006-05-02` to `2026-12-24`, `5,196` bars, zero gaps longer than five days) reveals four quantitative traits that directly shaped our ten strategy designs:

- **Defensive large-cap compounding.** `VIG` delivered `10.16%/yr` at `16.90%` volatility (`0.55 ± 0.22` Sharpe), with a `0.959` correlation and `0.84 ± 0.01` Newey-West beta to `SPY`. Its `-46.80%` GFC drawdown (`2007-10-09` to `2009-03-09`) was roughly eight percentage points shallower than `SPY`'s and recovered in `709` trading days.
- **Strong negative lag-1 autocorrelation and heavy tails.** Daily returns have mild negative skew (`-0.13`), heavy kurtosis (`15.31`), and symmetric Hill tail exponents (`2.31 ± 0.14` lower, `2.41 ± 0.15` upper). Lag-1 raw autocorrelation is **`-0.116`** against a Bartlett IID standard error of `0.014` (more than eight standard errors below zero), alongside strong volatility clustering (absolute-return autocorrelations of `0.332` at lag 1, `0.362` at lag 5, and `0.205` at lag 21).
- **Sharp macro-regime separation.** Conditioned on `VIXCLS` and `T10Y2Y`, `VIG` earned `+0.084% ± 0.015%` per day (`0.723%` daily std) in Condition 1 (`43.3%` of days) and `+0.045% ± 0.021%` (`1.026%` std) in Condition 2 (`46.7%`). In high-volatility Conditions 3 (`1.8%`, `n = 93`) and 4 (`8.3%`, `n = 430`), daily means flipped negative (`-0.394% ± 0.214%` and `-0.077% ± 0.097%`) while volatility doubled above `2.0%`.
- **Cross-asset correlations.** Daily correlations sit at `+0.930` with `SCHD`, `+0.873` with `IWM`, `+0.847` with `QQQ`, `+0.846` with `VHT`, `+0.835` with `VGT`, and `+0.820` with `SPYD`, but drop to `+0.066` with `GLD`, `-0.012` with `AGG`, `-0.279` with `IEF`, and `-0.297` with `TLT`.

Q4 2026 provided a live laboratory for `VIG`'s defensive beta. Through `2026-12-24`, `VIG` finished up `12.90%` year to date (`+5.07%` in Q4) at `\$245.15` (`-2.99%` below its all-time total-return high). During the `2026-11-05` AI-capex and post-midterm selloff, `VIG` fell `-3.34%` but outperformed `SPY` by **`+1.07%`**. On `2026-12-10`, the session after the Federal Reserve's hawkish 25 bps rate hike to `4.00%–4.25%`, `VIG` fell `-2.52%` while beating `SPY` by **`+0.42%`**. On `2026-12-21` (its `\$1.069` Q4 ex-dividend session), total return was `+0.23%` (`-0.33%` less `SPY`).

## 4. Ten Systematic Tests on VIG

We built ten rules covering four distinct families: single-ticker macro/volatility filters (`vig-vix-calm-quality-trend`, `vig-yield-curve-regime-trend`, `vig-rate-regime-duration-filter`), single-ticker short-horizon mean reversion (`vig-short-term-pullback-trend`), equity and dividend-factor dual-momentum duels (`vig-qqq-defensive-growth-switch`, `vig-spy-quality-core-duel`, `vig-schd-dividend-factor-duel`, `vig-spyd-growth-vs-yield-duel`), and cross-asset barbells (`vig-gld-quality-gold-barbell`, `vig-tlt-quality-treasury-barbell`). Every strategy ran through the full `open-familyoffice` harness with spreads, UK offshore-fund tax rules, idle cash earning `DTB3`, look-ahead oracle checks, Deflated Sharpe Ratio (DSR), StepM alpha testing, and shared-pool screening.

| Strategy | Verdict | Span (bars) | Net Return | Vol | Net Sharpe | Bench Sharpe | Max DD (Bench) | DSR | StepM | Pool |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: |
| `vig-gld-quality-gold-barbell` | **candidate** | 2005–2026 (5,340) | **+10.18%** | 12.16% | **+0.729** | +0.758 | **-18.39%** (-28.08%) | **1.000** | **Pass** | **Yes** |
| `vig-spy-quality-core-duel` | **candidate** | 1993–2026 (8,322) | +7.40% | 12.59% | +0.469 | +0.533 | -31.97% (-51.47%) | 0.996 | Fail | No |
| `vig-qqq-defensive-growth-switch` | **candidate** | 2000–2026 (6,785) | +7.02% | 13.74% | **+0.448** | +0.294 | **-24.29%** (-82.96%) | **0.990** | **Pass** | No |
| `vig-yield-curve-regime-trend` | **candidate** | 2006–2026 (5,064) | +5.25% | 9.04% | +0.442 | +0.603 | -20.44% (-47.01%) | 0.976 | Fail | No |
| `vig-vix-calm-quality-trend` | **candidate** | 2006–2026 (5,064) | +5.03% | 9.23% | +0.414 | +0.603 | **-18.52%** (-47.01%) | 0.968 | Fail | No |
| `vig-rate-regime-duration-filter` | **candidate** | 2006–2026 (5,064) | +3.90% | 6.67% | +0.371 | +0.603 | -27.52% (-47.01%) | 0.952 | Fail | No |
| `vig-schd-dividend-factor-duel` | rejected | 2007–2026 (4,987) | +4.38% | 12.70% | +0.310 | +0.609 | -32.15% (-47.01%) | 0.916 | Fail | No |
| `vig-spyd-growth-vs-yield-duel` | rejected | 2007–2026 (4,987) | +3.75% | 12.96% | +0.253 | +0.518 | -31.72% (-47.01%) | 0.870 | Fail | No |
| `vig-tlt-quality-treasury-barbell` | rejected | 2003–2026 (5,930) | +3.59% | 11.28% | +0.216 | +0.460 | -23.28% (-26.99%) | 0.852 | Fail | No |
| `vig-short-term-pullback-trend` | rejected | 2007–2026 (4,994) | -0.56% | 7.65% | -0.250 | +0.595 | -38.24% (-47.01%) | 0.133 | Fail | No |

### 4.1 The Clear Winner: Why `VIG` + `GLD` Qualified for the Shared Pool

`vig-gld-quality-gold-barbell` rotated monthly into whichever of `VIG` or `GLD` led over 126 trading days whenever its 200-day return was positive, scaled to a `12%` annualized volatility target (otherwise holding `DTB3`). Across `5,340` bars (`2005-10-04` to `2026-12-24`), it compounded at **`+10.18%/yr`** with `12.16%` volatility, a **`+0.729`** net Sharpe ratio, and a **`-18.39%`** maximum drawdown — cutting the `1/N` benchmark's `-28.08%` drawdown by nearly ten percentage points while capturing `93.5%` of its annual return.

Its factor decomposition explains why it passed StepM and qualified for the shared pool (`null p = 0.032`, `4,908` in-market periods, in-market PSR `1.000`): against the Fama-French five-factor plus momentum model, it generated **`+6.12% ± 2.39%`** annualized alpha (`+6.42% ± 2.40%` Carhart) with only **`0.21`** market beta (`R² = 0.119`) and a `7%` cost drag. Because both `VIG` and `GLD` hold HMRC reporting-fund status, UK tax friction stayed minimal, and post-2008 out-of-sample Sharpe remained strong at `+0.864` (vs `+0.932` benchmark). Gold hedged the exact inflationary tightening regimes (2022 and late 2026) where equity and bond correlations converged.

### 4.2 Growth-vs-Quality Rotation: Cutting an 83% Crash to 24%

`vig-qqq-defensive-growth-switch` (`2000-01-04` to `2026-12-24`, `6,785` bars) was the second StepM winner and the **only strategy in the suite to beat its benchmark on net Sharpe** (`+0.448` vs `+0.294` for `1/N`, `+7.02%/yr` vs `+5.92%/yr`). Its biggest contribution was tail-risk control: maximum drawdown dropped from **`-82.96%`** to **`-24.29%`** while costs consumed just `8%` of gross Sharpe (`Mkt-RF` beta `0.52`, momentum loading `+0.269`). Note the caveat flagged by the harness: before `VIG` listed in 2006, the `1/N` benchmark held `QQQ` alone through the 2000–2002 dot-com collapse, which inflates the full-sample drawdown contrast; post-2008 out-of-sample Sharpe was `+0.751` against `+1.024` for `1/N`, and the shared-pool null test did not pass (`p = 0.348`).

### 4.3 Single-Ticker Macro Filters: Half the Drawdown, Lower Sharpe

All three weekly macro filters on `VIG` alone finished as `candidate` strategies with DSR above `0.95`, yet none passed StepM or matched buy-and-hold's `+0.603` Sharpe (`+9.77%/yr`):

- **`vig-yield-curve-regime-trend`** (`T10Y2Y > 0` and `126d` trend > 0): `+5.25%/yr`, `9.04%` vol, `+0.442` Sharpe, **`-20.44%`** max DD (vs `-47.01%`), `59.8%` mean gross exposure, `12%` cost drag.
- **`vig-vix-calm-quality-trend`** (`VIXCLS < 25` and `126d` trend > 0): `+5.03%/yr`, `9.23%` vol, `+0.414` Sharpe, **`-18.52%`** max DD, `66.4%` mean gross exposure, `13%` cost drag.
- **`vig-rate-regime-duration-filter`** (`DGS10 < 63d MA` and `126d` trend > 0): `+3.90%/yr`, `6.67%` vol, `+0.371` Sharpe, `-27.52%` max DD, only `32.6%` mean gross exposure, `22%` cost drag — though its post-2016 OOS Sharpe (`+0.956`) nearly matched buy-and-hold (`+0.959`).

The lesson is structural. Unlike a high-yield, levered telecom stock such as `VZ` (where falling-yield timing beat buy-and-hold and passed StepM), `VIG` already removes the top-yielding quartile and carries a `0.84` equity beta. Stepping into Treasury bills whenever VIX rises, the yield curve inverts, or rates climb cuts maximum drawdown by `55%` to `60%`, but surrenders too much of `VIG`'s steady `10.16%` upward drift.

### 4.4 Four Clear Rejections: High Correlation, Broken Bonds, and Turnover Death

Each of the four rejections teaches a distinct quantitative lesson:

1. **`vig-short-term-pullback-trend` (rejected, `-0.56%/yr`, `-0.250` Sharpe, DSR `0.133`).** This was the sharpest negative result of the study. Despite `VIG`'s statistically huge `-0.116` (`>8` SE) lag-1 daily autocorrelation, buying 5-day pullbacks inside a 200-day uptrend on a daily clock was destroyed by friction: **transaction costs consumed `106%` of gross Sharpe** (more than triple Carver's `33%` speed limit), while staying out of the market `70.4%` of the time missed the secular compounding drift (`FF5+Mom` alpha `-4.44% ± 1.45%`).
2. **`vig-schd-dividend-factor-duel` (rejected, `+4.38%/yr`, `+0.310` Sharpe, DSR `0.916`) and `vig-spyd-growth-vs-yield-duel` (rejected, `+3.75%/yr`, `+0.253` Sharpe, DSR `0.870`).** Switching monthly between `VIG` and other dividend ETFs failed badly against `1/N` (`+0.609` and `+0.518` Sharpe). With `+0.930` (`SCHD`) and `+0.820` (`SPYD`) daily correlations, relative momentum between dividend styles mostly chases mean-reverting sector rotations while triggering non-reporting UK tax drag on `SCHD` and `SPYD`.
3. **`vig-tlt-quality-treasury-barbell` (rejected, `+3.59%/yr`, `+0.216` Sharpe, DSR `0.852`).** Even though `VIG` and `TLT` share a `-0.297` full-sample correlation, rotating between them trailed `1/N` (`+0.460` Sharpe) and delivered near-zero factor alpha (`+0.18% ± 2.15%`). Long-duration Treasuries bled through the 2022–2026 inflation-tightening cycle and lagged `GLD` as an equity counterweight.

## 5. Bottom Line: How to Use VIG Systematically

`VIG`'s real edge is already baked into its index construction: Lintner's ten-year dividend-growth filter plus S&P's top-25% yield exclusion produces a `0.84`-beta, `1` bp spread, `0.04%` fee, HMRC-reporting quality core equity fund that naturally cushions shocks like `2026-11-05` (`+1.07%` over `SPY`) and `2026-12-10` (`+0.42%` over `SPY`). Trying to micro-time `VIG` on a daily clock or rotate it against highly correlated dividend peers (`SCHD`, `SPYD`) destroys value through turnover and whipsaw.

Where systematic rules genuinely earn their keep on `VIG` is **cross-asset and cross-regime pairing with genuinely orthogonal assets**:

- Pair `VIG` with **gold (`GLD`)** via monthly dual momentum and `12%` volatility targeting (`vig-gld-quality-gold-barbell`) to unlock `+6.12%` factor alpha, `-18.39%` max drawdown, full UK reporting-fund tax efficiency, and shared-pool qualification.
- Pair `VIG` with **high-beta growth (`QQQ`)** (`vig-qqq-defensive-growth-switch`) when the goal is capping secular growth crashes (`-24.29%` vs `-82.96%` max drawdown) while preserving positive StepM alpha.
- Use weekly VIX (`VIXCLS < 25`) or yield-curve (`T10Y2Y > 0`) trend gates only when the mandate explicitly prioritizes a `<21%` maximum drawdown cap over raw Sharpe ratio.
