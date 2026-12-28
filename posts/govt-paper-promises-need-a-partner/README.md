# Paper Promises Need a Partner: Fourteen Years of GOVT Across Ten Systematic Tests

Published 2026-12-28.

Buy and hold the entire U.S. Treasury curve for fourteen years and you earn 1.14% a year. After subtracting three-month Treasury bills, your Sharpe ratio is -0.11. Your worst drawdown—19.07% from August 2020 to October 2023—is still unrecovered more than three years later.

Yet when we ran ten systematic strategies around the iShares U.S. Treasury Bond ETF (`GOVT`) across its full history and cross-asset partners, a striking split emerged. **Every single pure-Treasury strategy failed—all six of them were rejected.** Even with volatility targeting, 200-day trend filters, yield-curve slope gates, VIX stress switches, and three-way duration ladders across `VGSH`, `GOVT`, and `TLT`, no rule extracted a statistically reliable standalone risk premium from U.S. Treasuries alone.

**Every single cross-asset pairing succeeded—all four earned `candidate` status.** Three cleared Romano-Wolf StepM multiple-testing control. And one pairing—rotating monthly between nominal U.S. Treasuries (`GOVT`) and physical gold (`GLD`)—not only passed StepM but **qualified for the shared portfolio pool** with a 0.634 net Sharpe ratio, +5.49% annualized five-factor plus momentum alpha, a 0.013 equity beta, an exposure-null p-value of 0.034, and a 0.886 out-of-sample Sharpe ratio after 2015.

This deep dive walks through the mechanics of `GOVT`, the academic term-structure literature we reviewed for it, the empirical anatomy of its 14.8-year tape, and the complete results of all ten backtested strategies.

## 1. What GOVT Actually Owns—and What It Costs

`GOVT` (ISIN `US46429B2676`, Cboe BZX) launched on February 14, 2012, managed by BlackRock Fund Advisors (James Mauro since 2012, joined by Jonathan Graves and Marcus Tom in 2025). It tracks the ICE U.S. Treasury Core Bond Index, which holds fixed-rate nominal U.S. Treasury notes and bonds with remaining maturities from 1 to 30 years. It excludes T-bills under one year, TIPS, floating-rate notes, and strips. Effective duration sits near 5.4 to 5.5 years, placing `GOVT` squarely in the belly of the sovereign curve—longer than `VGSH` (1 to 3 years) and far shorter than `TLT` (20+ years).

The fund charges 5 bps a year in management fees and trades with institutional depth: trailing 252-day median daily dollar volume is $190.06M, with an iShares-reported 30-day median bid-ask spread of 5 bps (`registry/tickers/GOVT.yaml`).

Tax treatment splits sharply across borders (`open_familyoffice/offshore_funds/__init__.py`):

- **U.S. taxable investors** pay federal ordinary income tax on monthly distributions, which are generally exempt from state and local income tax.
- **U.K. taxable investors** face a hidden penalty: `GOVT` does not appear on HMRC's December 4, 2026 approved reporting-fund list (unlike `IEF` and `VGSH`). Disposal gains are therefore taxed as offshore income gains at marginal income rates under SI 2009/3001, with no annual capital-gains allowance.

## 2. Anatomy of a Two-Regime Bond Tape (2012–2026)

Our store holds 3,732 daily `yahoo-finance` bars from 2012-02-24 through 2026-12-28 (`docs/tickers/GOVT.md`), with zero gaps over seven days (longest 5-day halt during Hurricane Sandy in October 2012). The numbers reveal an asset whose standalone return is weak, but whose tail geometry and cross-asset covariance are genuinely unusual:

| Metric | GOVT (2012-02-24 to 2026-12-28) | Interpretation |
| --- | ---: | --- |
| Annualized return | +1.14% | Barely positive over 14.8 years |
| Annualized volatility | 4.77% | Roughly a third of equity volatility |
| Sharpe ratio (over `DTB3`) | -0.11 +/- 0.26 | Trailed three-month Treasury bills |
| Maximum drawdown | -19.07% | 2020-08-04 to 2023-10-19, still -7.57% below peak |
| Skew / Kurtosis | +0.06 / 8.43 | Positive skew with fat tails (normal = 3) |
| Hill tail exponent (lower / upper) | 3.41 / 2.83 | Heavier right tail: crisis rallies beat crashes |
| Lag-1 / Lag-5 / Lag-21 raw autocorr | -0.044 / +0.015 / -0.005 | Significant 1-day mean reversion (SE 0.016) |
| Lag-1 / Lag-5 / Lag-21 abs autocorr | 0.239 / 0.188 / 0.144 | Strong, persistent volatility clustering |
| Correlation to `SPY` (beta) | -0.177 (-0.05 +/- 0.01) | Negative equity correlation and beta |
| Correlation to `AGG` / `GLD` / `BTC-USD` | +0.851 / +0.283 / +0.006 | Core bond anchor, mild gold link, zero crypto link |

