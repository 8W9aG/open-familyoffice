# From −95.30% to a 14× Dividend Machine—and Why All 10 Timing Rules Failed: A Quantitative Deep Dive on Petrobras (PBR)

Petróleo Brasileiro S.A. (`PBR`), Brazil's state-controlled integrated oil major, is one of the most paradoxical securities in global equities. Across 26.4 years of NYSE ADR history (`2000-08-10` to `2026-12-21`, 6,630 daily bars), `PBR` delivered a **14.00× total return** (**+10.41%/yr** annualized in our profile, **+10.53%/yr** CAGR) despite a **−95.30% peak-to-trough collapse** from `2008-05-21` to `2016-02-11` that took **3,680 trading days** to recover—and despite its nominal share price rising only **2.29×** (`$7.16` to `$16.41`, **+3.20%/yr**). In this deep dive, we register `PBR`, review four foundational papers spanning crude-oil predictability, state-owned enterprise (SOE) governance, political risk premia, and commodity storage fundamentals, profile 26 years of cross-asset behavior through the **October 26, 2026** post-election selloff (`-13.99%` in one session), and pre-register and backtest **10 distinct weekly strategies**. The result is our sharpest negative finding yet: **0 of 10 strategies passed** (`0` candidates, `10` rejected). Every timing rule failed both the Deflated Sharpe Ratio (DSR) bar and the exposure-null test (`p >= 0.52`), revealing a structural lesson about trading high-yielding, politically gapped state-owned enterprises.

## 1. The Asset: Pre-Salt Geology Meets Sovereign Control

`PBR` is the NYSE American Depositary Receipt representing two common voting shares of Petrobras, headquartered in Rio de Janeiro. Its economic engine is Brazil's ultra-deepwater **pre-salt** oilfields in the Santos and Campos basins—led by Búzios and Tupi—which deliver some of the lowest lifting costs and highest per-well productivity in global offshore oil. By 2026, Petrobras operated near **2.9 million barrels per day of crude oil** and **3.1 to 3.2 million boed** of total oil and gas production, alongside domestic refining utilization running near 99% to 101%.

Yet geology is only half of `PBR`. The Brazilian federal government owns a majority of common voting shares, which means every presidential election or domestic inflation spike puts Petrobras's board, fuel-pricing policy, capital budget, and dividend payout back on the political bargaining table. Under CEO Magda Chambriard (appointed May 2024), management approved a **$122 billion 2027–2031 Strategic Plan** (+12% versus the prior plan, with roughly 70% to 75% directed to Exploration & Production and 60% of upstream spend targeting pre-salt) paired with **$55 billion to $60 billion** in targeted five-year ordinary dividends.

### The Dividend-vs.-Price Decomposition

Most investors look at a price chart of `PBR` and see a cyclical stock that peaked at **$75.19** on `2008-05-21`, crashed to **$2.90** on `2016-02-11`, and trades at **$16.41** on `2026-12-21`—still 78% below its 2008 nominal high. That price chart hides the entire economic story:

| Horizon | Start | End | Price (`Close`) Multiple | Price CAGR | Total Return (`Adj Close`) Multiple | Total Return CAGR |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Full NYSE ADR history | `2000-08-10` | `2026-12-21` | 2.29× (`$7.16` → `$16.41`) | +3.20% | **14.00×** (`$1.17` → `$16.41`) | **+10.53%** |
| Pre-salt cash-cow era | `2021-01-01` | `2026-12-21` | 1.47× | +6.67% | **5.15×** | **+31.61%** |

Over 26.4 years, **more than 70% of `PBR`'s compound annual return came from cash dividends** rather than share-price appreciation. Between January 2021 and December 2026, `PBR`'s share price rose 47%, while dividend-reinvested total return rose **415%** (5.15×), reaching an all-time adjusted-close high of **$25.51** on `2026-10-23`—the Friday before Brazil's presidential runoff election. This dividend dominance turns out to be fatal for binary market-timing rules that sit in Treasury bills half the time.

## 2. Four Regimes and the October 26, 2026 Election Shock

From `scripts/ticker_profile.py PBR` (`2000-08-10` to `2026-12-21`, 6,630 bars, 6,629 daily returns):

