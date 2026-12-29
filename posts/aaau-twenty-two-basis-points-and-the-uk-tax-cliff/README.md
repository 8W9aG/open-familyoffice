# Twenty-Two Basis Points Cheaper, Four StepM Survivors, and the UK Tax Cliff: Stress-Testing Goldman Sachs Physical Gold (AAAU)

Published 2026-12-30.

Most gold ETF comparisons stop at the expense ratio. On paper, the Goldman Sachs Physical Gold ETF (`AAAU`, ISIN `US38150K1034`) looks like an obvious upgrade over SPDR Gold Shares (`GLD`, ISIN `US78463V1070`): both are US grantor trusts holding allocated London Good Delivery gold bars valued at the LBMA Gold Price PM, yet `AAAU` charges 0.18% a year against `GLD`'s 0.40%. Over the nine calendar years from `AAAU`'s August 2018 listing through December 2026, `AAAU` beat `GLD` in every single calendar year, compounding at 14.14%/yr versus `GLD`'s 13.89%/yr—a real-world edge of +25.4 basis points a year.

Look closer, however, and three structural trade-offs immediately complicate that simple fee story:

1. **Microstructure cost versus holding fee:** `AAAU` trades on Cboe BZX at a 3 basis point quoted spread ($67.64M median daily dollar volume over the last 252 sessions) against `GLD`'s 1 basis point spread ($3.7B daily dollar volume). Patient allocators keep the 22 bps fee advantage; high-turnover traders surrender it quickly.
2. **The UK offshore tax cliff:** A direct check of HMRC's 2026-12-04 approved offshore reporting-funds list confirms that `AAAU` (`US38150K1034`) is **not** a UK reporting fund, whereas `GLD` (`US78463V1070`) has held reporting-fund status since 2011-10-01. For a UK taxable investor, positive disposal gains on `AAAU` are taxed as offshore income gains at marginal income tax rates with no capital gains exemption—an institutional wedge that caused all ten strategies in our UK after-tax harness to fail the `excess after costs and tax` gate.
3. **Asymmetric crash dynamics:** After surging +64.03% in 2025 to a closing peak of $53.21 on 2026-01-29, `AAAU` plunged −10.05% the very next day and spent the rest of 2026 sliding into an unrecovered −34.73% drawdown (troughing at $34.73 on 2026-11-20 and closing at $34.875 on 2026-12-29).

To test how `AAAU` actually behaves inside systematic portfolios—not in hindsight narratives, but under strict point-in-time backtests with spreads, brokerage costs, deflated Sharpe ratios (DSR), and Romano-Wolf StepM multiple-testing controls—we onboarded `AAAU` into the registry, reviewed three foundational gold papers (`docs/literature/golden-dilemma.md`, `docs/literature/gold-hedge-or-safe-haven.md`, and `docs/literature/etfs-price-discovery-gold.md`), profiled `AAAU`'s full 2,104-bar history (`docs/tickers/AAAU.md`), and designed and backtested ten distinct `aaau-*` strategies. Six passed the deflated Sharpe ratio gate (`candidate`), four also survived StepM, and four were cleanly rejected.

---

## 1. Anatomy of AAAU: From Perth Mint Convertibility to Goldman Sachs Bullion Trust

`AAAU` launched on July 26, 2018 (first Yahoo Finance daily bar August 15, 2018, at $11.74) as the **Perth Mint Physical Gold ETF**, notable at the time for letting retail shareholders exchange shares for physical Perth Mint coins and bars. On December 11, 2020, Goldman Sachs Asset Management, L.P. assumed sole sponsorship, renamed the trust the **Goldman Sachs Physical Gold ETF**, and eliminated retail physical convertibility.

Today the trust (SEC CIK `0001708646`, AUM roughly $2.25 billion in Q4 2026) operates as a straightforward passive grantor trust:

- **Custody and valuation:** JPMorgan Chase Bank, N.A. (London branch) vaults allocated London Good Delivery gold bars; The Bank of New York Mellon serves as trustee; ICE Benchmark Administration sets the LBMA Gold Price PM benchmark at 3:00 PM London time (10:00 or 11:00 AM New York time). Because the trust holds allocated bullion rather than COMEX futures, it avoids the futures roll yield and contango mechanics documented in [commodity-futures-facts.md](../../docs/literature/commodity-futures-facts.md).
- **Fee mechanics:** The sponsor's 0.18% annual fee is paid by periodically selling small quantities of bullion, so the ounces of gold per share decline slowly over time. The trust pays zero dividends; every dollar of return arrives as capital appreciation.
- **Tax asymmetry across jurisdictions:**
  - **United States:** As a grantor trust holding physical bullion, long-term gains held over one year are taxed at the 28% maximum collectibles rate rather than the 20% equity rate (a modeling gap tracked in `#2739` where `open_familyoffice/costs/tax.py` still applies ordinary long-term rates).
  - **United Kingdom:** Because `AAAU` is absent from HMRC's approved offshore reporting-funds list (`open_familyoffice/offshore_funds/__init__.py`), UK holders pay marginal income tax rates on positive disposal gains as offshore income gains. A UK investor choosing `AAAU` over `GLD` to save 22 bps of sponsor fee can easily forfeit 20 percentage points of tax rate on realized gains.
  - **Australia, New Zealand, and UAE:** Standard FIFO with the 50% 12-month CGT discount in Australia; trading income or FIF rules above NZD 50,000 in New Zealand; zero personal capital gains tax and zero dividend withholding in the UAE.

### Nine Years Head-to-Head: AAAU vs GLD

Comparing daily closes over the exact `2018-08-15` to `2026-12-28` overlap (`2,103` common sessions) confirms that `AAAU`'s lower fee is not theoretical—it shows up in every calendar year on record:

| Year | AAAU return | GLD return | AAAU minus GLD |
| --- | ---: | ---: | ---: |
| 2018 (from Aug 15) | +9.20% | +9.05% | +0.15% |
| 2019 | +18.17% | +17.86% | +0.32% |
| 2020 | +25.02% | +24.81% | +0.20% |
| 2021 | −4.01% | −4.15% | +0.14% |
| 2022 | −0.50% | −0.77% | +0.28% |
| 2023 | +12.94% | +12.69% | +0.24% |
| 2024 | +26.97% | +26.66% | +0.31% |
| 2025 | +64.03% | +63.68% | +0.36% |
| 2026 (through Dec 28) | −16.83% | −16.98% | +0.15% |
| **Full overlap CAGR** | **+14.14%** | **+13.89%** | **+25.4 bps/yr** |

Daily return correlation between `AAAU` and `GLD` is **0.997** (Newey-West beta `0.99 ± 0.00`), with annualized close-to-close tracking error of **1.40%** driven by Cboe BZX versus NYSE Arca closing-auction noise and slightly wider spreads. Through `2026-12-29` (`AAAU` closed at `$34.875`), `AAAU`'s 2026 year-to-date loss reached **−18.04%**.

---

## 2. What the Literature Says About Physical Gold ETFs

Before designing a single rule, we reviewed three core academic studies alongside the repo's existing gold papers ([asymmetric-volatility-gold.md](../../docs/literature/asymmetric-volatility-gold.md), [best-strategies-inflationary-times.md](../../docs/literature/best-strategies-inflationary-times.md), and [commodity-futures-facts.md](../../docs/literature/commodity-futures-facts.md)):

