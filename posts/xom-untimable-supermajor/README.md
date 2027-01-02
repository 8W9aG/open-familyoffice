# The Un-Timable Supermajor: Sixty-Five Years of ExxonMobil (XOM) and Ten Systematic Rules That Lost to Buy-and-Hold

ExxonMobil (`XOM`) is one of the deepest, oldest, and most heavily analyzed equity series in U.S. markets: 65 years of daily NYSE trading (`1962-01-02` to `2026-12-23`, 16,354 bars), a $636 billion market capitalization, $2.31 billion in median daily turnover, and a 1.17-basis-point quoted spread. Over those 65 years, simply buying and holding `XOM` compounded at +12.26% a year with 23.02% annualized volatility and a Sharpe ratio of +0.42 ± 0.12 over Treasury bills. We reviewed four foundational academic papers on oil-shock transmission, energy volatility, and vertical integration, then pre-registered and backtested ten distinct systematic strategies on `XOM` covering macro oil-shock decomposition, refining crack spreads, volatility-managed trend following, supermajor momentum and pairs reversion against Chevron (`CVX`), integrated-versus-upstream divergence against Occidental (`OXY`), six-stock energy rotation, crude oil lead-lag, rising-yield inflation regimes, and point-in-time post-earnings announcement drift. Every single one failed the harness (`0 candidate`, `10 rejected`), and not one beat buy-and-hold `XOM` (or passive `1/N`) on net Sharpe ratio. That clean 0-for-10 rejection is one of the sharpest empirical demonstrations in our library of why mature, vertically integrated, dividend-compounding mega-caps resist single-name timing—and where `XOM` actually earns its keep inside cross-sectional factor portfolios.

---

## 1. Corporate Anatomy: Two Engines, One Balance Sheet

On `2026-07-01`, Texas-incorporated ExxonMobil Holdings Corporation (CIK `2115436`) succeeded New Jersey-incorporated Exxon Mobil Corporation (CIK `34088`) via Form 8-K12B, converting shares one-for-one under the same NYSE `XOM` ticker (`docs/tickers/XOM.md`). For quantitative pipelines, that redomiciliation split SEC EDGAR filings, XBRL fundamentals, Form 4 insider aggregates, and Form 13F institutional holdings across two CIKs and two CUSIPs (`30231G102` and `30233Q108`).

Operationally, ExxonMobil is not a leveraged crude oil bet. It is a four-segment industrial cash-flow machine whose downstream and chemical divisions deliberately dampen upstream commodity swings. In Q3 2026 (Form 10-Q filed `2026-11-02`), Energy Products nearly matched Upstream in pretax earnings:

| Segment | Core Activity | Q3 2026 Revenue | Q3 2026 Pretax Income |
| --- | --- | ---: | ---: |
| Upstream | Crude oil and natural gas E&P (Permian, Guyana, LNG) | $11.19B | $10.15B |
| Energy Products | Refining, fuels marketing, trading, logistics | $87.16B | $9.82B |
| Chemical Products | Petrochemicals manufacturing and sales | $6.45B | $0.89B |
| Specialty Products | Lubricants, basestocks, synthetics, waxes | $5.70B | $1.49B |
| **Segment Total** | | **$110.50B** | **$22.34B** |

Upstream also recorded $18.32 billion of intersegment crude transfers to Energy Products. Across the first nine months of 2026, ExxonMobil generated $314.32 billion in revenue, $34.12 billion in GAAP net income ($15.41 billion or $3.72 diluted EPS in Q3 2026 alone; adjusted EPS $4.23 vs $3.90 consensus), and $57.91 billion in operating cash flow against $20.18 billion in capital expenditures. Against that cash generation, the company returned $15.1 billion via share repurchases in nine months ($5.17 billion in Q3, shrinking diluted share count from 4.145 billion at `2026-03-31` to 4.079 billion at `2026-09-30`) and raised its quarterly dividend to $1.07 per share alongside Q3 results, extending its annual dividend growth streak to 44 consecutive years. Total debt stood at $34.3 billion against $12.15 billion in cash and $265.79 billion in stockholders' equity—a fortress balance sheet compared to pure-play shale producers or project-financed LNG exporters.

