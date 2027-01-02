# Freezing Gas into Cash Flow: Take-or-Pay Contracts, Inflation Betas, and Ten Systematic Tests on Cheniere Energy (LNG)

Cheniere Energy (`NYSE: LNG`) is the largest producer and exporter of liquefied natural gas in the United States, turning abundant Henry Hub shale gas cooled to −162°C into long-term dollar cash flows from Sabine Pass and Corpus Christi. Yet its 32.7-year equity record (`1994-04-04` to `2026-12-22`) is anything but a sleepy utility: `LNG` survived a 98.89% collapse in the 1990s, a second 97% collapse in 2008 when shale gas killed its import terminals, and then compounded more than tenfold from its March 2020 low to \$309.48. We reviewed four foundational academic papers on natural gas contracting, project finance, oil-gas decoupling, and global LNG integration, profiled `LNG`'s full statistical anatomy, and tested ten pre-registered systematic strategies under protocol 15. Four strategies passed as `candidate` and six were `rejected`. The results expose three sharp empirical lessons: volatility-managed trend and Henry Hub divergence cut `LNG`'s 97.8% drawdown in half while preserving risk-adjusted compounding, midstream momentum decisively beats pairs reversion, and treating `LNG` as a falling-rate bond proxy fails catastrophically because Cheniere carries a negative bond beta (−1.02 to `AGG`).

## 1. The Business Architecture: From Stranded Importer to Gulf Coast Toll Collector

Few public equities have executed a strategic reversal as violent as Cheniere Energy. In the mid-2000s, Cheniere borrowed heavily to build Sabine Pass as an LNG *import* regasification terminal on the premise that North America was running out of natural gas. Hydraulic fracturing inverted that thesis overnight. Domestic gas prices collapsed, import demand vanished, and `LNG` plunged from \$41.70 in 2007 to \$0.90 in late 2008.

Instead of liquidating, Cheniere obtained federal export permits and flipped Sabine Pass and Corpus Christi into *liquefaction* export terminals. The economic engine behind that pivot is straightforward: Cheniere buys U.S. pipeline gas linked to Henry Hub (`NG=F`), liquefies it at −162°C, and loads tankers for global utilities and portfolio traders. Most capacity is locked under 20-year take-or-pay Sale and Purchase Agreements (SPAs) structured as **115% of Henry Hub plus a fixed liquefaction fee**. The 115% factor passes feedstock gas costs and liquefaction fuel losses directly to the buyer, while the fixed fee services project debt and generates distributable cash flow.

By late 2026, that architecture has matured into a massive industrial cash generator. Our point-in-time `sec-xbrl` filings (`3570`) show FY2025 revenue of \$19.98B, operating income of \$9.11B, operating cash flow of \$5.54B, and Q3 2026 long-term debt of \$22.58B. In August 2026, Cheniere achieved substantial completion of Train 7—the final midscale train of Corpus Christi Stage 3—ahead of schedule and within budget, lifting overall LNG production capacity by more than 20% alongside its 5,000th exported cargo. In Q4 2026, Sabine Pass Liquefaction signed a 2 mtpa SPA through 2054 with QatarEnergy, and on `2026-10-29` management reported Q3 2026 EBITDA of \$1.90B, raised full-year 2026 EBITDA guidance for the third straight quarter to \$8.75B–\$9.25B, and lifted the quarterly dividend 12% to \$0.625 per share. The stock jumped **+7.11%** on the session (+7.49% relative to `SPY`).

Governance stabilized after the activist-driven 2016 transition. **Jack Fusco**—hired in May 2016 after leading Calpine out of bankruptcy—took the additional role of Chairman in May 2026. **Zach Davis**, who joined Cheniere in 2013 after energy project finance roles at Credit Suisse and Marathon Capital and became CFO in August 2020, was promoted to President and CFO in November 2026. Our `sec-insiders` copy (`3570`) records a \$1.04M open-market director purchase in November 2025, routine spring 2026 executive sales totaling \$29.4M across three dates in March and April 2026, and zero open-market insider sales during the second half of 2026.

## 2. Four Academic Pillars Behind LNG Equity Returns

Before writing a single rule, we reviewed four peer-reviewed papers in `docs/literature/` that map directly onto Cheniere's contract structure, balance sheet, and commodity exposure:

