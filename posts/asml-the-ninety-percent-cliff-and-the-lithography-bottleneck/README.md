# The Ninety-Percent Cliff and the Lithography Bottleneck: Thirty-One Years of ASML Across Ten Strategies

ASML Holding N.V. (`ASML`) is the closest thing public equity markets have to an irreplaceable industrial bottleneck: every leading-edge AI accelerator, smartphone processor, and high-bandwidth memory stack depends on its extreme ultraviolet (EUV) lithography machines, and from its March 1995 NASDAQ debut through `2026-12-23` the shares compounded 776.70x on a total-return basis (+23.32% per year). Yet that same monopoly inflicted a 90.00% peak-to-trough collapse between March 2000 and October 2002 that took 3,461 trading days—nearly a full decade—to recover. To test whether systematic rules can capture ASML's compounding while surviving its capital-equipment cliffs, we added two new academic literature reviews, built a full ticker research report (`docs/tickers/ASML.md`), and ran ten pre-registered strategies across 7,998 daily bars of `ASML` history and up to 46 years of semiconductor peer data. Eight of ten strategies earned `candidate` verdicts under our Deflated Sharpe Ratio (DSR) hurdle, one supply-chain rotation strategy beat its `1/N` benchmark on full-sample Sharpe, Sortino, and out-of-sample Sharpe across just 19 trades, and five single-name regime filters shaved 41 to 59 percentage points off ASML's 90.00% drawdown—while falling-yield gating and short-term dip buying failed outright.

## 1. The Monopoly Behind Modern Silicon

Headquartered in Veldhoven, Netherlands, ASML commands a 100% commercial monopoly in EUV lithography and leads the deep ultraviolet (DUV) immersion market that patterns older and mid-node silicon. Unlike most European blue chips that trade in New York via standard bank-sponsored American Depositary Receipts, ASML trades on NASDAQ as **New York Registry Shares** (`ASML`), representing ordinary shares directly fungible with its primary Euronext Amsterdam listing.

Governance follows the Dutch two-tier board model:

- **Christophe Fouquet (President and CEO, appointed April 2024):** Promoted from within after joining ASML in 2008 and scaling the Applications and EUV business units, following earlier semiconductor equipment roles at KLA-Tencor (2003–2008) and Applied Materials (1997–2001).
- **Roger Dassen (EVP and CFO, appointed June 2018):** Hired from outside after serving as Global Vice Chair of Deloitte and CEO of Deloitte Netherlands, and put forward for a four-year reappointment at the April 2026 AGM.
- **Nils Andersen (Chair of the Supervisory Board, appointed April 2023):** Former Group CEO of A.P. Moller-Maersk (2007–2016) and Carlsberg (2001–2007), and Chair of Unilever and formerly AkzoNobel.
- **Marco Pieters (CTO, appointed ahead of the April 2026 AGM):** Added to an expanded Board of Management to anchor ASML's High-NA EUV roadmap.

Because ASML is a Dutch foreign private issuer filing Form 20-F and Form 6-K (SEC CIK `0000937966`), its executives are exempt from U.S. Section 16(a) Form 4 insider-transaction reporting. Our `sec-insiders` dataset therefore holds zero Form 4 filings for ASML; any future insider-trading signal must ingest Netherlands AFM notifications instead. For U.S. and U.K. taxable accounts (`open_familyoffice/costs/tax.py`), ASML dividends also incur a 15% Dutch statutory withholding tax, typically recoverable via foreign tax credits.

## 2. Thirty-One Years in the Tape

Over `1995-03-15` to `2026-12-23` (7,998 daily bars, zero gaps over 7 days), `ASML` looks nothing like a defensive compounder. Whereas mature stalwarts like Johnson & Johnson generated nearly three-quarters of their lifetime wealth from reinvested dividends, ASML is a pure capital-appreciation engine:

- **Price vs. total return:** Unadjusted `Close` rose **498.28x** (`$2.7394` to `$1,365.01`), while dividend-adjusted `Adj Close` rose **776.70x** (`$1.757439` to `$1,365.01`). Reinvested dividends contributed roughly 35.8% of total cumulative wealth.
- **Return, volatility, and Sharpe:** Annualized return of **+23.32%**, annualized volatility of **48.19%**, and a full-sample Sharpe ratio over `DTB3` of **0.62 ± 0.18** with a high `SPY` beta of **1.51 ± 0.05** (`r = 0.594`).
- **Tail anatomy:** Positive skew (**+0.24**) and heavy kurtosis (**7.96**, with upper Hill tail exponent `2.59 ± 0.13` heavier than lower `2.80 ± 0.14`). Its top single-day surges (`+22.12%` on `2002-10-15`, `+20.81%` on `1999-01-06`, `+20.42%` on `2002-10-17`) and worst crashes (`-20.81%` on `2002-07-25`, `-20.79%` on `1998-08-31`, `-17.35%` on `2020-03-18`) cluster tightly around macro and semiconductor-cycle inflection points.
- **Autocorrelation and seasonality:** Raw lag-1 autocorrelation is slightly negative (**-0.018**, Bartlett SE `0.011`), while absolute-return autocorrelation is massive (**0.233** at lag 1, **0.237** at lag 5, **0.176** at lag 21), confirming intense volatility clustering. Calendar returns peak in January (**+0.433%/day**, SE `0.132%`, over 3.2 standard errors above zero) and sag in August (`-0.111%/day`) and September (`-0.136%/day`).
- **Volatility regimes:** In calm steep-curve markets (`VIXCLS`/`T10Y2Y` Condition 1, 36.4% of history), `ASML` averaged **+0.158%/day** at `2.462%` daily volatility; in stressed steep markets (Condition 4, 20.7%), daily returns dropped to `+0.097%/day` while daily volatility jumped to `4.185%`.

The most striking structural shift in `2026` (`+28.37%` YTD through `2026-12-23`, `$1,069.86` to `$1,365.01`, at `50.67%` volatility) is how sharply ASML's peer correlations tightened while its China linkage broke down:

| Peer / Macro Series | Overlap Days | Full-Sample Corr | 2026 Corr | Shift |
| --- | ---: | ---: | ---: | ---: |
| `EWN` (MSCI Netherlands) | 7,740 | +0.589 | +0.878 | +0.289 |
| `LRCX` (Lam Research) | 7,997 | +0.647 | +0.873 | +0.226 |
| `AMAT` (Applied Materials) | 7,997 | +0.674 | +0.843 | +0.169 |
| `SOXX` (Semiconductor ETF) | 6,399 | +0.789 | +0.841 | +0.052 |
| `EWY` (South Korea) | 6,692 | +0.523 | +0.719 | +0.196 |
| `EWJ` (Japan) | 7,740 | +0.456 | +0.678 | +0.222 |
| `SPY` (S&P 500) | 7,997 | +0.593 | +0.665 | +0.072 |
| `NVDA` (Nvidia) | 7,023 | +0.527 | +0.557 | +0.030 |
| `MCHI` (MSCI China) | 3,954 | +0.457 | +0.373 | -0.084 |
| `DEXUSEU` (USD/EUR) | 6,965 | +0.087 | +0.175 | +0.088 |
| `TLT` (20+ Yr Treasuries) | 6,140 | -0.183 | +0.054 | +0.237 |

In 2026, `ASML` became virtually synonymous with the Dutch equity index (`EWN` correlation `+0.878`) and moved in near-lockstep with wafer-fab equipment peers `LRCX` (`+0.873`) and `AMAT` (`+0.843`) as well as East Asian fab ecosystems (`EWY` `+0.719`, `EWJ` `+0.678`). At the exact same time, its correlation with Chinese equities (`MCHI`) fell from `+0.457` to `+0.373` as U.S. export-control policy severed China's leading-edge access.

## 3. Q4 2026 in Real Time: Record AI Bookings vs. the MATCH Act

The fourth quarter of 2026 illustrated the tug-of-war between ASML's operational monopoly and geopolitical overhang:

- **2026-10-14 (Q3 2026 earnings):** ASML posted EUR 11.7 billion in net sales, EUR 5.0 billion in net income, a 57.5% gross margin on 121 shipped systems, and EUR 3.3 billion in Installed Base Management revenue. Management guided Q4 sales to EUR 14.2–15.2 billion and raised full-year 2026 sales guidance to EUR 44–45 billion, noting that 2027–2028 AI demand already exceeded planned capacity. Even so, `ASML` fell **-3.94%** (`-2.86%` vs `SPY`) on the session as investors priced regulatory risk.
- **2026-10-27 (Q3 interim dividend ex-date):** NASDAQ shares gained **+2.94%** (`+2.38%` vs `SPY`) on their ex-dividend date.
- **2026-12-18 to 2026-12-22 (U.S. MATCH Act shock):** Congress passed the MATCH Act extending extraterritorial restrictions to older DUV immersion tools and aftermarket servicing in China. ASML warned of global supply-chain disruption and committed to expanding non-restricted DUV capacity by 30% in 2027, while Dutch and EU officials pushed back against unilateral U.S. enforcement. `ASML` whipsawed **+2.74%** (`+1.27%` vs `SPY`) on `2026-12-18`, then fell **-1.80%** (`-2.37%` vs `SPY`) on `2026-12-21` and **-4.16%** (`-3.78%` vs `SPY`) on `2026-12-22`, before stabilizing **+1.11%** on `2026-12-23`.