Leadership continuity reinforces that capital-discipline profile. Chairman and CEO Darren W. Woods has led ExxonMobil since `2017-01-01` after internal refining and chemicals roles. On `2026-02-01`, 25-year internal veteran Neil A. Hansen (former head of Global Business Solutions and Energy Products) succeeded Kathryn A. Mikells as CFO following her medical retirement (Form 8-K Item 5.02, `2025-12-09`). Across 2026 through `2026-12-17`, Form 4 records show $0 in open-market insider buys and $1.69 million in February–March sales.

---

## 2. Sixty-Five Years of Empirical Behavior (1962–2026)

From `scripts/ticker_profile.py XOM` (`1962-01-02` to `2026-12-23`, 16,354 daily bars, zero gaps longer than 7 calendar days):

| Statistic | XOM Full Sample (1962–2026) | Interpretation |
| --- | ---: | --- |
| Annualized total return | +12.26% | Includes 65 years of reinvested dividends (`$0.087` adj. in 1962 to `$155.90+` in Dec 2026) |
| Annualized volatility | 23.02% | Far lower than pure-play energy or LNG (`LNG`: 94.74%, `PBR`: 49.4%) |
| Sharpe ratio over `DTB3` | +0.42 ± 0.12 | Durable long-horizon risk premium |
| Maximum drawdown | −62.36% | `2014-06-23` to `2020-03-23`; recovered in 673 trading days |
| Daily skew / kurtosis | −0.00 / 15.77 | Symmetric heavy tails (Hill α: 2.93 ± 0.10 lower, 3.04 ± 0.11 upper) |
| Return autocorrelation (lag 1 / 5 / 21) | −0.032 / −0.006 / −0.002 | Mild 1-day reversal; essentially white noise at weekly/monthly lags |
| Abs. return autocorrelation (lag 1 / 5 / 21) | +0.254 / +0.211 / +0.147 | Strong volatility clustering |
| `SPY` correlation / NW beta | 0.561 / 0.77 ± 0.03 | Defensive equity beta over full sample |
| `AGG` correlation / NW beta | −0.071 / −0.36 ± 0.24 | Negative bond beta—inflation/energy hedge |
| `CVX` / `SLB` / `CL=F` full-sample corr | 0.704 / 0.628 / 0.279 | Tight supermajor pair; surprisingly low raw daily crude correlation |

Two structural features jump out of the profile and foreshadow why simple timing rules struggle:

1. **Low full-sample crude correlation (`0.279`) with sharp regime shifts.** Over 6,603 overlapping days, `XOM`'s daily correlation with WTI crude (`CL=F`) is only `0.279`, because refining margins and chemicals often expand when crude drops. Yet in 2026 (244 days), correlation jumped to `0.618` with `CL=F` and `0.877` with `CVX`, while turning negative (`−0.210`) against `SPY`. A fixed cross-asset rule trained on one correlation regime breaks in the next.
2. **Violent V-shaped rebounds embedded inside crises.** `XOM`'s worst days—Black Monday (`1987-10-19`, −23.43%), the GFC (`2008-10-15`, −13.95%), and the Covid oil price war (`2020-03-09`, −12.22%)—were followed almost immediately by its largest positive days (`1987-10-20` +17.91%, `2008-10-13` +17.19%, `2020-03-24` +12.69%, `2020-11-09` +12.66%). Any trend or VIX filter that exits after volatility spikes almost guarantees missing those rebound sessions.

---

## 3. Literature Foundation

To ground the ten strategies in peer-reviewed empirical finance rather than chart heuristics, we added four new reviews in `docs/literature/` alongside existing reviews (`striking-oil-equity-predictability.md`, `post-earnings-drift.md`, `volatility-managed-portfolios.md`, `simple-pairs-trading.md`):

