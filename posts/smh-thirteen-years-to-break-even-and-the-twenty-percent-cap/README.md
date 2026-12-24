# Thirteen Years to Break Even and the Twenty-Percent Cap: Twenty-Six Years of SMH Across Ten Strategies

The VanEck Semiconductor ETF (`SMH`) is the most widely traded concentrated bet on global silicon, yet its 26-year price record begins with one of the most punishing drawdowns in U.S. equity ETF history. Launching in May 2000 near the peak of the dot-com bubble as Merrill Lynch's static Semiconductor HOLDRs basket, `SMH` fell **−85.92%** between June 21, 2000 and November 20, 2008 and required **3,246 trading days** — nearly thirteen years — to reclaim its initial high. After converting into VanEck's rules-based 25-stock open-end ETF on December 20, 2011, it compounded through mobile, cloud, and AI capital-expenditure booms at **+46.45%/yr** from 2023 through 2026, before plunging **−26.89%** in Q4 2026 at **69.16% annualized volatility**. Across ten new systematic strategies tested on `SMH` after costs and UK capital-gains tax, **seven earned `candidate` verdicts and three were `rejected`**. One monthly regime switch (`smh-spy-regime-switch`) passed both Deflated Sharpe Ratio (1.000) and StepM on alpha, beating equal-weight `{SMH, SPY}` out of sample (+0.732 vs. +0.584) while cutting maximum drawdown from −69.61% to −29.73%. Meanwhile, a daily dip-buying rule built on `SMH`'s statistically significant negative lag-1 autocorrelation (−0.053, −4.4 SE) lost money across 245 trades (−0.90%/yr, Sharpe −0.379), and wafer-fab equipment bellwethers (`AMAT` and `LRCX`) outperformed mega-cap leaders (`NVDA` and `ASML`) as timing signals by a wide margin.

---

## 1. The Two Lives of SMH: From Static HOLDRs to a 20%-Capped Reporting Fund

Any quantitative study of `SMH` must begin with a structural break hidden inside its ticker history. From `2000-06-05` until `2011-12-20`, `SMH` was not a modern index ETF at all. It was the Merrill Lynch Semiconductor HOLDRs Trust, a fixed, unmanaged depositary basket whose constituent weights drifted mechanically with market prices and corporate actions. On December 20, 2011, VanEck exchanged those legacy HOLDRs units into an open-end ETF under VanEck ETF Trust tracking the **MarketVector US Listed Semiconductor 25 Index** (maintained by MarketVector Indexes GmbH and calculated by Solactive AG).

Under its modern rules, `SMH` holds the 25 largest U.S.-listed semiconductor companies, reviewed semi-annually in March and September and rebalanced quarterly. Crucially, the index permits individual constituent weights up to **20%** at rebalance. That design creates three concrete differences against its closest rival, BlackRock's iShares Semiconductor ETF (`SOXX`):

| Feature | `SMH` (VanEck Semiconductor ETF) | `SOXX` (iShares Semiconductor ETF) |
| --- | --- | --- |
| Index benchmark | MarketVector US Listed Semiconductor 25 | NYSE Semiconductor Index (`ICESEMIT`) |
| Holdings count | 25 | 30 |
| Single-stock cap at rebalance | 20% | 8% (top 5), 4% (remaining 25) |
| Prospectus expense ratio | 0.35% | 0.33% |
| UK HMRC reporting-fund status | **Reporting** (since 2011-12-20, ISIN `US92189F6768`) | **Non-reporting** (offshore income gains) |
| Shared-overlap CAGR (`2001-07-13` to `2026-12-23`) | **+13.17%/yr** | +12.84%/yr |
| Daily return correlation (`SMH` vs. `SOXX`) | **+0.972** full sample / **+0.989** in 2026 | — |