1. **Take-or-pay contracting ([Masten and Crocker, 1985](../../docs/literature/natural-gas-take-or-pay-contracts.md)).** Published in the *American Economic Review*, Masten and Crocker show that take-or-pay provisions are not arbitrary buyer penalties; they are liquidated-damage mechanisms that prevent post-investment bilateral hold-up on irreversible gas infrastructure. For `LNG`, this explains why equity cash flows remain resilient during U.S. natural gas gluts and motivates testing `LNG` divergence against Henry Hub (`NG=F`) and midstream pipeline peer Williams Companies (`WMB`).
2. **Project finance leverage ([Esty, 2004](../../docs/literature/project-finance-large-projects.md)).** In *European Financial Management*, Esty documents how non-recourse special purpose vehicles sustain roughly 70% debt ratios by isolating cash flows and allocating construction and offtake risks contractually. That framework explains Cheniere's \$22.58B debt stack and motivates testing whether high-yield credit spreads (`BAMLH0A0HYM2`), 10-year Treasury yields (`DGS10`), or filed gross profitability (`sec-xbrl`) govern `LNG`'s equity cycles.
3. **The weak oil-to-gas tie ([Ramberg and Parsons, 2012](../../docs/literature/oil-natural-gas-weak-tie.md)).** In *The Energy Journal*, Ramberg and Parsons reconcile econometric oil-gas cointegration with real-world decoupling: the long-run tie shifts across structural regimes and leaves huge short-horizon volatility unexplained. That shale-era decoupling created U.S. LNG export economics, while also warning that naive oil-minus-gas spread rules may be too noisy to time an equity insulated by fixed fees.
4. **Partial global gas integration ([Chiappini, Jégourel, and Raymond, 2019](../../docs/literature/global-natural-gas-integration.md)).** In *Energy Economics*, Chiappini et al. show that LNG trade links U.S., European, and Asian hubs asymmetrically—only when regional price spreads clear the variable cost stack of liquefaction, shipping, and regasification. When physical shocks like the 2022 European pipeline cut-off blow out regional spreads, Cheniere Marketing captures windfall merchant cargo margins on uncontracted volumes.

Alongside these four papers, [Moreira and Muir (2017)](../../docs/literature/volatility-managed-portfolios.md) and [Moskowitz and Grinblatt (1999)](../../docs/literature/industry-momentum.md) anchor our volatility-scaling and multi-asset energy rotation tests.

## 3. Statistical Anatomy of `LNG` (1994–2026)

Running `scripts/ticker_profile.py LNG` across 8,236 daily bars (`1994-04-04` to `2026-12-22`, median 252-day dollar turnover \$502.2M) reveals a return distribution shaped by two distinct eras: a microcap exploration/distress era with infinite-variance jumps, followed by an institutional energy-infrastructure era.

| Metric | Full Sample (`1994–2026`) | Interpretation |
| --- | ---: | --- |
| Annualized return | +8.32% | Compounds across two near-fatal drawdowns |
| Annualized volatility | 94.74% | Dominated by 1994–2011 microcap and pivot swings |
| Sharpe ratio (over `DTB3`) | +0.45 ± 0.17 | Respectable long-run drift, extreme path risk |
| Maximum drawdown | −98.89% | `1994-04-05` to `2001-11-30` (1,154d recovery); −97.8% in 2008 |
| Skew / Kurtosis | +12.04 / 501.25 | Extreme right-tail squeezes and fat tails |
| Hill tail α (lower / upper) | 1.99 ± 0.10 / 1.70 ± 0.08 | Below 2.0 on upper tail; classic heavy-tailed equity |
| Lag-1 autocorrelation (raw / abs) | −0.041 / +0.177 | Mild daily reversal; strong volatility clustering (SE 0.011) |
| Beta to `SPY` / `AGG` | +0.92 ± 0.07 / −1.02 ± 0.36 | Low equity corr (0.183); **negative bond beta** |

Two features stand out immediately for strategy design:

- **Strong volatility clustering (`+0.177` at lag 1, `+0.149` at lag 5, `+0.109` at lag 21).** Calm regimes (Condition 1: low `VIXCLS`, steep `T10Y2Y`, 35.3% of days) averaged +0.339% ± 0.091% per day at 4.89% std, while stressed, flat/inverted regimes (Condition 3, 8.8% of days) averaged −0.074% ± 0.316% at 8.50% std.
- **Negative bond beta (`−1.02 ± 0.36` to `AGG`, correlation `−0.084`).** Despite \$22.58B in long-term debt and 20-year fixed-fee contracts, `LNG` does *not* trade like a regulated electric utility or bond proxy. Energy-supply shocks and global inflation raise both benchmark Treasury yields and global LNG cargo margins simultaneously.

## 4. Ten Pre-Registered Strategies: Full Empirical Leaderboard

We pre-registered ten strategies in `registry/strategies/lng-*.yaml` and tested every rule under protocol 15 (square-root price impact `Y = 0.5`, point-in-time data, look-ahead oracle verification, Deflated Sharpe Ratio at 0.95, and StepM). Four passed as **`candidate`** and six were **`rejected`**.

