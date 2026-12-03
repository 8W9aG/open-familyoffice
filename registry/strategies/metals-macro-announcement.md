# Metal futures across scheduled CPI and payroll releases

Draw `draw-1201235508`: an explore draw for an hourly strategy in the futures market. This thesis is committed before any test.

## In brief

- **Claim:** Metal futures earn a premium around scheduled CPI and payroll releases.
- **Rule:** Hold equal shares of GC, SI and HG from 12 hours before to 12 hours after each CPI or payroll release, else bills.
- **Result:** Sharpe -0.91 and -3.3% a year, against bills' +4.2% a year, from 2024 to 2026, with a drawdown of 13%; rejected.

## The claim

Hold equal shares of COMEX gold (`GC`), silver (`SI`) and copper (`HG`) futures during the 24-hour window centered on each scheduled US Consumer Price Index (`release.10`) and Employment Situation / Nonfarm Payrolls (`release.50`) release: from 12 hours before the 08:30 ET release to 12 hours after it. Hold three-month Treasury bills (`DTB3`) on all other hours. This rule captures the scheduled macroeconomic announcement risk premium documented by Savor and Wilson (2013) across the metal futures that Elder, Miao and Ramchander (2012) show react most sharply at 08:30 ET, earning a positive net excess return over `cash`.

## The mechanism

Savor and Wilson (2013) show that investors earn a large share of annual asset risk premia on scheduled macroeconomic announcement days (inflation, employment and FOMC releases) because investors demand compensation for bearing non-diversifiable macro uncertainty as it resolves. Elder, Miao and Ramchander (2012) show using intraday data on COMEX gold, silver and copper futures that 08:30 ET US macroeconomic announcements — especially nonfarm payrolls and inflation prints — trigger the sharpest volume, volatility and price-discovery reactions in metals.

Because both CPI and Employment Situation releases occur at 08:30 ET (one hour before US stock exchanges open), 23-hour COMEX futures (`GC`, `SI`, `HG`) allow continuous hourly exposure across the announcement window. Concentrating futures exposure inside roughly 24 scheduled release windows per year avoids paying daily or weekly turnover drag while capturing macroeconomic announcement-risk resolution. Those who lose to the rule are risk-averse investors who cut exposure before major macro releases to avoid jump risk and buy back after uncertainty clears.

Crude oil (`CL`) is excluded to keep the sleeve focused on COMEX metals (`GC`, `SI`, `HG`) studied by Elder et al. (2012).

## The sources

- Savor, P. and Wilson, M. (2013). How much do investors care about macroeconomic risk? Evidence from scheduled economic announcements. *Journal of Financial and Quantitative Analysis* 48(2), 343–375. <https://doi.org/10.1017/S002210901300015X>. Only its citation and summary findings were read here. A literature issue will be opened for a full review.
- Elder, J., Miao, H. and Ramchander, S. (2012). Impact of macroeconomic news on metal futures. *Journal of Banking & Finance* 36(1), 51–65. <https://doi.org/10.1016/j.jbankfin.2011.06.007>. Only its citation and abstract/summary findings were read here. A literature issue will be opened for a full review.
- The 12-hour pre-release and 12-hour post-release bounds around 08:30 ET (a symmetric 24-hour window) are un-tuned choices fixed before testing. In `macro-calendar`, each release date is known from 00:00 ET the day before (32.5 hours ahead), so the 12-hour lead has zero look-ahead.

## The exact rule

- Tickers: `GC` (gold), `SI` (silver) and `HG` (copper), Yahoo Finance hourly continuous front-month futures.
- Datasets: `macro-calendar` / `release.10` (CPI, registered as untradable ticker `CPI-RELEASE`) and `macro-calendar` / `release.50` (Employment Situation, registered as untradable ticker `NFP-RELEASE`).
- Horizon: `hourly`.
- Parameters: `lead_hours: 12`, `trail_hours: 12`.
- Signal (`score`): `price` (positive constant selection whenever `when` holds).
- Condition (`when`): `before(macro-calendar, release.10, lead_hours, released) or after(macro-calendar, release.10, trail_hours, released) or before(macro-calendar, release.50, lead_hours, released) or after(macro-calendar, release.50, trail_hours, released)`.
- Sizing: `weights: equal`, `side: long` (equal 1/3 shares of `GC`, `SI` and `HG` inside each 24-hour release window; 100% three-month Treasury bills otherwise).
- Benchmark: `cash` (FRED three-month Treasury bill rate, `DTB3`), so the strategy must earn excess return above Treasury bills rather than riding passive bill carry.

