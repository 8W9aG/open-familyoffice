# Heating oil against crude after a distillate report that differs from its season, hourly

Draw `draw-1227211609`: an explore draw (`strategies`, `futures`, `hourly`). The draw suggested the tickers `6E`, `MGC`, `HE`, `HO` and `CT`. This unit uses `HO` from that list, against `CL`. This thesis is committed before any test.

## The claim

Each week the EIA reports US distillate stocks. When they fall by more than usual for that week of the year, heating oil futures (`HO`) earn more than crude futures (`CL`) until the next report. When they fall by less than usual, or rise by more, `HO` earns less than `CL`. So a pair that takes its side from each report, and keeps it for the week, earns more than bills after costs.

## The mechanism

Distillate is diesel and heating oil. Low stocks leave less to absorb a shock, so holders of the fuel value it more, and the refining margin over crude rises. Stocks have a strong season, so a fall in winter alone is no news. The part of a change that differs from the same week of past years is closer to news. The claim needs that part to reach the price slowly, because the rule fills about an hour after the report. Stocks also rebuild slowly, so one week's shortage can last for more weeks, and the premium for it with them.

Who loses: refiners who sell fuel forward, and pay to pass on the price risk in a short market. So do traders who read the headline change and not its season.

The mechanism is weak at one point. The report is public to everyone at 10:30 New York time, and the first move takes minutes. A seasonal mean is also a crude forecast. Analysts publish better ones, which this repo does not have, so part of this "surprise" was expected.

## The sources

- Gorton, Hayashi and Rouwenhorst (2013), `docs/literature/commodity-futures-fundamentals.md`: low inventories go with higher later futures returns. The repo's page read the abstract, not the journal paper. The paper is about the level of stocks over months, not one week's change.
- `docs/tickers/HO.md` (`data_through: 2026-12-07`): its second idea holds `HO` long and `CL` short while distillate stocks are low. The pair and the series come from there, so this unit carries that report's hindsight. The spec sets `sample_end: 2026-12-07`. Almost no data is after it.
- Units of this registry that I read first. All were rejected, so the prior is poor:
  - `distillate-stocks-low-ho-cl-weekly` tested the report's idea, on the level of stocks, each week. Sharpe ratio −0.30.
  - `crude-draw-uso-weekly` held `USO` after a fall in crude stocks. Sharpe ratio −0.36.
  - `crude-stocks-change-uso-session` and `crude-eia-report-drift-hourly` traded crude for some hours after each report. Costs took most of the loss.

This unit differs in three ways. It reads the change less its season, not the level or the raw change. It holds the refined fuel against crude, so the oil price itself mostly cancels. It acts in the hour after the report and trades at most once a week, so costs are lower than for a trade each report day. It is a new family, because no earlier unit has this signal.

No new source was read. This run is unattended, so it read no external page.

## What the dependency graph says

Section 4 of `docs/tickers/HO.md` says that the latest build has no usable edge for `HO`. `registry/graphs/suggested-edges.json` has none for `HO`, `CL` or the distillate series. The rule uses no edge.

## The exact rule

- **Tickers:** `HO` and `CL`, Yahoo's front-month futures, which the harness back-adjusts at each roll.
- **Signal:** g is the percentage change in distillate stocks from one report to the next (`macro-calendar` `wpsr.distillate`, field `stocks`). Take g at 52, 104, 156, 208 and 260 reports back, and subtract the latest g from each. The surprise is the sum of these five differences. It is above 0 when stocks fell by more than the five-year mean for the week.
- **Position:** when the surprise is above 0, half of the book long `HO` and half short `CL`. When it is below 0, the reverse. The side can change only after a report, usually Wednesday at 10:30 New York time, and the pair is always held.
- **One expression** gives the legs opposite signs. On `HO` it reads 1 − `HO`/`CL`, and on `CL` it reads `HO`/`CL` − 1. `HO` is in dollars a gallon and `CL` in dollars a barrel, so `HO`/`CL` is about 0.04, and the signs never change. Divided by the surprise, only the sign counts.
- **Buffer:** 0.10 of a held weight, so that drift alone doesn't trade each hour.
- **Parameters:** `change: 1`, `year1` to `year5` = 52, 104, 156, 208, 260 reports, `one: 1`, `buffer: 0.10`. The five years are the EIA's own comparison. None was tuned.
- **Benchmark:** bills (`DTB3`), because the pair holds no net exposure.
- **Costs:** the harness's, with each future's spread estimated from hourly ranges (#1175).

## The result expected, and what refutes it

- **Expected:** about 100 reports and 40 to 50 changes of side in two years, a mean return a little above 0 before costs, and a net Sharpe ratio near 0.
- **Refuted** if the net Sharpe ratio is not above 0, or if the pair's mean return before costs is not above 0.
- Yahoo keeps about 730 days of hourly bars, too few to pass the deflated Sharpe ratio (#1360). So a pass of the other checks would be a reason to get longer data, not a result.
