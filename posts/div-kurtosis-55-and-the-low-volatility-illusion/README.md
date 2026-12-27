# Kurtosis 55 and the Low-Volatility Illusion: Why Gold Beat VIX Timing Across Ten Tests on Global X SuperDividend U.S. (DIV)

Published 2026-12-27.

"Low volatility" and "super dividend" sound like an ideal defensive pairing: collect a 6.6% to 7.0% monthly yield from fifty equally weighted U.S. stocks, REITs, and MLPs screened for market beta at or below 0.85, and let the low-volatility anomaly cushion the ride. On paper, Global X SuperDividend U.S. ETF (`DIV`) promises calm income.

Across 3,470 trading days from March 2013 through December 2026, the empirical distribution tells a starkly different story. `DIV` compounded at just +4.57% a year (Sharpe 0.24 ± 0.27 over Treasury bills) while its unadjusted share price eroded from \$29.80 on `2014-08-29` to \$18.79 on `2026-12-24`—still 37% below its 2014 peak more than twelve years later. Worse, its daily return distribution carries **−2.86 skewness** and **55.68 kurtosis** (normal = 3), punctuated by a **−52.75% crash in just nine weeks** (`2020-01-16` to `2020-03-23`). In calm markets (97.2% of sessions), `DIV` behaves like a sleepy 0.71%–0.87% daily-std income fund. In the remaining 2.8% of high-VIX stress days, daily volatility explodes up to 6.4x (4.48%) and daily mean returns plunge to −1.15%.

We onboarded `DIV` to the registry (including verifying its UK HMRC approved offshore reporting-fund status effective `2013-11-01`), added three new literature reviews (closing `#2875`), wrote its quarterly research report ([docs/tickers/DIV.md](../../docs/tickers/DIV.md), `data_through: 2026-12-24`), and tested ten systematic strategies sequentially. Only **two** cleared candidate status (`div-gld-income-gold-barbell` at **+0.725 Sharpe, DSR 1.000, StepM pass, 99.8th-percentile exposure null**, and `div-spy-income-equity-barbell` at +0.438 Sharpe), while **eight** were rejected—including a brutal surprise where weekly VIX gating finished dead last at **−0.198 Sharpe**, whereas monthly volatility-managed trend passed StepM and cut drawdown from −52.85% to −12.44% before missing the 0.95 DSR bar by just 0.015.

---

## 1. Anatomy of the Index: Fifty Names, Beta 0.85, and a 20% Yield Ceiling

Launched on `2013-03-11` by Global X Management Company LLC (a subsidiary of Mirae Asset Financial Group), `DIV` tracks the Indxx SuperDividend U.S. Low Volatility Index on NYSE Arca. Its rules look straightforward on the surface:

- **Selection & weighting:** 50 equally weighted U.S.-listed securities (common stocks, REITs, and Master Limited Partnerships) with a trailing 12-month dividend yield between 1% and 20%, at least two consecutive years of dividend payments, and trailing beta ≤ 0.85 against the U.S. equity market.
- **Concentration caps & reconstitution:** Individual sectors are capped at 25% (12 names) and MLPs at 20% (10 names), reconstituted annually.
- **Costs, liquidity, and distributions:** 0.45% expense ratio, ~\$750M–\$760M AUM, monthly distributions (~6.6%–7.0% trailing yield, roughly \$0.106–\$0.11/share in late 2026), 252-day median daily volume of 209,600 shares (\$3.99M daily dollar volume), and a 5 basis point (0.05%) 30-day median bid-ask spread.
- **Tax wrapper (`open_familyoffice/offshore_funds/__init__.py`):** Unlike many U.S.-domiciled high-yield ETFs (`SPYD`, `SCHD`), `DIV` (ISIN `US37950E2919`, HMRC reference `G0080-0009`) appears on HMRC's `2026-12-04` approved offshore reporting funds list with reporting-fund status effective `2013-11-01`. UK investors holding `DIV` after that date therefore pay Capital Gains Tax rather than punitive offshore income tax on disposals (subject to annual Excess Reportable Income reporting). U.S. taxable investors, however, face mixed qualified dividends, ordinary REIT income, and periodic return-of-capital (ROC) adjustments.