The tax distinction is easy to overlook and large in practice. Inside `open_familyoffice/offshore_funds/__init__.py` and `open_familyoffice/costs/tax.py`, `SMH` qualifies as a UK HMRC reporting fund, so UK investors pay capital-gains tax rather than income tax on disposals. Despite `SMH` and `SOXX` moving nearly in lockstep (+0.989 daily correlation in 2026), `SMH`'s higher 20% single-stock cap captured slightly more mega-cap AI compounding (+13.17%/yr vs. +12.84%/yr over their 25-year overlap) while delivering a structural after-tax advantage for UK-domiciled books.

---

## 2. Twenty-Six Years in Five Regimes and Distribution Forensics

Across `2000-06-05` to `2026-12-23` (6,678 daily bars, 6,677 returns, zero gaps longer than the seven-day post-9/11 closure), `SMH` compounded at **+9.38%/yr** with **35.42% annual volatility**, a Sharpe ratio of **0.38 ± 0.19** over `DTB3`, and a **1.38 ± 0.04** Newey-West beta to `SPY` (correlation 0.744). That full-sample average blends five wildly different eras:

| Era | Span | Bars | Total Return | Annualized (CAGR) | Annual Vol | Max Drawdown |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Dot-com bust & GFC (HOLDRs) | `2000-06-05`..`2008-12-31` | 2,157 | −82.16% | −18.21%/yr | 43.71% | −85.92% |
| Late HOLDRs recovery | `2009-01-02`..`2011-12-20` | 749 | +63.38% | +18.02%/yr | 30.45% | −26.07% |
| VanEck ETF expansion | `2011-12-20`..`2019-12-31` | 2,020 | +434.33% | +23.21%/yr | 21.40% | −27.02% |
| Pandemic & rate tightening | `2020-01-02`..`2022-12-30` | 756 | +43.62% | +12.86%/yr | 39.55% | −45.30% |
| AI capex boom | `2023-01-03`..`2026-12-23` | 997 | +354.70% | +46.45%/yr | 38.32% | −40.19% |
| *2026 YTD* | `2026-01-02`..`2026-12-23` | 245 | +21.00% | +21.66%/yr | 49.84% | −40.19% |
| *2026 Q4* | `2026-10-01`..`2026-12-23` | 58 | −26.89% | −74.80%/yr | 69.16% | −36.89% |

Three statistical fingerprints from `scripts/ticker_profile.py SMH` define how `SMH` behaves under stress:

1. **Mild positive skew with ETF-dampened tails.** Daily returns have skew **+0.26**, kurtosis **7.63** (normal = 3), lower Hill tail α **3.02 ± 0.17**, and upper Hill α **2.64 ± 0.14**. That tail thickness is far tamer than single-name chip stocks (`AMD`, `MU`, `ASML`), because even a 25-stock basket diversifies away idiosyncratic blowups.
2. **Sharp negative lag-1 autocorrelation alongside persistent volatility clustering.** Against a Bartlett IID standard error of **0.012**, lag-1 raw autocorrelation is **−0.053 (−4.4 SE)** while lags 5 (−0.002) and 21 (−0.003) vanish. Meanwhile, absolute-return autocorrelation sits at **0.249** (lag 1), **0.280** (lag 5), and **0.213** (lag 21). Big days reliably cluster together.
3. **Asymmetric macro-regime payoff.** Splitting `SMH`'s 6,677 daily returns by `VIXCLS` and `T10Y2Y` shows that 100% of `SMH`'s positive drift arrives in calm volatility regimes:

| Condition (`VIXCLS`, `T10Y2Y`) | Share of Days | n | Daily Mean | SE | Daily Std |
| --- | ---: | ---: | ---: | ---: | ---: |
| Condition 1 (calm VIX, normal curve) | 41.4% | 2,765 | +0.092% | 0.033% | 1.723% |
| Condition 2 (moderate regime) | 42.1% | 2,809 | +0.094% | 0.039% | 2.093% |
| Condition 3 (inverted curve, high VIX) | 4.3% | 284 | **−0.267%** | 0.231% | **3.895%** |
| Condition 4 (normal curve, high VIX) | 12.3% | 819 | **−0.047%** | 0.112% | **3.213%** |

Calendar effects echo `SOXX`: Wednesday (+0.154% ± 0.063%) leads the week while Friday (−0.077% ± 0.058%) lags; May (+0.183%) and November (+0.158%) lead the calendar while September (−0.150%) is the weakest month.

