# Ten Percent Cash, One-Point-Oh-Six Beta, and Zero Alpha Alone: Stress-Testing Ares Capital (ARCC)

Published 2026-12-29.

Ares Capital Corporation (`ARCC`) is the flagship public face of private credit. Over 22.2 years of daily history (`2004-10-05` to `2026-12-28`), `ARCC` compounded at `11.90%` a year. Yet its unadjusted share price barely moved, rising from $15.02 on its first day to $18.40 on December 28, 2026. Virtually every dollar of wealth came from cash distributions paid out under Regulated Investment Company (RIC) rules, which force Business Development Companies (BDCs) to distribute at least 90% of taxable income each year.

That income stream tempts investors to treat `ARCC` as a high-yielding bond substitute. The data says otherwise. Across 5,592 daily returns, `ARCC` carried `31.66%` annualized volatility, a `1.06 ± 0.05` beta to `SPY`, and a `79.37%` drawdown during the 2007–2009 financial crisis. At the same time, its daily correlation with aggregate bonds (`AGG`) was `-0.004` and its correlation with gold (`GLD`) was `-0.002`.

To test whether systematic rules can harvest `ARCC`'s floating-rate credit carry without absorbing its equity-like crashes, we reviewed three core academic studies on BDCs and private debt, compiled a full quarterly ticker report in [ARCC.md](../../docs/tickers/ARCC.md), and backtested ten distinct strategies across four families: standalone timing, intra-credit rotation, cross-asset barbells, and multi-asset stacks. Seven failed. Three passed the Deflated Sharpe Ratio (DSR) gate as `candidate` strategies, and zero passed StepM. The empirical pattern matches the academic literature almost to the decimal point.

## 1. The Instrument: Private Credit in a Public Equity Wrapper

`ARCC` (NASDAQ, CIK `1287750`) is an externally managed, closed-end BDC advised by Ares Capital Management LLC, a subsidiary of Ares Management Corporation. As of September 30, 2026, its portfolio stood at roughly $29.2 billion at fair value across 636 middle-market companies, concentrated in first-lien and second-lien floating-rate corporate loans. With a trailing 252-day median daily dollar volume of $98.42 million, `ARCC` is the most liquid single-name BDC on U.S. exchanges.

Governance has been defined by internal continuity. Kort Schnabel, who joined Ares in 2001, succeeded Kipp deVeer as CEO on April 30, 2025, while deVeer stayed on as Executive Vice President and Director. CFO Scott C. Lem joined Ares in 2003, and Co-Chairmen Mitchell Goldstein and Michael L. Smith co-head the Ares Credit Group.

The fourth quarter of 2026 brought two major balance-sheet milestones. On October 27, 2026, before the market open, `ARCC` reported Q3 2026 Core EPS of $0.46 per share (slightly below its $0.48 quarterly dividend, cushioned by $1.37 per share in taxable-income spillover) and NAV per share of $19.31. On the same morning, it announced a $2.6 billion stock-and-cash merger agreement to acquire MidCap Financial Investment Corporation (`MFIC`), expanding the combined portfolio above $31 billion and 800 borrowers when it closes in the first half of 2027. Shares dipped `-0.54%` (`-1.10%` less `SPY`) on the announcement day. In mid-December, `ARCC` closed an $878.8 million consolidated CLO securitization (ADL CLO 1) to refinance credit facilities, and shares fell `-2.48%` (`-1.21%` less `SPY`) on the December 15 ex-dividend date for the $0.48 Q4 payout.

## 2. What the Academic Literature Says

Three peer-reviewed and NBER studies frame `ARCC`'s return engine and its structural limits:

1. **Bank substitution drives BDC growth.** In [Direct Lenders in the U.S. Middle Market](../../docs/literature/direct-lenders-middle-market.md) (*Journal of Financial Economics*, 2024), Davydiuk, Marchuk, and Rosen assemble a panel of 53 BDCs across 2001–2023 (677 BDC-years). Using post-2008 banking regulations and finance-company failures as credit-supply shocks, they show BDCs step in directly when commercial banks retrench, raising borrower employment and patenting through capital and managerial assistance.
2. **Regulation pushes riskier borrowers to nonbanks at a ~190 bps spread.** In [Why Do Firms Borrow Directly from Nonbanks?](../../docs/literature/why-firms-borrow-from-nonbanks.md) (*Review of Financial Studies*, 2022), Chernenko, Erel, and Prilmeier study middle-market credit agreements from 2010 to 2015. Roughly one-third of loans come from nonbanks, and bank regulation explains about two-thirds of that share. Borrowers with negative EBITDA or leverage above 6x shift sharply to nonbanks and pay roughly 190 basis points more than bank loans. That spread explains `ARCC`'s high yield in expansions and its sharp credit-cycle drawdowns.
3. **Fees absorb gross alpha once equity beta is priced.** In [Risk-Adjusting the Returns to Private Debt Funds](../../docs/literature/risk-adjusting-private-debt-returns.md) (NBER Working Paper 32278, 2024), Erel, Flanagan, and Weisbach replicate Burgiss-MSCI private-debt cash flows (1992–2015 vintages) with public debt and equity benchmarks. Gross of fees, private debt earns positive abnormal returns (~13.9% gross vs. ~8.6% net). Net of management and incentive fees, alpha looks positive against debt-only indices but vanishes to statistical zero once equity risk factors enter the benchmark.

