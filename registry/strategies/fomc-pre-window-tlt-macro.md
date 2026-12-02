# Pre-announcement macro window on long-term Treasuries (FOMC, CPI, payrolls)

Draw `draw-1202083548`: a revise draw for an hourly strategy in the bonds market, revising `fomc-pre-window-tlt` (trial 3 in the `fomc-window-tlt` family). This thesis is committed before any test.

## The claim

Hold `TLT` (iShares 20+ Year Treasury Bond ETF) during the pre-announcement window before each of the three major scheduled US monetary-policy and macroeconomic releases — FOMC statements (`fomc.statement`, 14:00 ET), US Consumer Price Index (`release.10`, 08:30 ET), and US Employment Situation / Nonfarm Payrolls (`release.50`, 08:30 ET) — exiting cleanly before each release time so the book never takes the announcement jump itself. Hold three-month US Treasury bills (`DTB3`) on all other hours, and benchmark directly against `cash` (`DTB3`).

This revision directly addresses why `fomc-pre-window-tlt` (`candidate`, +16.3% / +5.3%/yr net vs +4.4% `cash`, excess Sharpe +0.51, DSR 1.000, max drawdown −0.8%, costs 3% of gross Sharpe) failed **StepM**:

- Across Yahoo Finance's ~730-day hourly history, FOMC meets only 8 times a year (**23 scheduled events** in `fomc-pre-window-tlt`), giving a pre-FOMC gross return of +11.51 bps/meeting but a `t`-statistic of only +0.88 — far too few independent observations to reject zero alpha at a 10% family-wise error rate.
- Expanding the identical pre-announcement risk-premium window to include monthly US CPI and Nonfarm Payrolls (each 12 scheduled releases a year) quadruples the event sample from ~23 to roughly **90+ scheduled macro windows** over the same hourly span while maintaining `TLT`'s 1 bp quoted spread and zero exposure to the release surprises themselves.

## The mechanism

Ai and Bansal (2018) and Savor and Wilson (2013) establish that scheduled macroeconomic announcements resolving uncertainty about monetary policy, inflation, and real activity carry a systematic pre-announcement risk premium under generalized risk sensitivity. Fisher, Martineau and Sheng (2022) further show that elevated macroeconomic attention ahead of scheduled FOMC, CPI, and employment releases concentrates risk premia into the hours immediately preceding the announcement, while Pan and Peng (2024) document this pre-announcement bond rally in long-term US Treasuries ahead of FOMC meetings.

In long-duration Treasuries (`TLT`), risk-averse duration holders and dealers shed duration exposure ahead of scheduled FOMC, CPI, and payroll releases to avoid two-sided macro-surprise jump risk. Stepping in during the pre-release window — and exiting strictly before the scheduled timestamp — collects that ex-ante liquidity and uncertainty premium without taking the directional policy or inflation surprise at 14:00 ET (FOMC) or 08:30 ET (CPI and payrolls):

- **FOMC (`14:00` ET on day 0, `fomc.statement`, `field: scheduled`):** `before(24)` and `not before(2)` holds `TLT` from the `14:30` ET bar on day −1 through the `11:30` ET bar on day 0, exiting at the `12:30` ET bar close (`13:30` ET, 30 minutes before the 14:00 ET statement).
- **CPI (`release.10`, `08:30` ET on day 0, `field: released`) and Payrolls (`release.50`, `08:30` ET on day 0, `field: released`):** `before(24)` and `not before(17.5)` enters at the `09:30` ET bar on day −1 (23 hours before the 08:30 ET release, strictly after the release date is known from `00:00` ET on day −1) and exits on the `15:30` ET bar on day −1 (`17.0` hours before 08:30 ET, closing the position at the `16:00` ET market close on day −1 — cleanly before the overnight 08:30 ET macro release).

Those who lose to the rule are institutional bond desks and duration-hedged portfolios that pay to reduce duration risk ahead of scheduled macro releases.

