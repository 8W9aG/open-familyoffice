# Fifteen Percent Below 2021: Twenty-Two Years of VNQ, Three REIT Papers, and Why Gold Beat Treasuries Across Ten Systematic Tests

Published 2026-12-28.

On `2026-12-24`, the Vanguard Real Estate ETF (`VNQ`) closed at `\$98.04`. That nominal share price sat 15.5% below its `2021-12-31` peak of `\$116.01`, even after a `+9.38%` Q4 2026 rally and a `+13.94%` full-year total return. Yet over its full 22.25-year history since `2004-09-29`, `VNQ` compounded at `+7.61%` a year once distributions are reinvested.

That gap between nominal price stagnation and total-return compounding defines equity real estate investment trusts (REITs). Investors often treat `VNQ` as a bond proxy or a low-volatility income sleeve. Twenty-two years of daily data tell a harsher story: `VNQ` ran at `28.13%` annual volatility, suffered a `-73.07%` Global Financial Crisis crash that took 1,286 trading days to recover, and carried a `1.10` beta to `SPY` alongside a `0.025` unconditional correlation to `AGG`.

To test whether systematic rules can tame that risk without forfeiting `VNQ`'s real-asset return, we reviewed three foundational REIT studies, built `VNQ`'s quarterly research report in [docs/tickers/VNQ.md](../../docs/tickers/VNQ.md), and backtested ten distinct `vnq-*` strategies across trend, volatility management, macro rate and credit filters, short-term mean reversion, and cross-asset duels. Every rule ran through the full net-of-costs, UK-taxed harness before a word of this analysis was written.

## 1. What `VNQ` Actually Owns — and Why Price Alone Lies

`VNQ` launched on NYSE Arca on 23 September 2004 and tracks the MSCI US Investable Market Real Estate 25/50 Index for a `0.13%` annual expense ratio. Vanguard Portfolio Management, LLC replicates the index across roughly 140 to 155 U.S. equity REITs and real estate companies. Unlike older property benchmarks dominated by malls and offices, modern `VNQ` spans healthcare (Welltower), industrial logistics (Prologis), data centers (Equinix), cell towers (American Tower), and retail (Simon Property Group).

Trading friction is minimal. Across the 252 sessions ending `2026-12-24`, `VNQ` averaged a median daily dollar volume of `\$331.73` million. For UK taxable investors, `VNQ` (ISIN `US9229085538`) also carries an advantage that many U.S. dividend ETFs lack: `open_familyoffice/offshore_funds/__init__.py` records `VNQ` as an approved UK HMRC offshore reporting fund since `2011-02-01`. Disposals therefore face UK capital gains tax rather than punitive offshore income gains rates, though U.S. taxable investors still pay ordinary income rates on most REIT distributions.

Because U.S. tax law requires REITs to distribute at least 90% of taxable income, distributions drive the bulk of long-term wealth creation. Looking only at unadjusted price makes `VNQ` look nearly stagnant across two decades (`\$49.85` on `2004-09-29` to `\$98.04` on `2026-12-24`). Including distributions lifts annualized compounding to `+7.61%`, while also making naive price-only relative-strength signals slightly biased against `VNQ` around quarterly ex-dividend dates.

Q4 2026 also challenged the reflex that higher policy rates automatically crush REITs. After the Federal Reserve paused at `3.75%`–`4.00%` on `2026-10-28`, `VNQ` slipped `-0.65%` (`-0.99%` less `SPY`). When the Fed reversed course with a 25-basis-point hike to `4.00%`–`4.25%` on `2026-12-09` amid sticky inflation and resilient growth, `VNQ` rose `+0.36%` (`+0.31%` ahead of `SPY`) and finished the quarter up `+9.38%`.

## 2. The 22-Year Quantitative Anatomy of `VNQ`

Our profile script (`scripts/ticker_profile.py VNQ`) evaluated `5,596` daily bars (`5,595` returns) from `2004-09-29` to `2026-12-24` with zero gaps longer than five calendar days.

