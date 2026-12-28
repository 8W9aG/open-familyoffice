# Minus Zero Point Ten Alone, Shared-Pool Gold Paired: Seventeen Years of VGSH Across Ten Systematic Tests

Published 2026-12-28.

On December 9, 2026, the Federal Open Market Committee voted 12 to 0 to raise the federal funds target range by 25 basis points to 4.00%–4.25%, resuming tightening after its October 28 pause amid sticky inflation. If you only knew textbook bond math, you would expect a short-term Treasury ETF to fall on a rate hike. Instead, Vanguard Short-Term Treasury ETF (`VGSH`) rose 0.07% on December 9 and touched an all-time adjusted high of $57.78 six days later before closing at $57.49 on December 24 (+0.85% in Q4 2026, +1.30% year to date). Two-year Treasury yields had already repriced from 4.45% to 4.85% in November as markets absorbed hawkish inflation data and guidance — a textbook demonstration of Gürkaynak, Sack, and Swanson's (2005) finding that central bank *words* (the path factor) move 2-year Treasuries well before the vote itself.

That calm surface hides a sharper statistical puzzle. Across its full 17.1-year daily tape from `2009-11-23` through `2026-12-24` (4,298 trading days), `VGSH` compounded at just 1.40% per year with 1.39% annual volatility — delivering a **Sharpe ratio over three-month Treasury bills (`DTB3`) of -0.10 +/- 0.24**. Why does a $36B–$41B, 3-basis-point Vanguard fund with a 2 bps bid-ask spread and $208.27 million in median daily dollar volume underperform 3-month bills over seventeen years? And why would a systematic portfolio ever touch an asset with a negative standalone Sharpe ratio?

To test that question rigorously, we onboarded `VGSH` into the repository (including HMRC offshore reporting-fund verification under ISIN `US92206C1027`, effective `2010-09-01`, ref `V0020-0007`), reviewed three foundational Treasury papers in `docs/literature/`, published the full eight-section research report in [docs/tickers/VGSH.md](../../docs/tickers/VGSH.md), and backtested ten distinct `vgsh-*` strategies sequentially through `2026-12-24`.

The empirical verdict splits cleanly down the middle — **5 `candidate`, 5 `rejected`, 6 Romano-Wolf `StepM` passes, and 1 rare shared-pool qualifier**:

- **Zero of four standalone `VGSH` timers passed.** Even the best standalone rule (`vgsh-yield-curve-steep-trend`, gated on `T10Y2Y > 0`) flipped buy-and-hold's `-0.391` Sharpe to `+0.148` and slashed drawdown from `-5.87%` to `-0.97%`, yet still failed the 0.95 deflated Sharpe ratio (DSR) gate (`0.725`).
- **Rotating strictly inside Treasuries (`vgsh-tlt-curve-duration-switch`) also failed (`0.016` Sharpe, `0.532` DSR).**
- **Five of five risk-asset safe-harbor switches passed as `candidate` — and `vgsh-gld-gold-short-treasury-barbell` cleared EVERY gate in the repository, including the shared-pool exposure-null (`null_p = 0.021`, `0.640` Sharpe vs `0.494` 1/N, `-19.91%` max DD, `+5.46%` FF5+Mom alpha at `0.03` equity beta and `2.5%` R-squared).**

## 1. Three Academic Pillars Explaining Short-Term Treasuries

Before running a single backtest, we added three foundational fixed-income papers to `docs/literature/`:

1. **The Treasury convenience yield — [Krishnamurthy & Vissing-Jorgensen (2012)](../../docs/literature/aggregate-demand-treasury-debt.md).** In *The Aggregate Demand for Treasury Debt* (*Journal of Political Economy* 120(2), 233–267), the authors prove that investors treat U.S. Treasuries as money-like safe assets, bidding down average Treasury yields by **73 basis points per year** across 1926–2008 (roughly 46 bps for liquidity and 26 bps for safety). Because `VGSH`'s 1- to 3-year notes sit right beside cash on the liquidity spectrum, investors pay that convenience yield up front in the form of near-zero standalone excess return over `DTB3`. You do not buy `VGSH` for standalone alpha; you buy it for crisis liquidity and negative equity correlation.
2. **Forward-rate term premiums — [Fama & Bliss (1987)](../../docs/literature/fama-bliss-forward-rates.md).** In *The Information in Long-Maturity Forward Rates* (*AER* 77(4), 680–692), Fama and Bliss show that the strict expectations hypothesis fails at 1- and 2-year horizons (spot-change R-squared near zero) while forward-spot spreads predict 1-year excess returns on 2- to 5-year Treasuries through time-varying term premiums. Steep yield curves pay roll-down and carry for holding 1- to 3-year notes over bills; inverted curves punish it.
3. **Target factor versus path factor — [Gürkaynak, Sack & Swanson (2005)](../../docs/literature/monetary-policy-actions-statements.md).** In *Do Actions Speak Louder Than Words?* (*IJCB* 1(1), 55–93), high-frequency FOMC event studies reject single-factor monetary models. Immediate rate surprises ("target factor") dominate overnight rates and decay quickly, whereas FOMC statements about future policy ("path factor") drive 2-year, 5-year, and 10-year yields. Because `VGSH` carries 1.8–1.9 years of duration, it sits squarely on the path-factor sweet spot.