## The sources

- `fomc-pre-window-tlt` and `fomc-window-tlt` (this registry): prior trials in the `fomc-window-tlt` family (`fomc-pre-window-tlt` earned +11.51 bps/meeting gross, excess Sharpe +0.51 over `cash`, DSR 1.000, costs 3% of gross Sharpe, but failed StepM across n = 23 FOMC meetings).
- Pan, J. and Peng, Q. (2024). The pre-FOMC drift and the secular decline in long-term interest rates. SSRN Working Paper 4764451 (literature issue #1138).
- Savor, P. and Wilson, M. (2013). How much do investors care about macroeconomic risk? Evidence from scheduled economic announcements. *Journal of Financial and Quantitative Analysis* 48(2), 343–375 (literature issue #1111).
- Ai, H. and Bansal, R. (2018). Risk preferences and the macroeconomic announcement premium. *Econometrica* 86(4), 1383–1430. <https://doi.org/10.3982/ECTA14607>. Only its citation and summary findings were read here. A literature issue will be opened for a full review.
- Fisher, A. J., Martineau, C. and Sheng, J. (2022). Macroeconomic attention and announcement risk premia. *Review of Financial Studies* 35(11), 5057–5093. <https://doi.org/10.1093/rfs/hhac019>. Only its citation and summary findings were read here. A literature issue will be opened for a full review.
- The 24-hour lead window and exact pre-release cutoffs (`2` hours for 14:00 ET FOMC; `17.5` hours for 08:30 ET CPI and payrolls, corresponding to the day −1 market close) are mechanical calendar boundaries fixed before testing.

## The exact rule

- Ticker: `TLT` (iShares 20+ Year Treasury Bond ETF, 1 bp quoted spread), hourly bars from Yahoo Finance.
- Datasets: `macro-calendar` / `fomc.statement` (`scheduled`), `macro-calendar` / `release.10` (US CPI, `released`), and `macro-calendar` / `release.50` (US Employment Situation / Nonfarm Payrolls, `released`).
- Horizon: `hourly`.
- Family: `fomc-window-tlt` (trial 3 in the family, so DSR counts all trials in the family; #1217).
- Benchmark: `cash` (three-month Treasury bills, FRED `DTB3`).
- Parameters: `lead_hours: 24`, `fomc_cutoff_hours: 2`, `early_cutoff_hours: 17.5`.
- Signal (`score`): `price`.
- Condition (`when`):
  - `(before(fomc.statement, 24, scheduled) and not before(fomc.statement, 2, scheduled))`
  - **or** `(before(release.10, 24, released) and not before(release.10, 17.5, released))`
  - **or** `(before(release.50, 24, released) and not before(release.50, 17.5, released))`
- Sizing: `weights: equal`, `side: long` (100% `TLT` inside any pre-announcement window; 100% three-month Treasury bills otherwise).

## The result expected, and what refutes it

Expected: roughly fourfold higher event count (~90 scheduled macro windows) and higher mean gross exposure (~7%–10% vs 2.3% in `fomc-pre-window-tlt`); positive average gross `TLT` returns across all three event types (FOMC, CPI, and payrolls) before costs; low trading costs well inside Carver's one-third limit of gross Sharpe (`trading speed` pass, thanks to `TLT`'s 1 bp quoted spread); positive net excess return over `cash` after costs and UK tax; and higher statistical power toward passing StepM and DSR (0.95 over the 3-trial family).

Refuted if mean excess return over `cash` after costs and UK tax is at or below zero, if DSR fails 0.95 across the family, if StepM still fails to reject zero alpha, if costs exceed Carver's one-third limit, or if pre-CPI and pre-payroll `TLT` windows earn zero or negative gross returns (showing that the pre-FOMC bond drift in `fomc-pre-window-tlt` does not generalize to CPI and payroll releases in 2024–2026).