1. **Real yields rule the medium term, not CPI — Erb & Harvey (2013), *The Golden Dilemma* ([review](../../docs/literature/golden-dilemma.md)):** Examining 1975–2012 US data and multi-century purchasing-power histories, Erb and Harvey show that gold's "golden constant" holds only over centuries. Over practical 5- to 20-year horizons, gold is far too volatile to hedge CPI reliably. Instead, its real price tracks **real interest rates** closely—posting a **−0.82 correlation** with 10-year TIPS yields after 1997—because real yields represent the opportunity cost of holding a zero-coupon metal. Equally important for systematic design: the repo's prior tests show that real-price valuation mean reversion (`gold-real-value*`) fails because gold can stay "expensive" relative to CPI for years, whereas exiting only on acute 20-day real-yield jumps (`gold-real-yield-shock-exit`) earned paper-trade status.
2. **Average equity hedge, 15-day crisis safe haven — Baur & Lucey (2010), *Is Gold a Hedge or a Safe Haven?* ([review](../../docs/literature/gold-hedge-or-safe-haven.md)):** Using daily 1995–2005 data across the US, UK, and Germany, Baur and Lucey separate a **hedge** (uncorrelated or negatively correlated on average) from a **safe haven** (uncorrelated or negatively correlated during 1%, 2.5%, and 5% lower-tail crashes). Gold qualifies as both for equities, but **not** reliably for government bonds—and critically, its safe-haven impulse fades after roughly **15 trading days**. That finding predicts a sharp asymmetry: permanent equity-gold barbells should stabilize portfolios, while reactive strategies that wait for high VIX before buying gold should buy too late and miss calm-market rallies.
3. **ETFs lead intraday price discovery, but spreads govern turnover — Ivanov (2013), *The Influence of ETFs on the Price Discovery of Gold, Silver and Oil* ([review](../../docs/literature/etfs-price-discovery-gold.md)):** Analyzing 1-minute intraday bars from March to August 2009 via Hasbrouck Information Shares, Ivanov shows that physically backed gold (`GLD`) and silver (`SLV`) ETFs shifted primary price discovery away from COMEX futures into the ETF market, whereas roll-based oil (`USO`) kept price discovery in NYMEX futures. For `AAAU`, this validates executing systematic gold signals directly in physical ETFs—while reminding us that `AAAU`'s 3 bps spread punishes high-turnover mean reversion far more than slow monthly rebalancing.
4. **Inverted volatility asymmetry — Baur (2012) ([review](../../docs/literature/asymmetric-volatility-gold.md)):** Unlike equities, where volatility explodes during crashes (the leverage effect), gold's volatility rises more sharply after **positive** return shocks than negative shocks. That single empirical quirk turns out to be the decisive mechanism behind our top standalone `AAAU` strategy.

---

## 3. Quantitative Profile of AAAU (2018–2026)

From `scripts/ticker_profile.py AAAU` (`2018-08-15` to `2026-12-29`, `2,104` daily bars, `0` gaps above 7 days, longest gap 4 days over Labor Day 2018):