## 2. The 17.1-Year Statistical Profile of `VGSH`

Our quantitative profile (`scripts/ticker_profile.py VGSH`, 4,298 daily bars from `2009-11-23` through `2026-12-24`) explains both why standalone `VGSH` lags bills and why it shines inside multi-asset switches:

| Metric | Value (`2009-11-23` to `2026-12-24`) |
| --- | ---: |
| Annualized return (CAGR) | 1.40% |
| Annualized volatility | 1.39% |
| Sharpe ratio over `DTB3` | -0.10 +/- 0.24 |
| Largest drawdown (recovery) | -5.70% (2021-04-20 to 2022-10-20; 573d) |
| Daily skewness / kurtosis | +0.54 / 11.95 (normal = 3) |
| Hill tail alpha (lower / upper) | 2.48 +/- 0.17 / 2.55 +/- 0.17 |
| Raw autocorrelation (lag 1 / 5 / 21) | -0.078 / +0.021 / +0.006 (SE 0.015) |
| Absolute autocorrelation (lag 1 / 5 / 21) | 0.278 / 0.213 / 0.165 |
| `SPY` correlation / Newey-West beta | -0.166 / -0.01 +/- 0.00 |
| `AGG` / `GLD` / `BTC-USD` correlation | 0.668 / 0.257 / -0.015 |
| 252d median daily dollar volume | $208.27 million (3.57M shares) |
| Vanguard 30-day median spread (`VGSH.yaml`) | 2 bps |

Four features jump off the page:

- **Negative equity correlation and crisis right tail.** `VGSH` correlates at `-0.166` with `SPY`, displays `+0.54` positive daily skewness, and earns its strongest daily returns during equity stress: `+0.059%/day` in Condition 3 and `+0.011%/day` in Condition 4, versus `+0.001%/day` in calm Condition 1.
- **Sharp daily mean reversion.** Lag-1 raw autocorrelation is `-0.078` (more than five standard errors below zero against a 0.015 Bartlett SE), reflecting ETF closing-price bounce around underlying Treasury NAV. Fast weekly momentum should get shredded by that microstructure noise.
- **Strong rate-regime volatility clustering.** Absolute-return autocorrelation reaches `0.278` at lag 1 and `0.213` at lag 5, separating zero-rate calm (2012–2015, 2020) from inflation-tightening regimes (2021–2023, late 2026).
- **The 2021–2022 rate shock was the entire drawdown.** `VGSH`'s `-5.70%` maximum loss (`2021-04-20` to `2022-10-20`, 573 trading days to recover) wiped out years of thin carry and pulled the 17.1-year Sharpe over `DTB3` below zero.

## 3. Ten Systematic Strategies Tested on `VGSH`

We designed ten `vgsh-*` strategies split into two economic questions:

1. **Can standalone timing or Treasury curve rotation beat `DTB3`?** We tested four single-ticker `VGSH` rules — monthly 200-day volatility-managed trend (`vgsh-vol-managed-long-trend`), a Fama-Bliss `T10Y2Y > 0` steep-curve gate (`vgsh-yield-curve-steep-trend`), a Krishnamurthy-Vissing-Jorgensen `VIXCLS > 20` flight-to-safety gate (`vgsh-vix-stress-flight-to-safety`), and weekly 21d/63d momentum (`vgsh-short-term-momentum-weekly`) — plus a pure Treasury duration switch (`vgsh-tlt-curve-duration-switch`).
2. **How well does `VGSH` perform as a safe-harbor parking leg against risk assets?** We tested five monthly 126-day dual-momentum switches pairing `VGSH` with `GLD` (`vgsh-gld-gold-short-treasury-barbell`), `NVDA` (`vgsh-nvda-silicon-safe-harbor`), `SMH` (`vgsh-smh-semi-treasury-barbell`), `SPY` (`vgsh-spy-equity-treasury-switch`), and `QQQ` (`vgsh-qqq-nasdaq-safe-harbor`).