### Correlation Regime Shift in 2026

Comparing full-sample daily correlations against 2026 alone exposes how AI capital expenditure fused the global semiconductor supply chain while breaking old hedges:

- **Equipment makers track `SMH` tighter than `NVDA`:** Over 26 years, `AMAT` (**+0.869**, +0.885 in 2026) and `LRCX` (**+0.838**, +0.900 in 2026) sit closer to `SMH`'s daily return than `NVDA` (**+0.710**, +0.755 in 2026) or `AVGO` (**+0.737**, +0.723 in 2026).
- **Global chip hubs converged:** South Korea (`EWY`) jumped from **+0.588** full-sample to **+0.819** in 2026, and the Netherlands (`EWN`) jumped from **+0.609** to **+0.795**, while China (`MCHI`) decoupled downward from **+0.513** to **+0.387**.
- **Bond diversification vanished:** `TLT` shifted from a useful **−0.222** full-sample hedge to **−0.010** in 2026, while `QQQ` tightened from **+0.856** to **+0.924**.

---

## 3. Q4 2026: Sixty-Nine Percent Volatility in Real Time

After peaking at **\$668.91** on June 22, 2026, `SMH` closed December 23, 2026 at **\$451.68**. Its Q4 2026 drawdown (**−26.89%** across 58 sessions, max intra-quarter loss **−36.89%**) packed multiple 7%–15% single-session swings into eight weeks. Measured via `scripts/ticker_news.py SMH`:

| Session | Market Event and Timing | SMH Return | Less SPY |
| --- | --- | ---: | ---: |
| `2026-10-30` | Late-October AI capex valuation sell-off across megacap chipmakers (intraday) | −6.98% | −5.20% |
| `2026-11-05` | Broad semiconductor and AI-infrastructure pullback across `NVDA`, `AVGO`, and peers (intraday) | −11.21% | −6.80% |
| `2026-11-20` | `NVDA` plunges amid CEO governance turmoil and delayed-filing fears (intraday) | −10.60% | −6.96% |
| `2026-11-23` | `NVDA` surges on CEO Jensen Huang reinstatement news (pre-open and intraday) | **+15.03%** | **+10.32%** |
| `2026-11-24` | Sharp follow-through reversal after the prior session's 15% single-day spike (intraday) | −7.26% | −6.78% |
| `2026-12-17` | `MU` reports record Q1 FY27 results, \$8.5B Apple deal, and \$19B buyback (post-close Dec 16, taken Dec 17) | +8.33% | +5.02% |

Notice the November 20–24 sequence: `SMH` dropped −10.60%, exploded +15.03% the next trading day, and immediately gave back −7.26% the day after. Because `SMH` allows a 20% single-stock cap, governance headlines at one company (`NVDA`) rattled the entire fund by more than ten percent in a single session.

---

## 4. What the Academic Literature Says About Concentrated Sector ETFs

To anchor our strategy design in peer-reviewed evidence, we reviewed three foundational ETF microstructure papers in `docs/literature/` alongside the repository's existing semiconductor and ETF canon:

1. **ETF creation/redemption flows signal non-fundamental demand shocks (`etf-arbitrage-non-fundamental-demand`, Brown, Davies & Ringgenberg, 2021, *Review of Finance*):** Authorized participants enforce the law of one price between an ETF and its basket, not fundamental fair value. Heavy primary-market inflows reflect temporary non-fundamental demand that subsequently reverses, generating 1.1%–2.0% monthly long-short spreads across flow-sorted ETFs.
2. **ETF trading speeds up systematic earnings pricing (`etf-activity-informational-efficiency`, Glosten, Nallareddy & Zou, 2021, *Management Science*):** Across U.S. equities (2004–2013), higher ETF activity accelerates incorporation of systematic macro and industry earnings news, attenuating post-earnings drift while raising return comovement across constituents.
3. **ETF turnover drives excess constituent correlation and reversals (`etf-asset-return-correlations`, Da & Shive, 2018, *European Financial Management*):** Basket-level ETF turnover transmits order-flow shocks into underlying stocks, elevating return correlations beyond fundamentals and producing partial subsequent reversals.

