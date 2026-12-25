# Two Stocks in an Offshore Wrapper: How Taxes and Concentration Reshaped Ten Strategies on IHE

On paper, the iShares U.S. Pharmaceuticals ETF (`IHE`) looks like a calm, boring defensive core holding. Across 5,193 trading days from May 5, 2006 through December 24, 2026, it compounded at 10.97% per year with just 18.70% annualized volatility, a 0.56 ± 0.22 Sharpe ratio, a defensive 0.71 beta to `SPY`, and a maximum drawdown of only −38.20% (recovered in 284 trading days after the 2008 financial crisis). Through December 24, 2026, it gained +26.32% year to date (+5.64% in Q4), closing at $104.13.

Look under the hood, however, and `IHE` is far stranger than a diversified sector fund. First, it is functionally a **two-stock duopoly wrapped in a 0.37% fee**: Eli Lilly (`LLY`, ~22%–24%) and Johnson & Johnson (`JNJ`, ~22%–23%) account for roughly **45% of the entire portfolio**, leaving the remaining thirty-plus holdings (`ZTS`, `MRK`, `VTRS`, `RPRX`, `PFE`, `BMY`, `JAZZ`) to share the rest. Second, for UK-resident investors modeled in our backtest harness, `IHE` is a **non-reporting US offshore fund** under HMRC's SI 2009/3001 rules: every realized disposal gain is taxed as **UK offshore income** (up to marginal income tax rates with zero CGT allowance and zero capital-loss offset). When we tested ten systematic strategies around `IHE`, those two structural features—extreme internal concentration and punishing non-reporting tax drag—decisively shaped every verdict: **six candidates, four rejections, zero `StepM` passes**, and a striking twist where rotating *out* of `IHE` into its own #1 constituent (`LLY`) was the only strategy to beat its benchmark out of sample.

---

## 1. Anatomy of `IHE`: Duopoly Weighting, Thin Liquidity, and Tax Asymmetry

BlackRock launched `IHE` on May 1, 2006 to track the Dow Jones U.S. Select Pharmaceuticals Index. At roughly $1.72 billion in assets and a 0.37% annual expense ratio, it is an established US sector vehicle—yet its trading liquidity is far thinner than broad ETFs or its own mega-cap holdings. Over the last 252 trading days through December 24, 2026, median daily volume averaged just 119.3 thousand shares, or **$11.26 million per day** (compared to billions per day in `LLY` or `SPY`).

Why does a sector ETF end up 45% concentrated in two names? Academic health economics explains the mechanism cleanly:

- **Rising R&D scale barriers (`docs/literature/pharma-rd-costs-dimasi.md`):** DiMasi, Grabowski & Hansen (2016) document the steep rise in capitalized R&D costs per approved drug driven by clinical attrition and multi-year timelines, naturally concentrating commercial pipelines in mega-cap balance sheets.
- **Patent-cliff dispersion (`docs/literature/pharma-generic-entry-competition.md`):** Grabowski & Vernon (1992) and Higgins et al. (2020) show how Hatch-Waxman generic entry rapidly erodes post-exclusivity unit share. Inside `IHE`, that creates a permanent tug-of-war between secular patented compounders (`LLY` in incretins/GLP-1s, which received FDA approval for Foundayo on December 11, 2026) and post-cliff laggards (`PFE`, `BMY`, `VTRS`).
- **Secular demographic demand (`docs/literature/market-size-pharma-innovation.md`):** Acemoglu & Linn (2004) prove that demographic market-size growth drives new drug approvals, anchoring `IHE`'s defensive 0.71 market beta.

---

## 2. Statistical Profile (2006–2026)

All profile figures below come from `scripts/ticker_profile.py IHE` across 5,193 daily bars (`2006-05-05` to `2026-12-24`).

