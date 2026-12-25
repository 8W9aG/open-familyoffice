# The Offshore Tax Trap and the Gold Barbell: Fifteen Years of SCHD Across Ten Strategies

The Schwab U.S. Dividend Equity ETF (`SCHD`) is one of the most popular retail and advisory funds in the United States, holding more than \$124 billion in net assets at a 0.06% expense ratio. Over its full history from `2011-10-20` through `2026-12-24` (3,817 daily bars), `SCHD` compounded at **+13.44% a year** at **15.34% volatility** (Sharpe **0.79 ± 0.26**, beta **0.80 ± 0.02** to `SPY`), recovering its worst drawdown (−33.37% in March 2020) in just **163 trading days**. In 2026, it staged one of the sharpest defensive decouplings in modern ETF history, climbing **+31.10% YTD** at **12.61% volatility** while its daily correlation to `SMH` collapsed from `+0.588` to **`+0.008`** and its correlation to `QQQ` fell from `+0.699` to **`+0.112`**. Yet when we put `SCHD` through ten hypothesis-driven systematic strategies net of Interactive Brokers costs and UK taxes, **six of ten failed**—including VIX-gated volatility management, falling-rate demand timing, long-Treasury rotation, and short-term dip buying on a **−6.1 SE** negative lag-1 autocorrelation. Only **four strategies cleared the Deflated Sharpe Ratio hurdle**, and just **two passed StepM**: a low-turnover monthly barbell with gold (`schd-gld-income-hard-asset-barbell`, **+11.27%/yr, Sharpe +0.736, 11 trades**) and a monthly dividend-catering switch against `QQQ` (`schd-qqq-dividend-catering-switch`, **Sharpe +0.411 vs. `1/N` +0.317**, cutting maximum drawdown by **57.6 percentage points** from −82.96% to −25.40%). The single biggest reason active timing on `SCHD` struggled is structural, not statistical: `SCHD` is **not** a UK HMRC reporting fund, so every realised gain in a UK taxable account is taxed as offshore income rather than capital gains.

## Inside the Machine: How the Dow Jones U.S. Dividend 100 Builds Quality

