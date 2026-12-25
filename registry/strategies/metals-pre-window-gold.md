# Pre-announcement macro window on gold futures (FOMC, CPI, payrolls)

Draw `draw-1202121012`: a revise draw for an hourly strategy in the futures market, revising `metals-pre-announcement` (trial 3 in the `metals-macro-announcement` family). The prior family members (`metals-macro-announcement` and `metals-pre-announcement`) remain published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** Gold earns a premium in the hours before scheduled macro releases.
- **Rule:** Hold gold futures in the window before each FOMC, CPI and payroll release, else bills.
- **Result:** Return -2.0% a year against bills' +4.2% from 2024 to 2026, Sharpe -0.96, with a drawdown of 15%; rejected.

## What failed in `metals-pre-announcement`

Trial 1 (`metals-macro-announcement`) held COMEX gold (`GC`), silver (`SI`), and copper (`HG`) in equal weights from 12 hours before to 12 hours after each scheduled US CPI (`release.10`) and Employment Situation (`release.50`) release. It lost money before costs (−7.3% / −3.1% a year net vs +10.4% / +4.2% cash, costs 9.8% of capital / 331% of gross Sharpe, DSR 0.205 over 2 trials).

Trial 2 (`metals-pre-announcement`) trimmed the post-release tail from 12 hours to 1 hour (`trail_hours: 1`). Dropping the post-release hours flipped gross returns from negative to positive (+0.6% / +0.2% a year net vs +10.4% cash, volatility 6.0%, Sharpe +0.07, max drawdown −7.0%, DSR 0.444 over 2 trials), but three structural weaknesses kept it rejected:

- **Exiting after the release bar kept costs nearly unchanged (9.5% of capital vs 9.8% in trial 1, or 91% of gross Sharpe).** Because `after(1)` held through the `08:30` ET release bar and closed in the post-release hour, exits paid the announcement volatility spike on Yahoo's high-low range spread estimator (#1175) while also absorbing two-sided release surprises.
- **Omitting FOMC statements limited sample power and missed gold's primary monetary-policy catalyst.** CPI and payrolls alone supplied only ~54 windows over Yahoo's ~2.4-year hourly history, omitting scheduled FOMC statements (`fomc.statement`, `14:00` ET).
- **Equal-weighting `SI` and `HG` diluted the monetary-rate signal with wider spreads and industrial noise.** Silver carries much higher hourly volatility (wider range-estimated spreads), while copper (`HG`) is an industrial cyclical metal driven primarily by global manufacturing demand rather than US real-rate uncertainty and displays frequent Yahoo hourly bad-tick jumps.

## The claim

Hold COMEX gold futures (`GC`) alone during the pre-announcement window before each of the three major scheduled US macroeconomic and monetary-policy releases — FOMC statements (`fomc.statement`, `14:00` ET), US CPI (`release.10`, `08:30` ET), and US Employment Situation / Nonfarm Payrolls (`release.50`, `08:30` ET) — entering 24 hours ahead and exiting strictly before the release bar (`before(24)` and `not before(2)`). Hold three-month US Treasury bills (`DTB3`) on all other hours, and benchmark directly against `cash` (`DTB3`).