| Strategy | Verdict | Window (Days) | Ann. Ret. | Vol | Sharpe | Max DD | DSR | OOS Sharpe |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `lng-ng-commodity-divergence` | **candidate** | `2001–2026` (6,484) | +9.82% | 18.8% | **+0.479** | −45.5% | **0.992** | +0.572 |
| `lng-vix-trend-vol-target` | **candidate** | `1995–2026` (8,032) | +10.25% | 19.8% | **+0.453** | −52.1% | **0.995** | +0.540 |
| `lng-energy-infrastructure-rotation` | **candidate** | `1962–2026` (16,206) | +9.16% | 17.3% | **+0.321** | **−38.3%** | **0.995** | **+0.602** |
| `lng-midstream-duopoly-spread` | **candidate** | `1994–2026` (8,104) | +6.49% | 17.3% | **+0.299** | −41.9% | **0.955** | +0.441 |
| `lng-gross-profitability-cycle` | rejected | `2017–2026` (2,444) | +8.01% | 28.3% | +0.354 | −57.5% | 0.865 | +0.455 |
| `lng-credit-spread-regime` | rejected | `2023–2026` (765) | +9.91% | 21.1% | +0.329 | −22.2% | 0.717 | +0.526 |
| `lng-upstream-producer-divergence` | rejected | `1994–2026` (8,104) | +6.32% | 17.6% | +0.288 | −47.5% | 0.949 | +0.599 |
| `lng-oil-gas-spread-regime` | rejected | `2001–2026` (6,484) | +3.89% | 16.5% | +0.200 | −54.0% | 0.845 | +0.470 |
| `lng-rate-regime-filter` | rejected | `1994–2026` (8,104) | +3.57% | 13.8% | +0.136 | −38.8% | 0.780 | +0.427 |
| `lng-midstream-cointegration-reversion` | rejected | `1994–2026` (8,168) | +2.28% | 15.2% | +0.057 | −44.6% | 0.627 | +0.209 |

*Benchmark reference: Buy-and-hold `LNG` returned +11.40%/yr at 82.2% volatility (Sharpe +0.512, max drawdown −97.8%) over `1995–2026`, and +23.91%/yr at 64.8% volatility (Sharpe +0.630, max drawdown −97.8%) over `2001–2026`. The six-stock energy benchmark (`1/N` of `{LNG, WMB, KMI, XOM, CVX, COP}`) returned +12.80%/yr at 24.3% volatility (Sharpe +0.430, max drawdown −64.9%) over `1962–2026`.*

## 5. What Worked and Why: Dissecting the Four Candidates

### 1. Henry Hub Divergence (`lng-ng-commodity-divergence`, Sharpe +0.479, DSR 0.992)

The top Sharpe performer tests the core mechanism of Masten and Crocker (1985): holding `LNG` scaled to 25% target volatility only when `LNG`'s trailing 126-day return is positive *and* beats Henry Hub natural gas futures (`NG=F`). Across 25.8 years (6,484 days), it earned **+9.82%/yr** at **18.8% volatility** (71% lower volatility than buy-and-hold) and cut maximum drawdown from **−97.8% to −45.5%** while staying invested 53.2% of days. Why did this signal beat `lng-upstream-producer-divergence` (DSR 0.949, missed 0.950 by 0.001)? Because `NG=F` isolates the pure domestic feedstock price without mixing in equity-market beta or crude oil noise from `DVN`. When domestic gas is cheap or falling while `LNG` climbs, the market is rewarding Cheniere's toll-collector margin expansion.

### 2. Volatility-Managed Trend (`lng-vix-trend-vol-target`, Sharpe +0.453, DSR 0.995, StepM Passed)

Combining a 200-day trend filter with `VIXCLS < 30` and a 25% inverse-volatility target delivered the highest compound annual return (**+10.25%/yr** over 31.9 years) and was the **only strategy in the ten-test battery to pass StepM against zero**. Post-2015 out-of-sample Sharpe held up at **+0.540**. By stepping into Treasury bills during the 1998–2001 collapse, the 2008 financial crisis, and the 2020 pandemic crash, it compressed realized volatility from 82.2% to 19.8% and cut maximum drawdown from −97.8% to −52.1% (barely above the 50% drawdown warning cap).

### 3. Multi-Asset Energy Infrastructure Rotation (`lng-energy-infrastructure-rotation`, Sharpe +0.321, DSR 0.995)