### Full Post-Test Scorecard

| Strategy | Verdict | Net CAGR | Vol | Net Sharpe | Max DD | BM Sharpe | DSR | StepM | Pool | FF5+Mom Alpha |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: |
| `vgsh-gld-gold-short-treasury-barbell` | **candidate** | 7.32% | 9.08% | **0.640** | -19.91% | 0.494 | 0.998 | **Pass** | **PASS** (`p=0.021`) | **+5.46% +/- 1.92%** |
| `vgsh-nvda-silicon-safe-harbor` | **candidate** | **10.05%** | 11.58% | **0.744** | -25.29% | 0.705 | 1.000 | **Pass** | Fail | **+6.82% +/- 1.98%** |
| `vgsh-smh-semi-treasury-barbell` | **candidate** | 7.06% | 10.55% | 0.570 | -19.58% | 0.449 | 0.998 | **Pass** | Fail | +2.85% +/- 1.64% |
| `vgsh-spy-equity-treasury-switch` | **candidate** | 6.17% | 9.70% | 0.433 | -28.01% | 0.457 | 0.994 | Fail | Fail | -1.06% +/- 1.11% |
| `vgsh-qqq-nasdaq-safe-harbor` | **candidate** | 5.90% | 11.54% | 0.407 | -23.11% | 0.282 | 0.983 | **Pass** | Fail | +0.79% +/- 1.52% |
| `vgsh-yield-curve-steep-trend` | rejected | 1.73% | 0.82% | 0.148 | -0.97% | -0.391 | 0.725 | **Pass** | Fail (`p=0.052`) | +0.25% +/- 0.18% |
| `vgsh-vol-managed-long-trend` | rejected | 1.66% | 0.93% | 0.044 | -1.08% | -0.391 | 0.571 | **Pass** | Fail | +0.19% +/- 0.21% |
| `vgsh-tlt-curve-duration-switch` | rejected | 1.72% | 5.94% | 0.016 | -15.01% | 0.095 | 0.532 | Fail | Fail | +1.04% +/- 1.16% |
| `vgsh-vix-stress-flight-to-safety` | rejected | 1.56% | 0.55% | -0.016 | **-0.91%** | -0.322 | 0.473 | Fail | Fail | +0.10% +/- 0.11% |
| `vgsh-short-term-momentum-weekly` | rejected | 1.23% | 0.82% | -0.444 | -4.33% | -0.322 | 0.034 | Fail | Fail | -0.15% +/- 0.18% |

## 4. Four Key Empirical Findings

### Finding 1: The Shared-Pool Breakthrough — `vgsh-gld-gold-short-treasury-barbell`

Passing the repository's shared-pool gate is rare: a strategy must beat random exposure-matched entries on the exact same tickers at `p < 0.05` while clearing DSR, StepM, and drawdown checks. **`vgsh-gld-gold-short-treasury-barbell` cleared every single gate (`null_p = 0.021`, `DSR = 0.998`, `StepM = Pass`, `pool = True`).**

Over 21.2 years (`2005-10-04` to `2026-12-24`), rotating monthly between gold (`GLD`) and short-term Treasuries (`VGSH`) at a 10% volatility target delivered **7.32% CAGR at 9.08% volatility (0.640 Sharpe, 0.912 Sortino)** — beating static 1/N buy-and-hold (`0.494` Sharpe) by nearly 0.15 Sharpe points and cutting maximum drawdown by a third (`-19.91%` vs `-29.41%`). Even more striking is its factor profile: **+5.46% +/- 1.92% annual FF5+Mom alpha with an equity-market beta of just 0.03 and an R-squared of 2.5%**, plus a post-2013 out-of-sample Sharpe of **0.791 versus 0.586** for 1/N.

Why did `GLD` + `VGSH` qualify for the shared pool when high-Sharpe equity pairs like `NVDA` + `VGSH` (`0.744` Sharpe, `null_p = 0.872`) did not? Because gold endures decade-long dead zones (like 2012–2018) interspersed with powerful monetary-inflation bull markets (2006–2011, 2019–2026). Switching into `VGSH` during gold's multi-year bear markets adds genuine timing value that random exposure-matched entries cannot replicate.

### Finding 2: Fama & Bliss (1987) Works Directionally on Standalone `VGSH` — Just Not Enough to Clear DSR