The next major catalyst lands on **2027-01-27**, when ASML reports Q4 and full-year 2026 results alongside 2027 gross margin guidance and High-NA EUV shipment updates.

## 4. Four Pillars of Academic Evidence

To ground our ten strategies in falsifiable mechanisms rather than chart patterns, we added two new literature reviews (`Caldara & Iacoviello 2022` and `Lee, Padmanabhan & Whang 1997`) alongside existing repo reviews of `Cohen & Frazzini (2008)`, `Titman, Wei & Xie (2004)`, `Hou & Robinson (2006)`, `Patatoukas (2012)`, `Miller (2022)`, `Froot & Dabora (1999)`, and `Bodnar, Dumas & Marston (2002)`:

1. **Customer-supplier return predictability (`docs/literature/economic-links-predictable-returns.md`):** Cohen and Frazzini (2008, *Journal of Finance*) show that investor inattention causes supplier stocks to lag return shocks at their principal customers, generating over 150 bps per month in gross long-short alpha over `1980–2004`. Because ASML sells to a tiny club of leading foundries and memory makers, downstream chipmaker trends should carry information about upstream lithography cycles.
2. **Geopolitical risk and fixed investment (`docs/literature/measuring-geopolitical-risk.md`):** Caldara and Iacoviello (2022, *American Economic Review*) construct the newspaper-based Geopolitical Risk (GPR) index and demonstrate that geopolitical spikes depress fixed investment and equity returns while amplifying downside risk—a direct template for export-control shocks on ASML.
3. **Capital-investment cycles (`docs/literature/capital-investments-stock-returns.md`):** Titman, Wei, and Xie (2004, *JFQA*) document that firms ramping abnormal capital expenditures subsequently earn negative benchmark-adjusted returns. For ASML, the asymmetry is inverted on the way up—foundry overinvestment floods ASML's order book—and lethal on the way down when customers slam the brakes on fab spending.
4. **The supply-chain bullwhip effect (`docs/literature/supply-chain-bullwhip-effect.md`):** Lee, Padmanabhan, and Whang (1997, *Management Science*) prove that rational demand-signal updating, order batching, and shortage gaming amplify order variance at every step upstream. Sitting at the extreme upstream tip of silicon manufacturing explains ASML's 48.19% realized volatility and 90.00% dot-com drawdown.

## 5. Ten Pre-Registered Strategies Head to Head

Every strategy below was written as a locked YAML rule in `registry/strategies/asml-*.yaml` before running `scripts/backtest.py` with explicit transaction costs, three-month Treasury bill (`DTB3`) cash yields, volatility targeting, publication-date out-of-sample splits, and Deflated Sharpe Ratio (DSR) multiple-testing hurdles.