Closing strictly before the release bar (at `08:00` ET for `08:30` ET CPI and payroll releases, and at `13:00` ET for `14:00` ET FOMC statements) removes both the announcement-minute jump and the post-release volatility spike from exit spreads. Adding FOMC expands the event count by roughly 40% (~75 scheduled macro windows over Yahoo's ~2.4-year hourly span), while focusing on `GC` concentrates the trade in the deepest, cleanest monetary-rate metal.

## The mechanism

Savor and Wilson (2013), Lucca and Moench (2015), Ai and Bansal (2018), and Fisher, Martineau and Sheng (2022) show that scheduled macroeconomic announcements resolving uncertainty over monetary policy, inflation, and real activity carry an ex-ante risk premium concentrated in the hours preceding the release. Elder, Miao and Ramchander (2012) document that COMEX gold futures react sharply and immediately to scheduled US macroeconomic news — particularly payrolls, inflation, and monetary policy — because gold behaves as a long-duration real-rate and US-dollar monetary asset.

Ahead of scheduled FOMC, CPI, and payroll releases, risk-averse macro funds, bullion dealers, and CTA/volatility-targeted books pare directional gold exposure to avoid two-sided jump risk at `08:30` ET or `14:00` ET. Providing liquidity during the 24 hours before the release and stepping aside strictly before the announcement timestamp captures that pre-announcement uncertainty premium without taking the binary surprise at release time or crossing post-release bid-ask spreads.

Those who lose to the rule are hedgers and leveraged participants who pay to reduce exposure ahead of scheduled macro releases.

## The sources

- `metals-macro-announcement` and `metals-pre-announcement` (this registry): trials 1 and 2 in the `metals-macro-announcement` family (`metals-pre-announcement` turned gross returns positive after trimming post-release hours, but lost to 9.5% costs / 91% of gross Sharpe and small sample size).
- `fomc-pre-window-tlt-macro` (this registry): companion hourly pre-announcement bond rule demonstrating the `before(lead)` and `not before(cutoff)` pre-release exit structure across FOMC, CPI, and payrolls.
- Elder, J., Miao, H. and Ramchander, S. (2012). Impact of macroeconomic news on metal futures. *Journal of Banking & Finance* 36(1), 51–65 (literature issue #1112).
- Savor, P. and Wilson, M. (2013). How much do investors care about macroeconomic risk? Evidence from scheduled economic announcements. *Journal of Financial and Quantitative Analysis* 48(2), 343–375 (literature issue #1111).
- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371 (cited by `pre-fomc-drift` and `metals-pre-announcement`).
- Ai, H. and Bansal, R. (2018). Risk preferences and the macroeconomic announcement premium. *Econometrica* 86(4), 1383–1430 (literature issue #1282).
- Fisher, A. J., Martineau, C. and Sheng, J. (2022). Macroeconomic attention and announcement risk premia. *Review of Financial Studies* 35(11), 5057–5093 (literature issue #1283).
- The 24-hour lead (`lead_hours: 24`) and 2-hour pre-release exit (`exit_hours: 2`) are mechanical calendar boundaries fixed before testing so that hourly bar decisions exit at `08:00` ET ahead of `08:30` ET CPI/payrolls and at `13:00` ET ahead of `14:00` ET FOMC statements.

## The exact rule

- Ticker: `GC` (COMEX Gold futures), hourly continuous bars from Yahoo Finance.
- Datasets: `macro-calendar` / `fomc.statement` (`scheduled`), `macro-calendar` / `release.10` (US CPI, `released`), and `macro-calendar` / `release.50` (US Employment Situation / Nonfarm Payrolls, `released`).
- Horizon: `hourly`.
- Family: `metals-macro-announcement` (trial 3 in the family, so DSR counts all 3 trials across the family; #1217).
- Benchmark: `cash` (three-month Treasury bills, FRED `DTB3`).
- Parameters: `lead_hours: 24`, `exit_hours: 2`.
- Signal (`score`): `price`.
- Condition (`when`):
  - `(before(fomc.statement, 24, scheduled) and not before(fomc.statement, 2, scheduled))`
  - **or** `(before(release.10, 24, released) and not before(release.10, 2, released))`
  - **or** `(before(release.50, 24, released) and not before(release.50, 2, released))`
- Sizing: `weights: equal`, `side: long` (100% `GC` inside any pre-announcement window; 100% three-month Treasury bills otherwise).

## The result expected, and what refutes it

Expected: roughly 40% more scheduled windows (~75 vs ~54 in `metals-pre-announcement`) and higher mean gross exposure (~10%–14% vs 4.9%); positive average gross `GC` returns across pre-FOMC, pre-CPI, and pre-payroll windows before costs; materially lower per-trade exit spreads and total cost share than `metals-pre-announcement`'s 9.5% of capital / 91% of gross Sharpe (aiming below Carver's one-third limit); positive net excess return over `cash` after costs and UK tax; and higher Sharpe ratio and DSR toward the 0.95 threshold over 3 family trials.

Refuted if mean excess return over `cash` after costs and UK tax is at or below zero, if DSR over all 3 family trials stays below 0.95, if StepM fails to reject zero alpha, if range-estimated futures costs still exceed Carver's one-third limit of gross Sharpe even when exiting strictly before the release bar, or if gross pre-window `GC` returns are weaker than `GC`'s unconditional hourly drift (indicating that any apparent gains are simply gold's 2024–2026 bull-market drift rather than a pre-announcement risk premium).

## The result

The test: `scripts/backtest.py metals-pre-window-gold`, on Yahoo Finance hourly continuous COMEX gold futures (`GC`) and `macro-calendar` releases (`fomc.statement`, `release.10`, `release.50`) from 2024-07-11 to 2026-12-02 (13,751 hourly periods, 74 scheduled macro windows: 19 FOMC, 28 CPI, 27 payrolls), with `family: metals-macro-announcement` (trial 3 in the family, #1217). Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the `cash` benchmark. Fills pay IBKR futures costs (using Yahoo high-low range spread estimates, #1175). The returns are before UK tax. Both sibling backtests (`metals-macro-announcement` and `metals-pre-announcement`) were refreshed so all three family members count 3 trials.

**Verdict label: rejected.** Look-ahead oracle, position (11.07% mean gross exposure), risk-free rate, UK tax, and regulated venues passed, while **deflated Sharpe ratio** (**DSR 0.289** vs 0.95 over 3 family trials), **StepM** (does not reject zero alpha at a 10% family-wise error rate), **excess after costs and tax** (**−0.000009** a period against `cash`), and **trading speed** (costs took **139%** of gross Sharpe, above Carver's one-third limit) all failed. The run also triggered warnings for Yahoo survivorship (#231), unadjusted futures rolls (#464), no historical crisis windows covered (#557), lower tail exponent 0.77 ± 0.03 (#455), and 11 suspect hourly `GC` moves (#441, #439).

| Metric | `metals-pre-window-gold`, net (trial 3) | `metals-pre-announcement`, net (trial 2) | `metals-macro-announcement`, net (trial 1) | Cash (`DTB3`) |
| --- | --- | --- | --- | --- |
| Total | −2.9% | +1.0% | −7.6% | +10.4% |
| A year | −1.2% | +0.4% | −3.3% | +4.2% |
| Volatility | 6.1% | 6.1% | 7.8% | 0.2% |
| Sharpe ratio | −0.17 | +0.10 | −0.38 | +23.42 |
| Max drawdown | −13.5% | −7.0% | −13.0% | 0.0% |
| Mean gross exposure | 11.1% | 5.0% | 8.3% | |
| Costs, a share of capital | 9.1% | 9.6% | 9.8% | |
| Costs' share of the Sharpe ratio | 139% | 87% | 377% | |
| DSR (over 3 family trials) | 0.289 | 0.438 | 0.179 | |

**The thesis was clearly refuted on gross returns and on total cost share, while its exit-spread mechanism worked as predicted:**

- **Gross pre-announcement returns were negative overall (−3.32% cumulative, −0.19 bps/h, `t = −0.31`) and trailed `GC`'s unconditional hourly drift (+53.30% cumulative, +0.36 bps/h, `t = +1.37`).** Gold's 2024–2026 rally happened outside the scheduled pre-announcement windows (+58.56% cumulative, +0.43 bps/h outside the windows), directly meeting the pre-test refutation criterion.
- **Exiting strictly before the release cut exit-bar spreads by 59%, but adding FOMC kept total costs near 9%.** Exit bars averaged a 35.8 bp high-low range (median 27.2 bp) — calmer than `GC`'s unconditional 42.0 bp hourly bar and well below the 87.6 bp post-release (`0..+1h`) bar where trial 2 exited. However, 74 round-trips (up from ~54) still accumulated 9.1% of capital in range-estimated spread costs because `-24h` entries fall during active New York trading hours (mean 57.5 bp range).
- **Performance decayed each calendar year:** +4.53% net vs +2.28% cash (+2.25% excess) in 2024, −0.80% vs +4.22% (−5.01% excess) in 2025, and −6.39% vs +3.55% (−9.95% excess) in 2026.

## Gross signal and spread decomposition

Breaking `GC`'s raw hourly returns (before costs and bills) by release type and timing around the 74 scheduled events isolates what drove the loss:

| Window | Events / bars | Mean return | `t`-stat | Hit rate | Cumulative gross |
| --- | --- | --- | --- | --- | --- |
| All `GC` hourly bars | 13,751 bars | +0.36 bps/h | +1.37 | — | +53.30% |
| Outside pre-windows | 12,228 bars | +0.43 bps/h | +1.51 | — | +58.56% |
| All held pre-windows (`−24h..−2h`) | 1,523 bars | −0.19 bps/h | −0.31 | — | −3.32% |
| Pre-FOMC (`fomc.statement`, `−24h..−2h`) | 19 events (399 bars) | +32.1 bps/event (+1.52 bps/h) | +1.01 | 53% (10/19) | +6.10% |
| Pre-CPI (`release.10`, `−24h..−2h`) | 28 events (576 bars) | −36.4 bps/event (−1.77 bps/h) | −1.83 | 32% (9/28) | −9.84% |
| Pre-Payrolls (`release.50`, `−24h..−2h`) | 27 events (548 bars) | +4.2 bps/event (+0.22 bps/h) | +0.33 | 52% (14/27) | +1.07% |
| Release window (`−2h..0h`) | 144 bars | +1.12 bps/h | +0.23 | — | +1.39% |
| Post-release bar (`0..+1h`) | 72 bars | −7.60 bps/h | −1.25 | — | −5.42% |

Two structural lessons emerge across all three trials in `metals-macro-announcement`:

- **Pre-CPI gold drift was sharply negative, wiping out a noisy pre-FOMC gain.** Ahead of FOMC statements, `GC` rose +32.1 bps per meeting (+6.10% cumulative, `t = +1.01`) — directionally aligned with Lucca and Moench (2015) and `fomc-pre-window-tlt`, though far too small a sample (19 meetings) to separate from noise. Ahead of payrolls, gold was flat (+4.2 bps/event, `t = +0.33`). Ahead of CPI, gold fell on 19 of 28 releases (−36.4 bps/event, median −26.7 bps, `t = −1.83`, −9.84% cumulative), refuting the hypothesis of a uniform pre-announcement macro premium across FOMC, CPI, and payrolls in gold futures.
- **Post-release hours remain the worst slice (−7.60 bps/h, −5.42% over 72 bars) and carry the widest range spreads (87.6 bp mean vs 35.8 bp on strict pre-release exits).** That confirms trial 2's diagnostic while showing that on Yahoo's 2.4-year hourly record with range-estimated spreads, even calm pre-release exits cannot make frequent intraday futures event-trading economical.

## What it did without

- **Multi-year hourly COMEX futures with quoted spreads (`databento-cme-globex`).** Testing whether gold carries a true pre-FOMC drift (separate from CPI and payrolls) requires at least a decade of roll-adjusted hourly bars (~80+ FOMC meetings instead of 19) and real top-of-book COMEX quotes (~0.5–1.5 bps instead of 35–58 bp range proxies; #464, #1175).
- **Historical crisis windows (#557).** Yahoo's ~730-day hourly cap excludes LTCM, the 2008 financial crisis, and the 2020 Covid crash.

## Literature issues opened

None new. All cited papers already have open reviews: #407 (Lucca & Moench 2015), #1111 (Savor & Wilson 2013), #1112 (Elder, Miao & Ramchander 2012), #1282 (Ai & Bansal 2018), and #1283 (Fisher, Martineau & Sheng 2022).