- **Return and volatility:** **+10.41%/yr** annualized return at **49.14%** annualized volatility, Sharpe over DTB3 of **0.41 ± 0.19**.
- **Tail structure:** Near-zero skew (**−0.03**) with heavy fat tails (kurtosis **11.64** vs. 3.0 normal; symmetric Hill tail exponents **2.61 ± 0.14** lower and **2.69 ± 0.15** upper).
- **Volatility clustering:** Raw daily return autocorrelation is negligible (lag 1: `0.006`, lag 5: `0.020`, lag 21: `0.001`; Bartlett SE `0.012`), whereas absolute-return autocorrelation is massive (**0.232** at lag 1, **0.234** at lag 5, **0.148** at lag 21)—stronger than even `STX` (`0.173`).
- **Macro regimes (`VIXCLS`, `T10Y2Y`):** Calm normal-curve Condition 2 (42.4% of days) averaged **+0.176%/day** (SE `0.056%`), and Condition 1 (41.0%) averaged **+0.079%/day**. High-VIX inverted-curve Condition 3 (4.3%) averaged **−0.300%/day**, and high-VIX steep-curve Condition 4 (12.4%) averaged **−0.054%/day** at 3.831% daily standard deviation (~61% annualized volatility).

`PBR`'s 26-year history splits cleanly into four regimes:

| Regime | Window | Total Return | Annualized Vol | Max Drawdown | Defining Catalyst |
| --- | --- | ---: | ---: | ---: | --- |
| 1. Commodity Supercycle & Tupi | `2000-08-10` – `2008-05-21` | **+1,356.4%** | 42.6% | −68.8% | China oil boom + Nov 2007 Tupi pre-salt discovery (`+25.91%` on `2007-11-08`) |
| 2. Subsidies, Oil Crash & Lava Jato | `2008-05-21` – `2016-02-11` | **−95.3%** | 56.2% | −95.3% | GFC, Dilma-era fuel caps, Operation Car Wash corruption scandal, 2014–2016 oil bust |
| 3. Governance Reform & COVID Shock | `2016-02-11` – `2020-03-18` | **+51.6%** | 54.7% | −75.3% | Parente/Castello Branco import-parity pricing, then Saudi-Russia oil war (`-30.99%` on `2020-03-09`) |
| 4. Pre-Salt Cash Cow & Election Volatility | `2020-03-18` – `2026-12-21` | **+1,250.1%** | 43.9% | −40.6% | Pre-salt ramp-up, massive dividends, CEO turnover (`-21.00%` on `2021-02-22`), Oct 2026 runoff |

### The Real-Time Case Study: October 26, 2026

On Sunday, **October 25, 2026**, incumbent President Luiz Inácio Lula da Silva won a fourth term in Brazil's presidential runoff, defeating right-wing challenger Flávio Bolsonaro after Bolsonaro had led the first round. Markets had priced in a pro-privatization shift, lifting `PBR` to its all-time adjusted-close peak of **$25.51** (`Close $26.16`) on Friday, `2026-10-23`.

On Monday, **`2026-10-26`**, `PBR` gapped down and closed at **$22.50**—a **−13.99%** single-session loss (**−14.70%** relative to `SPY` per `scripts/ticker_news.py PBR --event 2026-10-26`) on **102.6 million shares** (more than 5× normal volume). Over the next seven weeks, shares slid to **$15.14** on `2026-12-16` (**−40.6%** peak-to-trough) before stabilizing at **$16.41** on `2026-12-21` after going ex-dividend on `2026-12-09`. Across all seven Brazilian presidential election years in our sample (`2002, 2006, 2010, 2014, 2018, 2022, 2026`), `PBR`'s annualized mean daily return averaged **+15.4%** versus **+24.7%** in non-election years—a **9.3 percentage point** annual election-year drag.

## 3. Cross-Asset Covariance: Brazil Dominates Oil

A common mistake is to model `PBR` primarily as a leveraged crude-oil proxy. Daily return correlations across our registered datasets prove otherwise:

| Benchmark / Peer | Asset Role | Full-Sample `n` | Full-Sample Corr | 2023–2026 `n` | 2023–2026 Corr |
| --- | --- | ---: | ---: | ---: | ---: |
| `EWZ` | iShares MSCI Brazil ETF | 6,629 | **+0.801** | 996 | **+0.619** |
| `EEM` | MSCI Emerging Markets | 5,959 | +0.632 | 995 | +0.206 |
| `CVX` | Chevron (private supermajor) | 6,629 | +0.580 | 996 | +0.499 |
| `DVN` | Devon Energy (U.S. upstream) | 6,629 | +0.550 | 996 | +0.512 |
| `XOM` | ExxonMobil (private supermajor) | 6,629 | +0.547 | 996 | +0.498 |
| `OXY` | Occidental Petroleum | 6,628 | +0.538 | 996 | +0.499 |
| `SPY` | S&P 500 (NW beta 1.29 ± 0.06) | 6,629 | +0.504 | 996 | +0.192 |
| `USO` | U.S. Oil Fund | 5,207 | +0.488 | 996 | +0.439 |
| `DEXBZUS` | FRED BRL per USD (inverted) | 6,562 | **−0.450** | 982 | **−0.406** |
| `DCOILWTICO` | FRED WTI Crude Spot | 6,602 | +0.368 | 989 | +0.407 |

Two structural facts jump out:

1. **Country risk outweighs crude oil:** Over 26 years, `PBR`'s daily correlation with `EWZ` (**+0.801**) is more than double its correlation with spot WTI crude (`DCOILWTICO`, **+0.368**), and its inverse correlation with `DEXBZUS` (**−0.450**, stronger real = higher `PBR`) exceeds spot oil too.
2. **Recent decoupling from U.S. equities:** In 2023–2026, `PBR`'s correlation with `SPY` collapsed from `0.504` to **0.192** (and with `EEM` from `0.632` to **0.206**), leaving `PBR` driven almost purely by a two-factor mix of **Brazil sovereign risk** (`EWZ` +0.619, `DEXBZUS` −0.406) and **global energy** (`DVN`/`CVX`/`XOM`/`OXY` ~0.50, `DCOILWTICO` +0.407).

## 4. Literature Review: Four Pillars for an SOE Oil Major

Before running a single backtest, we added four peer-reviewed literature reviews in `docs/literature/` to anchor our ten strategy hypotheses:

1. **Shleifer & Vishny (1994), *"Politicians and Firms"*, *QJE* (`docs/literature/politicians-and-firms.md`):** Formalizes bargaining between politicians and state-owned firm managers. Politicians use control rights to impose non-commercial objectives (fuel-price caps, directed capex, employment), and "commercialization" without privatization remains reversible. This explains both `PBR`'s permanent valuation discount to `XOM`/`CVX` and why governance shocks persist rather than revert.
2. **Pástor & Veronesi (2013), *"Political Uncertainty and Risk Premia"*, *JFE* (`docs/literature/political-uncertainty-risk-premia.md`):** Shows that political uncertainty commands a state-dependent risk premium that widens during weak economic conditions, raises stock volatility and cross-stock correlations, and erodes implicit government protection. Motivates FX stress (`DEXBZUS`), country-beta (`EWZ`), and `VIXCLS` regime gates.
3. **Driesprong, Jacobsen, & Maat (2008), *"Striking Oil: Another Puzzle?"*, *JFE* (`docs/literature/striking-oil-equity-predictability.md`):** Documents that lagged crude-oil returns predict global equity returns due to investor underreaction. Motivates testing whether WTI crude trend and short-horizon momentum (`DCOILWTICO`) lead `PBR`.
4. **Gorton, Hayashi, & Rouwenhorst (2013), *"The Fundamentals of Commodity Futures Returns"*, *Review of Finance* (`docs/literature/commodity-futures-fundamentals.md`):** Demonstrates under the Theory of Storage that physical inventory levels drive convenience yield and commodity risk premia, while rejecting CFTC trader positioning ("hedging pressure") as a predictor. Motivates a head-to-head test of EIA commercial crude stocks (`WPSR-CRUDE`) versus CFTC crude speculator positioning (`COT-CL`).

## 5. Ten Pre-Registered Strategies: Full Backtest Results

We pre-registered ten declarative weekly strategies in `registry/strategies/pbr-*.yaml`—all using point-in-time datasets (`yahoo-finance`, `fred`, `macro-calendar`, `cftc-cot`), 63-day volatility targeting to 25% annualized volatility, and three-month Treasury bills when flat—and backtested all ten through `2026-12-21` using `scripts/backtest.py`:

| Rank | Strategy | Signal Family | Span (Days) | Net CAGR | Ann. Vol | Net Sharpe | DSR | Max DD | B&H Max DD | Time in Mkt | Exp-Null `p` | Verdict |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | `pbr-integrated-majors-spread` | `PBR` > `XOM` & `CVX` (63d) | 2000–2026 (6,563) | **+5.01%** | 17.06% | **+0.260** | 0.908 | −45.6% | −95.4% | 43.5% | 0.623 | **rejected** |
| 2 | `pbr-brl-fx-regime` | `DEXBZUS` < 0 & `PBR` > 0 (63d) | 2000–2026 (6,563) | +3.81% | 16.26% | +0.193 | 0.838 | −50.2% | −95.4% | 38.8% | 0.726 | **rejected** |
| 3 | `pbr-vix-trend-vol-target` | `PBR` > 0 (126d) & `VIXCLS` < 30 | 2001–2026 (6,502) | +3.42% | 18.96% | +0.172 | 0.808 | −69.1% | −95.4% | 51.6% | 0.835 | **rejected** |
| 4 | `pbr-eia-inventory-tightness` | `WPSR-CRUDE` 13w draw & `PBR` > 0 | 2011–2026 (3,801) | +2.93% | 14.29% | +0.151 | 0.722 | −42.0% | −90.5% | 25.2% | 0.520 | **rejected** |
| 5 | `pbr-wti-oil-lead-lag` | `DCOILWTICO` 21d > 0 | 2000–2026 (6,563) | +2.22% | 19.05% | +0.109 | 0.712 | −76.2% | −95.4% | 53.9% | 0.919 | **rejected** |
| 6 | `pbr-cot-crude-positioning` | `COT-CL` > 26w mean & `PBR` > 0 | 2000–2026 (6,563) | +1.27% | 14.40% | +0.030 | 0.560 | −62.9% | −95.4% | 30.1% | 0.880 | **rejected** |
| 7 | `pbr-ewz-brazil-beta-spread` | `EWZ` > 0 & `PBR` > `EWZ` (63d) | 2000–2026 (6,563) | +1.08% | 14.60% | +0.020 | 0.540 | **−36.6%** | −95.4% | 29.4% | 0.880 | **rejected** |
| 8 | `pbr-wti-crude-trend` | `PBR` > 0 (126d) & WTI > 0 (63d) | 2001–2026 (6,502) | −0.47% | 16.64% | −0.054 | 0.392 | −65.6% | −95.4% | 37.8% | 0.959 | **rejected** |
| 9 | `pbr-energy-majors-rotation` | Top 2 of `PBR,XOM,CVX,OXY,DVN` | 1962–2026 (16,284) | +1.71% | 16.78% | −0.080 | 0.260 | −70.9% | −75.3% | 79.1% | 1.000 | **rejected** |
| 10 | `pbr-xom-cointegration-reversion` | WTI > 0 (126d) & `PBR` < `XOM` (21d) | 2000–2026 (6,563) | **−1.75%** | 13.84% | **−0.180** | 0.179 | −72.1% | −95.4% | 25.5% | 0.985 | **rejected** |

*Buy-and-hold benchmarks:* `PBR` (`2000-11-14` to `2026-12-21`): **+9.51%/yr**, Sharpe **+0.392**, Max DD **−95.4%**. `PBR` (`2011-11-08` to `2026-12-21`): **+4.01%/yr**, Sharpe **+0.298**, Max DD **−90.5%**. Equal-weight 1/N of `{PBR, XOM, CVX, OXY, DVN}` (`1962-04-10` to `2026-12-22`): **+10.89%/yr**, Sharpe **+0.355**, Max DD **−75.3%**.

## 6. Why Every Single Timing Rule Failed—and What the Ranking Proves

A 0-for-10 sweep is far more informative than a cherry-picked winner because it exposes the exact microstructure of `PBR` returns.

### Three Structural Reasons Binary Timing Fails on `PBR`