The structural flaw sits right inside the selection rule: pairing a trailing beta ≤ 0.85 filter with a raw highest-yield sort (up to 20%) and **zero profitability, cash-flow coverage, or balance-sheet quality screen**. In calm markets, leveraged mortgage REITs, stressed pipelines, shipping trusts, and shrinking legacy businesses often post low trailing betas while their falling share prices push trailing dividend yields into double digits—qualifying them directly for equal-weight inclusion in `DIV`.

---

## 2. Literature Review: Why Low Volatility Breaks Inside a 50-Stock Yield Basket

To frame `DIV`'s empirical behavior, we added three new reviews to `docs/literature/`—closing open issue `#2875`—alongside our existing dividend and rate-sensitivity library:

1. **Portfolio Breadth and Idiosyncratic Risk — [Blitz, Hanauer, and Lohre (2026)](../../docs/literature/diversification-twenty-stocks-not-enough.md) (SSRN 7771338, closes `#2875`):** Using four decades of global developed-market data, the authors dismantle the textbook myth that 20–30 stocks suffice for diversification. Total volatility conflates systematic market risk with diversifiable idiosyncratic risk; measured properly via tracking error, eliminating idiosyncratic risk requires hundreds of stocks, and **long-only low-volatility portfolios need at least 100 stocks**. At 50 equally weighted names—half that floor—`DIV` carries heavy stock-specific tail risk.
2. **The Volatility Effect — [Blitz and van Vliet (2007)](../../docs/literature/the-volatility-effect.md) (*The Journal of Portfolio Management*):** Established that low-volatility equity deciles beat high-volatility deciles by roughly 12 percentage points of annualized alpha across U.S., European, and Japanese markets (1986–2006), independent of size, value, and momentum. `DIV` borrows the low-volatility label, yet its 0.24 Sharpe ratio shows how quickly raw yield selection can overwrite low-vol alpha.
3. **Benchmarks as Limits to Arbitrage — [Baker, Bradley, and Wurgler (2011)](../../docs/literature/benchmarks-limits-to-arbitrage-low-vol.md) (*Financial Analysts Journal*):** Explains why delegated institutional managers constrained by fixed benchmarks and leverage bans avoid low-beta stocks. Critically for `DIV`, however, trailing calm-market beta understates crisis correlation: leveraged income vehicles pass a beta ≤ 0.85 screen in quiet years and still suffer equity-like crashes when credit freezes.
4. **Dividend Traps and Rate Sensitivity:** [Michaely, Thaler, and Womack (1995)](../../docs/literature/dividend-initiations-omissions.md) document severe post-cut negative drift after dividend omissions, while [Hartzmark and Solomon (2019)](../../docs/literature/dividend-disconnect.md) and [Reaching for Dividends](../../docs/literature/reaching-for-dividends.md) explain why income-focused investors overpay for nominal cash yield while ignoring total-return erosion.

---

## 3. Thirteen Years of Data: Two-Speed Volatility and 37% Price Erosion

Running `scripts/ticker_profile.py DIV` (`2013-03-12` to `2026-12-24`, 3,470 bars) reveals why `DIV` is one of the most deceivingly asymmetric ETFs in the U.S. market:

- **Return, risk, and capital erosion:** +4.57% annualized total return, 16.44% annualized volatility, Sharpe 0.24 ± 0.27 over `DTB3`. On an unadjusted price basis, `DIV` peaked at \$29.80 on `2014-08-29`, plunged to \$11.17 on `2020-03-23`, and closed at \$18.79 on `2026-12-24` (+15.28% YTD total return, +1.55% Q4 total return; 2026 range \$17.23 to \$20.21).
- **Extreme left-tail geometry:** Skewness of **−2.86**, kurtosis of **55.68**, Hill tail exponents of 2.36 ± 0.18 (lower) and 2.52 ± 0.19 (upper), and a −52.75% maximum drawdown (`2020-01-16` to `2020-03-23`, 651 trading days to recover).
- **Intense volatility clustering:** Raw return autocorrelation is slightly negative at lag 1 (−0.038; Bartlett SE 0.017) and near zero at lags 5 (0.018) and 21 (0.002), while absolute return autocorrelation reaches **0.405** at lag 1, **0.438** at lag 5, and **0.196** at lag 21.
- **Two-speed VIX regime split:** In calm Conditions 1 and 2 (97.2% of days), `DIV` averaged +0.052% and +0.049% per day at just 0.705% and 0.867% daily std. In stress Conditions 3 and 4 (2.8% of days), daily mean returns collapsed to **−1.154%** (std 2.749%) and **−0.796%** (std **4.480%**).
- **Cross-asset correlations:** Strong equity tie (`SPY` correlation 0.694, Newey-West beta 0.67 ± 0.05), meaningful bond sensitivity (`AGG` correlation 0.227, beta 0.75 ± 0.24), and near-zero gold correlation (`GLD` correlation **0.082**, beta 0.08 ± 0.02).

---

## 4. Ten Systematic Strategies Tested on `DIV`

We tested ten distinct rules on `DIV`: VIX calm-regime gating, monthly volatility-managed trend, 10-year Treasury yield gating, peer dividend duels (`SCHD`, `VIG`, `SPYD`), cross-asset barbells (`SPY`, `GLD`, `TLT`), and a weekly short-term pullback rule. All ten ran sequentially through `scripts/backtest.py` with full costs, Treasury bills for cash, and DSR, StepM, exposure-null, and FF5+momentum checks.

| Strategy | Verdict | Span (Bars) | Net Ann. Return | Vol | Net Sharpe | Benchmark Sharpe | Max DD (vs BM) | DSR | StepM | FF5+Mom Alpha |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| `div-gld-income-gold-barbell` | **candidate** | 2005–2026 (5,340) | **+9.59%** | 11.24% | **+0.725** | +0.525 (1/N) | −20.38% (−33.95%) | **1.000** | **Pass** | **+7.33% ± 2.37%** |
| `div-spy-income-equity-barbell` | **candidate** | 1993–2026 (8,322) | +6.73% | 11.29% | +0.438 | +0.422 (1/N) | −28.16% (−55.40%) | **0.994** | Fail | −1.58% ± 1.24% |
| `div-vol-managed-long-trend` | rejected | 2014–2026 (3,264) | +5.03% | 7.60% | **+0.421** | +0.163 (B&H) | **−12.44%** (−52.85%) | 0.935 | **Pass** | +1.75% ± 2.04% |
| `div-schd-yield-quality-duel` | rejected | 2012–2026 (3,597) | +5.64% | 10.15% | +0.397 | +0.512 (1/N) | −17.36% (−43.53%) | 0.934 | Fail | −0.81% ± 2.34% |
| `div-vig-yield-growth-duel` | rejected | 2007–2026 (4,987) | +4.60% | 11.56% | +0.338 | +0.423 (1/N) | −27.38% (−47.01%) | 0.934 | Fail | −2.01% ± 1.73% |
| `div-tlt-income-duration-barbell` | rejected | 2003–2026 (5,930) | +3.94% | 9.62% | +0.263 | +0.201 (1/N) | −17.87% (−29.96%) | 0.899 | Fail | +3.22% ± 1.96% |
| `div-spyd-high-yield-duel` | rejected | 2014–2026 (3,264) | +3.61% | 9.03% | +0.224 | +0.288 (1/N) | −19.65% (−49.67%) | 0.790 | Fail | −0.65% ± 2.25% |
| `div-rate-regime-trend` | rejected | 2013–2026 (3,339) | +1.96% | 7.35% | +0.033 | +0.188 (B&H) | −24.60% (−52.85%) | 0.548 | Fail | −1.57% ± 2.05% |
| `div-short-term-pullback-trend` | rejected | 2013–2026 (3,266) | +1.78% | 2.23% | −0.116 | +0.160 (B&H) | −7.00% (−52.85%) | 0.337 | Fail | −0.38% ± 0.50% |
| `div-vix-calm-regime-trend` | rejected | 2013–2026 (3,339) | +0.21% | 7.06% | **−0.198** | +0.188 (B&H) | −25.84% (−52.85%) | 0.236 | Fail | −2.81% ± 2.02% |

