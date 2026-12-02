# Pre-announcement macro window on gold futures (FOMC, CPI, payrolls)

Draw `draw-1202121012`: a revise draw for an hourly strategy in the futures market, revising `metals-pre-announcement` (trial 3 in the `metals-macro-announcement` family). The prior family members (`metals-macro-announcement` and `metals-pre-announcement`) remain published unchanged. This thesis is committed before any test.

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