| Metric | `VNQ` Value (`2004-09-29` to `2026-12-24`) |
| --- | ---: |
| Annualized total return | `+7.61%` |
| Annualized volatility | `28.13%` |
| Sharpe ratio (over `DTB3`) | `0.34 ± 0.21` |
| Maximum drawdown | `-73.07%` (`2007-02-07` to `2009-03-06`) |
| Recovery time from max drawdown | `1,286` trading days |
| Daily skew / kurtosis (normal = 3) | `0.00` / `20.92` |
| Hill tail exponent (lower / upper) | `2.04 ± 0.12` / `1.90 ± 0.11` |
| Raw autocorrelation (lag 1 / lag 5 / lag 21) | `-0.157` / `-0.021` / `-0.066` |
| Absolute autocorrelation (lag 1 / lag 5 / lag 21) | `0.459` / `0.460` / `0.390` |
| Correlation / NW beta to `SPY` | `0.738` / `1.10 ± 0.05` |
| Correlation / NW beta to `AGG` | `0.025` / `0.13 ± 0.19` |
| Correlation / NW beta to `GLD` | `0.062` / `0.10 ± 0.04` |
| Correlation / NW beta to `BTC-USD` | `0.162` / `0.05 ± 0.01` |

Three statistical features jump out immediately:

1. **Borderline infinite-variance tails and massive volatility clustering.** Both Hill tail exponents sit right near `2.0`, and excess kurtosis reaches `20.92`. Absolute daily returns exhibit `0.459` autocorrelation at lag 1 and `0.460` at lag 5, meaning turbulent days arrive in violent multi-month storms. Across our `VIXCLS` and `T10Y2Y` regimes, `VNQ` earned `+0.102% ± 0.022%` per day at `1.069%` daily standard deviation in calm Condition 1 (`41.7%` of days), but lost `-0.334% ± 0.295%` in Condition 3 (`2.847%` std) and `-0.090% ± 0.184%` in Condition 4 (`3.818%` std — more than `3.5x` calm-regime volatility).
2. **Sharp short-horizon mean reversion.** Against a Bartlett IID standard error of `0.013`, `VNQ`'s lag-1 raw autocorrelation is `-0.157` — twelve standard errors below zero. On paper, that looks like an invitation for short-term pullback strategies.
3. **Near-zero unconditional bond and gold correlations.** Despite the market cliché that REITs are bond substitutes, `VNQ`'s 22-year daily correlation to `AGG` is just `0.025` (beta `0.13 ± 0.19`), while its correlation to `GLD` is `0.062` (beta `0.10 ± 0.04`). In daily returns, `VNQ` behaves like a leveraged equity value basket (`1.10` beta to `SPY`), not a Treasury proxy.

## 3. What the Literature Actually Says — and Where Earlier Rules Misread It

Before designing ten new rules, we reviewed three core REIT studies in `docs/literature/` (closing open issues `#1635` and `#1636`):

