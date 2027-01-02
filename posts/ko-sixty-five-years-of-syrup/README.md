# Sixty-Five Years of Syrup, Three Passing Rules, and Zero Ways to Beat the Benchmark: A Deep Dive on Coca-Cola (KO)

Over 16,354 trading days from January 2, 1962 through December 23, 2026, The Coca-Cola Company (`KO`) compounded at 12.51% per year with a 0.55 market beta, a positive Treasury bond beta (+0.16 against `AGG`), and 64 consecutive annual dividend increases. When we pre-registered and backtested ten systematic strategies around `KO`—spanning beverage-duopoly pairs trading, interest-rate duration regimes, multinational currency translation, raw sugar input costs, volatility management, earnings drift, and 64-year consumer-staples rotations—three strategies cleared our 0.95 Deflated Sharpe Ratio gate and earned `candidate` verdicts (`ko-vix-trend-vol-target`, `ko-staples-momentum-rotation`, and `ko-staples-low-vol-rotation`). Yet not a single rule out of ten beat its own passive benchmark (`buy and hold` or `1/N`) after costs and taxes.

## 1. The Concentrate Machine and Its 2026 Transition

Coca-Cola is often grouped with packaged-food and household-goods companies, yet its economic engine is closer to a global intellectual-property royalty than a traditional manufacturer. In FY 2025, the company generated $47.94 billion in net operating revenues, $13.76 billion in operating income, and $13.11 billion in net income attributable to shareowners ($3.04 diluted EPS). Roughly 59% of revenue came from selling concentrates and syrups to independent bottling partners worldwide, with finished products accounting for the remaining 41%. Because independent bottlers carry the capital-intensive trucks, plants, and local distribution networks, Coca-Cola's parent income statement converts top-line brand demand directly into high operating margins and free cash flow.

Two structural facts define `KO` as a financial asset:

- **International revenue dominance:** In FY 2025, $28.81 billion (60.1%) of revenue came from outside the United States, against $19.13 billion (39.9%) domestically. Every quarterly income statement is therefore a joint bet on global beverage unit volumes, local pricing power, and foreign-exchange translation.
- **Cash-flow durability and dividend continuity:** Through the first nine months of 2026, operating cash flow reached $12.5 billion and free cash flow reached $11.4 billion. In Q3 2026 (period ended October 2, 2026), net revenues rose 7% year over year to $13.4 billion on 5% global unit case volume growth and 1% price/mix, lifting GAAP operating margin to 33.4% and comparable EPS by 11% to $0.91. At $0.53 per share quarterly ($2.12 annualized), Coca-Cola extended its streak to 64 consecutive annual dividend increases.

At the close of $93.59 on December 23, 2026 (across 4.302 billion common shares outstanding as of October 26, 2026), `KO` carried a market capitalization of roughly $402.6 billion, backed by $13.69 billion in cash and short-term investments ($16.60 billion including marketable securities), $41.62 billion in gross debt, and $37.37 billion in shareowners' equity. Liquidity is deep: median daily volume over the trailing 252 trading days reached 16.08 million shares ($1.36 billion per day), with a 2.51 basis-point quoted spread and 0.53 basis-point IBKR commission.