Combined with Ben-David, Franzoni & Moussawi (2018) (`etf-volatility-arbitrage`), Ben-David, Franzoni, Kim & Moussawi (2023) (`etf-competition-for-attention`), Israeli, Lee & Sridharan (2017) (`etf-dark-side-information`), Huang, O'Hara & Zhong (2021) (`industry-etfs-informed-trading`), and Moskowitz & Grinblatt (1999) (`industry-momentum`), the literature makes two testable predictions for `SMH`:

- **Why regime switching and volatility scaling should work:** Thematic ETF inflows and arbitrage amplify boom-bust volatility clustering, so stepping out during high-VIX or negative-trend regimes should slash catastrophic drawdowns.
- **Why short-horizon dip-buying is a trap:** Negative lag-1 daily autocorrelation (−0.053) is real in gross returns, but bid-ask spreads, realized tax drag, and multi-day crash cascades can wipe out any daily reversal strategy.

---

## 5. What the Project Already Knew About SMH

Before this deep dive, `open-familyoffice` had already tested nine strategies referencing `SMH`. The pattern was stark:

- **Volatility management survived:** `smh-vol-target-hourly` (hourly 12% volatility targeting on Alpha Vantage intraday bars) earned a `candidate` verdict with net Sharpe **+0.441** versus `SMH` buy-and-hold **+0.396**.
- **Sector momentum survived:** `soxx-smh-concentration-rotation` (+0.496), `amd-smh-industry-momentum` (+0.525), `stx-smh-industry-momentum` (+0.556), and `wdc-smh-industry-momentum` (+0.412) all earned `candidate` verdicts.
- **High-turnover intraday clock rules died catastrophically:** `smh-night-spyd-day-rotation` (Sharpe **−9.614**), `equity-etf-closing-half-hour-periodicity` (**−15.587**), `etf-rod-intraday-momentum-timed` (**−17.217**), and `etf-rod-intraday-momentum` (**−17.377**) all collapsed under trading costs.

Our ten new strategies therefore focused on daily, weekly, and monthly horizons across cross-asset rotation, volatility targeting, supply-chain confirmation, macro credit/curve filters, and a direct test of lag-1 ETF arbitrage reversal.

---

## 6. Ten Systematic Strategies on SMH: Full Results