- **Equity factors dominate, and bond beta is contemporaneous ([Banati et al., 2015](../../docs/literature/reit-interest-rate-risk.md), `#1635`).** In monthly regressions from December 1994 to December 2014, a standalone 10-year nominal Treasury bond factor explained just `0.06%` of All Equity REIT return variance (`beta = -0.07`, `t = -0.26`). Adding Fama–French `Market` (`0.81`), `SMB` (`0.51`), and `HML` (`0.93`) lifted $R^2$ to `57.6%` and uncovered a positive contemporaneous nominal bond beta of `+0.32` (`t = 2.23`), led by Industrial (`+0.71`), Self-Storage (`+0.57`), and Healthcare (`+0.53`). Crucially, every regression in the report was contemporaneous. It never tested whether lagged yields forecast future REIT returns.
- **Recessions — not rising yields — cause REIT crashes ([Pierzak, 2025](../../docs/literature/reits-rising-falling-rates.md), `#1636`).** Using quarterly FTSE Nareit All Equity REITs data from Q1 1992 to Q4 2024, Pierzak found positive four-quarter REIT returns in `78.0%` of rising 10-year Treasury yield periods (Quadrant I average `+19.7%`, real GDP `+3.3%`) and `78.1%` of falling-yield periods (Quadrant II average `+19.3%`, real GDP `+2.6%`). Catastrophic losses clustered in Quadrant III — falling yields combined with economic contraction — where four-quarter returns averaged `-20.0%` and real GDP averaged `-0.1%`. Even discounting Nareit's industry-association framing and overlapping quarterly windows, the empirical lesson is clear: exiting REITs whenever yields rise forfeits healthy economic expansions.
- **Short-run stocks, long-run property ([Hoesli and Oikarinen, 2012](../../docs/literature/reits-real-estate-or-stocks.md)).** Across the U.S., U.K., and Australia, vector error-correction models show securitized REITs co-move with stock-market liquidity in the short run but cointegrate with direct commercial real estate over multi-year horizons.

Those three papers explain why all ten prior repo strategies touching `VNQ` were rejected. `vnq-real-yield` (`#1634`, Sharpe `-0.21`, drawdown `-70.2%`) turned Banati et al.'s contemporaneous bond beta into a 20-day real-yield timing rule and got whipsawed. `vnq-bill-yield-hourly` (Sharpe `-0.08`, drawdown `-63.4%`) and six intraday/overnight ETF rules traded short-run equity noise. Even `reits-lead-sp500-weekly` (`#2055`, Sharpe `+0.22`) failed to replicate Hong, Torous, and Valkanov's (2007) pre-2002 industry lead out of sample.

## 4. Ten Systematic Strategies on `VNQ`: Full Post-Test Scorecard

We designed ten pre-registered `vnq-*` strategies spanning five mechanisms: single-ticker volatility-managed trend (`1`), macro/regime filters (`3`: nominal 10-year yield cap, VIX calm regime, high-yield credit spread), short-term pullback mean reversion (`1`), real-asset/duration barbells (`2`: `GLD`, `TLT`), and equity/income duels (`3`: `SPY`, `VIG`, `SCHD`). Every strategy used a `12%` annualized volatility target (63-day realized vol window) and three-month Treasury bills (`DTB3`) when flat.

| Strategy | Horizon / Span | Net CAGR | Vol | Net Sharpe | Max DD | BM Sharpe / DD | DSR | FF5+Mom Alpha | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `vnq-gld-real-asset-barbell` | Monthly (`2005`–`2026`) | `+6.48%` | `12.27%` | `+0.426` | `-35.66%` | `+0.501` / `-43.95%` | `0.976` | `+3.23% ± 2.52%` | **candidate** |
| `vnq-spy-property-equity-duel` | Monthly (`1993`–`2026`) | `+6.24%` | `11.67%` | `+0.382` | `-30.52%` | `+0.455` / `-63.43%` | `0.986` | `-1.80% ± 1.40%` | **candidate** |
| `vnq-rate-cap-trend` | Weekly (`2005`–`2026`) | `+4.19%` | `9.03%` | `+0.292` | `-21.20%` | `+0.362` / `-73.49%` | `0.913` | `+0.70% ± 1.85%` | rejected |
| `vnq-vig-reit-growth-duel` | Monthly (`2005`–`2026`) | `+3.75%` | `12.03%` | `+0.230` | `-33.02%` | `+0.422` / `-60.75%` | `0.856` | `-2.62% ± 1.92%` | rejected |
| `vnq-vix-calm-regime-trend` | Weekly (`2005`–`2026`) | `+3.47%` | `9.40%` | `+0.213` | `-21.20%` | `+0.362` / `-73.49%` | `0.840` | `+0.12% ± 1.92%` | rejected |
| `vnq-schd-reit-dividend-duel` | Monthly (`2005`–`2026`) | `+3.25%` | `11.68%` | `+0.184` | `-36.49%` | `+0.403` / `-73.49%` | `0.802` | `-2.42% ± 2.15%` | rejected |
| `vnq-vol-managed-long-trend` | Monthly (`2005`–`2026`) | `+2.68%` | `11.11%` | `+0.137` | `-40.61%` | `+0.327` / `-73.49%` | `0.737` | `-2.34% ± 2.20%` | rejected |
| `vnq-tlt-property-duration-barbell` | Monthly (`2003`–`2026`) | `+2.45%` | `11.18%` | `+0.112` | `-32.06%` | `+0.320` / `-37.84%` | `0.706` | `+0.07% ± 2.23%` | rejected |
| `vnq-short-term-pullback-trend` | Weekly (`2005`–`2026`) | `+1.12%` | `3.99%` | `-0.148` | `-24.60%` | `+0.334` / `-73.49%` | `0.246` | `-1.19% ± 0.97%` | rejected |
| `vnq-credit-spread-regime-trend` | Weekly (`2023`–`2026`) | `-1.54%` | `9.61%` | `-0.586` | `-16.13%` | `+0.350` / `-17.69%` | `0.153` | `-6.99% ± 4.83%` | rejected |