Alongside [Do Credit Default Swaps Still Lead?](../../docs/literature/do-credit-default-swaps-still-lead.md) (Gadgil, 2024), which shows pooled liquid credit leads slower-moving bond indices, these studies yield a testable prediction: `ARCC` should struggle to generate standalone timing alpha after fees and equity beta, but its near-zero duration and gold correlations should make it useful inside multi-asset portfolios.

## 3. Statistical Anatomy of `ARCC` (2004–2026)

From `scripts/ticker_profile.py ARCC` (`data_through: 2026-12-28`, `5,593` daily bars, zero gaps over seven calendar days):

| Metric | Value | Interpretation |
| --- | ---: | --- |
| Annual total return | 11.90% | Driven almost entirely by reinvested cash dividends ($1.51 to $18.40 adj. close) |
| Annual volatility | 31.66% | Equity-like risk, nearly twice high-yield bond volatility |
| Sharpe ratio (over `DTB3`) | 0.46 ± 0.21 | Respectable long-run drift, wide uncertainty |
| Max drawdown | -79.37% | 2007-02-22 to 2009-03-05 ($3.21 low); fast 292-day recovery |
| Skew / Kurtosis | 0.17 / 28.48 | Heavy symmetric tails (Hill $\alpha$: 1.93 lower, 1.91 upper) |
| Raw autocorrelation (lags 1, 5, 21) | -0.045, -0.028, -0.037 | Statistically negative short-horizon bounce (IID SE 0.013) |
| Abs. autocorrelation (lags 1, 5, 21) | 0.464, 0.442, 0.286 | Extreme volatility clustering across weeks |
| `SPY` corr / beta | 0.633 / 1.06 ± 0.05 | Full stock-market beta hidden inside a credit wrapper |
| `AGG` corr / beta | -0.004 / -0.03 ± 0.25 | Zero aggregate bond sensitivity (floating-rate loan book) |
| `GLD` corr / beta | -0.002 / -0.00 ± 0.05 | Completely orthogonal to gold |

Macro regimes under `VIXCLS` and `T10Y2Y` highlight the tail asymmetry. In Condition 1 (low VIX, positive Treasury slope, `41.6%` of days), `ARCC` averaged `+0.121% ± 0.024%/d` with `1.174%` daily standard deviation. In Condition 3 (`1.7%` of days), mean return plunged to `-0.794% ± 0.349%/d`, while Condition 4 (`7.7%` of days) exploded to `4.582%` daily standard deviation.

Two numbers in that table govern everything that happened in our backtests: the **292-day post-crash recovery** (meaning V-shaped rebounds punish slow trend exits) and the **zero correlation to `AGG` and `GLD`** (meaning cross-asset pairing has real diversification room).

## 4. Ten Strategies Tested: Complete Results

Every strategy was specified before testing, run through `scripts/backtest.py` with full equity costs, slippage, and `DTB3` cash returns, and judged by Deflated Sharpe Ratio (DSR) and Romano-Wolf StepM against its own buy-and-hold or `1/N` benchmark.