## The result expected, and what refutes it

Expected: positive average gross return across the roughly 50 to 70 scheduled CPI and payroll windows in Yahoo's 730-day hourly record, positive mean excess return over `cash` after costs, and low maximum drawdown. Because Yahoo's continuous futures carry wide range-based spread estimates (33 to 53 bps), ~24 round trips a year could eat into a modest announcement premium.

Refuted if mean excess return over `cash` after costs and UK tax is at or below zero, if the average gross return across CPI and payroll windows is at or below zero, if DSR fails 0.95, or if costs take more than Carver's one-third limit of gross Sharpe.

## The result

The test: `scripts/backtest.py metals-macro-announcement`, on Yahoo Finance hourly continuous bars for `GC`, `SI` and `HG` and `macro-calendar` `release.10` (CPI) and `release.50` (Employment Situation) from 2024-07-11 to 2026-12-01 (13,743 periods, 54 announcement windows). Idle cash earns FRED's three-month bill rate (`DTB3`), and UK tax applies.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.284 against the level 0.95, over 1 trial. StepM does not reject zero alpha at a 10% family-wise error rate. Mean excess return over `cash` after costs and UK tax is −0.000012 a period.

| Metric | Strategy, net | Cash (`DTB3`) |
| --- | --- | --- |
| Total | −7.3% | +10.4% |
| A year | −3.1% | +4.2% |
| Volatility | 7.8% | 0.2% |
| Sharpe ratio | −0.37 | +23.42 |
| Max drawdown | −13.0% | 0.0% |

Mean gross exposure was 8.2%, and turnover was 0.8% a rebalance. Costs summed to 9.8% of capital over 2.4 years and took 330% of the Sharpe ratio before costs (far above Carver's one-third limit).

**The signal before costs.** Across the 54 scheduled CPI and payroll windows (1,148 hourly bars), equal-weight metals lost money even before trading costs, while rallying strongly outside those windows:

| Slice | Windows / bars | Mean gross (bps) | t-stat | Hit rate | Compounded |
| --- | --- | --- | --- | --- | --- |
| All 54 windows (equal-weight metals) | 54 windows | −10.22 | −0.41 | 51.9% | −6.21% |
| CPI windows (`release.10`) | 28 windows | +4.63 | +0.19 | 50.0% | +1.07% |
| NFP windows (`release.50`) | 26 windows | −26.20 | −0.60 | 53.8% | −7.20% |
| `GC` across all 54 windows | 54 windows | +2.06 | +0.12 | 53.7% | +0.66% |
| `SI` across all 54 windows | 54 windows | −8.68 | −0.24 | 53.7% | −6.39% |
| `HG` across all 54 windows | 54 windows | −23.63 | −0.75 | 50.0% | −13.31% |
| Outside windows (equal-weight metals) | 12,578 bars | +0.41 / bar | — | — | +53.17% |

**The thesis did not hold.** Every refutation condition triggered: the gross signal averaged −10.22 bps per window (−6.21% compounded), net excess return over `cash` was negative (−3.1%/yr vs +4.2%/yr), DSR was 0.284, and costs took 330% of gross Sharpe. Unlike equities in Savor and Wilson (2013), COMEX metal futures earned their gains outside CPI and payroll announcements (+53.17%) and lost money across NFP releases (−7.20%), especially in copper (`HG`, −13.31%).

## What it did without

- **A long intraday record.** Yahoo Finance keeps only about 2.4 years of hourly futures bars (54 CPI and payroll releases here), leaving low power on one macro regime.
- **Release-surprise direction.** Elder, Miao and Ramchander (2012) show that gold/silver and copper react with opposite signs to unexpected economic growth surprises, whereas this rule held all three unconditionally long.
- **Back-adjusted futures and quoted spreads.** Yahoo's continuous futures include unadjusted roll jumps and wide range-estimated spreads, though the −6.21% gross loss means tighter spreads would not rescue the rule.
- **The full papers.** We read only the citations and summary findings of Savor and Wilson (2013) and Elder et al. (2012) before testing. #1111 and #1112 ask for full reviews.

## Literature issues opened

- #1111: Savor & Wilson (2013), *Journal of Financial and Quantitative Analysis*.
- #1112: Elder, Miao & Ramchander (2012), *Journal of Banking & Finance*.