Every strategy was backtested net of transaction costs and UK capital-gains tax (using `SMH`'s HMRC reporting-fund status) with 20% annualized volatility targeting over a 63-day realized-volatility window and three-month Treasury bills (`DTB3`) when out of the market.

| Strategy | Verdict | Span (Bars) | TiM | Trades | Net CAGR | Net Vol | Net Sharpe | Sortino | Net Max DD | B&H Sharpe | B&H Max DD | DSR | StepM |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `smh-spy-regime-switch` | **candidate** | `1993–2026` (8,321) | 79.4% | 19 | **+10.50%** | 16.71% | **+0.574** | **+0.810** | **−29.73%** | +0.496 | −69.61% | **1.000** | **PASS** |
| `smh-qqq-tech-rotation` | **candidate** | `2000–2026` (6,784) | 75.6% | 19 | +7.90% | 17.68% | **+0.445** | +0.624 | −33.24% | +0.385 | −84.24% | 0.990 | fail |
| `smh-vix-vol-managed-trend` | **candidate** | `2001–2026` (6,474) | 64.5% | 41 | +7.46% | 15.92% | +0.436 | +0.611 | −40.15% | +0.499 | −72.98% | 0.987 | fail |
| `smh-korea-netherlands-supply-rotation` | **candidate** | `1997–2026` (7,541) | 78.1% | 17 | +7.67% | 18.57% | **+0.401** | +0.557 | −50.23% | +0.400 | −65.16% | 0.986 | fail |
| `smh-tlt-barbell-rotation` | **candidate** | `2001–2026` (6,532) | 79.4% | 17 | +6.10% | 17.63% | +0.346 | +0.487 | −50.27% | +0.431 | −59.39% | 0.961 | fail |
| `smh-yield-curve-capex-filter` | **candidate** | `2000–2026` (6,550) | 57.6% | 54 | +5.76% | 15.14% | +0.344 | +0.477 | −35.99% | +0.486 | −75.38% | 0.961 | fail |
| `smh-equipment-capex-lead` | **candidate** | `2000–2026` (6,613) | 52.5% | 86 | +5.35% | 14.28% | +0.329 | +0.464 | **−29.84%** | +0.401 | −84.63% | 0.954 | fail |
| `smh-megacap-breadth-filter` | rejected | `2000–2026` (6,613) | 50.8% | 102 | +1.89% | 13.90% | +0.072 | +0.100 | −39.85% | +0.401 | −84.63% | 0.645 | fail |
| `smh-credit-spread-cycle` | rejected | `2024–2026` (704) | 50.4% | 13 | +4.15% | 15.96% | +0.072 | +0.097 | −22.34% | +0.796 | −40.19% | 0.548 | fail |
| `smh-lag1-arbitrage-reversion` | rejected | `2001–2026` (6,476) | 9.3% | 245 | **−0.90%** | 7.70% | **−0.379** | −0.512 | −36.50% | +0.497 | −72.98% | 0.027 | fail |

### Finding 1: Cross-Asset Regime Switching Beat Buy-and-Hold and Passed StepM

The standout winner of the entire suite is **`smh-spy-regime-switch`**. By rotating monthly into whichever of `SMH` or `SPY` leads on 126-day return — gated by a positive 200-day trend and sized to 20% volatility — it delivered **+10.50%/yr**, **Sharpe +0.574**, **Sortino +0.810**, and a **−29.73%** maximum drawdown across 33 years and just **19 trades**. It beat equal-weight `{SMH, SPY}` across every risk-adjusted metric (+0.574 vs. +0.496 full sample; **+0.732 vs. +0.584** out of sample after 1995), shaved **39.9 percentage points** off benchmark drawdown (−69.61% to −29.73%), and was the only strategy in the ten-rule suite to **pass StepM on alpha** at a 10% family-wise error rate.

The same structural edge appeared in **`smh-qqq-tech-rotation`** and **`smh-korea-netherlands-supply-rotation`**:

- `smh-qqq-tech-rotation` beat equal-weight `{SMH, QQQ}` on full-sample Sharpe (**+0.445 vs. +0.385**) and out-of-sample Sharpe (**+0.568 vs. +0.454**) while cutting **51.0 percentage points** off max drawdown (−33.24% vs. −84.24%) in 19 trades.
- `smh-korea-netherlands-supply-rotation` rotated across U.S. chips (`SMH`), South Korean memory (`EWY`), and Dutch lithography (`EWN`), beating equal-weight `{SMH, EWY, EWN}` out of sample (**+0.534 vs. +0.491**) while cutting max drawdown from −65.16% to −50.23% in 17 trades.

Why did monthly equity-to-equity rotation beat every single-ticker filter? Because `SMH`'s biggest enemy is sitting idle in cash during slow recoveries or getting whipsawed weekly. Rotating into `SPY` or `QQQ` keeps capital compounding during semiconductor inventory digestion while still exiting to bills when broad equity trends break.

### Finding 2: Single-Ticker Crisis Filters Trade Sharpe for Drawdown Survival

Among rules that trade `SMH` alone against cash, **`smh-vix-vol-managed-trend`** led with **+7.46%/yr**, **Sharpe +0.436** (DSR 0.987), and a **−40.15%** max drawdown versus `SMH`'s **−72.98%** over 2001–2026. Out of sample after 2015, its net Sharpe climbed to **+0.979** (nearly matching `SMH`'s extraordinary +1.079 AI-era buy-and-hold Sharpe at less than half the volatility).