| Strategy | Verdict | Span (Days) | TiM | Trades | Ann. Ret | Vol | Sharpe | Sortino | Max DD | DSR | Bench Sharpe | OOS Sharpe (vs Bench) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `asml-china-decoupling-regime` | `candidate` | 2011–2026 (3,828) | 62.9% | 31 | +14.08% | 20.23% | **+0.715** | +1.029 | -30.65% | 0.997 | +0.864 | +0.741 (vs +0.803) |
| `asml-wafer-capex-rotation` | `candidate` | 1981–2026 (11,587) | 83.0% | 19 | +18.46% | 24.66% | **+0.641** | +0.943 | -69.82% | 1.000 | +0.632 | **+0.933 (vs +0.913)** |
| `asml-soxx-dispersion-switch` | `candidate` | 1996–2026 (7,795) | 72.7% | 21 | +12.18% | 22.16% | +0.535 | +0.775 | -46.26% | 0.999 | +0.595 | +0.562 (vs +0.581) |
| `asml-vix-capex-vol-target` | `candidate` | 1996–2026 (7,795) | 59.8% | 71 | +9.25% | 19.44% | +0.423 | +0.622 | -38.37% | 0.991 | +0.618 | +0.755 (vs +0.927) |
| `asml-foundry-customer-lead` | `candidate` | 1999–2026 (6,959) | 52.9% | 81 | +8.24% | 18.34% | +0.416 | +0.605 | **-31.41%** | 0.986 | +0.554 | +0.507 (vs +0.780) |
| `asml-ewn-dutch-location-switch` | `candidate` | 1996–2026 (7,795) | 76.1% | 20 | +8.22% | 18.39% | +0.404 | +0.583 | -39.04% | 0.988 | +0.591 | +0.537 (vs +0.650) |
| `asml-euro-fx-regime` | `candidate` | 1999–2026 (6,964) | 33.4% | 76 | +5.95% | 14.28% | +0.340 | +0.499 | -35.97% | 0.963 | +0.560 | +0.488 (vs +0.607) |
| `asml-equipment-triopoly-rotation` | `candidate` | 1981–2026 (11,587) | 74.9% | 35 | +8.38% | 22.98% | +0.290 | +0.418 | -91.98% | 0.975 | +0.519 | **+0.710 (vs +0.655)** |
| `asml-rate-regime-growth-filter` | `rejected` | 1995–2026 (7,868) | 29.4% | 96 | +3.42% | 14.08% | +0.141 | +0.199 | -30.65% | 0.785 | +0.590 | +0.351 (vs +0.658) |
| `asml-bullwhip-dip-reversion` | `rejected` | 1996–2026 (7,796) | 5.4% | 194 | +2.06% | 7.03% | **-0.014** | -0.021 | -32.55% | 0.469 | +0.619 | +0.274 (vs +0.605) |

### The Supply-Chain Winner: `asml-wafer-capex-rotation`

Across the entire 10-strategy suite, **`asml-wafer-capex-rotation`** is the standout risk-adjusted performer. Rotating monthly into the top two names among `{ASML, NVDA, INTC, MU, AVGO}` by 126-day return whenever their 200-day trend is positive (25% target volatility) delivered **+18.46%/yr** at **24.66% volatility** over 46 years (`1981–2026`, 11,587 days, DSR `1.000`). Remarkably, it executed only **19 trades** (83.0% time in market) yet **beat its `1/N` benchmark on full-sample Sharpe (`+0.641` vs `+0.632`), Sortino (`+0.943` vs `+0.927`), and maximum drawdown (`-69.82%` vs `-85.45%`)** while nearly halving realized volatility (`24.66%` vs `45.16%`). Even more encouragingly, it beat `1/N` in *both* halves of the publication split: `+0.672` vs `+0.611` before `2004-12-31`, and **`+0.933` vs `+0.913`** across 5,529 out-of-sample days after 2004.

Why did this work so well? Semiconductor profit pools migrate across the stack over multi-year epochs—from Intel in the 1990s to memory spikes in `MU`, EUV monopoly compounding in `ASML`, and AI accelerator dominance in `NVDA` and `AVGO`. Holding a static `1/N` basket forces an investor to carry laggards through multi-year secular declines (such as `INTC` post-2020), whereas slow 126-day/200-day rotation follows where capex margins actually accrue with minimal turnover.

### Geopolitics as a Regime Filter: `asml-china-decoupling-regime`

The highest absolute Sharpe in the suite belongs to **`asml-china-decoupling-regime`** (**Sharpe `+0.715`**, Sortino `+1.029`, `+14.08%/yr` at `20.23%` volatility, DSR `0.997` over `2011–2026`). Requiring `ASML`'s 126-day return to beat `MCHI` while staying positive kept the strategy invested 62.9% of the time across 31 trades and **cut ASML's post-2011 max drawdown nearly in half (`-30.65%` vs `-56.94%`)**. Post-2019 out-of-sample—precisely when U.S. and Dutch export controls escalated—it held a `+0.741` Sharpe against `+0.803` for buy-and-hold at roughly half the drawdown. The caveat is honest: `MCHI` starts in 2011, so this window excludes the 2000–2002 dot-com bust and 2008 financial crisis.

### Shaving Fifty Points Off the Ninety-Percent Cliff

If an investor cannot stomach holding a single stock through a 90.00% drawdown and a ten-year recovery, five long-sample `candidate` rules proved that simple macro, customer, FX, and dispersion gates compress ASML's tail risk dramatically:

- **`asml-foundry-customer-lead` (`1999–2026`, DSR `0.986`):** Requiring positive 63-day `NVDA` momentum alongside positive 126-day `ASML` trend shaved **58.6 percentage points** off buy-and-hold's drawdown (`-31.41%` vs `-90.00%`) at a `+0.416` Sharpe (`52.9%` in market). Pre-2004 it nearly doubled buy-and-hold's Sharpe (`+0.621` vs `+0.339`).
- **`asml-euro-fx-regime` (`1999–2026`, DSR `0.963`):** Conditioning `ASML` on a rising euro (`DEXUSEU` 63-bar return > 0) cut drawdown by **54.0 percentage points** (`-35.97%` vs `-90.00%`) and still cleared DSR despite sitting in Treasury bills two-thirds of the time (`33.4%` in market).
- **`asml-vix-capex-vol-target` (`1996–2026`, DSR `0.991`):** Combining a 200-day trend filter with `VIXCLS < 25` cut drawdown by **51.6 percentage points** (`-38.37%` vs `-90.00%`) at `+9.25%/yr` (`Sharpe +0.423`, post-2015 OOS `+0.755`).
- **`asml-ewn-dutch-location-switch` (`1996–2026`, DSR `0.988`):** Switching monthly between `ASML` and `EWN` shaved **46.3 points** off `1/N`'s drawdown (`-39.04%` vs `-85.32%`) across just 20 trades.
- **`asml-soxx-dispersion-switch` (`1996–2026`, DSR `0.999`):** Switching monthly between `ASML` and `SOXX` delivered `+12.18%/yr` (`Sharpe +0.535`, post-1997 OOS `+0.562` vs `+0.581`) while cutting drawdown by **40.9 points** (`-46.26%` vs `-87.19%`).
- **`asml-equipment-triopoly-rotation` (`1981–2026`, DSR `0.975`):** Although pre-1995 `AMAT`/`LRCX` whipsaws inflated its full-sample drawdown to `-91.98%`, once `ASML` entered the sample post-1996 out-of-sample, it **beat `1/N` on Sharpe (`+0.710` vs `+0.655`)** across 7,542 trading days.

### Why the Two Rejected Rules Failed

Both rejected rules carry clear economic lessons:

1. **Falling Treasury yields are the wrong filter for a capex monopoly (`asml-rate-regime-growth-filter`, `rejected`, DSR `0.785`):** Waiting for `DGS10` to fall over 63 bars kept the strategy out of the market 70.6% of the time (`29.4%` TiM, 96 trades) and dragged returns down to `+3.42%/yr` (`Sharpe +0.141`). Semiconductor capital-spending booms—including both the late-1990s build-out and the 2023–2026 AI expansion—happen when real growth and inflation push long yields *higher*, not lower.
2. **Negative lag-1 autocorrelation does not rescue bullwhip dip buying (`asml-bullwhip-dip-reversion`, `rejected`, DSR `0.469`):** Despite `ASML`'s `-0.018` lag-1 autocorrelation, buying 5-day drops worse than `-6%` inside 200-day uptrends lost to Treasury bills (`+2.06%/yr`, **Sharpe `-0.014`**, 194 trades, `5.4%` TiM). Upstream equipment selloffs driven by order cancellations or export-control statutes do not mean-revert in a day; they cluster across multi-day repricings while high turnover bleeds transaction costs.

## 6. What Survives Into Live Research

Two rigorous caveats temper these results before any rule leaves `prelive` status:

- **Survivorship bias:** Selecting `ASML` (alongside `NVDA` and `AVGO`) in 2026 selects the sole surviving EUV winner after Nikon and Canon lost the leading-edge lithography race. Any 1995–2026 backtest overstates the ex-ante expected return available to a 1995 allocator.
- **Exposure-null discipline:** Across all ten strategies, exposure-null `p`-values range from `0.614` (`asml-wafer-capex-rotation`) to `0.997` (`asml-equipment-triopoly-rotation`). That tells us clearly what these rules are and are not: none proves standalone market-timing alpha over exposure-matched semiconductor beta, yet trend-filtered supply-chain rotation (`asml-wafer-capex-rotation`) and geopolitical/customer/volatility gates (`asml-china-decoupling-regime`, `asml-foundry-customer-lead`, `asml-vix-capex-vol-target`) reliably convert an unholdable 90.00% cliff into a survivable 31%–46% drawdown profile.

Future research should ingest ASML's quarterly net-bookings backlog, Euronext Amsterdam EUR quotes, and Netherlands AFM insider disclosures so fundamental cycle turning points can be tested directly against price trend.