Expanding the canvas to the full U.S. hydrocarbon value chain—monthly top-2 momentum across `{LNG, WMB, KMI, XOM, CVX, COP}` with a positive 126-day filter and 20% volatility target—delivered the lowest drawdown of any multi-decade test (**−38.3%** vs. −64.9% for equal-weight buy-and-hold across 64.4 years) and the strongest post-1995 out-of-sample Sharpe (**+0.602**). Rotating dynamically between upstream majors, domestic pipelines, and Gulf Coast liquefaction lets the portfolio capture whichever slice of the energy margin stack is winning without absorbing single-issuer collapse risk.

### 4. Midstream Momentum vs. Pairs Reversion (`lng-midstream-duopoly-spread` vs. `lng-midstream-cointegration-reversion`)

Our head-to-head test against natural gas pipeline peer Williams Companies (`WMB`) repeated the exact lesson we found in nearline HDD duopolies (`STX` vs. `WDC`): **momentum beats reversion**. Buying `LNG` when it *led* `WMB` over 126 days passed as a `candidate` (+6.49%/yr, Sharpe +0.299, DD −41.9%, DSR 0.955). Buying `LNG` when it *lagged* `WMB` over 21 days during `SPY` uptrends (`lng-midstream-cointegration-reversion`) finished dead last at **+2.28%/yr** (Sharpe +0.057, DSR 0.627)—essentially the Treasury bill rate with a −44.6% drawdown. Export permitting shocks, train completions, and global gas crises drive multi-quarter structural divergence from domestic pipelines, punishing short-term mean reversion.

## 6. Why Six Plausible Hypotheses Failed

The six rejections are just as informative as the four candidates:

- **The bond-proxy myth fails (`lng-rate-regime-filter`, Sharpe +0.136, DSR 0.780).** Because Cheniere carries \$22.58B in debt and 20-year fixed-fee SPAs, it is tempting to filter for falling 10-year yields (`DGS10 < mean(DGS10, 63)`). That rule sat in cash 69.4% of the time and missed the 2021–2023 inflation/energy-crisis surge when both Treasury yields and `LNG` rocketed higher—confirming the ticker profile's **−1.02 beta to `AGG`**.
- **Raw WTI-minus-Henry Hub spreads mislead (`lng-oil-gas-spread-regime`, Sharpe +0.200, DSR 0.845).** Confirming Ramberg and Parsons (2012), requiring `DCOILWTICO` to beat `NG=F` over 126 days is a flawed equity filter. During the 2022 global gas shock, Henry Hub surged alongside European TTF while `LNG` rallied; the crude-minus-gas rule exited right into the boom and suffered a −54.0% drawdown.
- **Pass-through accounting distorts XBRL gross profitability (`lng-gross-profitability-cycle`, Sharpe +0.354, DSR 0.865).** Unlike `WDC`, where gross profitability beat buy-and-hold, Cheniere's 115%-of-Henry-Hub pass-through revenue inflates top-line dollars when gas prices spike and contracts them when gas falls, while non-cash derivative mark-to-market swings whipsaw GAAP operating margins. Annual filing lag compounded the noise, leaving the strategy with buy-and-hold's full −57.5% drawdown at less than half its return (+8.01% vs. +21.99%).
- **Benign credit-spread window (`lng-credit-spread-regime`, Sharpe +0.329, DSR 0.717).** Our local `BAMLH0A0HYM2` high-yield spread series begins in December 2023 (765 days). High-yield spreads stayed benign throughout that 3-year bull window, so the 5.0% OAS filter never had a credit crisis to dodge, leaving too few observations to clear DSR.

**Note, 2027-01-01 (#5136).** `lng-gross-profitability-cycle` held `LNG` from October 2020 on a cost of sales that Cheniere had stopped filing. Without that old number it holds bills from then on. Its return is +1.8% a year and its Sharpe ratio is +0.083, against the +8.01% and +0.354 above. It stays rejected.

## 7. Practical Takeaways and Caveats

1. **Trade `LNG` as an inflation-resilient momentum and volatility-managed asset, not a rate-sensitive utility.** Both `lng-ng-commodity-divergence` (Sharpe +0.479) and `lng-vix-trend-vol-target` (Sharpe +0.453) tame `LNG`'s 97.8% historical drawdown into the 45%–52% range while keeping volatility under 20%.
2. **None of the ten rules beat unlevered buy-and-hold `LNG` on raw Sharpe after costs.** Because `LNG` is a rare survivor that compounded 10× from 2020 to 2026, any defensive filter with 30%–40% mean gross exposure gives up raw upside in exchange for surviving the 98.9% and 97.8% collapses that wipe out unhedged holders.
3. **Missing global hub data remains the biggest research frontier.** Adding European TTF and Asian JKM natural gas futures plus global LNG shipping charter rates would allow testing the true liquefaction netback arbitrage of Chiappini et al. (2019) directly, rather than proxying global destination prices through WTI crude oil.