| Statistic | `IHE` (2006–2026) | Interpretation |
| --- | ---: | --- |
| Annualized return | 10.97% | Solid defensive compounding |
| Annualized volatility | 18.70% | Less than half of `AAPL` (43.6%) or `TSM` (43.7%) |
| Sharpe ratio (over `DTB3`) | 0.56 ± 0.22 | Matches mega-cap tech on lower risk |
| Max drawdown & recovery | −38.20% / 284d | 2007-05-22 to 2009-03-05; fast recovery |
| Daily skew / Kurtosis | −0.19 / 8.26 | Mild left skew, moderate fat tails |
| Hill tail α (lower / upper) | 2.81 ± 0.17 / 3.03 ± 0.19 | Slightly heavier left tail |
| Return autocorr (lags 1, 5, 21) | **−0.046** / −0.007 / −0.017 | Significant lag-1 mean reversion (SE 0.014) |
| Absolute return autocorr (1, 5, 21) | 0.232 / 0.251 / 0.135 | Persistent volatility clustering |
| Condition 1 / 2 daily mean | +0.095% / +0.042% | Calm-regime gains at 1.0%–1.1% daily std |
| Condition 3 / 4 daily mean | **−0.331% / −0.076%** | Both turbulent VIX regimes are negative |
| `SPY` correlation / NW beta | 0.736 / **0.71 ± 0.01** | Classic low-beta defensive equity |
| `AGG` / `GLD` / `BTC-USD` corr | 0.018 / 0.044 / 0.142 | Near-zero correlation to bonds and gold |

Notice two tempting statistical clues that turned out to be traps once UK offshore-fund taxation hit: (1) both turbulent VIX regimes (condition 3 at −0.331%/day and condition 4 at −0.076%/day) were strongly negative, and (2) raw lag-1 autocorrelation was significantly negative (−0.046). Both would look like easy wins before tax—and both failed badly after tax.

---

## 3. Ten Strategies Around `IHE`: Full Backtest Results

We tested ten strategies across orthogonal macro barbells (`GLD`, `SPY`, `QQQ`, `SCHD`, `TLT`), healthcare-internal switches (`IBB`, `XBI`, `LLY`), a weekly `VIXCLS` trend filter, and a weekly dip-reversion rule.

| Strategy | Span | Trades | TiM | Net CAGR | Net Vol | Net Sharpe | BM Sharpe | Net DD | BM DD | DSR | StepM | OOS Sharpe (vs BM) | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| `ihe-gld-pharma-gold-barbell` | 2005–2026 | 14 | 91.2% | **+9.27%** | 14.44% | **+0.564** | +0.756 | −45.93% | −24.61% | 0.995 | Fail | +0.510 vs +0.790 | candidate |
| `ihe-spy-defensive-market-switch` | 1993–2026 | 21 | 81.4% | +8.30% | 12.99% | +0.523 | +0.551 | −36.13% | −47.76% | 0.999 | Fail | +0.507 vs +0.809 | candidate |
| `ihe-schd-pharma-dividend-barbell` | 2007–2026 | 16 | 80.7% | +7.40% | 12.53% | +0.507 | +0.650 | −27.00% | −38.41% | 0.988 | Fail | +0.443 vs +0.776 | candidate |
| `ihe-qqq-pharma-tech-barbell` | 2000–2026 | 17 | 77.2% | +6.23% | 13.92% | +0.388 | +0.309 | **−26.29%** | −82.96% | 0.978 | Fail | +0.597 vs +0.881 | candidate |
| `ihe-xbi-pharma-vs-small-biotech-switch` | 2006–2026 | 17 | 81.1% | +6.28% | 14.52% | +0.383 | +0.526 | −41.00% | −40.53% | 0.957 | Fail | +0.195 vs +0.486 | candidate |
| `ihe-lly-etf-vs-leader-switch` | 1973–2026 | 43 | 68.1% | +9.01% | 13.38% | +0.369 | +0.383 | −42.04% | −64.61% | 0.997 | Fail | **+1.011 vs +0.962** | candidate |
| `ihe-tlt-defensive-duration-switch` | 2003–2026 | 23 | 79.7% | +3.64% | 13.15% | +0.198 | +0.449 | −45.69% | −28.60% | 0.832 | Fail | +0.193 vs +0.586 | **rejected** |
| `ihe-vix-vol-managed-trend` | 2007–2026 | 58 | 62.5% | +2.89% | 11.22% | +0.164 | +0.569 | −46.56% | −38.41% | 0.767 | Fail | +0.059 vs +0.530 | **rejected** |
| `ihe-ibb-pharma-vs-biotech-switch` | 2002–2026 | 27 | 72.3% | +2.49% | 13.73% | +0.122 | +0.398 | −54.31% | −54.63% | 0.729 | Fail | −0.062 vs +0.484 | **rejected** |
| `ihe-post-drop-reversion` | 2007–2026 | 42 | 4.4% | +1.63% | 3.93% | +0.029 | +0.569 | −13.53% | −38.41% | 0.552 | Fail | +0.474 vs +0.657 | **rejected** |

---

