# Pre-announcement macro window on long-term Treasuries (FOMC, CPI, payrolls)

Draw `draw-1202083548`: a revise draw for an hourly strategy in the bonds market, revising `fomc-pre-window-tlt` (trial 3 in the `fomc-window-tlt` family). This thesis is committed before any test.

## In brief

- **Claim:** Bonds rise before US policy and macro releases, so holding TLT before them beats bills.
- **Rule:** Hold TLT in the 24 hours before each FOMC statement, CPI release and payrolls release, and leave before the release, else bills.
- **Result:** Sharpe +0.49 and +5.9% a year, against bills' +4.4% a year, from 2024 to 2026, with a drawdown of 3%, under decision rule version 6 (#1562); rejected.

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

## The result

The test: `scripts/backtest.py fomc-pre-window-tlt-macro`, on Yahoo Finance hourly `TLT` bars and `macro-calendar` releases (`fomc.statement`, `release.10`, `release.50`) from 2024-01-04 to 2026-12-01 (5,072 hourly periods, 90 scheduled pre-announcement windows), with `family: fomc-window-tlt` (trial 3 in the family, #1217). Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the `cash` benchmark. Fills pay IBKR costs (using `TLT`'s 1 bp quoted spread). The returns are before UK tax.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/fomc-pre-window-tlt-macro.json`) has a DSR of 0.569, against 0.989 before. The failed gating checks are: deflated Sharpe ratio, StepM. The text below is from the run before the change.

**Verdict label: candidate.** Look-ahead oracle, **deflated Sharpe ratio** (**DSR 0.990** against 0.95, **over all 3 trials in the `fomc-window-tlt` family**), **excess after costs and tax** (**+0.000005** a period over `cash`), **position** (mean gross exposure **10.27%**, up 4.5× from 2.27% in `fomc-pre-window-tlt`), **trading speed** (costs took **11%** of gross Sharpe, inside Carver's one-third limit), and **market competitor** (**+0.000021** a period over `AGG`) all passed. **StepM still failed:** at a 10% family-wise error rate, StepM on alpha does not reject zero over this 2.9-year hourly sample. The run also triggered a Hill tail-exponent warning (lower tail exponent 0.47 ± 0.03, #455, reflecting the 90% zero-excess cash hours alongside 10% bond-window hours).

| Metric | Strategy, net | Cash (`DTB3`) | Prior `fomc-pre-window-tlt`, net | Original `fomc-window-tlt`, net |
| --- | --- | --- | --- | --- |
| Total | +18.3% | +13.4% | +16.3% | +14.5% |
| A year | +5.9% | +4.4% | +5.3% | +4.8% |
| Volatility | 3.0% | 0.3% | 1.7% | 3.4% |
| Sharpe ratio | +1.91 | +16.41 | +2.98 | +1.41 |
| Max drawdown | −2.8% | 0.0% | −0.8% | −3.1% |

Annualized excess Sharpe ratio over three-month Treasury bills was **+0.49** (`+0.0117` a period, vs `+0.51` in `fomc-pre-window-tlt`), lifting net return over `cash` from +2.9 percentage points (+0.9%/yr) in `fomc-pre-window-tlt` to **+4.9 percentage points (+1.5%/yr)**. Costs summed to 2.2% of capital across ~90 round trips (11% of gross Sharpe), with 3.5% turnover a rebalance, 10.3% time in market, and **+14.4% capital efficiency**.

**Event-type gross `TLT` decomposition before costs (2024–2026, 5,072 hourly periods).** Separating the three scheduled macro releases shows that all three contributed positive pre-announcement bond returns while `TLT` fell −22.79% outside those windows:

| Window (before costs, hourly `TLT` close) | Events | Held bars | Mean gross (bps/event) | Median (bps) | Event t-stat | Hit rate | Mean (bps/hr) | Compounded return |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FOMC (`24h -> 2h` before 14:00 ET) | 23 | 115 | +11.51 | −2.90 | +0.88 | 43.5% | +2.30 | +2.64% |
| US CPI (`24h -> 17.5h` before 08:30 ET) | 35 | 210 | +4.29 | −0.54 | +0.45 | 48.6% | +0.72 | +1.46% |
| US Payrolls (`24h -> 17.5h` before 08:30 ET) | 33 | 198 | +5.78 | +1.16 | +0.85 | 51.5% | +0.97 | +1.90% |
| **Union (actual rule)** | **90** | **522** | **+6.78** | **−0.85** | **+1.17** | **47.8%** | **+1.17** | **+6.15%** |
| Outside all pre-announcement windows | — | 4,550 | — | — | — | — | −0.52 (t = −1.18) | −22.79% |

**Did the thesis hold? Directionally yes across all three release types, while StepM remained unpassed.** Every scheduled release type — FOMC (+11.51 bps/event, +2.64%), CPI (+4.29 bps/event, +1.46%), and Nonfarm Payrolls (+5.78 bps/event, +1.90%) — delivered positive pre-announcement gross `TLT` returns against a −22.79% backdrop outside the windows. Adding CPI and payrolls quadrupled the sample (23 → 90 windows), lifted compounded gross price gain from +2.64% to +6.15%, raised the window `t`-statistic from +0.88 to +1.17, lifted net excess over `cash` from +0.9%/yr to +1.5%/yr, and still passed DSR (0.990) across all three family trials. Yet because CPI (+0.72 bps/hr) and payrolls (+0.97 bps/hr) carried smaller per-hour premia than FOMC (+2.30 bps/hr) and the Yahoo hourly span covers only 2.9 years, `t = +1.17` still fell short of StepM's 10% family-wise error bar (triggering our StepM refutation condition).

## What it did without

- **Multi-decade history for genuine StepM power.** Even with 90 events across FOMC, CPI, and payrolls, Yahoo Finance's ~730-day hourly ceiling limits statistical power (`t = +1.17` over 2.9 years, vs ~800+ macro events available over 2002–2026 on daily `TLT` bars). Moving the same day-before FOMC/CPI/payrolls rule to daily `TLT` bars (or sourcing multi-decade intraday bond futures via Databento CME) is the natural path to test whether the +0.49 annualized excess Sharpe holds over two decades.
- **Macroeconomic attention conditioning.** Fisher, Martineau and Sheng (2022) and Pan and Peng (2024) argue that pre-announcement bond premia concentrate when ex-ante macro uncertainty or attention is elevated; this rule held unconditionally before every release.
- **The full papers.** We read only citations and summary findings of Ai and Bansal (2018) and Fisher, Martineau and Sheng (2022) before testing. #1282 and #1283 ask for full reviews (alongside existing #1111, #1138, #1139, and #1084).

## Literature issues opened

- #1282: Ai & Bansal (2018), *Econometrica*.
- #1283: Fisher, Martineau & Sheng (2022), *Review of Financial Studies*.