1. **Kilian & Park (2009)** — *The Impact of Oil Price Shocks on the U.S. Stock Market* (`docs/literature/oil-shocks-stock-market.md`, closing #3827): Uses a structural VAR over 1973–2006 to show that oil-market shocks explain roughly 22% of long-run U.S. equity return variance, but *why* oil moves matters. Global aggregate demand shocks lift both oil and equities, whereas precautionary oil-specific demand shocks depress broad equities.
2. **Jones & Kaul (1996)** — *Oil and the Stock Markets* (`docs/literature/oil-and-stock-markets.md`): Tests whether postwar stock reactions to oil shocks are rational. In the United States and Canada, realized cash-flow impacts fully explain stock price adjustments, setting a strict market-efficiency null hypothesis for any crude-to-equity lead-lag rule.
3. **Sadorsky (1999)** — *Oil price shocks and stock market activity* (`docs/literature/oil-price-shocks-volatility.md`): Estimates a 1947–1996 VAR with GARCH oil volatility, showing that energy volatility shocks asymmetrically depress real stock returns and explain more equity variance after 1986 than short-term interest rates.
4. **Misund (2016)** — *Vertical integration and value-relevance: Empirical evidence from oil and gas producers* (`docs/literature/vertical-integration-oil-valuation.md`): Uses a 1992–2013 global panel to show that vertical integration lowers earnings volatility relative to pure-play E&P producers, motivating tests comparing `XOM` against refining crack margins (`HO=F` vs `DCOILWTICO`), fellow supermajor `CVX`, and upstream producer `OXY`.

---

## 4. Ten Pre-Registered Strategies: The Complete Scoreboard

All ten strategies were pre-registered in `registry/strategies/xom-*.yaml` with fixed parameters, sized to a 20% annualized volatility target (holding three-month Treasury bills `DTB3` when flat), and evaluated through `scripts/backtest.py` under protocol 15 with IBKR U.S. stock commissions, quoted spread, and full DSR/StepM/out-of-sample checks.

| Rank | Strategy | Span (Days) | Net Ret/yr | Vol | Net Sharpe | Max DD | Benchmark Sharpe | DSR | OOS Sharpe (Split) | Time in Mkt | Verdict |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | `xom-earnings-surprise-drift` | 2020–2026 (1,666) | +8.29% | 12.8% | +0.419 | −13.1% | +0.813 | 0.859 | +0.642 (1986) | 39.7% | **rejected** |
| 2 | `xom-integrated-energy-rotation` | 1962–2026 (16,206) | +6.56% | 17.3% | +0.187 | −50.4% | +0.326 (`1/N`) | 0.933 | +0.309 (1995) | 80.2% | **rejected** |
| 3 | `xom-vix-trend-vol-target` | 1990–2026 (9,308) | +3.78% | 14.6% | +0.141 | −43.7% | +0.434 | 0.804 | +0.205 (2015) | 63.2% | **rejected** |
| 4 | `xom-cvx-pairs-reversion` | 1962–2026 (16,149) | +5.08% | 10.4% | +0.093 | −44.3% | +0.409 | 0.773 | +0.277 (2002) | 32.5% | **rejected** |
| 5 | `xom-oil-equity-lead-lag` | 1986–2026 (10,253) | +2.93% | 11.7% | +0.038 | −38.2% | +0.457 | 0.596 | +0.186 (2003) | 39.3% | **rejected** |
| 6 | `xom-oil-demand-shock-regime` | 1993–2026 (8,469) | +2.03% | 11.1% | +0.009 | −62.4% | +0.427 | 0.520 | +0.044 (2006) | 40.9% | **rejected** |
| 7 | `xom-upstream-divergence-spread` | 1982–2026 (11,270) | +2.96% | 11.7% | −0.003 | −33.8% | +0.487 | 0.491 | +0.279 (2013) | 36.0% | **rejected** |
| 8 | `xom-cvx-supermajor-momentum` | 1962–2026 (16,223) | +3.31% | 11.1% | −0.056 | −43.0% | +0.409 | 0.327 | +0.271 (2013) | 33.9% | **rejected** |
| 9 | `xom-inflation-rate-regime` | 1962–2026 (16,223) | +1.93% | 10.6% | −0.185 | −54.3% | +0.409 | 0.069 | +0.001 (1991) | 32.5% | **rejected** |
| 10 | `xom-refining-crack-margin-regime` | 2000–2026 (6,546) | −1.70% | 9.9% | −0.309 | −59.1% | +0.381 | 0.058 | +0.139 (2013) | 28.4% | **rejected** |

**Note, 2026-12-31 (#2762):** `xom-earnings-surprise-drift` now reads every earnings release since 2004, and its test starts in May 2012, not May 2020. Its Sharpe ratio falls to +0.175, its drawdown is −24.5%, and its DSR is 0.748. So `xom-integrated-energy-rotation` now has the highest Sharpe ratio of the ten rules. The verdict stays `rejected`. The table and the text show the earlier run.

Not a single rule passed DSR (`0.950`), StepM, or excess return after costs and tax. Every strategy surrendered between 0.14 and 0.69 Sharpe points relative to passive ownership over its own test window.

---

## 5. Five Autopsies: Why Every Timing Rule Failed

A 0-for-10 sweep is far more informative than a single lucky backtest, because the *pattern* of failures isolates the exact economic mechanisms at work in `XOM`.

### Autopsy 1: Market Efficiency Vindicated (`xom-oil-equity-lead-lag` & `xom-oil-demand-shock-regime`)

Jones and Kaul (1996) proposed that U.S. equities absorb oil cash-flow news rapidly and rationally; Driesprong, Jacobsen, and Maat (2008) documented lagged oil predictability across broader indices. On `XOM`, Jones and Kaul win decisively. Holding `XOM` only when WTI crude (`DCOILWTICO`) had positive 21-day and 63-day momentum (`xom-oil-equity-lead-lag`) returned just +2.93%/yr (Sharpe +0.038, DSR 0.596) over 40 years (`1986–2026`), versus +11.25%/yr (Sharpe +0.457) for buy-and-hold. With $2.31 billion in daily turnover and institutional commodity desks trading `XOM` intraday against front-month crude futures, there is no multi-week crude-to-`XOM` lag left to harvest.

The Kilian and Park (2009) causal proxy (`xom-oil-demand-shock-regime`: both 63-day `DCOILWTICO` and `SPY` returns positive) fared even worse: +2.03%/yr, Sharpe +0.009, and a −62.4% drawdown that matched buy-and-hold's −63.6% while forfeiting nearly 8 percentage points of annual return. The flaw is structural: requiring `SPY > 0` filters out stagflationary energy booms when crude surges and equities fall. In 2022, when `SPY` fell in a rate-shock bear market and `XOM` surged +87.4%, the Kilian-Park equity-confirmation gate sat in Treasury bills.

### Autopsy 2: The Refining Crack-Spread Denominator Trap (`xom-refining-crack-margin-regime`)

Intuitively, because Energy Products earned $9.82 billion pretax in Q3 2026, holding `XOM` when NY Harbor ULSD heating oil (`HO=F`) outperforms WTI crude (`DCOILWTICO`) over 63 days should capture expanding refining margins. Instead, `xom-refining-crack-margin-regime` finished dead last at −1.70%/yr (Sharpe −0.309, DSR 0.058, max DD −59.1%).

Why did a sensible fundamental idea lose money over 26 years? Because a relative return spread (`HO=F` minus `DCOILWTICO`) turns positive in two completely opposite economic environments: (a) refining demand surges while crude is steady (bullish for `XOM`), or (b) crude oil crashes faster than refined fuels lag downward (bearish for `XOM`'s upstream earnings and equity multiple). That denominator trap repeatedly put the strategy long `XOM` into crude-driven sell-offs while keeping it in cash during synchronized crude rallies.

### Autopsy 3: Why VIX-Trend Vol-Targeting Worked on `LNG` Yet Failed on `XOM`

One of the sharpest cross-ticker contrasts in our entire research library is `xom-vix-trend-vol-target` versus `lng-vix-trend-vol-target`. Both used the exact same Moreira and Muir (2017) architecture: hold the stock vol-targeted when its 200-day trend is positive and `VIXCLS < 30`.

- On **`LNG`** (94.7% full-sample volatility, −98.9% historical crash), `lng-vix-trend-vol-target` was the sole `LNG` strategy to pass StepM (DSR 0.995, +10.25%/yr, Sharpe +0.453), cutting drawdown from −98.9% to −52.1%.
- On **`XOM`** (23.0% full-sample volatility, 0.77 `SPY` beta), `xom-vix-trend-vol-target` failed cleanly (+3.78%/yr, Sharpe +0.141, DSR 0.804) against buy-and-hold (+10.25%/yr, Sharpe +0.434).

The economic reason is straightforward: `XOM`'s vertical integration and conservative leverage already act as an internal volatility buffer. Stepping out to Treasury bills whenever `VIXCLS` crosses 30 or the 200-day trend dips does not prevent a −43.7% drawdown, but it systematically forfeits `XOM`'s 2.6%–4.5% dividend yield and misses the explosive post-panic rebound days (`+17.2%` in Oct 2008, `+12.7%` in Nov 2020) that account for a large share of long-term equity compounding.

### Autopsy 4: Reversion Beat Momentum Between Supermajors (`XOM` vs `CVX` & `OXY`)

In our earlier deep dives on `STX`/`WDC` and `LNG`/`WMB`, medium-horizon relative momentum crushed short-horizon pairs reversion because those pairs underwent structural regime breaks. On `XOM` versus `CVX` over 65 years (`1962–2026`), the relationship **reversed**:

- `xom-cvx-pairs-reversion` (21-day laggard reversion inside a 200-day uptrend) earned +5.08%/yr (Sharpe +0.093, DSR 0.773).
- `xom-cvx-supermajor-momentum` (126-day relative momentum) earned +3.31%/yr (Sharpe −0.056, DSR 0.327)—trailing reversion by 0.149 Sharpe over six and a half decades.

Because `XOM` and `CVX` are mature, structurally parallel integrated supermajors (0.704 daily correlation since 1962, 0.877 in 2026), neither permanently obsoletes the other; chasing 6-month outperformance buys `XOM` right as relative valuation mean-reverts. Meanwhile, comparing `XOM` against pure-play upstream producer `OXY` (`xom-upstream-divergence-spread`) cut maximum drawdown nearly in half (−33.8% vs −63.6%), confirming Misund's (2016) defensive-cushion mechanism—yet still delivered a −0.003 Sharpe because high-beta upstream names lead during early crude bull runs, keeping the filter in bills during `XOM`'s own rallies.

### Autopsy 5: Rising Yields Failed Over 64 Years, While Earnings Drift Needs a Cross-Section

Because `XOM` has a negative bond beta (`−0.36` vs `AGG`), we tested whether holding `XOM` during rising 10-year Treasury yields (`xom-inflation-rate-regime`: `DGS10 > mean(DGS10, 63)`) isolated its inflation-hedge premium. Over 64 years (`1962–2026`), it delivered +1.93%/yr and a −0.185 Sharpe (DSR 0.069, OOS Sharpe +0.001 since 1991). The secular 1982–2014 bond bull market saw nominal yields drift lower for three decades while `XOM` compounded steadily; conversely, late-cycle yield spikes frequently preceded recessions and oil-demand collapses.

Finally, `xom-earnings-surprise-drift` (holding `XOM` when point-in-time `earnings(sue) > 0` from `sec-edgar` + `sec-xbrl`) posted the highest Sharpe (+0.419, +8.29%/yr) and tightest drawdown (−13.1%) of all ten rules. Yet over its `2020–2026` sample (1,666 days, only 3 holding stretches), buy-and-hold `XOM` returned +25.92%/yr (Sharpe +0.813), leaving the single-name drift switch at DSR 0.859. The same Bernard and Thomas (1989) `earnings(sue)` signal *passes* cleanly as a cross-sectional S&P 100 rule (`pead-sp100-sue`, candidate, Sharpe +0.68), where holding the top 10 surprise leaders across 100 stocks diversifies away single-name timing luck.

---

## 6. Where `XOM` Actually Belongs

If ten dedicated timing and relative-value rules all fail on `XOM`, what is the actionable portfolio conclusion?

1. **Stop trying to time `XOM` standalone.** Over 65 years, `XOM`'s +12.26%/yr total return is built on uninterrupted dividend reinvestment, capital-disciplined buybacks, and vertical integration. Sitting in Treasury bills 59%–72% of the time destroys the very compounding engine that makes `XOM` attractive.
2. **Use `XOM` as a cross-sectional factor and energy-infrastructure building block.** While `xom-integrated-energy-rotation` (6 oil & gas names, `1962–2026`, DSR 0.933, Sharpe +0.187) fell just short of the 0.950 DSR threshold, `XOM` already contributes to `lng-energy-infrastructure-rotation` (`candidate`, Sharpe +0.321, DSR 0.995) and to **23 `candidate` S&P 100 strategies** in our registry—including `accruals-sp100` (Sharpe +1.01), `share-count-shrink-sp100` (Sharpe +0.80, directly capturing ExxonMobil's $15.1B buyback cadence), `quality-profit-safety-sp100` (Sharpe +0.79), and `pead-sp100-sue` (Sharpe +0.68).
3. **Fix the data gaps before testing richer fundamental rules.** As documented in `docs/tickers/XOM.md`, `sec-xbrl` stops `long_term_debt` in 2017 and lacks `cogs` under legacy CIK `34088`, while our commodity store lacks gasoline futures (`RB=F`) needed to construct a true 3-2-1 refining crack spread. Until those series are added, single-name fundamental and refining-margin timing rules on `XOM` remain structurally handicapped—and passive or cross-sectional factor ownership remains the undisputed benchmark.