Most high-dividend ETFs fall into the "yield trap": sorting blindly by trailing dividend yield loads a portfolio with distressed balance sheets, leveraged utilities, and shrinking businesses right before they cut their payouts. `SCHD` avoids that trap through the rules of the **Dow Jones U.S. Dividend 100 Index** (published by S&P Dow Jones Indices and replicated by Schwab Asset Management's passive equity team of Ferian Juwono, Christopher Bliss, and Jeremy Brown).

The index enforces a three-stage filter on US equities outside real estate investment trusts (REITs):

1. **Payout durability and liquidity floor:** Constituents must have paid cash dividends for at least **10 consecutive years** and clear minimum market-capitalization and trading-volume thresholds.
2. **Yield eligibility:** Eligible firms are screened on indicated annual dividend (IAD) yield to keep the upper half of dividend payers.
3. **Four-factor fundamental composite:** Remaining stocks are ranked on an equally weighted composite of **free cash flow to total debt**, **return on equity (ROE)**, **indicated annual dividend yield**, and **five-year dividend growth rate**. The top 100 names enter under modified market-capitalization weights with single-stock and sector caps, reconstituted once a year after the third Friday of March and rebalanced quarterly.

You can see the empirical payoff of that quality screen directly against `SPYD` (SPDR Portfolio S&P 500 High Dividend ETF), which simply equal-weights the 80 highest-yielding S&P 500 stocks without profitability or cash-flow filters. Across their shared 11-year overlap (`2015-10-23` to `2026-12-10`, 2,799 trading days), `SCHD` and `SPYD` share a **+0.906 daily return correlation**, yet `SCHD` compounded at **+12.80%/yr** versus **+9.02%/yr** for `SPYD`—an advantage of **+378 basis points per year** purely from refusing to buy unscreened yield.

The March 20, 2026 reconstitution illustrated how aggressively those fundamental screens reshape the portfolio. S&P Dow Jones Indices executed 25 additions and 22 deletions, cutting Energy exposure by roughly **8 percentage points** (dropping names such as Valero Energy and Halliburton alongside Cisco Systems, AbbVie, and CF Industries) while lifting Health Care (+4%) and Technology (+3%) through additions including UnitedHealth Group (`UNH`), Abbott Laboratories (`ABT`), Procter & Gamble (`PG`), Qualcomm (`QCOM`), Accenture (`ACN`), and Blackstone (`BX`). That rotation lowered the portfolio's immediate cash yield: Q4 2026 paid \$0.2798 per share (ex-dividend `2026-12-09`, paid `2026-12-14`), bringing full-year 2026 distributions to \$1.0557 per share (+0.77% over 2025). That extended `SCHD`'s annual dividend growth streak to **15 consecutive years**, even if 2026 was the slowest yearly payout increase since inception, while a +31% share-price rally compressed the 30-day SEC yield to roughly 3.23%.

## The Offshore Tax Trap: Why Active Timing on SCHD Starts in a Hole

Before testing a single indicator, every non-US investor needs to confront the tax mechanics encoded in `open_familyoffice/offshore_funds/__init__.py`. Under Part 8 of TIOPA 2010 and the Offshore Funds (Tax) Regulations 2009 (SI 2009/3001), US-domiciled ETFs are offshore funds for UK tax purposes. When a US ETF holds HMRC **reporting-fund status** (as `GLD` has since `2011-10-01`, `SMH` since `2011-12-20`, and `QQQ` since `2024-10-01`), disposals qualify for UK capital gains tax with the annual exempt amount and loss offsets.

**`SCHD` (ISIN `US8085247976`) is not on HMRC's approved reporting-fund list.** Every realised gain on `SCHD` in a UK taxable account is taxed as an **offshore income gain** at the holder's marginal income tax rate, with no capital-gains allowance and no offset against capital losses.

This single legal fact transforms strategy design:

- **Buy-and-hold compounds unrealised.** Holding `SCHD` without selling defers offshore income tax indefinitely (aside from quarterly dividend withholding and dividend income tax), allowing the fund to compound near its raw **+12.48%/yr** (Sharpe **0.799**) rate over 2012–2026.
- **High-turnover timing pays the full toll repeatedly.** Every time a weekly or daily timing rule exits `SCHD` into Treasury bills after a rally, it crystallizes an offshore income gain and loses a large slice of compounded equity capital to the tax collector.
- **Pairing `SCHD` with a reporting fund helps.** Rotating into `GLD` (an HMRC reporting fund since before `SCHD` even existed) at a monthly cadence—only **11 trades in 21 years**—keeps realised `SCHD` tax events rare while allowing gains on the gold leg to receive capital-gains treatment.

## What the Academic Literature Predicts

To ground our strategy suite in peer-reviewed mechanisms rather than curve-fitting, we reviewed three foundational dividend-equity papers alongside our existing factor and ETF-microstructure library (`gross-profitability-premium`, `quality-minus-junk`, `betting-against-beta`, `payout-yield-asset-pricing`, `value-momentum-everywhere`, `etf-arbitrage-non-fundamental-demand`, and `etf-volatility-arbitrage`):

1. **Hartzmark & Solomon (2019), *The Dividend Disconnect* (`docs/literature/dividend-disconnect.md`):** Studying US retail brokerage accounts (1991–1996) and institutional holdings (1980–2015), the authors document the "free dividends fallacy." Investors mentally separate dividends from capital gains, rarely reinvest payouts into the paying stock, and systematically bid up dividend payers when interest rates fall or equity markets struggle—treating dividend stocks as bond substitutes. This motivates testing both a `SCHD`/`TLT` rotation and a direct falling-10-year-yield (`fred.DGS10`) filter.
2. **Baker & Wurgler (2004), *A Catering Theory of Dividends* (`docs/literature/catering-theory-dividends.md`):** Across 1963–2000 CRSP/Compustat data, investor demand for dividend payers fluctuates over multi-year cycles as a measurable "dividend premium," causing firms to initiate dividends when payers trade at a premium and omit them when growth non-payers dominate. For an ETF allocator, this implies `SCHD` will alternate between multi-year outperformance (defensive catering regimes like 2022 and 2026) and multi-year lag (growth booms), motivating a monthly relative-momentum switch against `QQQ` and `SPY`.
3. **Hartzmark & Solomon (2013), *The Dividend Month Premium* (`docs/literature/dividend-month-premium.md`):** Over 1927–2011, dividend-paying stocks earned roughly 37–53 bps/month of abnormal return during predicted dividend months due to transitory pre-ex-dividend buying pressure followed by post-event reversals. Combined with ETF arbitrage flow pressure (Brown, Davies & Ringgenberg, 2021), this motivates testing whether `SCHD`'s pronounced negative lag-1 daily autocorrelation (−0.098) can be harvested via short-term dip buying.

## Fifteen Years of SCHD in Numbers—and the 2026 Decoupling

From `2011-10-20` to `2026-12-24` (3,817 bars, 3,816 daily returns, zero gaps above 7 days; longest gap 5 days during Hurricane Sandy in October 2012), `SCHD` posted a remarkably steady profile:

- **Return and risk:** +13.44%/yr annualized return, 15.34% annualized volatility, Sharpe over `DTB3` of **0.79 ± 0.26**.
- **Drawdown resilience:** Worst peak-to-trough loss was **−33.37%** (`2020-01-23` to `2020-03-23`), recovered in **163 trading days**. By comparison, `SMH` fell −85.92% and took 3,246 trading days (~13 years) to break even.
- **Tail shape and autocorrelation:** Skewness **−0.30**, kurtosis **17.26**, Hill tail exponents **2.62 ± 0.19** (lower) and **2.90 ± 0.21** (upper). Lag-1 daily autocorrelation is **−0.098** (**−6.1 Bartlett SE** of 0.016)—even stronger mean reversion at the daily close than `SMH` (−0.053)—while lag-5 is **+0.042** and lag-21 is **+0.018**. Absolute-return autocorrelation stands at **0.369 / 0.313 / 0.121**, confirming strong volatility clustering.
- **Calendar patterns:** Fridays averaged **+0.105% ± 0.035%** (3.0 SE) while Wednesdays lagged at +0.025%; November (**+0.161% ± 0.053%**) and July (**+0.133% ± 0.040%**) led the calendar, and September was the only negative month (**−0.042% ± 0.046%**).
- **Macro regimes (`VIXCLS` and `T10Y2Y`):** In calm conditions 1 and 2 (96.6% of all trading days), `SCHD` averaged **+0.080%** and **+0.064%** per day at 0.73%–0.89% daily standard deviation. In crisis conditions 3 (0.9% of days) and 4 (2.5% of days), daily means plunged to **−0.907%** and **−0.234%** as daily volatility more than tripled to **2.72%–2.96%**.

The most striking empirical feature in the entire dataset is the **2026 correlation break**. Across `2011–2026` versus `2026` alone:

| Peer | Overlap Bars | Full-History Corr | 2026 Corr | SCHD Ann. Return | Peer Ann. Return |
| --- | ---: | ---: | ---: | ---: | ---: |
| `SPYD` | 2,799 | +0.906 | +0.867 | +12.80%/yr | +9.02%/yr |
| `SPY` | 3,806 | +0.870 | +0.339 | +13.26%/yr | +14.14%/yr |
| `IWM` | 3,806 | +0.809 | +0.435 | +13.26%/yr | +10.55%/yr |
| `QQQ` | 3,806 | +0.699 | +0.112 | +13.26%/yr | +18.24%/yr |
| `HYG` | 3,806 | +0.693 | +0.345 | +13.26%/yr | +4.62%/yr |
| `KO` | 3,806 | +0.637 | +0.457 | +13.26%/yr | +10.38%/yr |
| `XOM` | 3,806 | +0.637 | +0.226 | +13.26%/yr | +8.86%/yr |
| `JNJ` | 3,806 | +0.592 | +0.460 | +13.26%/yr | +12.84%/yr |
| `SMH` | 3,806 | +0.588 | +0.008 | +13.26%/yr | +25.73%/yr |
| `GLD` | 3,806 | +0.064 | +0.206 | +13.26%/yr | +5.10%/yr |
| `IEF` | 3,806 | −0.190 | +0.214 | +13.26%/yr | +1.45%/yr |
| `TLT` | 3,806 | −0.235 | +0.201 | +13.26%/yr | +0.65%/yr |

In Q4 2026 alone (`2026-09-30` to `2026-12-24`), while semiconductor equities suffered a violent selloff, `SCHD` rose **+7.89%** at 16.14% volatility—beating `SPY` by **+3.32%** on `2026-10-22` (+2.14% vs. a sharp market drop) and by **+2.23%** on `2026-11-05` (−2.18% vs. a much steeper S&P 500 decline). Meanwhile, `SCHD`'s correlation to `TLT` and `IEF` flipped from negative to positive (+0.201 and +0.214), confirming that dividend equities behaved more like long-duration income assets in 2026 than like high-beta tech.

## Ten Strategies Tested Head to Head

We designed ten prelive rules across monthly cross-asset rotation (6 strategies), weekly macro/volatility gating (3 strategies), and daily short-horizon reversion (1 strategy), all sized to a 15% annualized volatility target (63-day realized volatility) and evaluated net of IBKR commissions, spreads, dividend withholding, and UK offshore income tax through `2026-12-24`:

| Strategy | Cadence | Verdict | Span (Bars) | Net Return | Net Sharpe | Max DD | Benchmark Sharpe / DD | DSR | StepM | TiM | Trades |
| --- | --- | --- | --- | ---: | ---: | ---: | --- | ---: | --- | ---: | ---: |
| `schd-gld-income-hard-asset-barbell` | Monthly | **candidate** | 2005–2026 (5,340) | **+11.27%/yr** | **+0.736** | **−25.84%** | +0.763 / −29.41% (`1/N`) | **1.000** | **PASS** | 89.8% | 11 |
| `schd-spy-quality-defensive-switch` | Monthly | **candidate** | 1993–2026 (8,322) | +7.28%/yr | +0.459 | −33.64% | +0.519 / −55.40% (`1/N`) | **0.996** | fail | 78.7% | 24 |
| `schd-qqq-dividend-catering-switch` | Monthly | **candidate** | 2000–2026 (6,785) | +6.52%/yr | **+0.411** | **−25.40%** | +0.317 / −82.96% (`1/N`) | **0.984** | **PASS** | 76.3% | 19 |
| `schd-yield-curve-defensive-filter` | Weekly | **candidate** | 2012–2026 (3,612) | +6.32%/yr | +0.485 | −22.18% | +0.799 / −33.37% (B&H) | **0.967** | fail | 68.6% | 24 |
| `schd-vix-vol-managed-trend` | Weekly | rejected | 2012–2026 (3,612) | +5.64%/yr | +0.409 | −24.73% | +0.799 / −33.37% (B&H) | 0.939 | fail | 73.9% | 31 |
| `schd-tlt-rate-disconnect-rotation` | Monthly | rejected | 2003–2026 (5,930) | +4.13%/yr | +0.254 | −27.65% | +0.481 / −27.51% (`1/N`) | 0.891 | fail | 75.3% | 23 |
| `schd-spyd-quality-vs-raw-yield-switch` | Monthly | rejected | 2012–2026 (3,597) | +4.88%/yr | +0.318 | −25.40% | +0.647 / −40.21% (`1/N`) | 0.885 | fail | 78.5% | 15 |
| `schd-iwm-large-quality-small-cap-switch` | Monthly | rejected | 2001–2026 (6,471) | +3.21%/yr | +0.173 | −35.08% | +0.465 / −58.76% (`1/N`) | 0.809 | fail | 74.5% | 23 |
| `schd-falling-rates-yield-demand` | Weekly | rejected | 2012–2026 (3,612) | +3.07%/yr | +0.206 | −21.12% | +0.799 / −33.37% (B&H) | 0.782 | fail | 33.3% | 55 |
| `schd-lag1-dip-reversion` | Daily | rejected | 2012–2026 (3,615) | +1.64%/yr | −0.019 | −7.48% | +0.799 / −33.37% (B&H) | 0.471 | fail | 5.6% | 86 |

### The Two StepM Winners: Uncorrelated Diversification and Catering Cycles

1. **The Gold Barbell (`schd-gld-income-hard-asset-barbell`)** was the runaway return and risk-adjusted leader: **+11.27%/yr** at **13.62% volatility** (Sharpe **+0.736**, Sortino **+1.039**, DD **−25.84%**, DSR **1.000**, **StepM PASS**). Why did it work so cleanly? Three structural advantages aligned at once: (a) `SCHD` and `GLD` have a **+0.064** full-history daily correlation, giving the 126-day momentum selector two genuinely distinct return engines (corporate cash-flow compounding vs. monetary/inflation protection); (b) the rule traded only **11 times in 21 years** (89.8% time in market), keeping friction and tax realization tiny; and (c) `GLD` has held UK HMRC reporting-fund status since `2011-10-01`, sparing the gold leg from offshore income tax.
2. **The Dividend-Catering Switch (`schd-qqq-dividend-catering-switch`)** directly validated Baker & Wurgler's (2004) catering cycle: **+6.52%/yr** at **13.73% volatility**, beating equal-weight `{SCHD, QQQ}` on full-sample Sharpe (**+0.411 vs. +0.317**), beating it **out of sample after 2000 (+0.597 vs. +0.527)**, passing **StepM** (DSR **0.984**), and cutting maximum drawdown by an extraordinary **57.6 percentage points (−25.40% vs. −82.96%)** across just **19 trades**. Because `SCHD` and `QQQ` sit at opposite ends of the growth-versus-payout spectrum (with 2026 correlation dropping to `+0.112`), monthly style momentum harvests multi-year leadership regimes without getting trapped in a single-factor bust.

### The Two Other Candidates: Drawdown Control at a Tax Cost

- **`schd-spy-quality-defensive-switch`** (`candidate`, DSR **0.996**, +7.28%/yr, Sharpe +0.459) cut maximum drawdown by **21.8 percentage points** versus equal-weight `{SCHD, SPY}` (−33.64% vs. −55.40%) across 24 trades, though it trailed equal weight post-2016 (+0.542 vs. +0.952 OOS Sharpe) because `SPY` and `SCHD` share a +0.870 historical correlation and neither is a UK reporting fund.
- **`schd-yield-curve-defensive-filter`** (`candidate`, DSR **0.967**, +6.32%/yr, Sharpe +0.485, DD −22.18%) was the **only single-ticker `SCHD` filter** to clear the DSR threshold. Stepping to T-bills when `T10Y2Y` inverted trimmed 11.2 percentage points off buy-and-hold's −33.37% drawdown across 24 trades, though staying out of the market during the 2022–2024 curve inversion sacrificed roughly half of buy-and-hold's annual compounding (+6.32% vs. +12.48%/yr).

### Why Six Strategies Failed—and What Each Failure Teaches

- **VIX-gated volatility management (`schd-vix-vol-managed-trend`, rejected, DSR 0.939):** Just missed the 0.95 bar. Unlike `SMH` (where VIX gating saved investors from multi-year −85% collapses), `SCHD` rebounds rapidly from panics (163 trading days after March 2020). Exiting at `VIXCLS >= 28` across 31 trades locked in UK offshore income tax on exits and missed the sharpest V-shaped recoveries (post-2015 OOS Sharpe fell to +0.434 vs. +0.912 for buy-and-hold).
- **Falling-rates dividend demand (`schd-falling-rates-yield-demand`, rejected, DSR 0.782):** A textbook out-of-sample regime reversal. Before 2016, holding `SCHD` only when 10-year yields sat below their 63-day average posted a **+1.225 Sharpe** (confirming Hartzmark & Solomon's zero-rate era!). After 2015, as rising-rate inflation cycles arrived and value stocks rallied *with* higher rates, OOS Sharpe collapsed to **+0.232** across 55 trades (33.3% time in market).
- **Long-Treasury rotation (`schd-tlt-rate-disconnect-rotation`, rejected, DSR 0.891):** `TLT` compounded at just +0.65%/yr over 2011–2026 and endured a historic post-2020 bear market, while flipping to positive correlation (+0.201) with `SCHD` in 2026. Rotating into `TLT` diluted returns (+4.13%/yr, Sharpe +0.254) without even improving drawdown (−27.65% vs. `1/N` −27.51%).
- **Quality vs. raw-yield switching (`schd-spyd-quality-vs-raw-yield-switch`, rejected, DSR 0.885):** With a **+0.906 daily correlation**, `SCHD` and `SPYD` move together too tightly for momentum switching to add value; rotating between them simply generated tax drag and lagged `1/N` (+4.88% vs. +10.75%/yr). The lesson is simple: just own the quality screen (`SCHD`) rather than trying to time when raw yield (`SPYD`) temporarily bounces.
- **Small-cap cycle switching (`schd-iwm-large-quality-small-cap-switch`, rejected, DSR 0.809):** `IWM` suffered repeated false breakouts after 2021, whipsawing the 126-day selector into +3.21%/yr (Sharpe +0.173) vs. `1/N` +9.16%/yr.
- **Daily lag-1 dip reversion (`schd-lag1-dip-reversion`, rejected, DSR 0.471):** Even though `SCHD` carries an eye-catching **−0.098 (−6.1 SE)** lag-1 daily autocorrelation, buying 5-day dips below −2% inside an uptrend generated **+1.64%/yr** and a **negative net Sharpe (−0.019)** across 86 trades (5.6% TiM). Daily close-to-close mean reversion in a liquid US dividend ETF does not survive bid-ask spreads, dividend tax, and UK offshore income tax.

## Practical Takeaways

1. **Treat `SCHD` as a low-turnover defensive anchor, never a trading vehicle.** Its 0.80 `SPY` beta, 163-day crisis recovery, +378 bps/yr quality edge over `SPYD`, and 2026 decoupling (+31.10% YTD at 0.008 correlation to `SMH`) make it an exceptional core holding—especially when held in tax-advantaged accounts or left undisturbed to compound unrealised.
2. **Pair `SCHD` with genuinely uncorrelated assets, not near-clones or broken hedges.** Switching between `SCHD` and `GLD` (+0.064 corr, 11 trades, **StepM PASS**, +11.27%/yr, Sharpe +0.736) or `SCHD` and `QQQ` (**StepM PASS**, −57.6 pts max DD reduction, OOS Sharpe beat) worked precisely because the paired asset carried a different economic engine. Switching against `SPYD` (+0.906 corr), `TLT`, or `IWM` failed.
3. **Mind the UK offshore-fund status.** For UK taxable investors, `SCHD`'s lack of HMRC reporting-fund status is a first-order drag on any strategy that realises frequent gains. Before deploying any active rule on `SCHD` in a UK taxable book, either pair it with low-turnover reporting funds (`GLD`) or evaluate a UK-reporting UCITS/US-reporting equivalent.