---

## 5. Deep Analysis: The Two Candidates and the Near-Miss That Passed StepM

### 5.1 `div-gld-income-gold-barbell`: Uncorrelated Diversification Done Right

Pairing `DIV` with `GLD` (only 0.082 daily correlation) under monthly dual momentum (select the stronger 126-day performer whenever 200-day return is positive, scaled to a 12% volatility target, holding Treasury bills otherwise) dominated the entire suite:

- **Return and risk:** +9.59% annualized at 11.24% volatility, Sharpe **+0.725** (Sortino +1.03) versus 1/N's +0.525, cutting max drawdown from −33.95% to **−20.38%**.
- **Statistical validation:** **DSR 1.000**, **StepM pass**, **99.8th-percentile exposure-null score (`p = 0.003`)**, and **+7.33% ± 2.37%** annualized FF5+momentum alpha (`R² = 0.038`).
- **Out-of-sample check (listing-date caveat addressed):** Because `GLD` predates `DIV` (`2005` vs `2013`), the first seven years trade `GLD` against bills before `DIV` joins in March 2013. Crucially, however, strictly out-of-sample after `2020-12-31` (when both ETFs are fully live), the barbell delivered a **+1.124 Sharpe ratio** versus **+0.803** for 1/N—confirming that the gold rotation works live alongside `DIV`, especially during inflation and rate-hike regimes where high-yield equities stall and bullion trends.

### 5.2 `div-spy-income-equity-barbell`: Modest Candidate, Zero Factor Alpha

Rotating monthly between `DIV` and `SPY` cleared candidate status (`DSR 0.994`, +6.73%/yr, Sharpe +0.438 vs 1/N +0.422, DD −28.16% vs −55.40%), but failed StepM, scored at the 34.6th percentile on the exposure null, and posted negative FF5+momentum alpha (−1.58% ± 1.24%, `R² = 0.578`). Post-2006 out-of-sample Sharpe (+0.510) trailed 1/N (+0.555). With a 0.694 equity correlation, `DIV` adds far less diversification to `SPY` than `GLD` adds to `DIV`.

### 5.3 `div-vol-managed-long-trend`: The Single-Asset Repair That Missed DSR by 0.015

Strictly on `DIV` alone (`2014-01-03` to `2026-12-24`, 3,264 bars, zero listing-date distortion), monthly 200-day trend with 63-day inverse-volatility scaling to a 12% target transformed `DIV`'s risk profile:

- Beat buy-and-hold return by +179 bps/yr (**+5.03%** vs +3.24%) while cutting volatility by more than half (7.60% vs 16.44%).
- Multiplied Sharpe by **2.6x** (**+0.421** vs +0.163) and slashed maximum drawdown by **40.4 percentage points** (**−12.44%** vs −52.85%).
- **Passed StepM** and delivered **+0.610** post-2015 out-of-sample Sharpe versus +0.299 for buy-and-hold.

Why was it rejected? Its DSR landed at **0.935**—just 0.015 below the 0.95 bar—because thirteen years of a single ETF is slightly too short for a +0.421 Sharpe to cross the 95% confidence threshold. That is the exact right behavior for an honest harness: it proves that volatility-managed trend repairs `DIV`'s crash tail dramatically, while keeping it out of the candidate pool until more live history accumulates.

---

## 6. Why VIX Gating, Rate Gating, Pullbacks, and Peer Duels All Failed