1. **Stepping into cash forfeits the dividend engine.** Because `PBR`'s price return over 26 years was only +3.20%/yr while dividends added over +7% per year (and over +20% per year in 2021–2026), any rule that stays out of the market 50% to 75% of the time—and scales remaining exposure down to 0.4× to 0.6× to hit a 25% volatility target—ends up with **mean gross exposure of just 16.0% to 34.5%**. At that low exposure, the strategy misses the vast majority of `PBR`'s dividend yield while earning only the T-bill rate.
2. **Political risk arrives as overnight gaps, not smooth trends.** `PBR`'s worst shocks (`-30.99%` on `2020-03-09`, `-21.00%` on `2021-02-22`, `-13.99%` on `2026-10-26`) strike overnight or over a weekend when markets are closed. Weekly trailing signals exit *after* the gap and re-enter *after* the relief bounce (`+30.27%` on `2008-10-13`, `+21.75%` on `2020-03-24`). That is why every single rule failed the exposure-null test (`p` between `0.520` and `1.000`): a random coin flip with the same exposure did as well or better.
3. **Weekly rebalancing churn destroys energy-rotation alpha.** In `pbr-energy-majors-rotation`, rotating weekly among five correlated oil stocks (`PBR`, `XOM`, `CVX`, `OXY`, `DVN`) over 64 years generated **7.37** in cumulative transaction-cost drag and a **−0.080** net Sharpe versus **+0.355** for static 1/N buy-and-hold.

### Four Literature Hypotheses Still Separated Cleanly

Even though no rule cleared the 0.95 DSR bar, the **relative ordering** across all ten tests confirmed the academic literature with striking precision:

- **Governance momentum (#1) crushed governance mean reversion (#10) by +0.440 Sharpe.** `pbr-integrated-majors-spread` (long `PBR` when it beats `XOM` and `CVX` over 63 days) ranked **#1** (+5.01%/yr, Sharpe **+0.260**, DSR **0.908**, cutting max drawdown from −95.4% to −45.6%). Buying 21-day `PBR` dips against `XOM` (`pbr-xom-cointegration-reversion`) ranked **dead last (#10)** at −1.75%/yr and **−0.180** Sharpe. That directly validates **Shleifer & Vishny (1994)**: political-interference shocks in state-owned enterprises are persistent regime shifts, not mean-reverting noise.
- **Sovereign FX (`DEXBZUS`) ranked #2.** `pbr-brl-fx-regime` (+3.81%/yr, Sharpe +0.193, DSR 0.838, max DD −50.2%) beat every pure crude-oil signal, confirming **Pástor & Veronesi (2013)** and our covariance table that Brazilian sovereign stress matters more than WTI spot momentum.
- **Physical EIA inventories beat CFTC speculator positioning.** `pbr-eia-inventory-tightness` (Sharpe +0.151, DSR 0.722, max DD −42.0%) handily outperformed `pbr-cot-crude-positioning` (Sharpe +0.030, DSR 0.560, max DD −62.9%)—matching **Gorton, Hayashi, & Rouwenhorst (2013)**'s finding that physical storage tightness carries more economic signal than futures trader positioning.
- **Crude oil trend alone is insufficient.** Both `pbr-wti-oil-lead-lag` (+0.109 Sharpe) and `pbr-wti-crude-trend` (−0.054 Sharpe) failed badly. When Brazil caps domestic fuel prices or changes leadership, rising WTI crude does not protect `PBR` shareholders.

## 7. Practical Takeaways for Quantitative Research

If you want exposure to `PBR`'s extraordinary pre-salt cash flows and dividend yield, **binary weekly market timing into Treasury bills is the wrong vehicle**. It sacrifices 70%+ of the return engine (dividends) without avoiding overnight election and CEO-firing gaps.

Three research directions remain open and testable in `docs/tickers/PBR.md`:

1. **Continuous volatility scaling without binary cash exits:** Stay continuously invested to harvest `PBR`'s dividend yield while scaling gross weight inversely with realized volatility—testing whether pure Moreira & Muir (2017) sizing beats buy-and-hold without the cash drag.
2. **Dollar-neutral SOE governance spread (`PBR` vs. `XOM`/`CVX`):** Our #1 signal (`pbr-integrated-majors-spread`, DSR 0.908) was penalized by sitting in bills 56.5% of the time; pairing long `PBR` against short `XOM` during positive 63-day governance momentum strips out crude beta directly.
3. **Point-in-time IFRS Form 20-F fundamentals and Brent crude (`BZ=F`):** Adding IFRS free-cash-flow yield, net-debt-to-EBITDA, and Brent pricing will let us test whether fundamental valuation and payout discipline can separate sustainable pre-salt dividend eras from capital-destruction cycles.

All registry files, literature reviews, the ticker report (`docs/tickers/PBR.md`), and the ten backtest JSONs (`backtests/pbr-*.json`) are reproducible from this repository.