**Leadership transition and 2026 market regime.** Operationally, 2026 marked a generational handover inside Atlanta. On March 31, 2026, 30-year veteran **Henrique Braun** (formerly Chief Operating Officer and head of International Development, Latin America, Brazil, and Greater China/South Korea) succeeded **James Quincey** as Chief Executive Officer, while Quincey moved to Executive Chairman of the Board. On November 23, 2026—the busiest GDELT media day of Q4 with 68 mentions—Coca-Cola filed a Form 8-K announcing that **David Elkins** will succeed **John Murphy** as Executive Vice President and CFO in April 2027, with Murphy remaining President. Across 2026, our `sec-insiders` dataset recorded zero open-market insider purchases alongside routine executive option exercises and Rule 10b5-1 sales by Quincey, Murphy, and Braun (including Braun's 93,887-share sale on December 1 for $9.13 million).

Despite the executive turnover and modest post-announcement dips (−1.64% on Q3 earnings October 27; −1.14% on the November 23 CFO succession filing), `KO` surged **+37.23% year-to-date in 2026** (+9.33% in Q4 alone), compressing its dividend yield near 2.2%. More striking than the rally itself was its correlation flip: `KO`'s daily correlation with `SPY` dropped from its 33-year average of **+0.483** to **−0.162** in 2026, while its correlation with long-duration Treasuries (`TLT`) flipped from **−0.155** to **+0.127**.

## 2. Sixty-Five Years of Statistical Anatomy

Running `scripts/ticker_profile.py KO` across all 16,354 daily bars (`1962-01-02` to `2026-12-23`) reveals an asset whose headline return looks almost identical to ExxonMobil (`XOM`: +12.26%/yr, 23.02% vol, Sharpe 0.42), yet whose internal risk geometry is completely different:

| Profile Metric | Coca-Cola (`KO`) | Interpretation |
| --- | ---: | --- |
| History span | 1962-01-02 to 2026-12-23 | 16,354 daily bars (65 years; 0 gaps > 7 days) |
| Annualized return | +12.51% | Compounded with dividend reinvestment |
| Annualized volatility | 22.74% | Moderate single-stock volatility |
| Sharpe ratio (over `DTB3`) | 0.44 ± 0.12 | Durable long-run risk-adjusted compounding |
| Maximum drawdown | −68.23% | 1973-03-14 to 1974-10-04 (Nifty Fifty unwind) |
| Recovery time | 2,953 trading days | Nearly 12 years to reclaim the 1973 peak |
| Skew / Excess kurtosis | −0.06 / 15.85 | Symmetric returns with heavy crash and rally tails |
| Hill tail exponents (lower / upper) | 2.77 ± 0.10 / 2.78 ± 0.10 | Heavier tails than `XOM` (2.93 / 3.04) |
| Autocorrelation (lag 1 raw / abs) | +0.018 / +0.260 | Mild positive drift; strong volatility clustering |
| `SPY` beta (Newey-West) | 0.55 ± 0.02 | Textbook low-beta defensive blue chip |
| `AGG` beta (Newey-West) | +0.16 ± 0.13 | Positive bond-proxy duration exposure |

Four empirical signatures stand out for systematic strategy design:

1. **Valuation-bubble drawdowns last a decade:** `KO`'s worst loss was not the 2008 financial crisis or the 2020 pandemic, but the 1973–1974 Nifty Fifty collapse (−68.23%), which took 2,953 trading days to recover. Even a low-beta compounder suffers lost decades when bought at peak multiples (as in 1973 and 1998).
2. **Strong volatility clustering and calm-regime alpha:** Lag-1 absolute-return autocorrelation is +0.260 (+0.188 at lag 5, +0.124 at lag 21). Across `VIXCLS`/`T10Y2Y` regimes, `KO` earned +0.067%/day (Condition 1, 1.157% daily std) and +0.064%/day (Condition 2, 1.183% std) across the 65.2% of sessions in calm regimes, falling to −0.003%/day in Condition 3 (1.562% std) and +0.032%/day in Condition 4 (1.683% std).
3. **Clear macro and peer factor structure:** Over 54 to 65 years, `KO`'s daily returns correlate **+0.533** with `PEP` (jumping to +0.625 in 2026), **+0.474** with `PG`, **+0.436** with `CL.N`, **+0.515** with `MDLZ`, and **+0.522** with `PM`. Against macro variables, `KO` correlates **−0.095** with 10-year Treasury yield changes (`DGS10`, 16,185 days), **−0.152** with the broad trade-weighted U.S. dollar (`DTWEXBGS`, 5,254 days), and **+0.025** with ICE Sugar No. 11 futures (`SB=F`, 6,722 days; flipping to −0.103 in 2026).
4. **No causal graph shortcut:** Our dependency graph reports no usable causal edge pointing into `KO`, meaning any timing signal must earn its keep out of sample against a relentless passive compounder.

## 3. What the Academic Literature Predicts

To ground our ten strategies before running a single backtest, we paired existing repository reviews ([buffetts-alpha.md](../../docs/literature/buffetts-alpha.md), [betting-against-beta.md](../../docs/literature/betting-against-beta.md), [quality-minus-junk.md](../../docs/literature/quality-minus-junk.md), [pairs-trading.md](../../docs/literature/pairs-trading.md), [volatility-managed-portfolios.md](../../docs/literature/volatility-managed-portfolios.md)) with four new peer-reviewed literature reviews tailored to `KO`'s economic channels:

- **Low-volatility benchmark limits to arbitrage — Baker, Bradley & Wurgler (2011, *FAJ*; [low-volatility-benchmarks.md](../../docs/literature/low-volatility-benchmarks.md)):** Institutional managers judged on unlevered tracking error against the S&P 500 systematically underweight low-beta, high-alpha franchises like `KO` (0.55 beta), while behavioral demand bids up lottery-like high-beta stocks. This motivates both `ko-low-vol-defensive-flight` and `ko-staples-low-vol-rotation`.
- **Bond-like stocks and yield comovement — Baker & Wurgler (2012, *RAPS*; [bond-like-stocks.md](../../docs/literature/bond-like-stocks.md)):** Large, mature, profitable, dividend-paying stocks comove structurally with government bonds and respond to yield-curve predictors even when aggregate equities decouple from Treasuries. This directly motivates `ko-bond-proxy-rate-regime`.
- **Lagged multinational FX adjustment — Bartov & Bodnar (1994, *JF*; [multinational-fx-exposure.md](../../docs/literature/multinational-fx-exposure.md)):** Equity investors and analysts incorporate U.S. dollar moves into multinational earnings with a lag rather than instantaneously. With 60.1% international revenue and a −0.152 `DTWEXBGS` correlation, `KO` is a textbook test case for `ko-dollar-headwind-fx-regime`.
- **Brand equity as systematic risk reduction — Madden, Fehle & Fournier (2006, *JAMS*; [brand-equity-shareholder-value.md](../../docs/literature/brand-equity-shareholder-value.md)):** Strong consumer brands (led by Coca-Cola in Interbrand rankings) earn higher Fama-French risk-adjusted returns with significantly lower market beta. Together with Moskowitz & Grinblatt (1999), this motivates rotating across six entrenched consumer-brand franchises (`KO`, `PEP`, `PG`, `CL.N`, `WMT`, `MO`) in `ko-staples-momentum-rotation`.

## 4. The Ten-Strategy Experiment: Full Scoreboard

All ten strategies were pre-registered in `registry/strategies/ko-*.yaml` before running `scripts/backtest.py` and evaluated under identical transaction-cost, spread, volatility-targeting (20% annualized target over a 63-day window), and statistical gates (Deflated Sharpe Ratio ≥ 0.95, Romano-Wolf StepM, and excess return after costs and tax).

| Rank | Strategy | Verdict | Span (Bars) | Time in Market | Net Annual | Vol | Net Sharpe | Max DD | Benchmark Annual / Sharpe / DD | OOS Sharpe | DSR |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| 1 | `ko-earnings-surprise-drift` | rejected | 2019–2026 (1,926) | 73.6% | +9.57% | 14.7% | +0.522 | −26.8% | +11.88% / +0.545 / −37.1% | +0.724 | 0.926 |
| 2 | `ko-vix-trend-vol-target` | **candidate** | 1990–2026 (9,308) | 66.1% | +6.50% | 13.7% | +0.330 | −39.9% | +10.56% / +0.447 / −55.4% | +0.551 | **0.978** |
| 3 | `ko-staples-momentum-rotation` | **candidate** | 1962–2026 (16,206) | 92.7% | +9.07% | 16.9% | +0.320 | −58.4% | +14.40% / +0.594 / −56.5% | +0.548 | **0.995** |
| 4 | `ko-staples-low-vol-rotation` | **candidate** | 1962–2026 (16,141) | 94.9% | +8.83% | 17.1% | +0.316 | −57.2% | +14.57% / +0.603 / −56.5% | +0.580 | **0.994** |
| 5 | `ko-sugar-input-cost-regime` | rejected | 2000–2026 (6,678) | 33.5% | +4.11% | 8.5% | +0.296 | −19.9% | +7.46% / +0.379 / −40.9% | +0.518 | 0.936 |
| 6 | `ko-dollar-headwind-fx-regime` | rejected | 2006–2026 (5,209) | 36.4% | +3.56% | 8.8% | +0.246 | −14.5% | +10.34% / +0.561 / −40.9% | +0.444 | 0.869 |
| 7 | `ko-pep-relative-momentum` | rejected | 1972–2026 (13,626) | 36.6% | +5.02% | 11.0% | +0.095 | −37.0% | +10.62% / +0.352 / −68.4% | +0.510 | 0.758 |
| 8 | `ko-low-vol-defensive-flight` | rejected | 1993–2026 (8,469) | 38.1% | +2.61% | 11.3% | +0.062 | −47.4% | +9.17% / +0.404 / −55.4% | +0.285 | 0.641 |
| 9 | `ko-bond-proxy-rate-regime` | rejected | 1962–2026 (16,223) | 33.8% | +3.91% | 10.6% | −0.009 | −33.1% | +12.51% / +0.427 / −68.4% | +0.559 | 0.471 |
| 10 | `ko-pep-cola-pairs-reversion` | rejected | 1972–2026 (13,732) | 31.5% | +3.62% | 10.6% | −0.031 | −31.1% | +10.70% / +0.355 / −68.4% | +0.156 | 0.408 |

**Note, 2026-12-31 (#2762):** `ko-earnings-surprise-drift` now reads every earnings release since 2004, and its test starts in July 2012, not April 2019. Its Sharpe ratio is +0.454 against +0.488 for `KO` held, and its DSR is 0.958. So its verdict is now `candidate`, and four of the ten rules are candidates. It still doesn't beat `KO` held. The table and the text show the earlier run.

## 5. Autopsy of the Results: Five Empirical Lessons

### Lesson 1: Why Three Rules Passed DSR—Yet Still Lost to Buy-and-Hold

Unlike our zero-for-ten sweep on ExxonMobil (`XOM`), three `KO` strategies cleared the 0.95 Deflated Sharpe Ratio threshold: `ko-vix-trend-vol-target` (DSR 0.978), `ko-staples-momentum-rotation` (DSR 0.995), and `ko-staples-low-vol-rotation` (DSR 0.994). Each stayed invested for the majority of the sample (66.1% to 94.9% of trading days) and posted healthy post-publication out-of-sample Sharpe ratios (+0.548 to +0.580).

Yet every single one of those three candidates failed Romano-Wolf StepM and excess return after costs and tax. Look at the two 64-year consumer-staples rotations (`{KO, PEP, PG, CL.N, WMT, MO}`): equal-weight `1/N` compounded at **+14.40% to +14.57% per year** with a **+0.594 to +0.603 Sharpe ratio** and a −56.5% maximum drawdown. That basket combines six iconic multi-decade survivors—including Walmart and Altria—whose dividends and brand moats compounded relentlessly. Rotating monthly into only the top two names by momentum (+9.07%/yr, Sharpe +0.320) or the bottom two by 63-day volatility (+8.83%/yr, Sharpe +0.316) threw away diversification across four other compounders, paid monthly turnover costs, and scaled down exposure during calm periods. Inside a homogeneous staples peer group, momentum sorting and low-volatility sorting converged to almost identical results (+0.320 vs +0.316 Sharpe), both well behind simply holding all six equally.

### Lesson 2: The VIX-Trend Trilogy (`LNG` vs. `KO` vs. `XOM`)

Comparing the exact same weekly rule (`200d return > 0` and `VIXCLS < 30`, scaled to 20% target volatility) across three mega-cap deep dives reveals how asset volatility and cyclicality govern volatility-managed trend following:

- On high-volatility **Cheniere Energy (`LNG`, 94.7% vol)**: `lng-vix-trend-vol-target` cleared DSR 0.995 and **passed StepM**, avoiding catastrophic single-name crashes.
- On low-beta defensive **Coca-Cola (`KO`, 22.7% vol, 0.55 beta)**: `ko-vix-trend-vol-target` earned **candidate** status (DSR 0.978, Sharpe +0.330, cutting max drawdown from −55.4% to −39.9%, OOS Sharpe +0.551), because `KO`'s smooth trends survive a 200-day filter without excessive whipsaw—yet forfeiting 33.9% of days in Treasury bills still left it 0.117 Sharpe below passive `KO` (+0.447).
- On cyclical **ExxonMobil (`XOM`, 23.0% vol, 0.77 beta)**: `xom-vix-trend-vol-target` was **rejected** (DSR 0.804, Sharpe +0.141) because exiting at `VIXCLS >= 30` missed energy's violent V-shaped post-crisis rebounds.

### Lesson 3: Earnings Drift Posted the Highest Sharpe—and Missed DSR Only on Sample Length

`ko-earnings-surprise-drift` delivered the highest net Sharpe (+0.522) and highest annual return (+9.57%) of all ten rules, coming within 0.023 Sharpe of passive `KO` (+0.545) while cutting maximum drawdown from −37.1% to −26.8% and posting a +0.724 out-of-sample Sharpe. It missed the `candidate` gate only because our `alpha-vantage-earnings` history for `KO` spans 1,926 trading days (7.6 years), leaving DSR at 0.926 versus the 0.95 cutoff. The takeaway matches our S&P 100 evidence: post-earnings drift is real in `KO`, but it needs cross-sectional breadth (`pead-sp100-sue`, candidate, Sharpe +0.672) rather than a single ticker to clear multiple-testing bars.

### Lesson 4: Commodity & FX Filters Cut Drawdowns Sharply—at Too High an Opportunity Cost

Both macro-input rules delivered remarkably smooth equity curves:

- `ko-sugar-input-cost-regime` (`SB=F` 63-day return < 0) was the surprise #5 finisher (+4.11%/yr at 8.5% vol, Sharpe +0.296, DSR 0.936, OOS Sharpe +0.518), halving `KO`'s drawdown (−19.9% vs −40.9%) over 26 years.
- `ko-dollar-headwind-fx-regime` (`DTWEXBGS` 63-day return < 0) recorded the **smallest maximum drawdown of all ten strategies (−14.5% vs −40.9%)** over 20 years, with +3.56%/yr at 8.8% vol (Sharpe +0.246, DSR 0.869).

Why did both still lose to passive `KO`? Because Coca-Cola hedges currency and commodity inputs and raises concentrate prices during inflationary cycles. Sitting in T-bills for 64% to 67% of trading days kept both rules out of the market during strong-dollar or rising-sugar years like 2022, when `KO` gained +10.61% while both the S&P 500 and Treasury bonds tumbled.

### Lesson 5: The Bond-Proxy Trap and the Reversal of the Cola Wars

Two widely believed narratives failed outright over 54 to 65 years:

- **The bond-proxy trap (`ko-bond-proxy-rate-regime`, −0.009 Sharpe, DSR 0.471):** Even though `KO` carries a −0.095 daily correlation with 10-year yield changes over 65 years and a +0.16 `AGG` beta, holding `KO` only when `DGS10` sat below its 63-day mean earned less than three-month Treasury bills (+3.91%/yr vs +12.51%/yr for buy-and-hold). Pricing power let `KO` compound right through the 1962–1981 secular rising-rate era and the 2022 rate shock; conditioning on falling yields locked the rule out of decades of nominal dividend growth.
- **Cola Wars momentum beat pairs reversion (`+0.095` vs `−0.031` Sharpe):** On ExxonMobil versus Chevron (`XOM`/`CVX`), short-horizon pairs reversion beat relative momentum by +0.149 Sharpe over 65 years. On Coca-Cola versus PepsiCo (`KO`/`PEP`), the exact opposite happened: `ko-pep-relative-momentum` (+5.02%/yr, Sharpe +0.095, OOS Sharpe +0.510) beat `ko-pep-cola-pairs-reversion` (+3.62%/yr, Sharpe −0.031, finished dead last) by +0.126 Sharpe. Unlike two integrated oil supermajors tied to the same crude barrel, `KO`'s asset-light concentrate franchise and `PEP`'s snack-and-bottling conglomerate diverge structurally for years at a time, turning 21-day mean-reversion entries into catching falling relative knives.

## 6. Where `KO` Belongs in a Systematic Portfolio

The verdict from 65 years of data and ten pre-registered tests is unambiguous: **`KO` is a compounding engine to own cross-sectionally, not a single-stock macro timing vehicle.**

Across our broader registry, `KO` already participates in **26 candidate S&P 100 strategies**, led by quality, accounting discipline, payout, and earnings-drift rules: `accruals-sp100` (Sharpe +1.014), `sp100-buyback-capex-discipline` (+0.878), `sp100-gross-profitability-capex` (+0.847), `share-count-shrink-sp100` (+0.803), `quality-profit-safety-sp100` (+0.787), `gross-profitability-sp100` (+0.781), and `pead-sp100-sue` (+0.672). In those cross-sectional books, `KO`'s 0.55 market beta, 33%+ operating margins, and positive bond beta diversify cyclical and high-beta holdings without paying the cash-drag penalty of jumping in and out of Treasury bills. As a standalone asset, the three rules that cleared DSR (`ko-vix-trend-vol-target`, `ko-staples-momentum-rotation`, and `ko-staples-low-vol-rotation`) prove that low-beta smoothness can survive multiple-testing gates—yet even they could not outrun 65 years of uninterrupted syrup and dividends.