Two microstructure and regime details stand out immediately:

1. **The flight-to-safety cliff.** Across the four `VIXCLS`/`T10Y2Y` market conditions in `scripts/ticker_profile.py`, quiet markets (Conditions 1 and 2, covering 97.4% of trading days) average -0.002% and +0.008% a day. In **Condition 3** (high VIX with a steep yield curve—just 0.9% of days, n = 34), `GOVT` averages **+0.184% +/- 0.101% per day** (roughly +46% annualized). That single row explains why `GOVT`'s upper tail exponent (2.83) is heavier than its lower tail (3.41).
2. **Monday auction drag and Q4 2026 macro sensitivity.** Mondays average -0.026% +/- 0.011% (the only significantly negative weekday), while Wednesdays (+0.021%) and Fridays (+0.017%) recover. In Q4 2026 (`+2.19%` for the quarter, `-0.55%` YTD, closing at `$22.05`), `GOVT` showed both sides of its personality: it surged `+0.82%` (`+2.00%` ahead of `SPY`) during the October 22 risk-off equity sell-off, dropped `-0.54%` on massive `222.82M`-share volume during the soft `$25B` 30-year Treasury refunding auction on November 12 (clearing at 5.441% with a 2.36 bid-to-cover after hot November 10 CPI), and rallied `+0.36%` on December 9 even as the FOMC hiked 25 bps to 4.00%–4.25% because long-end yields eased on tighter inflation control.

## 3. What the Literature Predicts

To ground our ten strategy hypotheses, we added three foundational fixed-income reviews to `docs/literature/` alongside our existing reviews of Fama and Bliss (1987), Cochrane and Piazzesi (2005), and Campbell, Sunderam, and Viceira (2017):

- **Ludvigson and Ng (2009)** ([Macro Factors in Bond Risk Premia](../../docs/literature/macro-factors-bond-risk-premia.md)) show that macroeconomic factors (real activity and inflation) extracted from 132 U.S. series explain 21% to 26% of one-year Treasury excess return variance beyond forward-rate spreads, uncovering countercyclical bond risk premia that spike in recessions.
- **Baele, Bekaert, Inghelbrecht, and Wei (2020)** ([Flights to Safety](../../docs/literature/flights-to-safety.md)) study 23 countries from 1980 to 2015 and find that flight-to-safety episodes occur on fewer than 2% of trading days, yet sovereign bonds beat equities by an average of 2.7% on those days—a near-exact match to `GOVT`'s Condition 3 profile.
- **Adrian, Crump, and Moench (2013)** ([Pricing the Term Structure with Linear Regressions](../../docs/literature/pricing-term-structure-linear-regressions.md)) develop the five-factor linear ACM term-structure model, separating expected short-rate paths from time-varying term premia across maturities.

Together with Campbell, Sunderam, and Viceira (2017), the literature issues a clear warning: Treasuries hedge deflationary growth shocks brilliantly, but when inflation drives monetary tightening—as in 2022—the stock-bond correlation flips positive and duration becomes a liability. Any strategy using `GOVT` must either filter out rate-hike trends or pair `GOVT` with an asset that thrives when nominal paper suffers.

## 4. Ten Systematic Tests on GOVT

We designed ten strategies covering standalone trend, macro/VIX/yield-curve gates, multi-maturity Treasury ladders, equity-Treasury crisis switches, a sovereign-gold barbell, and a weekly momentum falsification test. All ten ran sequentially through `scripts/backtest.py` net of spreads, realistic rebalancing, and full statistical checks (Deflated Sharpe Ratio, Romano-Wolf StepM at 10% family-wise error, exposure-null p-value, and Fama-French five-factor plus momentum regressions):