- **Return, risk, and drawdown:** Annualized return **13.89%**, annualized volatility **17.74%**, Sharpe ratio over `DTB3` **0.66 ± 0.35**. Maximum drawdown is **−34.73%** (`2026-01-29` peak `$53.21` to `2026-11-20` trough `$34.73`, still unrecovered at `$34.875`).
- **Distribution and tails:** Daily skewness **−0.56**, excess kurtosis **8.78** (normal = 3), Hill tail exponent **2.75 ± 0.27** on the lower tail versus **3.25 ± 0.32** on the upper tail—meaning severe left-tail air pockets (like `2026-01-30`'s −10.05% drop and `2025-10-21`'s −6.18% drop) are heavier than right-tail spikes (`2026-02-03` +6.23%, `2020-03-24` +5.62%).
- **Autocorrelation (IID SE 0.022):** Raw daily returns show virtually zero short-horizon memory (`−0.012` at lag 1, `−0.011` at lag 5, `+0.069` at lag 21), whereas absolute returns cluster meaningfully (`0.154` at lag 1, `0.184` at lag 5, `0.103` at lag 21). In plain English: yesterday's direction does not predict tomorrow's direction, but yesterday's volatility regime persists.
- **Cross-asset correlations and betas (`n = 2,102`):**
  - `GLD`: correlation **0.997**, beta **0.99 ± 0.00**
  - `AGG`: correlation **0.295**, beta **0.90 ± 0.11** (confirming Erb & Harvey's real-rate linkage)
  - `BTC-USD`: correlation **0.150**, beta **0.05 ± 0.01**
  - `SPY`: correlation **0.142**, beta **0.13 ± 0.03** (confirming Baur & Lucey's equity-hedge property)
- **Macro regime behavior (`VIXCLS` and `T10Y2Y`):** `AAAU` earned `+0.019% ± 0.050%/d` in Condition 1 (calmest, 17.6% of days, `0.968%` std), `+0.069% ± 0.027%/d` in Condition 2 (78.6% of days, `1.113%` std), `+0.236% ± 0.226%/d` in Condition 3 (34 days, `1.318%` std), and **−0.147% ± 0.308%/d** at `2.044%` daily std in Condition 4 (44 most turbulent days)—a warning that forced-liquidation panic days still hit gold.
- **Q4 2026 macro sessions (`scripts/ticker_news.py AAAU`):** Hawkish Fed pricing pressured bullion across the quarter: `2026-10-29` (−1.32%, −0.94% less `SPY`), `2026-11-18` (−3.17%, −2.86% less `SPY`), `2026-12-09` (+2.32%, +2.27% less `SPY` after the December Fed decision), and `2026-12-18` (−1.51%, −2.98% less `SPY`). `gdelt` carries no mention series for `AAAU`.

---

## 4. Ten Systematic Strategies Around AAAU: Full Post-Test Results

We designed ten prelive strategies spanning cross-asset barbells, standalone macro/volatility timing, precious-metals rotation, crisis safe-haven entry, and high-turnover reversal. Every strategy ran through `scripts/backtest.py` with realistic spreads (3 bps on `AAAU`), `ibkr-us-stocks` commissions, idle cash earning `DTB3`, look-ahead oracle checks, deflated Sharpe ratio (DSR, threshold 0.95), and Romano-Wolf StepM testing.

| Strategy | Span (bars) | Net CAGR | Net Vol | Net Sharpe | Sortino | Max DD | Bench Sharpe (DD) | DSR | StepM | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | --- | --- |
| [`aaau-btc-hard-asset-barbell`](../../registry/strategies/aaau-btc-hard-asset-barbell.md) | 2016–2026 (3,955) | +19.82% | 15.25% | **+1.113** | +1.652 | −19.32% | +1.042 (−76.63%) | 1.000 | **Pass** | **candidate** |
| [`aaau-vol-managed-trend`](../../registry/strategies/aaau-vol-managed-trend.md) | 2019–2026 (1,884) | +12.84% | 12.95% | **+0.768** | +1.084 | **−17.54%** | +0.603 (−34.73%) | 0.982 | **Pass** | **candidate** |
| [`aaau-real-yield-shock-exit`](../../registry/strategies/aaau-real-yield-shock-exit.md) | 2018–2026 (2,100) | **+14.07%** | 17.45% | **+0.694** | +0.963 | −35.03% | +0.662 (−34.73%) | 0.977 | Fail | **candidate** |
| [`aaau-dollar-regime-filter`](../../registry/strategies/aaau-dollar-regime-filter.md) | 2019–2026 (1,976) | +11.94% | 15.69% | +0.614 | +0.845 | −26.84% | +0.615 (−34.73%) | 0.957 | Fail | **candidate** |
| [`aaau-spy-gold-barbell`](../../registry/strategies/aaau-spy-gold-barbell.md) | 1993–2026 (8,324) | +8.26% | 10.89% | **+0.575** | +0.796 | −19.28% | +0.552 (−55.40%) | 1.000 | **Pass** | **candidate** |
| [`aaau-spy-vgit-all-weather`](../../registry/strategies/aaau-spy-vgit-all-weather.md) | 1993–2026 (8,324) | +6.46% | 8.37% | **+0.513** | +0.708 | −19.80% | +0.445 (−55.40%) | 0.998 | **Pass** | **candidate** |
| [`aaau-slv-precious-momentum`](../../registry/strategies/aaau-slv-precious-momentum.md) | 2006–2026 (5,069) | +5.40% | 25.20% | +0.268 | +0.357 | −65.81% | +0.290 (−72.37%) | 0.886 | Fail | rejected |
| [`aaau-tlt-real-rate-barbell`](../../registry/strategies/aaau-tlt-real-rate-barbell.md) | 2003–2026 (5,932) | +3.69% | 9.60% | +0.241 | +0.338 | −26.47% | +0.320 (−33.10%) | 0.879 | Fail | rejected |
| [`aaau-vix-crisis-haven`](../../registry/strategies/aaau-vix-crisis-haven.md) | 2018–2026 (2,100) | +3.35% | 11.58% | +0.098 | +0.136 | −25.55% | +0.662 (−34.73%) | 0.611 | Fail | rejected |
| [`aaau-short-term-reversal`](../../registry/strategies/aaau-short-term-reversal.md) | 2018–2026 (2,095) | +2.27% | 8.44% | **−0.025** | −0.037 | −17.90% | +0.653 (−34.73%) | 0.471 | Fail | rejected |

*Note on multi-asset start dates:* Under the harness's listing-date rule (`#1422`), multi-asset strategies begin when the earliest ticker in their universe has sufficient history (`SPY` in 1993, `TLT` in 2003, `SLV` in 2006, `BTC-USD` in 2016) and add `AAAU` upon its 2018-08-15 listing. Standalone `AAAU` strategies span strictly 2018–2026 (`1,884` to `2,100` bars).

---

## 5. Deep Diagnostic: Why Six Survived and Four Broke

### A. The Standalone Surprise: Why Volatility-Managed Trend Cut Drawdown in Half

Historically in this repo, most single-asset gold timers fail to beat passive bullion on Sharpe. Yet [`aaau-vol-managed-trend`](../../registry/strategies/aaau-vol-managed-trend.md) produced the cleanest standalone result in the entire study: **+12.84%/yr** (virtually matching buy-and-hold's +12.91%/yr over `2019-07-02` to `2026-12-29`) at **12.95% volatility** versus 18.40%, lifting net Sharpe from **+0.603 to +0.768**, passing both DSR (`0.982`) and **StepM**, and slashing maximum drawdown from **−34.73% to −17.54%**.

Why did simple 63-day inverse-volatility scaling to a 14% target work so well on gold? Because of **Baur (2012)'s inverted volatility asymmetry**. When `AAAU` rallied +64.03% in 2025 toward its January 29, 2026 blow-off peak, realized volatility expanded *during the rally*. Targeting 14% volatility automatically de-risked the position *before* the −10.05% crash on January 30, 2026, and the 200-day trend filter kept exposure parked in Treasury bills during the autumn grind lower (average gross exposure 62.5%, 75.5% time in market, turnover 0.01).

### B. Real-Yield Shock Exits Travel Cleanly to AAAU

[`aaau-real-yield-shock-exit`](../../registry/strategies/aaau-real-yield-shock-exit.md) replicated the repo's paper-traded `gold-real-yield-shock-exit` rule directly on `AAAU`: stay long `AAAU` every week unless FRED's real-time 10-year TIPS yield (`DFII10`) jumped by more than 0.50 percentage points over the prior 20 bars. It was the **only strategy in the ten-strategy suite to beat buy-and-hold `AAAU` on raw annual return (+14.07% versus +13.69%)** and the **only strategy to pass the `after the source` post-2021 check**, lifting Sharpe from +0.662 to +0.694 while remaining invested 97.0% of the time with near-zero turnover. Its limitation is equally clear: because the 2026 gold crash was a post-parabolic unwind rather than a 50 bps 20-day TIPS spike, it still absorbed the full −35.03% drawdown.

[`aaau-dollar-regime-filter`](../../registry/strategies/aaau-dollar-regime-filter.md) (`DX-Y.NYB` below its 126-bar mean OR `AAAU` above its 126-bar mean) also passed DSR (`0.957`, `candidate`), cutting drawdown from −34.73% to −26.84% while matching passive Sharpe (+0.614 vs +0.615), though it gave up 108 bps of annual return (+11.94% vs +13.02%).

### C. Orthogonal Pairing: Three Multi-Asset StepM Survivors

The three cross-asset trend-filtered inverse-volatility stacks that paired `AAAU` with genuinely orthogonal risk engines all beat 1/N buy-and-hold on Sharpe, cut drawdowns dramatically, and passed **both DSR and StepM**:

- **[`aaau-btc-hard-asset-barbell`](../../registry/strategies/aaau-btc-hard-asset-barbell.md):** Pairing `AAAU` with `BTC-USD` (`0.150` correlation) delivered **+19.82%/yr**, Sharpe **+1.113** (vs +1.042 1/N), Sortino **+1.652**, and cut maximum drawdown from a catastrophic **−76.63%** to **−19.32%**. Inverse-volatility weighting naturally lets physical gold absorb the bulk of capital while capping Bitcoin's tail volatility.
- **[`aaau-spy-gold-barbell`](../../registry/strategies/aaau-spy-gold-barbell.md):** Pairing `AAAU` with `SPY` (`0.142` correlation) delivered **+8.26%/yr**, Sharpe **+0.575** (vs +0.552 1/N), and reduced maximum drawdown from **−55.40%** to **−19.28%** across 8,324 daily bars.
- **[`aaau-spy-vgit-all-weather`](../../registry/strategies/aaau-spy-vgit-all-weather.md):** Adding intermediate Treasuries (`VGIT`) cut realized volatility to **8.37%**, lifted Sharpe to **+0.513** (vs +0.445 1/N), and held max drawdown to **−19.80%** versus −55.40%.

### D. The Four Rejections Validate Every Warning in the Literature

Each of the four rejected strategies failed for an exact economic reason predicted before the backtest ran:

1. **Waiting for crashes fails (`aaau-vix-crisis-haven`, Sharpe +0.098, rejected):** Holding `AAAU` only when `VIXCLS > 20` kept the book in cash 61.8% of the time, missing the calm-VIX 2023–2025 bull run and returning +3.35%/yr against +13.69%/yr passive. This confirms Baur & Lucey (2010): gold works as a *permanent* portfolio hedge, not a reactive panic trigger.
2. **Buying 5-day dips loses to Treasury bills (`aaau-short-term-reversal`, Sharpe −0.025, rejected):** With lag-1 autocorrelation at −0.012 and a 3 bps spread, high-turnover dip-buying (turnover 0.05, 14.1% time in market) earned +2.27%/yr—below T-bills—validating Ivanov (2013)'s microstructure trade-off.
3. **Chasing silver blow-offs destroys capital (`aaau-slv-precious-momentum`, Sharpe +0.268, DD −65.81%, rejected):** Winner-take-all 126-day rotation between `AAAU` and `SLV` repeatedly rotated into silver near parabolic peaks and suffered a −65.81% drawdown.
4. **Gold plus long nominal bonds lacks an equity engine (`aaau-tlt-real-rate-barbell`, Sharpe +0.241, DD −26.47%, rejected):** Because both `AAAU` and `TLT` share negative sensitivity to rising real yields (`AAAU` has 0.295 correlation and 0.90 beta to `AGG`), pairing them without equities suffered through the 2022–2023 rate-hike cycle and lagged 1/N (+0.320 Sharpe).

---

## 6. Practical Allocation Takeaway: Who Should Hold AAAU—and Who Should Hold GLD?

The empirical evidence splits cleanly by investor domicile and turnover:

- **For US and tax-exempt / UAE slow-rebalance allocators:** `AAAU` is strictly superior to `GLD` for buy-and-hold and monthly-rebalance strategies (`aaau-vol-managed-trend`, `aaau-spy-gold-barbell`, `aaau-spy-vgit-all-weather`, `aaau-btc-hard-asset-barbell`, `aaau-real-yield-shock-exit`). Saving 22 bps a year (realized as +25.4 bps/yr across 2018–2026) easily outweighs paying 2 extra basis points of spread once or twice a year.
- **For UK taxable investors:** **Do not use `AAAU` in a taxable account.** Because `AAAU` is a non-reporting offshore fund under HMRC's 2026-12-04 list, positive gains are taxed as offshore income gains at marginal income rates with no capital gains allowance. That tax cliff wiped out after-tax excess returns across all ten strategies under our UK tax check. UK taxable allocators who want physical US-listed gold exposure should use `GLD` (HMRC reporting fund since 2011-10-01) or a UK-reporting European physical gold ETC instead.
- **For high-turnover or intraday gold traders:** Stick to `GLD` (1 bp spread, $3.7B median daily dollar volume, hourly bars available) or COMEX futures—and avoid short-term mean reversion on `AAAU` altogether.
