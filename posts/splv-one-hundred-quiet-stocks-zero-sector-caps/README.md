# One Hundred Quiet Stocks, Zero Sector Caps: Why SPLV Breaks Under Single-Asset Timing and Needs High-Dispersion Partners

Published 2026-12-28.

The Invesco S&P 500 Low Volatility ETF (`SPLV`) is built on one of the simplest rules in quantitative equity investing: take the 500 companies in the S&P 500, measure each stock's trailing 252-day realized daily return volatility, pick the 100 quietest names, weight them by the inverse of their volatility, and rebalance every quarter. Unlike minimum-variance funds such as `USMV`, `SPLV` uses no covariance matrix, no optimizer, and no sector caps.

That rule looks disarmingly clean on paper. Yet across 15.6 years of live market data (`2011-05-05` through `2026-12-24`, `3,934` trading sessions), three new academic literature reviews, and ten systematic strategies tested net of spreads, borrowing rates, and taxes, `SPLV` produced a sharp empirical split:

- **Every single-asset timing rule on `SPLV` failed**, surrendering between 48% and 80% of buy-and-hold's Sharpe ratio (`+0.67` to `+0.68`) while failing Deflated Sharpe Ratio (DSR) and StepM significance checks.
- **Rotating `SPLV` against defensive equity twins (`SCHD` and `VIG`) failed badly**, because closely correlated defensive baskets generate whipsaw and cash drag rather than usable momentum dispersion.
- **Pairing `SPLV` with long Treasuries (`TLT`) finished dead last** (`+0.098` Sharpe), confirming that an unconstrained low-volatility equity index already carries substantial bond-proxy duration (`AGG` beta `+0.32 ± 0.13`).
- **All three `candidate` verdicts — and both StepM survivors — came from high-dispersion cross-regime barbells:** `splv-gld-defensive-gold-barbell` (`+0.682` Sharpe, StepM pass, post-2020 out-of-sample pass, `+5.92% ± 2.41%` FF5+Mom alpha), `splv-qqq-defensive-growth-duel` (`+0.413` Sharpe vs `1/N`'s `+0.289`, StepM pass, drawdown cut from `-82.96%` to `-21.20%`), and `splv-spy-lowvol-market-duel` (`+0.445` Sharpe, drawdown cut in half from `-55.40%` to `-27.30%`).

This post walks through `SPLV`'s construction and tax profile, synthesizes the low-volatility literature we reviewed around it, dissects its 15.6-year return and tail anatomy, and examines every result from our ten-strategy backtest suite.

---

## 1. Structural Anatomy: Simple Rules, Concentrated Sectors, and UK Reporting Status

`SPLV` launched on May 5, 2011, managed by Invesco Capital Management LLC and tracking S&P Dow Jones Indices' S&P 500 Low Volatility Index. It charges a `0.25%` annual expense ratio, holds roughly \$7.5 billion in assets under management, and distributes income monthly at a roughly `2.3%` to `2.5%` yield. On NYSE Arca, liquidity is deep: its 252-day median daily dollar volume through `2026-12-24` is **\$190.36 million**, supporting a `2 bps` round-trip spread assumption in `registry/tickers/SPLV.yaml`.

The defining mechanical feature of `SPLV` is what it omits: **sector caps**. Every February, May, August, and November (effective after the close on the third Friday), the index ranks all S&P 500 constituents by trailing 252-day standard deviation of daily price returns and weights the lowest 100 inversely by volatility. Because low realized volatility clusters in regulated, mature, income-heavy industries, `SPLV` naturally migrates into large sector concentrations. Recent weights cluster around utilities (~27%), financials (~26%), real estate (~18%), industrials (~12%), and consumer staples (~7%), with less than 1% in technology and communication services combined.

For UK taxable investors modeled in `open_familyoffice/offshore_funds/__init__.py`, `SPLV` (ISIN `US46138E3541`) carries an important distinction from many U.S.-listed dividend ETFs (`SCHD`, `SPHD`, `SPYD`): it **is** on HMRC's approved offshore reporting-funds list with effect from **2022-09-01**. Holdings opened on or after `2022-09-01` receive UK capital gains tax treatment rather than punitive offshore income gain rates, while pre-2022 holdings can use a Regulation 48 deemed-disposal election (`open_familyoffice/offshore_funds/election.py`) to avoid tainting subsequent gains.

---

## 2. What the Low-Volatility Literature Actually Claims — and Disagrees On

Our repository already holds foundational low-volatility reviews — Baker, Bradley & Wurgler (2011) on benchmark limits to arbitrage (`docs/literature/benchmarks-limits-to-arbitrage-low-vol.md`), Blitz & van Vliet (2007) on the global volatility effect (`docs/literature/the-volatility-effect.md`), Frazzini & Pedersen (2014) on betting against beta (`docs/literature/betting-against-beta.md`), Clarke, de Silva & Thorley (2006) on minimum-variance portfolios (`docs/literature/minimum-variance-us-equity.md`), and Novy-Marx (2014) alongside Novy-Marx & Velikov (2022) on factor spanning (`docs/literature/understanding-defensive-equity.md`, `docs/literature/betting-against-betting-against-beta.md`).

For this deep dive, we added three reviews targeting the exact mechanics, cyclicality, and live-ETF vulnerabilities of `SPLV`:

1. **Chow, Hsu, Kuo & Li (2014)** — *"A Study of Low-Volatility Portfolio Construction Methods"* (`docs/literature/low-volatility-construction-methods.md`). Comparing heuristic inverse-volatility ranking (`SPLV`'s exact rule) with minimum-variance optimization (`USMV`'s approach), the authors find that both families beat cap-weighted benchmarks on risk-adjusted returns across U.S. and global markets, **but** that value, betting-against-beta, and a newly introduced **equity duration** factor explain the bulk of excess returns. They also flag naive low-volatility construction for high turnover, concentrated sector bets, and valuation risk after inflows.
2. **Garcia-Feijóo, Kochard, Sullivan & Wang (2015)** — *"Low-Volatility Cycles: The Influence of Valuation and Momentum on Low-Volatility Portfolios"* (`docs/literature/low-volatility-cycles.md`). Published in the *Financial Analysts Journal*, this study dismantles the "permanent free lunch" narrative: low-volatility outperformance arrives in multi-year cycles driven by starting valuation spreads and prevailing momentum. Entering low-volatility equities after a crowded "dash for safety" exposes investors to valuation compression and prolonged underperformance.
3. **Blitz, van Vliet & Baltussen (2020)** — *"The Volatility Effect Revisited"* (`docs/literature/volatility-effect-revisited.md`). Extending U.S. evidence back to January 1929, the authors argue that size, value, profitability, and interest-rate exposure do not fully erase the volatility effect — directly pushing back against Novy-Marx (2014). Yet even these defenders of the anomaly warn that **generic, single-factor low-volatility indexes** suffer from crowding, valuation bloat, and index-arbitrage pressure unless paired with value or momentum.

Taken together, the literature sets up four testable hypotheses for `SPLV`:

- **Hypothesis A (Duration sensitivity):** Because `SPLV` tilts heavily into utilities and REITs without sector caps, rising 10-year Treasury yields should hurt `SPLV` and limit the diversification benefit of pairing `SPLV` with `TLT`.
- **Hypothesis B (Volatility clustering and regime timing):** Because `SPLV`'s daily returns cluster strongly in volatility, volatility targeting or VIX regime gates might improve its Sharpe ratio and cut crash losses.
- **Hypothesis C (Cyclical momentum rotation):** If low-volatility leadership moves in multi-year cycles (Garcia-Feijóo et al., 2015), dual-momentum rotation between `SPLV` and broad or growth equities (`SPY`, `QQQ`) or defensive peers (`SCHD`, `VIG`) should capture regime shifts.
- **Hypothesis D (Uncorrelated real-asset diversification):** Pairing `SPLV` with a near-zero-correlation, zero-duration asset (`GLD`) should outperform duration-heavy bond pairings (`TLT`).

---

## 3. Empirical Anatomy: 15.6 Years of `SPLV` (`2011-05-05` to `2026-12-24`)

Running `scripts/ticker_profile.py SPLV` across all `3,934` daily bars (`3,933` returns, zero gaps over seven calendar days; longest gap five calendar days during Hurricane Sandy, `2012-10-26` to `2012-10-31`) yields a profile that is much more nuanced than "boring defensive stocks":

| Metric | `SPLV` (`2011-05-05`..`2026-12-24`) |
| --- | ---: |
| Annualized total return | +9.97% |
| Annualized volatility | 14.42% |
| Sharpe ratio (over `DTB3`) | 0.62 ± 0.25 |
| Maximum drawdown | -36.25% (`2020-02-14`..`2020-03-23`) |
| Recovery time | 394 calendar days |
| Daily skewness / kurtosis | -0.59 / 27.45 (normal = 3) |
| Hill tail exponent (lower / upper) | 2.38 ± 0.17 / 2.78 ± 0.20 |
| Lag-1 autocorrelation (raw / absolute) | -0.129 / 0.419 (SE 0.016) |
| Lag-5 / Lag-21 absolute autocorrelation | 0.356 / 0.166 |
| `SPY` correlation / beta (NW) | 0.793 / 0.67 ± 0.04 |
| `AGG` correlation / beta (NW) | 0.108 / 0.32 ± 0.13 |
| `GLD` correlation / beta (NW) | 0.078 / 0.07 ± 0.02 |
| `BTC-USD` correlation / beta (NW) | 0.141 / 0.04 ± 0.01 |
| Close on `2026-12-24` / nominal ATH | \$76.32 / \$78.51 (`2026-11-04`, -2.8%) |
| 2026 YTD / Q4 2026 total return | +9.34% / +8.90% |

Three empirical facts jump out immediately:

1. **The March 2020 sector-concentration shock.** `SPLV` carries a true low market beta (`0.67 ± 0.04`) and calm everyday volatility (`14.42%`), yet its worst drawdown was **-36.25%** (`2020-02-14` to `2020-03-23`, recovering in `394` calendar days) — slightly deeper than `SPY`'s `-33.7%` peak-to-trough drop during the same panic. Why? Because unconstrained trailing volatility had packed `SPLV` into REITs, utilities, and financials right before a pandemic liquidity freeze hit commercial property and leveraged balance sheets. That single event explains `SPLV`'s `-0.59` skewness and `27.45` kurtosis.
2. **Stark VIX regime asymmetry.** Across the four `VIXCLS`/`T10Y2Y` market conditions, `SPLV` compounded smoothly in calm regimes (condition 1: `+0.068% ± 0.015%/day` at `0.649%` std across `46.9%` of days; condition 2: `+0.050% ± 0.018%/day` at `0.777%` std across `48.3%` of days) and plunged in volatility spikes (condition 3: `-0.864% ± 0.464%/day` at `2.707%` std; condition 4: `-0.182% ± 0.214%/day` at `2.639%` std).
3. **Quiet bond-proxy duration and near-zero gold correlation.** `SPLV`'s Newey-West beta to `AGG` (`+0.32 ± 0.13`) is more than double `VNQ`'s (`+0.13 ± 0.19`) over its live span, while its correlation to `GLD` is just `0.078` (`0.07 ± 0.02` beta). Meanwhile, nearly all of `SPLV`'s `+9.34%` 2026 total return arrived in Q4 (`+8.90%`), even though `SPLV` lagged `SPY` by `-3.71%` (`+1.00%` absolute) on `2026-11-23`, the first session after its November quarterly rebalance.

---

## 4. Ten Systematic Strategies Tested Net of Costs and Taxes

We designed and backtested ten `splv-*` strategies sequentially through `scripts/backtest.py` — four single-asset timing rules on `SPLV`, four equity relative-strength duels (`SPY`, `QQQ`, `SCHD`, `VIG`), and two cross-asset barbells (`GLD`, `TLT`). Note that multi-asset strategies begin when the earliest constituent has 200 days of history, with `SPLV` joining once its live series begins in May 2011.

| Strategy | Span (days) | Net CAGR | Net Vol | Net Sharpe | BM Sharpe | Max DD (BM DD) | DSR | StepM | Post-Source OOS | FF5+Mom Alpha | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: | --- |
| `splv-gld-defensive-gold-barbell` | `2005–2026` (5,340) | +9.53% | 12.00% | **+0.682** | +0.696 | -22.15% (-29.41%) | 0.999 | **Pass** | **Pass** (+0.89 vs +0.82) | **+5.92% ± 2.41%** | **candidate** |
| `splv-spy-lowvol-market-duel` | `1993–2026` (8,322) | +6.77% | 11.25% | **+0.445** | +0.501 | -27.30% (-55.40%) | 0.995 | Fail | Fail (+0.66 vs +0.96) | -1.49% ± 1.21% | **candidate** |
| `splv-qqq-defensive-growth-duel` | `2000–2026` (6,785) | +6.03% | 11.71% | **+0.413** | +0.289 | -21.20% (-82.96%) | 0.984 | **Pass** | Fail (+0.79 vs +1.04) | +0.44% ± 1.48% | **candidate** |
| `splv-vol-managed-long-trend` | `2012–2026` (3,726) | +4.66% | 10.30% | +0.349 | +0.667 | -27.61% (-36.30%) | 0.910 | Fail | Fail (+0.36 vs +0.70) | -3.07% ± 1.96% | rejected |
| `splv-schd-lowvol-dividend-duel` | `2012–2026` (3,726) | +4.83% | 11.79% | +0.337 | +0.754 | -33.54% (-34.61%) | 0.903 | Fail | Fail (+0.47 vs +0.92) | -3.95% ± 2.08% | rejected |
| `splv-vig-lowvol-growth-duel` | `2007–2026` (4,987) | +4.23% | 11.47% | +0.311 | +0.569 | -27.56% (-47.01%) | 0.917 | Fail | Fail (+0.56 vs +0.92) | -2.37% ± 1.66% | rejected |
| `splv-short-term-pullback-trend` | `2012–2026` (3,729) | +2.33% | 3.37% | +0.190 | +0.669 | -7.32% (-36.30%) | 0.768 | Fail | Fail (+0.75 vs +0.81) | -0.27% ± 0.77% | rejected |
| `splv-rate-cap-trend` | `2011–2026` (3,804) | +2.84% | 8.44% | +0.169 | +0.682 | -24.38% (-36.30%) | 0.744 | Fail | Fail (+0.33 vs +0.80) | -2.87% ± 1.97% | rejected |
| `splv-vix-calm-regime-trend` | `2011–2026` (3,804) | +2.53% | 8.39% | +0.135 | +0.682 | -23.83% (-36.30%) | 0.700 | Fail | Fail (+0.27 vs +0.70) | -2.61% ± 2.00% | rejected |
| `splv-tlt-defensive-duration-barbell` | `2003–2026` (5,930) | +2.30% | 10.33% | +0.098 | +0.359 | -24.41% (-28.00%) | 0.683 | Fail | Fail (+0.24 vs +0.62) | +0.27% ± 2.06% | rejected |

---

## 5. Four Structural Lessons From the Backtests

### Lesson 1: Single-asset timing destroys half to four-fifths of `SPLV`'s Sharpe ratio

Every single-asset filter on `SPLV` — volatility-managed 200-day trend (`+0.349`), 5-day pullback (`+0.190`), 10-year yield cap below `4.5%` (`+0.169`), and VIX calm gate below `25` (`+0.135`) — lost decisively to buy-and-hold `SPLV` (`+0.67` to `+0.68`).

Why did rules motivated by real in-sample statistics (`0.419` lag-1 absolute autocorrelation, `-0.864%/day` stress spikes, `+0.32` `AGG` beta, `-0.129` lag-1 mean reversion) fail so completely out of the gate? Three mechanisms compounded against them:

1. **Volatility-targeting drag on an already low-volatility asset.** `SPLV`'s unconditional volatility is only `14.42%`. Scaling it down to a `10%` volatility target whenever recent realized volatility jumps keeps exposure small during V-shaped rebounds (like April–December 2020), while cash bills earn modest yields during 2012–2021.
2. **False-positive cash exits.** In `splv-rate-cap-trend`, capping `DGS10` at `4.5%` forced the strategy into T-bills during 2023–2026 episodes where long yields stayed elevated yet `SPLV` continued grinding higher (`+9.34%` in 2026 alone). In `splv-vix-calm-regime-trend`, exiting when `VIXCLS >= 25` cut maximum drawdown from `-36.30%` to `-23.83%`, but weekly re-entry lag missed the sharpest post-panic recovery weeks.
3. **Exposure starvation in pullback timing.** `splv-short-term-pullback-trend` stayed in the market only `185` of `3,729` days (`5.0%`), capping drawdown at `-7.32%` but earning just `+2.33%/yr` (`+0.190` Sharpe) — barely above Treasury bills.

### Lesson 2: Rotating between defensive twins (`SCHD`, `VIG`) is a trap

On paper, rotating between pure low volatility (`SPLV`), profitability-and-yield value (`SCHD`), and dividend growth (`VIG`) sounds like an elegant factor-timing upgrade. In practice, both duels failed DSR and lost roughly half the `1/N` benchmark's Sharpe ratio:

- `splv-schd-lowvol-dividend-duel`: `+0.337` Sharpe vs `1/N`'s **`+0.754`**, FF5+Mom alpha `-3.95% ± 2.08%`, drawdown `-33.54%` (barely better than `1/N`'s `-34.61%`).
- `splv-vig-lowvol-growth-duel`: `+0.311` Sharpe vs `1/N`'s **`+0.569`**, FF5+Mom alpha `-2.37% ± 1.66%`.