| Strategy | Window | Net / yr | Vol | Sharpe | B&H Sharpe | Max DD | B&H DD | DSR | Null p | StepM | Pool | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: | :---: |
| `govt-gld-sovereign-gold-barbell` | 2005–2026 | +7.30% | 9.16% | **0.634** | 0.524 | -20.59% | -29.41% | 0.998 | **0.034** | Pass | **Yes** | **candidate** |
| `govt-smh-semi-treasury-barbell` | 2001–2026 | +6.68% | 10.79% | **0.521** | 0.446 | -23.36% | -72.98% | 0.996 | 0.561 | Pass | No | **candidate** |
| `govt-spy-equity-treasury-switch` | 1993–2026 | +6.24% | 11.06% | 0.403 | 0.455 | -36.18% | -49.41% | 0.990 | 0.772 | Fail | No | **candidate** |
| `govt-qqq-nasdaq-treasury-switch` | 2000–2026 | +5.62% | 11.61% | **0.380** | 0.283 | -27.62% | -82.96% | 0.976 | 0.568 | Pass | No | **candidate** |
| `govt-vol-managed-long-trend` | 2013–2026 | +2.06% | 3.17% | 0.075 | -0.212 | -7.47% | -19.78% | 0.610 | 0.185 | Fail | No | rejected |
| `govt-yield-curve-steep-trend` | 2013–2026 | +1.96% | 3.01% | 0.044 | -0.212 | -7.47% | -19.78% | 0.566 | 0.213 | Fail | No | rejected |
| `govt-vgsh-tlt-duration-ladder` | 2003–2026 | +1.85% | 4.56% | 0.033 | 0.100 | -10.67% | -26.75% | 0.563 | 0.661 | Fail | No | rejected |
| `govt-tlt-core-vs-long-duel` | 2003–2026 | +1.80% | 6.08% | 0.029 | 0.132 | -14.40% | -35.67% | 0.557 | 0.727 | Fail | No | rejected |
| `govt-vix-stress-flight-to-safety` | 2012–2026 | +1.49% | 1.76% | -0.172 | -0.223 | -4.86% | -19.78% | 0.256 | 0.790 | Fail | No | rejected |
| `govt-short-term-momentum-weekly` | 2012–2026 | +0.99% | 3.02% | -0.247 | -0.168 | -5.39% | -19.78% | 0.171 | 0.758 | Fail | No | rejected |

## 5. Why Every Pure-Treasury Rule Failed (0 for 6)

The cleanest negative result of this study is that **six distinct attempts to trade U.S. Treasuries on their own—or rotate among Treasury maturities—all ended in rejection.**

- **Trend filtering rescued the drawdown, not the Sharpe.** `govt-vol-managed-long-trend` cut `GOVT`'s maximum drawdown by 62% (from -19.78% to -7.47%) and flipped Sharpe from -0.212 to +0.075, with a strong post-2015 out-of-sample Sharpe of 0.726. Yet over the full 2013–2026 window, earning 2.06% a year when bills averaged close to 2% leaves almost zero excess return (DSR 0.610, `null_p = 0.185`).
- **Yield-curve gating hurt rather than helped.** `govt-yield-curve-steep-trend` added `T10Y2Y > 0` to the 200-day trend filter. Because the 2022 bond crash began while `T10Y2Y` was still positive, the slope filter did not prevent the drawdown (-7.47%, identical to the ungated rule) while trimming time in market from 49.4% to 45.8% and lowering Sharpe from 0.075 to 0.044.
- **Rotating across the Treasury curve did not save pure-bond momentum.** Both `govt-vgsh-tlt-duration-ladder` (Sharpe 0.033 vs 0.100 1/N) and `govt-tlt-core-vs-long-duel` (Sharpe 0.029 vs 0.132 1/N) slashed drawdowns by more than half (-10.67% and -14.40%) and beat 1/N out of sample after 2011 (0.439 and 0.348), yet full-sample excess return stayed near zero because all three Treasury buckets move together during inflation shocks.
- **Monthly VIX gating is too slow for flight-to-safety spikes.** `govt-vix-stress-flight-to-safety` stayed in the market just 9.3% of days, achieved the shallowest drawdown of the entire suite (-4.86%), and posted a 1.030 out-of-sample Sharpe after 2015. Over the full sample, however, waiting for month-end when `VIXCLS > 20` missed rapid panic rallies and produced a -0.172 Sharpe (DSR 0.256).
- **Weekly momentum confirmed the mean-reversion falsification.** As predicted from `GOVT`'s -0.044 lag-1 autocorrelation and 5-bps spread, `govt-short-term-momentum-weekly` churned at 4.51% daily turnover (seven times the monthly rule), burned 9.4% in cumulative costs, and finished dead last at -0.247 Sharpe (worse than buy-and-hold's -0.168).