## 4. Five Lessons From the `IHE` Experiment

### Lesson 1: Non-Reporting UK Offshore Tax Destroys Tactical Turnover on Defensive ETFs

Look at **`ihe-vix-vol-managed-trend`**. On pre-tax regime stats alone, gating `IHE` on `VIXCLS < 25` should have looked brilliant—both turbulent regimes had negative daily returns (−0.331% and −0.076%). Yet in the after-tax backtest, 58 weekly trades triggered UK offshore income tax on every realized gain without CGT allowances, crushing annualized return from +10.59% down to **+2.89%** (Sharpe **+0.164**, DSR 0.767) and actually *worsening* max drawdown from −38.41% to **−46.56%**! The exact same tax drag hit `ihe-post-drop-reversion` (42 trades, +1.63%/yr, Sharpe +0.029, rejected).

### Lesson 2: Rotating Into `IHE`'s Own Flagship Stock (`LLY`) Was the Sole Out-of-Sample Winner

**`ihe-lly-etf-vs-leader-switch`** was the **only** strategy in the entire ten-rule suite to beat its benchmark out of sample (**+1.011 vs +0.962 after 2013**), while cutting max drawdown by 22.6 percentage points (−42.04% vs −64.61%). Because `LLY` is a single equity taxed under normal CGT rules (not a non-reporting offshore fund) and carries no 0.37% ETF fee or post-patent-cliff laggards, rotating into `LLY` during the GLP-1 supercycle outperformed holding the wrapped pharma basket.

### Lesson 3: Equal-Weight Buy-and-Hold Beat Monthly Switching on Low-Vol Barbells

When you pair two already-calm, uncorrelated assets (`IHE` + `GLD`), static equal-weight `1/N` buy-and-hold earned **+11.49%/yr, +0.756 Sharpe, and only −24.61% max drawdown**—with zero turnover and zero realized offshore income-tax bills until final disposal. By contrast, `ihe-gld-pharma-gold-barbell` (despite posting the highest Sharpe among our ten rules at +0.564) concentrated in one leg at a time and triggered realized tax events, widening max drawdown to −45.93% and trailing `1/N` by −0.192 Sharpe. The same pattern repeated on `ihe-schd-pharma-dividend-barbell` (+0.507 vs +0.650) and `ihe-tlt-defensive-duration-switch` (rejected, −45.69% DD vs −28.60%).

### Lesson 4: `IHE` Only Beat Full-Sample `1/N` When Paired With a High-Crash Growth Index (`QQQ`)

**`ihe-qqq-pharma-tech-barbell`** was the **only** rule to beat its full-sample `1/N` benchmark's Sharpe ratio (**+0.388 vs +0.309** over 2000–2026) and delivered the **lowest candidate drawdown (−26.29% vs −82.96%, a 56.7-point reduction)**. When the partner asset has an −83% crash risk (`QQQ` in 2000–2002), stepping into defensive `IHE` (0.71 beta) and Treasury bills earns genuine full-sample value—even though equal weight pulled ahead in the post-2013 tech boom (+0.597 vs +0.881).

### Lesson 5: Biotech Switching (`IBB`, `XBI`) Added Drag Rather Than Alpha

Switching between large-cap pharma (`IHE`) and broad biotech (`IBB`) was rejected outright (+2.49%/yr, Sharpe +0.122, DD −54.31%, post-2015 OOS Sharpe **−0.062**), while `ihe-xbi-pharma-vs-small-biotech-switch` barely cleared DSR 0.95 (0.957) and lagged `1/N` sharply out of sample (+0.195 vs +0.486). Both pairs combine two non-reporting offshore funds inside correlated healthcare downturns.

---

## 5. Practical Takeaways

1. **For UK investors, avoid active trading in `IHE`.** Because `IHE` lacks HMRC reporting-fund status, high-turnover timing rules suffer severe offshore income-tax drag. Either hold an HMRC-reporting UCITS healthcare ETF or own the core single-stock drivers (`LLY`, `JNJ`) directly under standard CGT rules.
2. **If you already hold `IHE` in a tax-sheltered or US account, pair it statically rather than timing it weekly.** Static `IHE` + `GLD` `1/N` delivered +0.756 Sharpe at −24.61% max drawdown without a single tactical switch, while `ihe-qqq-pharma-tech-barbell` (−26.29% DD) and `ihe-lly-etf-vs-leader-switch` (OOS +1.011 vs +0.962) were the only two rules that added distinct structural value.