When two ETFs share the same large-cap defensive equity core, trailing 126-day relative strength chases short-lived noise rather than durable macro regimes, while the 200-day trend gate whipsaws both legs into cash during synchronized sell-offs. If you want `SPLV` alongside `SCHD` or `VIG`, static `1/N` beats active switching by a wide margin.

### Lesson 3: Long Treasuries (`TLT`) fail worst of all — confirming Chow et al. (2014)

`splv-tlt-defensive-duration-barbell` posted the lowest Sharpe ratio of the entire suite: **`+0.098`** (`+2.30%/yr`, `-24.41%` DD, DSR `0.683`), trailing even its own `1/N` benchmark (`+0.359`). Because `SPLV` tilts heavily toward utilities and REITs (`AGG` beta `+0.32 ± 0.13`), it shares interest-rate duration with `TLT`. During the 2022–2023 bond bear market, both legs suffered rate pressure, leaving the dual-momentum rule whipsawed between two rate-sensitive assets and cash.

### Lesson 4: High-dispersion cross-regime barbells produce all three candidates and both StepM passes

The three strategies that passed DSR (`>= 0.95`) and earned `candidate` verdicts all paired `SPLV` with an asset that sits at the opposite end of the risk spectrum:

1. **`splv-gld-defensive-gold-barbell` (candidate, StepM PASS, post-2020 OOS PASS):** Earned **`+9.53%/yr`** at `12.00%` volatility (`+0.682` Sharpe vs `1/N`'s `+0.696`), trimmed maximum drawdown from `-29.41%` to **`-22.15%`**, passed DSR (`0.999`) and StepM at 10% family-wise error, generated a statistically significant **`+5.92% ± 2.41%` FF5+Mom alpha** ($R^2 = 8.0\%$), and **beat `1/N` out of sample after 2020** (`+0.89` vs `+0.82` across `1,502` sessions). Because `SPLV` and `GLD` share only `0.078` daily correlation and zero common equity-duration risk, momentum switching between them captures real macro regime shifts (deflationary equity compounding vs. inflationary gold breakouts).
2. **`splv-qqq-defensive-growth-duel` (candidate, StepM PASS):** Earned `+6.03%/yr` at `11.71%` volatility (`+0.413` Sharpe, beating `1/N`'s `+0.289`), passed DSR (`0.984`) and StepM, and slashed maximum drawdown from **`-82.96%`** (dominated by the 2000–2002 tech collapse before `SPLV`'s launch) to **`-21.20%`**. With `SPLV` holding under 1% technology and `QQQ` concentrated in mega-cap tech, the pair offers maximal equity-sector dispersion — though post-2012 OOS Sharpe (`+0.79`) still trailed `1/N` (`+1.04`) during the relentless 2013–2026 mega-cap tech bull market.
3. **`splv-spy-lowvol-market-duel` (candidate):** Earned `+6.77%/yr` at `11.25%` volatility (`+0.445` Sharpe vs `1/N`'s `+0.501`), passed DSR (`0.995`), and cut maximum drawdown in half (`-27.30%` vs `-55.40%`), though it failed StepM and carried negative FF5+Mom alpha (`-1.49% ± 1.21%`).

---

## 6. Honest Caveats and What `SPLV` Is Actually Good For

Even our strongest survivor deserves three sober caveats:

1. **No strategy qualified for the shared pool.** Across all ten tests, in-market randomization `null_p` ranged from `0.373` to `1.000` (well above the `0.05` shared-pool threshold), and none beat its benchmark after both costs and modeled taxes at the 10% one-sided level.
2. **Pre-2011 span asymmetry in multi-asset tests.** Because `SPLV` launched on `2011-05-05`, the pre-2012 portion of `splv-gld-defensive-gold-barbell`, `splv-spy-lowvol-market-duel`, and `splv-qqq-defensive-growth-duel` reflects single-asset trend following on `GLD`, `SPY`, or `QQQ` until `SPLV` completes its 200-day warmup. The post-2020 OOS win for `splv-gld-defensive-gold-barbell` (`+0.89` vs `+0.82`) is therefore its most informative live test, since both ETFs were fully active throughout.
3. **No local constituent-level valuation history.** Testing Garcia-Feijóo et al. (2015)'s valuation-cycle conditioning directly requires point-in-time index P/E and yield spreads against `SPY`, which our store does not yet hold.

**Bottom line:** `SPLV` is not a broken fund — `+9.97%/yr` at `14.42%` volatility (`0.62` Sharpe, `0.67` beta, UK reporting-fund status since 2022) is a respectable 15.6-year record, and it is far cleaner than yield-screened traps like `DIV`. But its lack of sector caps leaves it exposed to March 2020-style liquidity shocks and interest-rate duration. Trying to time `SPLV` alone with VIX, yield caps, or pullbacks destroys its Sharpe ratio, and rotating it against defensive twins (`SCHD`, `VIG`) or long bonds (`TLT`) makes matters worse. Where `SPLV` earns its keep systematically is as the defensive half of a **high-dispersion barbell** — above all paired with **gold (`GLD`)**, where near-zero correlation delivered our only StepM-passing, post-2020 out-of-sample winner (`+0.682` Sharpe, `+5.92% ± 2.41%` FF5+Mom alpha, `-22.15%` max drawdown).

---

## References and Artifacts

- Ticker research report: [docs/tickers/SPLV.md](../../docs/tickers/SPLV.md)
- New literature reviews: [low-volatility-construction-methods.md](../../docs/literature/low-volatility-construction-methods.md), [low-volatility-cycles.md](../../docs/literature/low-volatility-cycles.md), [volatility-effect-revisited.md](../../docs/literature/volatility-effect-revisited.md)
- Backtest artifacts: `backtests/splv-*.json` and `registry/strategies/splv-*.{yaml,md}`
- Official product and index references: <https://www.invesco.com/us/financial-products/etfs/product-detail?audienceType=Investor&ticker=SPLV>, <https://www.spglobal.com/spdji/en/indices/strategy/sp-500-low-volatility-index/>