The takeaway is stark: in a 2012–2026 world that includes both zero-rate financial repression and a 500-bps inflation shock, **you cannot squeeze a standalone risk premium out of nominal Treasury beta alone.**

## 6. Why Cross-Asset Pairings Transformed GOVT (4 for 4 Candidates)

The moment `GOVT` stops trying to be the return engine and instead acts as a **crisis and regime counterweight**, the numbers change completely.

### Equity-Treasury Safe-Harbor Switches

Pairing `GOVT` with volatile growth and cyclical equities under a monthly 126-day dual-momentum and 200-day trend rule (falling back to T-bills when both fall, as in 2022) produced three clear candidates:

- **`govt-smh-semi-treasury-barbell` (StepM pass):** Delivered +6.68%/yr at 10.79% volatility (Sharpe **0.521** vs 0.446 1/N), slicing semiconductor maximum drawdown by more than two-thirds from **-72.98% to -23.36%**. Out-of-sample Sharpe after 2013 reached **1.009** (vs 0.972 1/N), with +2.37% +/- 1.65% FF5+Momentum alpha and only 0.27 market beta.
- **`govt-qqq-nasdaq-treasury-switch` (StepM pass):** Delivered +5.62%/yr at 11.61% volatility (Sharpe **0.380** vs 0.283 1/N), cutting Nasdaq's -82.96% dot-com drawdown to **-27.62%**. Like `SMH`/`GOVT`, it cleared DSR (0.976) and Romano-Wolf StepM, though it lagged 1/N during the post-2013 mega-cap bull run (0.622 vs 0.928).
- **`govt-spy-equity-treasury-switch` (Candidate, StepM fail):** Delivered +6.24%/yr and cut `SPY` drawdown from -49.41% to -36.18%, clearing DSR (0.990) but trailing 1/N on Sharpe (0.403 vs 0.455) and failing StepM because broad U.S. equities had shallower bear markets than `QQQ` or `SMH`.

### The Shared-Pool Winner: Sovereign Paper Meets Physical Gold

The standout strategy of the entire study is **`govt-gld-sovereign-gold-barbell`**, which rotates monthly between `GOVT` (nominal U.S. Treasuries) and `GLD` (physical gold) under a 126-day relative score, 200-day absolute trend gate, and 10% target volatility:

- **Returns and risk:** +7.30% net a year at 9.16% volatility (**0.634 Sharpe** vs 0.524 for 1/N buy-and-hold; Sortino 0.901; cumulative +346.8% over 2005–2026). Maximum drawdown drops from -29.41% to **-20.59%**.
- **Factor independence:** Fama-French five-factor plus momentum regression yields **+5.49% +/- 1.94% annualized alpha** with an $R^2$ of just **2.4%** and an equity market beta of **0.013**—virtually orthogonal to the stock market.
- **Statistical rigor:** Clears DSR (**0.998**), passes **Romano-Wolf StepM**, and **qualifies for the shared pool** (`null_p = 0.034`, 4,028 in-market days, in-market PSR 0.998).
- **Out-of-sample persistence:** After the 2015 end of Baele et al.'s sample, Sharpe rises from 0.770 (vs 0.678 B&H) to **0.886** (vs 0.689 B&H).

Why does `GOVT` + `GLD` work where `GOVT` alone fails? Because the two assets hedge **opposite macro tail risks**. When growth collapses and disinflation returns, `GOVT` rallies on rate cuts and flight-to-safety flows. When inflation surges, deficits widen, and real rates reprice higher—destroying nominal Treasuries—`GLD` takes over. When neither asset is in an uptrend, the 200-day gate steps into three-month Treasury bills.

## 7. Bottom Line for Portfolio Construction

Our fourteen-year deep dive leaves three concrete rules for using `GOVT`:

1. **Do not hold `GOVT` as a standalone return strategy.** Even sophisticated trend, curve-slope, and duration-ladder rules could not lift standalone Treasury Sharpe above 0.08 over 2012–2026.
2. **Use `GOVT` as a defensive partner for assets with opposite macro exposure.** Pairing `GOVT` with `GLD` builds a near-zero-beta defensive sleeve that clears every statistical hurdle in our harness, while pairing `GOVT` with `SMH` or `QQQ` cuts equity crash drawdowns by two-thirds.
3. **Mind the tax wrapper.** For U.K. taxable accounts, `GOVT`'s absence from HMRC's reporting-fund list turns gains into offshore income gains—making HMRC-approved `IEF` or `VGSH` preferable unless held inside a tax-exempt wrapper.