**`smh-yield-curve-capex-filter`** (+5.76%/yr, Sharpe +0.344, DSR 0.961) shaved **39.4 percentage points** off buy-and-hold drawdown (−35.99% vs. −75.38%), though the long 2022–2024 `T10Y2Y` inversion kept it sidelined during the opening leg of the AI rally. **`smh-tlt-barbell-rotation`** (+6.10%/yr, Sharpe +0.346, DSR 0.961) worked well before 2009 (+0.029 vs. +0.010) when Treasuries hedged equity crashes, but trailed `1/N` post-2009 (+0.648 vs. +0.921) as the 2022 inflation shock broke the negative `SMH`–`TLT` correlation.

### Finding 3: Wafer-Fab Equipment Beat the Mega-Cap Kings

One of the sharpest empirical contrasts in this deep dive is the head-to-head comparison between two identical 63-day breadth filters on `SMH`:

- **`smh-equipment-capex-lead`** (require both `AMAT` and `LRCX` positive over 63 days): **candidate**, +5.35%/yr, **Sharpe +0.329**, DSR 0.954, and a **−29.84%** max drawdown — shaving **54.8 percentage points** off `SMH` buy-and-hold (−84.63%) and beating buy-and-hold pre-2013 (+0.112 vs. +0.035).
- **`smh-megacap-breadth-filter`** (require both `NVDA` and `ASML` positive over 63 days): **rejected**, +1.89%/yr, **Sharpe +0.072**, DSR 0.645, −39.85% max drawdown, 102 trades, and a **−0.147** Sharpe before 2013.

This mirrors our earlier finding on `SOXX`: wafer-fab equipment suppliers (`AMAT` corr +0.869, `LRCX` corr +0.838) sell tools into every major foundry and memory line, so their trend captures industry-wide capital spending with far fewer false exits than idiosyncratic mega-cap leaders (`NVDA`, `ASML`).

### Finding 4: Negative Lag-1 Autocorrelation Fails After Costs, and Credit Spreads Need History

Two clean rejections round out the picture:

- **`smh-lag1-arbitrage-reversion` failed decisively (−0.90%/yr, Sharpe −0.379, DSR 0.027).** Despite `SMH`'s statistically significant −0.053 lag-1 daily autocorrelation (−4.4 SE), buying five-day −3% pullbacks inside a 200-day uptrend lost money both before 2015 (−0.155) and after 2015 (−0.036) across 245 trades. Five-day dips in a concentrated chip ETF frequently mark the opening wave of a regime break (such as Q4 2026) rather than benign one-day AP arbitrage noise, and daily round trips compound spread and UK capital-gains drag.
- **`smh-credit-spread-cycle` failed on sample length as much as signal (+4.15%/yr, Sharpe +0.072, DSR 0.548).** Our local store's `BAMLH0A0HYM2` series only begins in `2024-03-05`, restricting the backtest to 704 bars during a sideways credit regime and excluding the 2008 and 2020 credit crunches.

---

## 7. Portfolio Takeaways and Next Steps

Putting the entire `SMH` record together yields four clear rules for running capital in semiconductors:

1. **Prefer monthly equity regime switches over daily timing.** `smh-spy-regime-switch` (Sharpe +0.574, DD −29.73%, StepM pass) and `smh-qqq-tech-rotation` (Sharpe +0.445, DD −33.24%) both beat equal-weight benchmarks out of sample with 19 trades over three decades.
2. **Use volatility targeting — weekly or hourly — for standalone `SMH` exposure.** Both `smh-vol-target-hourly` (+0.441) and `smh-vix-vol-managed-trend` (+0.436, +0.979 OOS post-2015) cut `SMH`'s worst drawdowns roughly in half without destroying long-run compounding.
3. **Read equipment makers, not single mega-caps, for sector health.** `AMAT` and `LRCX` beat `NVDA` and `ASML` by +0.257 Sharpe and 10 points of drawdown protection as weekly confirmation signals.
4. **Close two data gaps before further `SMH` research.** Adding daily ETF shares-outstanding (creation/redemption flows) would allow a direct test of Brown, Davies & Ringgenberg (2021), and backfilling `fred.BAMLH0A0HYM2` back to 1997 would allow a true multi-cycle credit-spread test on `SMH`.