1. **The VIX Trap (`div-vix-calm-regime-trend`, −0.198 Sharpe, `DSR 0.236`):** The biggest surprise of the study. Even though `DIV` lost −1.15%/day in high-VIX Condition 3, gating `DIV` weekly on `VIXCLS < 25` finished **dead last** (+0.21%/yr, −0.198 Sharpe, DD −25.84%). Why? Because `DIV`'s −2.86-skewed tail snaps downward *before* a weekly VIX close triggers an exit. Selling after VIX breaches 25 locks in the crash gap and leaves the strategy sitting in bills during the violent post-panic bounce. Smooth monthly volatility scaling (`div-vol-managed-long-trend`, +0.421 Sharpe) beat binary VIX gating by **+0.619 Sharpe**!
2. **The Rate Trap (`div-rate-regime-trend`, +0.033 Sharpe, `DSR 0.548`):** Exiting `DIV` whenever 10-year Treasury yields (`DGS10`) exceeded 4.5% missed post-2023 rallies while offering zero protection against the low-rate March 2020 crash (when 10-year yields were under 1%).
3. **Why Pullbacks Failed on `DIV` After Winning on `KMI` (`div-short-term-pullback-trend`, −0.116 Sharpe, `DSR 0.337`):** In our [previous deep dive on `KMI`](../kmi-the-falsification-that-passed/README.md), buying weekly dips inside a 200-day uptrend finished #1 at +0.598 Sharpe. On `DIV`, the same logic failed (−0.116 Sharpe, active just 1.8% of days). A 50-stock low-beta basket almost never drops −2.5% in five days during a calm uptrend; when it does, it signals a correlated macro tail shock rather than an idiosyncratic single-stock air-pocket.
4. **Quality Dividend Duels (`div-schd-yield-quality-duel`, `div-vig-yield-growth-duel`, `div-spyd-high-yield-duel`):** All three were rejected (`DSR` 0.934, 0.934, and 0.790) and all three **trailed their 1/N benchmarks** (+0.397 vs +0.512 for `SCHD`, +0.338 vs +0.423 for `VIG`, +0.224 vs +0.288 for `SPYD`). Rotating capital out of quality dividend compounders (`SCHD`, `VIG`) into `DIV` whenever `DIV` had a brief yield rally consistently diluted long-run compounding.
5. **Treasury Duration (`div-tlt-income-duration-barbell`, +0.263 Sharpe, `DSR 0.899`):** Beat 1/N (+0.263 vs +0.201) and cut drawdown (−17.87% vs −29.96%), yet fell short of DSR 0.95 because `DIV` and `TLT` share positive interest-rate sensitivity (`DIV` beta 0.75 to `AGG`), weakening diversification during the 2022–2023 bond bear market.

---

## 7. Bottom Line

`DIV` is a textbook case of why fund labels cannot replace distribution analysis:

- **"Low volatility" does not mean "low tail risk."** A beta ≤ 0.85 screen bolted onto a 50-stock raw-yield basket without profitability filters produced −2.86 skewness, 55.68 kurtosis, a −52.75% nine-week crash, and 37% unadjusted price erosion since 2014.
- **Smooth volatility scaling beats binary VIX switches.** Weekly `VIXCLS < 25` whipsawed to −0.198 Sharpe, while monthly 200-day trend with 63-day volatility targeting cut `DIV`'s drawdown from −52.85% to −12.44% and passed StepM (+0.421 Sharpe, missing DSR by 0.015).
- **Gold—not Treasuries, not `SCHD`, and not VIX—was `DIV`'s true partner.** `div-gld-income-gold-barbell` (+9.59%/yr, +0.725 Sharpe, −20.38% max DD, DSR 1.000, StepM pass, 99.8th-percentile exposure null, +1.124 post-2020 OOS Sharpe) was the clear winner of the ten-strategy suite because gold carries near-zero correlation (0.082) with `DIV` and thrives in the exact inflation and credit regimes that punish high-yield equities.