The verdict tally is sobering and clean: **2 candidates, 8 rejections, 0 StepM passes, and 0 shared-pool qualifiers.** Not a single strategy beat its buy-and-hold or equal-weight `1/N` benchmark on full-sample net Sharpe ratio.

## 5. Four Empirical Lessons From the 10-Strategy Sweep

### Lesson 1: Gold crushed long Treasuries as a REIT barbell partner

The sharpest contrast in the entire study sits between `vnq-gld-real-asset-barbell` and `vnq-tlt-property-duration-barbell`. Both run the exact same monthly dual-momentum rule (`126`-day relative momentum, `200`-day trend gate, `12%` volatility target). Pairing `VNQ` with `GLD` earned `+6.48%/yr` at `12.27%` volatility (Sharpe `+0.426`, Sortino `+0.592`, DSR `0.976`), generated positive `FF5+Mom` alpha of `+3.23% ± 2.52%` ($R^2 = 8.0\%$), and **passed the post-source out-of-sample check** (`1,502` trading days after Neville et al.'s `2020-12-31` sample end: net Sharpe **`+1.01`** versus **`+0.67`** for the `1/N` benchmark).

Pairing `VNQ` with `TLT` collapsed to `+2.45%/yr` and `+0.112` Sharpe (`DSR 0.706`). The reason matches Banati et al. (2015) and post-2022 inflation dynamics: when inflation surges and real rates climb, both `VNQ` and `TLT` sell off together. Gold (`0.062` daily correlation to `VNQ`) decouples from duration shocks and gives dual momentum a live trending asset when both real estate and bonds stall.

### Lesson 2: Volatility targeting and regime filters cut drawdowns by 33–52 points, yet still trail buy-and-hold on Sharpe

Every single-ticker risk filter dramatically reduced `VNQ`'s catastrophic `-73.49%` Global Financial Crisis drawdown:

- `vnq-rate-cap-trend` (`DGS10 < 4.5%` + `126`-day trend) held max drawdown to **`-21.20%`** (a `52.3`-percentage-point reduction) and achieved the highest single-ticker Sharpe (`+0.292`, `DSR 0.913`, `FF5+Mom` alpha `+0.70% ± 1.85%`).
- `vnq-vix-calm-regime-trend` (`VIXCLS < 25` + `126`-day trend) matched that **`-21.20%`** max drawdown at `+0.213` Sharpe (`DSR 0.840`, exposure-null `p = 0.828`).
- `vnq-vol-managed-long-trend` (`200`-day trend + `12%` vol target) cut max drawdown to **`-40.61%`** at `+0.137` Sharpe (`DSR 0.737`, post-2015 OOS Sharpe `+0.07` vs `+0.38`).

Why did all three still lose to passive `VNQ` on net Sharpe (`+0.327` to `+0.362`)? Because `VNQ`'s sharpest rebounds occur right after volatility spikes and rate peaks, exactly when a trailing 63-day volatility target scales exposure down and a 126-day or 200-day trend filter sits in bills. In `vnq-spy-property-equity-duel` (our second candidate, Sharpe `+0.382`, DSR `0.986`), the `200`-day gate sliced the `1/N` benchmark's `-63.43%` drawdown in half to `-30.52%`, yet still trailed passive `1/N` (`+0.455` Sharpe) by forfeiting early recovery gains.

### Lesson 3: Massive `-0.157` daily lag-1 autocorrelation does not survive weekly pullback execution

`VNQ`'s `-0.157` lag-1 autocorrelation looked like a textbook Lo and MacKinlay (1990) reversal signal. In `vnq-short-term-pullback-trend` (buy `VNQ` weekly after a `5`-day drop worse than `-2.5%` inside a positive `200`-day trend), the rule was invested just `4.47%` of the time, compounded at `+1.12%/yr`, delivered a **`-0.148`** net Sharpe ratio (`-24.60%` max drawdown), and lost **`47%`** of its pre-cost Sharpe to trading costs — failing Carver's 33% trading-speed limit. Daily liquidity bounces decay within one or two sessions; waiting for a weekly bar turns a microstructure bounce into a noisy entry right before multi-week rate selloffs.

### Lesson 4: The credit-spread span trap shows why local data horizons matter

`vnq-credit-spread-regime-trend` (`BAMLH0A0HYM2 < 5.0%` + `126`-day trend) was designed to test Pierzak's Quadrant III recession-crash thesis across 22 years. Instead, our local `BAMLH0A0HYM2` pullcache series only began on `2023-12-05` (`767` trading days). Across 2024–2026, high-yield credit spreads stayed calm while `VNQ` chopped sideways in a high-rate regime. Weekly trend whipsaws pushed costs to **`254%`** of pre-cost Sharpe and produced `-1.54%/yr` (`-0.586` Sharpe) against buy-and-hold's `+8.75%/yr` (`+0.350` Sharpe). That failure is a dual lesson: always verify the effective start date of macro series, and recognize that weekly trend filters bleed badly during range-bound, high-yield markets.

## 6. Portfolio Construction Takeaway for `VNQ`

Across twenty total strategies now tested on `VNQ` in this repository (ten earlier rules plus these ten), **zero** have passed StepM or qualified for the shared strategy pool. The data point to a clear operational conclusion:

1. **Do not trade `VNQ` with standalone rate-timing, VIX-timing, or pullback rules.** Every single-ticker timing rule — whether conditioned on real yields (`-0.21`), hourly bill yields (`-0.08`), weekly pullbacks (`-0.15`), pure volatility-managed trend (`+0.14`), VIX (`+0.21`), or a 4.5% nominal yield cap (`+0.29`) — trailed passive `VNQ` (`+0.33` to `+0.36`) on net Sharpe ratio.
2. **Use `VNQ` only for what it actually provides: liquid real-estate exposure inside a diversified real-asset or multi-asset allocation.** Pairing `VNQ` with uncorrelated gold (`vnq-gld-real-asset-barbell`, `0.062` correlation) produced our strongest risk-adjusted result (`+0.426` full-sample Sharpe, `+3.23%` FF5+Mom alpha, `+1.01` post-2020 OOS Sharpe) and cut drawdowns without leaning on fragile rate forecasts.
3. **Respect the `28%` volatility and `-73%` tail.** Anyone allocating passively to `VNQ` should size it like a volatile cyclical equity sleeve rather than a bond proxy — and pair it with genuine inflation diversifiers rather than long-duration Treasuries.
