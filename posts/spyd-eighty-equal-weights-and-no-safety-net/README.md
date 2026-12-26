# Eighty Equal Weights and No Safety Net: Why Ten-Year Yields and Gold Beat Short-Rate Timing on SPYD

The SPDR Portfolio S&P 500 High Dividend ETF (`SPYD`) is the bluntest instrument in the income-equity aisle. For 7 basis points a year, State Street buys the 80 highest-yielding stocks in the S&P 500, weights every stock equally at 1.25%, and resets the basket every January and July with no profitability, payout-coverage, or dividend-growth screen. Over 2,810 trading days from `2015-10-22` through `2026-12-24`, that mechanical formula returned **+9.06%/yr** at **19.32% volatility** (**0.43 ± 0.30** Sharpe over three-month bills), lagged `SPY` in seven of eleven full calendar years, and suffered a **−46.38%** Covid crash drawdown. We reviewed three foundational papers around its mechanics, refreshed [docs/tickers/SPYD.md](../../docs/tickers/SPYD.md) through `2026-12-24`, and tested **10 systematic strategies** across monetary policy, yield-curve duration, cross-asset barbells, peer momentum duels, and volatility-managed trend filters. Only **4 of 10** passed the Deflated Sharpe Ratio (DSR) gate as `candidate`, **1 of 10** (`spyd-gld-income-gold-barbell`) passed `StepM`, and **0 of 10** passed the strict `excess after costs and tax` test. Yet the dispersion across the 10 tests tells a sharp structural story: switching on 10-year Treasury yields (`DGS10`) against `VGT` delivered **+16.38%/yr** and **+0.815** Sharpe (beating `1/N` on return, Sharpe, and drawdown), whereas switching on short-term policy rates (`DTB3`) failed (**rejected**, **−46.52%** drawdown) and gating `SPYD` with `VIXCLS < 25` destroyed returns (**−0.088** Sharpe).

## 1. Anatomy of an Unscreened Equal-Weight Yield Basket

Most investors hear "S&P 500 High Dividend" and imagine a defensive sleeve of blue-chip consumer staples and pharmaceuticals. `SPYD`'s construction rules produce something quite different.

- **Index rules and buffer:** S&P Dow Jones Indices ranks all S&P 500 members by indicated annual dividend yield at the close of December and June. The top 64 enter automatically, existing members ranked up to 96 remain until the basket reaches 80 names, and every constituent resets to an equal 1.25% weight after the close on the last business day of January and July.
- **No quality filter:** Unlike `SCHD` (which requires ten consecutive years of dividends and screens on cash-flow-to-debt, return on equity, and five-year dividend growth), `SPYD` admits any S&P 500 company whose falling share price pushes its trailing yield into the top 80.
- **Sector concentration:** In late 2026, roughly **25%** of `SPYD` sits in **Real Estate (REITs)**, followed by **Consumer Staples (~13.5%)**, **Financials (~12%–13%)**, **Utilities (~10%)**, and **Consumer Discretionary (~9%)**, with minimal mega-cap technology.
- **Scale, liquidity, and tax:** Assets stand near **\$7.4B–\$7.5B** at a **0.07%** expense ratio, with 252-day median volume of **1.17M shares** (**\$55.70M/day**) and a **2 bps** quoted spread. Dividends pay quarterly (~4.3%–4.6% annual yield, with 2026 ex-dates on `2026-03-23`, `2026-06-22`, `2026-09-21`, and `2026-12-21` at 1.40%). For UK taxable investors, `SPYD` (ISIN `US78468R7888`) is **not** on HMRC's approved offshore reporting-fund list (`open_familyoffice/offshore_funds/__init__.py`), meaning every realized disposal gain is taxed as offshore income rather than capital gains. For US investors, its ~25% REIT allocation generates ordinary non-qualified dividends in practice.

## 2. Eleven Years of Empirical Reality (2015–2026)

From `2015-10-22` to `2026-12-24` (`scripts/ticker_profile.py SPYD`), `SPYD` behaves far more like a levered REIT-and-value basket than a low-risk equity core:

| Metric | SPYD (2015–2026) | Key takeaway |
| --- | ---: | --- |
| Annual return | +9.06% | Lagged `SPY` in 7 of 11 full years |
| Annual volatility | 19.32% | Comparable to broad equities despite 0.83 beta |
| Sharpe over `DTB3` | 0.43 ± 0.30 | Wide confidence band over 11.2 years |
| Max drawdown | −46.38% | `2020-01-16` to `2020-03-23`; 338-day recovery |
| Skew / Kurtosis | −0.61 / 23.35 | Heavy Covid tail; Hill α lower 2.49, upper 2.56 |
| Lag-1 raw / abs autocorr | −0.067 / 0.440 | Mild 1-day reversal; severe volatility clustering |
| `SPY` correlation / beta | +0.758 / 0.83 ± 0.05 | Low average beta hides crisis tail risk |

Its peer correlation structure across our local store exposes what `SPYD` actually owns:

- **Closer to REITs and small caps than to the S&P 500:** `SPYD` correlates at **+0.906** with `SCHD`, **+0.823** with `VNQ` (REITs), and **+0.796** with `IWM` (Russell 2000) — all three tighter than its **+0.759** correlation with `SPY`.
- **Deep diversification against mega-cap tech:** Correlation drops to **+0.536** with `QQQ`, **+0.532** with `VGT`, and **+0.441** with `SMH`.
- **Credit and defensive assets:** Correlation is **+0.695** with `HYG` (high-yield credit), **+0.670** with `VHT`, **+0.135** with `AGG`, **+0.060** with `GLD`, and **−0.146** with `TLT`.