All four standalone `VGSH` rules were rejected on DSR, yet comparing them reveals clear economic structure:

- Buy-and-hold `VGSH` over `2010-10-04` to `2026-12-24` earned `1.10%/yr`, `-0.391` Sharpe, and `-5.87%` max drawdown.
- Adding the **Fama-Bliss `T10Y2Y > 0` steep-curve gate** (`vgsh-yield-curve-steep-trend`) lifted CAGR to `1.73%`, flipped Sharpe from `-0.391` to **`+0.148`** (a +0.54 Sharpe improvement!), cut max drawdown by **83%** (from `-5.87%` to `-0.97%`), passed `StepM`, and missed the `0.05` exposure-null by just `0.002` (`null_p = 0.0519`).
- Yet even after dodging the entire 2021–2022 rate shock, `0.148` Sharpe over `DTB3` only yields a `0.725` DSR. That is Krishnamurthy and Vissing-Jorgensen's 73 bps convenience yield in action: short-term Treasuries do not pay enough standalone risk premium over bills to justify a standalone timing strategy.
- Meanwhile, **weekly momentum (`vgsh-short-term-momentum-weekly`) was a disaster (`-0.444` Sharpe, `0.034` DSR)** — confirming our pre-test warning that `-0.078` lag-1 daily mean reversion and 6x higher turnover (`0.0376` vs `0.0059`) destroy fast bond timers.

### Finding 3: Rotating Inside Nominal Treasuries (`VGSH` vs `TLT`) Failed

`vgsh-tlt-curve-duration-switch` cut `TLT`+`VGSH` drawdown almost in half (`-15.01%` vs `-29.09%`), yet still finished with `1.72%` CAGR, `0.016` Sharpe (below 1/N's `0.095`), and `0.532` DSR (`rejected`). Both legs are nominal U.S. government debt; during the 2020–2023 inflation shock, moving from `TLT` to `VGSH` merely slowed the bleeding rather than finding an asset that benefits from inflation (like `GLD`).

### Finding 4: `VGSH` Is an Elite Safe Harbor for High-Volatility Equities

Across all four equity + `VGSH` switches, `VGSH` delivered massive drawdown compression:

- **`vgsh-nvda-silicon-safe-harbor`**: `10.05%` CAGR, `0.744` Sharpe (vs `0.705` 1/N), `-25.29%` max DD (vs `-89.72%`), `StepM` pass, `+6.82%` FF5+Mom alpha, post-2013 OOS Sharpe `1.388` (vs `1.238`).
- **`vgsh-smh-semi-treasury-barbell`**: `7.06%` CAGR, `0.570` Sharpe (vs `0.449` 1/N), `-19.58%` max DD (vs `-72.98%`), `StepM` pass, post-2013 OOS Sharpe `1.104` (vs `0.984`).
- **`vgsh-qqq-nasdaq-safe-harbor`**: `5.90%` CAGR, `0.407` Sharpe (vs `0.282` 1/N), `-23.11%` max DD (vs `-82.96%`), `StepM` pass.
- **`vgsh-spy-equity-treasury-switch`**: `6.17%` CAGR, `0.433` Sharpe (vs `0.457` 1/N), `-28.01%` max DD (vs `-49.41%`), `candidate` (StepM fail).

## 5. Honest Caveats and Practical Conclusion

Two caveats deserve emphasis. First, `VGSH` launched in November 2009, so the multi-asset backtests starting in 1993 (`SPY`), 1999 (`NVDA`), 2000 (`QQQ`), 2001 (`SMH`), or 2005 (`GLD`) hold the risk asset and three-month Treasury bills before late 2009; the post-2013 out-of-sample splits (`0.791` Sharpe on `GLD`-`VGSH`, `1.388` on `NVDA`-`VGSH`, `1.104` on `SMH`-`VGSH`) confirm that the results hold cleanly once `VGSH` is live. Second, `VGSH` offers almost no advantage over `DTB3` bills during calm markets — its value is as a low-friction, 2-bps-spread, HMRC-reporting sanctuary that rallies slightly in panics (`+0.059%/day` in Condition 3) and keeps capital intact while waiting for high-volatility assets to resume their uptrends.

The verdict from seventeen years of data and ten systematic tests is crystal clear: **do not trade `VGSH` alone for alpha, and do not rotate it solely against long Treasuries — pair it as the sovereign parking leg against gold (`vgsh-gld-gold-short-treasury-barbell`, our shared-pool winner) or volatile growth equities (`NVDA`, `SMH`, `QQQ`), where its convenience yield becomes a feature rather than a drag.**