| Strategy | Horizon | Window | Net Return | Net Vol | Net Sharpe | Bench Sharpe | Max DD (Bench) | DSR | StepM | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| [`arcc-gld-income-gold-barbell`](../../registry/strategies/arcc-gld-income-gold-barbell.md) | Monthly | 2005–2026 | +7.40% | 11.42% | +0.545 | +0.567 | -27.67% (-49.60%) | Pass | Fail | **candidate** |
| [`arcc-credit-spectrum-stack`](../../registry/strategies/arcc-credit-spectrum-stack.md) | Monthly | 2003–2026 | +6.49% | 9.89% | +0.515 | +0.490 | -19.87% (-29.42%) | Pass | Fail | **candidate** |
| [`arcc-spy-equity-credit-rotation`](../../registry/strategies/arcc-spy-equity-credit-rotation.md) | Monthly | 1993–2026 | +6.61% | 12.17% | +0.400 | +0.495 | -20.15% (-46.73%) | Pass | Fail | **candidate** |
| [`arcc-vol-managed-trend`](../../registry/strategies/arcc-vol-managed-trend.md) | Monthly | 2005–2026 | +4.46% | 11.11% | +0.310 | +0.402 | -22.13% (-80.18%) | Fail | Fail | rejected |
| [`arcc-tlt-duration-barbell`](../../registry/strategies/arcc-tlt-duration-barbell.md) | Monthly | 2003–2026 | +3.58% | 10.38% | +0.228 | +0.396 | -22.28% (-45.21%) | Fail | Fail | rejected |
| [`arcc-bkln-floating-rate-switch`](../../registry/strategies/arcc-bkln-floating-rate-switch.md) | Monthly | 2005–2026 | +3.40% | 9.37% | +0.228 | +0.342 | -23.27% (-80.18%) | Fail | Fail | rejected |
| [`arcc-bdc-peer-momentum`](../../registry/strategies/arcc-bdc-peer-momentum.md) | Monthly | 2005–2026 | +1.43% | 13.25% | +0.039 | +0.391 | -38.82% (-74.66%) | Fail | Fail | rejected |
| [`arcc-hyg-credit-leadlag`](../../registry/strategies/arcc-hyg-credit-leadlag.md) | Weekly | 2007–2026 | +1.39% | 9.52% | +0.034 | +0.422 | -30.14% (-78.16%) | Fail | Fail | rejected |
| [`arcc-vix-curve-regime-gate`](../../registry/strategies/arcc-vix-curve-regime-gate.md) | Weekly | 2005–2026 | +0.20% | 11.54% | -0.087 | +0.400 | -38.85% (-80.18%) | Fail | Fail | rejected |
| [`arcc-short-term-reversal`](../../registry/strategies/arcc-short-term-reversal.md) | Weekly | 2005–2026 | +0.50% | 7.08% | -0.158 | +0.400 | -27.85% (-80.18%) | Fail | Fail | rejected |

## 5. Post-Mortem: Why Seven Failed and Three Survived

### A. Standalone timing destroys BDC carry (`0/4` candidates)

Every standalone timing rule on `ARCC` slashed max drawdown from `-80.18%` down to `-22.13%` through `-38.85%`, yet every single one trailed `ARCC` buy-and-hold (`+0.400` to `+0.422` Sharpe) badly on risk-adjusted return:

- **Volatility-managed trend (`arcc-vol-managed-trend`, `+4.46%/yr`, `+0.310` Sharpe)** was the best standalone rule, cutting max drawdown by nearly three-quarters (`-22.13%` vs. `-80.18%`). Yet scaling down during elevated volatility and waiting for a positive 200-day trend meant sitting in cash through the explosive 2009–2010 and 2020 V-shaped credit recoveries—precisely when BDC discounts to NAV snapped shut and yields compounded fastest.
- **VIX and yield-curve gating (`arcc-vix-curve-regime-gate`, `+0.20%/yr`, `-0.087` Sharpe)** fell into a textbook macro trap. Requiring `T10Y2Y > 0` forced the strategy out of `ARCC` for almost the entire 2022–2024 inverted-curve cycle—the exact regime when SOFR rose above 5% and `ARCC`'s floating-rate loan book printed record net investment income.
- **High-yield credit lead-lag (`arcc-hyg-credit-leadlag`, `+1.39%/yr`, `+0.034` Sharpe)** proved that weekly `HYG` 63-day trend flips are too noisy for a high-carry BDC. Whipsaws and weekly trading costs ate nearly all excess return over T-bills.
- **Short-term weekly reversal (`arcc-short-term-reversal`, `+0.50%/yr`, `-0.158` Sharpe)** confirmed that `ARCC`'s `-0.045` lag-1 autocorrelation does not survive weekly execution costs or the opportunity cost of missing sustained dividend-carry uptrends.

### B. Staying inside the credit silo—or trusting long duration—also failed (`0/3` candidates)

Rotating inside credit or pairing `ARCC` with long-duration Treasuries did not fix the problem:

- **Floating-rate switch (`arcc-bkln-floating-rate-switch`, `+3.40%/yr`, `+0.228` Sharpe)** paired `ARCC` with senior bank loans (`BKLN`). Both sell off together during liquidity crunches, so switching between them cut drawdown (`-23.27%` vs. `-80.18%`) mainly through the 200-day cash exit while lagging `1/N` (`+0.342` Sharpe).
- **BDC peer rotation (`arcc-bdc-peer-momentum`, `+1.43%/yr`, `+0.039` Sharpe)** rotated across `ARCC`, `GBDC`, and `HTGC`. Because public BDCs share one dominant credit-and-funding factor, chasing trailing 126-day winners among three correlated BDCs produced whipsaw turnover and a `-38.82%` drawdown against `+0.391` Sharpe for `1/N`.
- **Duration barbell (`arcc-tlt-duration-barbell`, `+3.58%/yr`, `+0.228` Sharpe)** looked ideal on paper because `ARCC` has `-0.004` correlation with aggregate bonds. In practice, the 2022–2024 Treasury bear market inflicted repeated trend whipsaws on `TLT`, dragging the barbell well below `1/N` (`+0.396` Sharpe).

### C. Orthogonal multi-asset pairings produced all three DSR candidates (`3/3` candidates)

Every strategy that cleared the Deflated Sharpe Ratio gate combined `ARCC` with genuinely distinct asset classes—and every one cut max drawdown by 32% to 57% relative to `1/N`:

1. **`arcc-credit-spectrum-stack` (`ARCC`, `HYG`, `LQD`, `IEF`, `GLD` — `+6.49%/yr`, `9.89%` vol, `+0.515` Sharpe, `-19.87%` max DD, `candidate`).** This was the **only strategy in the entire ten-strategy study to beat its `1/N` benchmark on both annual return (`+6.49%` vs. `+6.08%`) and net Sharpe (`+0.515` vs. `+0.490`)**, and the only one to pass the `after the source` post-publication check. Giving dual momentum a full five-rung ladder—from leveraged private credit down through high yield, investment grade, intermediate Treasuries, and gold—allowed it to harvest `ARCC` in credit expansions and rotate into `IEF` or `GLD` rather than sitting idle in T-bills or getting crushed in `TLT`.
2. **`arcc-gld-income-gold-barbell` (`ARCC`, `GLD` — `+7.40%/yr`, `11.42%` vol, `+0.545` Sharpe, `+0.760` Sortino, `-27.67%` max DD, `candidate`).** Exploiting `ARCC`'s `-0.002` correlation with gold delivered the highest absolute Sharpe and Sortino ratios of all ten tests. Unlike `TLT`, gold did not suffer a structural bear market during the 2022–2026 inflation-and-rate-hike regime, allowing the trend-filtered inverse-volatility barbell to nearly match `1/N`'s Sharpe (`+0.567`) while cutting max drawdown from `-49.60%` to `-27.67%`.
3. **`arcc-spy-equity-credit-rotation` (`ARCC`, `SPY`, `TLT` — `+6.61%/yr`, `12.17%` vol, `+0.400` Sharpe, `-20.15%` max DD, `candidate`).** Across 33 years (`1993–2026`, `8,323` bars), rotating across broad equities, private credit, and long Treasuries passed DSR and cut max drawdown by more than half (`-20.15%` vs. `-46.73%`), though it lagged `1/N` (`+0.495` Sharpe) because `SPY`'s secular bull run penalized cash exits.

Crucially, **zero of ten strategies passed StepM**. Even the three DSR candidates did not clear the strictest multiple-testing hurdle against their `1/N` benchmarks. That result echoes Erel, Flanagan, and Weisbach (2024): private credit is not a free-lunch alpha generator after fees and equity beta.

## 6. Practical Takeaways and Caveats

- **Treat `ARCC` as floating-rate equity-beta carry, not fixed income.** Sizing `ARCC` as a bond sleeve understates its `1.06` equity beta and `-79.37%` crisis drawdown.
- **Do not time `ARCC` into cash on yield-curve inversions.** Floating-rate middle-market loans earn their widest net interest margins when short rates rise and the curve inverts.
- **Pair `ARCC` with orthogonal sleeves (`GLD`, `IEF`, `LQD`, `HYG`) rather than peer BDCs.** Our only strategy that beat `1/N` on both return and Sharpe (`arcc-credit-spectrum-stack`) and our highest-Sharpe pairing (`arcc-gld-income-gold-barbell`) both relied on cross-asset orthogonality rather than single-name timing.
- **Caveats.** **Survivorship:** `ARCC` is the largest surviving BDC from 2004; crisis-era peers failed or merged at steep discounts. **Tax drag:** U.S. taxable investors pay ordinary-income tax rates on most BDC distributions, which our pre-tax dividend reinvestment series overstates in taxable accounts (making tax-advantaged wrappers materially better for holding `ARCC`). **Missing fundamental series:** Our store lacks point-in-time quarterly NAV per share and loan non-accrual rates, leaving price-to-NAV valuation strategies untested until those series are added.