That factor fingerprint explains its wild calendar-year dispersion against `SPY`: `SPYD` crushed `SPY` in **2022** (**−1.17%** vs. **−18.18%**), **2016** (**+24.59%** vs. **+12.00%**), and **2026 YTD** (**+14.35%** vs. **+9.40%**, including **+5.51%** vs. **−2.94%** in Q4 2026 as mega-cap growth pulled back). It trailed `SPY` by 20+ percentage points in **2020** (**−11.64%** vs. **+18.33%**) and **2023** (**+3.91%** vs. **+26.18%**). On `2020-11-09` (Pfizer's Covid vaccine trial readout), `SPYD` jumped **+10.18%** while `SPY` rose just **+1.26%**.

## 3. Three Literature Pillars Behind SPYD

We added three literature reviews to `docs/literature/` (closing `#2707` and `#1370`) to anchor our strategy hypotheses alongside existing reviews of [The Dividend Disconnect](../../docs/literature/dividend-disconnect.md) and [Volatility-Managed Portfolios](../../docs/literature/volatility-managed-portfolios.md):

1. **Daniel, Garlappi & Xiao (2021), *Monetary Policy and Reaching for Income*** ([review](../../docs/literature/monetary-policy-reaching-for-income.md), closes `#2707`): When policy rates drop, households who treat dividend payouts as a consumption commitment device shift out of low-yielding cash and bonds into high-dividend stocks and high-yield bonds, bidding up their relative valuations.
2. **Michaely, Thaler & Womack (1995), *Price Reactions to Dividend Initiations and Omissions*** ([review](../../docs/literature/dividend-initiations-omissions.md), closes `#1370`): Dividend omissions trigger roughly **−7.0%** 3-day drops followed by **−11.0%** 12-month negative drift. Without a profitability or payout-coverage filter, `SPYD`'s mechanical yield ranking is structurally exposed to distressed firms entering right before a cut.
3. **Plyakha, Uppal & Vilkov (2021), *Equal or Value Weighting? Implications for Asset-Pricing Tests*** ([review](../../docs/literature/equal-or-value-weighting.md)): Roughly **58%** of equal-weight outperformance comes from systematic size and value tilts, while **42%** and virtually all four-factor alpha come from contrarian rebalancing back to fixed weights. `SPYD`'s semi-annual schedule captures less short-term reversal than monthly rebalancing while preserving the size and value tilt.

## 4. Ten Systematic Strategies Tested on SPYD

Before this suite, four existing strategies in the registry touched `SPYD` (three intraday rules destroyed by spreads and commissions, plus `schd-spyd-quality-vs-raw-yield-switch`, rejected at **+4.89%/yr** and **+0.319** Sharpe because `SCHD` and `SPYD` correlate at +0.906). We built and backtested **10 new daily/weekly/monthly strategies** across every structural hypothesis in `docs/tickers/SPYD.md`.

| Strategy | Tickers / Data | Span | Net CAGR | Vol | Net Sharpe | BM Sharpe | Max DD (BM DD) | DSR | StepM | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| `spyd-vgt-treasury-yield-switch` | `SPYD`, `VGT`, `DGS10` | 2015–2026 | **+16.38%** | 20.78% | **+0.815** | +0.774 | −31.90% (−39.22%) | 0.997 | No | **candidate** |
| `spyd-gld-income-gold-barbell` | `SPYD`, `GLD` | 2005–2026 | +9.06% | 13.15% | +0.604 | +0.523 | −33.73% (−43.95%) | 0.997 | **Yes** | **candidate** |
| `spyd-policy-rate-income-switch` | `SPYD`, `SPY`, `DTB3` | 2015–2026 | +9.03% | 19.73% | +0.454 | +0.610 | −46.52% (−40.28%) | 0.935 | No | **rejected** |
| `spyd-spy-equal-weight-dividend-switch` | `SPYD`, `SPY` | 1993–2026 | +6.65% | 12.73% | +0.405 | +0.482 | −35.59% (−55.40%) | 0.990 | No | **candidate** |
| `spyd-vgt-yield-value-growth-duel` | `SPYD`, `VGT` | 2004–2026 | +6.34% | 14.81% | +0.386 | +0.600 | −26.75% (−54.65%) | 0.965 | No | **candidate** |
| `spyd-tlt-yield-bond-barbell` | `SPYD`, `TLT` | 2003–2026 | +3.65% | 11.18% | +0.219 | +0.301 | **−18.83%** (−29.39%) | 0.856 | No | **rejected** |
| `spyd-iwm-equal-weight-size-duel` | `SPYD`, `IWM` | 2001–2026 | +3.53% | 13.00% | +0.197 | +0.418 | −28.84% (−58.76%) | 0.841 | No | **rejected** |
| `spyd-vnq-reit-income-duel` | `SPYD`, `VNQ` | 2005–2026 | +3.43% | 13.43% | +0.194 | +0.358 | −38.03% (−73.49%) | 0.816 | No | **rejected** |
| `spyd-hyg-income-credit-switch` | `SPYD`, `HYG` | 2008–2026 | +2.21% | 8.27% | +0.133 | +0.358 | −35.43% (−35.08%) | 0.718 | No | **rejected** |
| `spyd-vix-vol-managed-trend` | `SPYD`, `VIXCLS` | 2016–2026 | +1.04% | 9.86% | **−0.088** | +0.387 | −34.53% (−46.52%) | 0.387 | No | **rejected** |

## 5. Five Empirical Lessons from the Results

### Lesson 1: Long-rate duration (`DGS10`) beats short-rate policy cuts (`DTB3`)

The sharpest contrast in the entire suite sits between our two always-invested rate switches:

- **`spyd-vgt-treasury-yield-switch` (`DGS10`):** Holding `VGT` when the 10-year Treasury yield sits at or below its 252-day median and `SPYD` when yields rise above it produced **+16.38%/yr**, **+0.815** Sharpe, **+1.178** Sortino, and **−31.90%** max drawdown — beating `1/N` (`+14.72%/yr`, `+0.774` Sharpe, `−39.22%` DD) on all three dimensions while staying 100% invested. When yields surged in 2022–2023, the rule sat in short-duration `SPYD` (`−1.17%` in 2022); when yields stabilized or fell, it owned `VGT`.
- **`spyd-policy-rate-income-switch` (`DTB3`):** Testing Daniel, Garlappi, and Xiao (2021) directly by holding `SPYD` whenever 3-month Treasury bill rates (`DTB3`) fell at or below their 252-day median and `SPY` otherwise was **rejected** (**+9.03%/yr**, **+0.454** Sharpe vs. `1/N` **+0.610**, DSR `0.935`). Why? Emergency Fed cuts happen *during recessions*, so a falling short-rate rule drove the portfolio straight into `SPYD`'s **−46.52%** Covid crash. Reaching for income is a multi-year slow-moving flow, not a recession-proof timing signal.

### Lesson 2: Gold (`GLD`) is the only partner that passed StepM

Among all eight dual-momentum rules, **`spyd-gld-income-gold-barbell`** was the **only strategy to pass `StepM`** (**+9.06%/yr**, **+0.604** Sharpe vs. `1/N` **+0.523**, **−33.73%** DD vs. **−43.95%**, DSR `0.997`, market beta `0.09`). Crucially, it beat `1/N` both before the 2011 sample split (**+1.127** vs. **+0.981**) and out of sample after 2011 (**+0.554** vs. **+0.438**). The reason is mathematical: `SPYD` and `GLD` share a **+0.060** daily correlation. When equities and REITs crack or real rates drop, gold trends cleanly without forcing the strategy into low-yielding cash.

### Lesson 3: High-correlation peer duels destroy compounding

Rotating between `SPYD` and closely correlated equity or credit peers failed across the board:

- `spyd-vnq-reit-income-duel` (`+0.823` corr): **rejected**, **+3.43%/yr**, Sharpe **+0.194** vs. `1/N` **+0.358**.
- `spyd-iwm-equal-weight-size-duel` (`+0.796` corr): **rejected**, **+3.53%/yr**, Sharpe **+0.197** vs. `1/N` **+0.418**.
- `spyd-hyg-income-credit-switch` (`+0.695` corr): **rejected**, **+2.21%/yr**, Sharpe **+0.133** vs. `1/N` **+0.358**.

Even `spyd-vgt-yield-value-growth-duel` (`+0.532` corr) and `spyd-spy-equal-weight-dividend-switch` (`+0.758` corr), while passing DSR as `candidate` by cutting drawdowns roughly in half, surrendered **3 to 5 percentage points of annual return** to `1/N` because stepping into bills (16%–21% of days) and capping volatility at 15% missed the sharpest equity rebounds.

### Lesson 4: Gating `SPYD` with `VIXCLS < 25` is actively harmful

Despite `SPYD`'s textbook 0.440 lag-1 volatility clustering and negative average returns in turbulent `VIXCLS` regimes, **`spyd-vix-vol-managed-trend`** finished dead last (**+1.04%/yr**, **−0.088** Sharpe vs. buy-and-hold **+0.387**, DSR `0.387`, 41 trades). `SPYD` does not recover gently from crashes; it snaps back on high-VIX relief days (`+11.32%` on `2020-03-24`, `+10.18%` on `2020-11-09`). Sitting in bills while `VIXCLS >= 25` whipsawed the book out of its own recovery and forfeited 38.2% of its dividend-compounding days.

### Lesson 5: Nobody cleared the final statistical bar

Not one of the 10 strategies passed `excess after costs and tax` against its benchmark. Even the two standouts — `spyd-vgt-treasury-yield-switch` (**+0.815** vs. **+0.774** Sharpe) and `spyd-gld-income-gold-barbell` (**+0.604** vs. **+0.523** Sharpe, **StepM pass**) — had monthly Sharpe gaps too narrow over 11–21 years to reject zero excess at the 10% one-sided threshold. Combined with `SPYD`'s non-reporting UK offshore tax status and ordinary REIT dividend character, the honest conclusion is straightforward: `SPYD` is not a standalone defensive core, nor is it improved by VIX or short-rate timing. Its real utility is as a **low-correlation, short-duration counterweight** held statically or rotated on long-term yields against mega-cap technology (`VGT`) or paired with gold (`GLD`).
